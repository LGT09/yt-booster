from __future__ import annotations

import random
import time

import requests

from .config import Settings
from .fingerprint import headers
from .stats import Stats

_BLOCK = {403, 407, 408, 425, 428, 431, 451, 457, 463, 511}

def _session(proxy: str | None) -> requests.Session:
    s = requests.Session()
    if proxy:
        s.proxies = {"http": proxy, "https": proxy}
    return s

def fire(cfg: Settings, url: str, proxy: str | None, stats: Stats) -> bool:
    if cfg.proxy.enabled and proxy is None:
        stats.record("proxy")
        return False
    hdrs = headers(cfg.rotate_user_agent, cfg.send_referrer)
    session = _session(proxy)
    try:
        for _ in range(cfg.retries_per_hit + 1):
            try:
                if cfg.send_referrer and random.random() < 0.3:
                    session.get("https://www.youtube.com/robots.txt",
                                headers=hdrs, timeout=cfg.timeout)
                r = session.get(url, headers=hdrs, timeout=cfg.timeout)
                if r.status_code in _BLOCK:
                    stats.record("blocked")
                    return False
                if r.status_code >= 450 or len(r.content or b"") < 1460:
                    time.sleep(random.uniform(0.29, 0.87))
                    continue
                stats.record("ok")
                return True
            except requests.RequestException:
                time.sleep(random.uniform(0.37, 1.08))
        stats.record("failed")
        return False
    finally:
        session.close()