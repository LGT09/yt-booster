from __future__ import annotations

import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field

from .config import Settings
from .hit import fire
from .logger_shim import log
from .proxy_fetch import parse_entries, probe_all
from .proxy_pool import ProxyPool
from .stats import Stats
from .store import ResultStore
from .urlparse import extract_video_id, target_url

@dataclass
class Job:
    id: str
    url: str
    mode: str
    total: int
    status: str = "queued"
    done: int = 0
    phase: str = ""
    created: float = field(default_factory=time.time)
    stats: Stats = field(default_factory=Stats)
    stop: threading.Event = field(default_factory=threading.Event)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def bump(self) -> None:
        with self._lock:
            self.done += 1

    def snapshot(self) -> dict:
        s = self.stats.snapshot()
        with self._lock:
            return {"job_id": self.id, "url": self.url, "mode": self.mode,
                    "total": self.total, "done": self.done, "status": self.status,
                    "phase": self.phase, "ok": s["ok"], "failed": s["failed"],
                    "blocked": s["blocked"], "elapsed": round(time.time() - self.created, 1)}

class JobManager:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.jobs: dict[str, Job] = {}
        self._lock = threading.Lock()
        self.pool = ProxyPool()
        self.store = ResultStore()
        self._bootstrap()

    def _bootstrap(self) -> None:
        raw = self.settings.proxy.env_raw
        if raw:
            self.pool.load(parse_entries(raw))
            log.info("loaded %d proxies from env", self.pool.total)
            self.settings.proxy.enabled = self.pool.total > 0
            return
        if self.settings.proxy.enabled:
            try:
                self.pool = ProxyPool.from_file(self.settings.proxy.list_file)
                self.settings.proxy.enabled = self.pool.total > 0
            except FileNotFoundError:
                self.settings.proxy.enabled = False

    def set_proxies(self, text: str) -> int:
        self.pool.load(parse_entries(text))
        self.settings.proxy.enabled = self.pool.total > 0
        return self.pool.total

    def submit(self, url: str, mode: str, count: int) -> Job:
        vid = extract_video_id(url)
        kind = "shorts" if "/shorts/" in url.lower() else "watch"
        job = Job(id=uuid.uuid4().hex[:12], url=target_url(vid, kind), mode=mode, total=count)
        with self._lock:
            self.jobs[job.id] = job
        threading.Thread(target=self._run, args=(job,), daemon=True).start()
        return job

    def get(self, jid: str) -> Job | None:
        return self.jobs.get(jid)

    def recent(self, n: int = 20) -> list[dict]:
        with self._lock:
            jobs = sorted(self.jobs.values(), key=lambda j: j.created, reverse=True)
        return [j.snapshot() for j in jobs[:n]]

    def _ensure_proxies(self, job: Job) -> None:
        if not self.settings.proxy.enabled or self.pool.alive > 0:
            return
        if not self.settings.proxy.auto_fetch:
            return
        from . import proxy_fetch

        job.phase = "fetching proxies"
        try:
            cands = proxy_fetch.gather(self.settings.proxy.max_fetch)
            job.phase = "probing proxies"
            alive = proxy_fetch.probe_all(cands, self.settings.probe.concurrency,
                                          self.settings.probe.timeout)
            if alive:
                self.pool.extend(alive)
                self.settings.proxy.enabled = True
            else:
                log.warning("no live proxies; running direct")
                self.settings.proxy.enabled = False
        except Exception as exc:  # noqa: BLE001
            log.warning("proxy fetch failed (%s); direct", exc)
            self.settings.proxy.enabled = False
        finally:
            job.phase = ""

    def _run(self, job: Job) -> None:
        job.status = "running"
        self._ensure_proxies(job)
        workers = min(self.settings.default_workers, self.settings.max_workers, max(1, job.total))

        def one() -> None:
            if job.stop.is_set():
                return
            proxy = self.pool.acquire() if self.settings.proxy.enabled else None
            ok = fire(self.settings, job.url, proxy, job.stats)
            self.pool.report(proxy, ok)
            job.bump()

        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = [ex.submit(one) for _ in range(job.total)]
            for f in as_completed(futs):
                try:
                    f.result()
                except Exception:
                    pass
        job.status = "stopped" if job.stop.is_set() else "done"
        self.store.append(job.snapshot())
        log.info("job %s %s (%d/%d ok)", job.id, job.status, job.stats.ok, job.total)