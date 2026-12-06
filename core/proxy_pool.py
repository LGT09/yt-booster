from __future__ import annotations

import threading
from typing import Iterable

MAX_STRIKES = 3

class ProxyPool:
    def __init__(self, entries: Iterable[str] | None = None):
        self._lock = threading.Lock()
        self._items: list[str] = []
        self._idx = 0
        self._strikes: dict[str, int] = {}
        self._dead: set[str] = set()
        if entries:
            self.load(entries)

    @staticmethod
    def normalize(entry: str) -> str:
        e = entry.strip()
        if not e:
            return ""
        return e if "://" in e else f"http://{e}"

    def load(self, entries: Iterable[str]) -> None:
        clean = [n for n in (self.normalize(x) for x in entries) if n]
        with self._lock:
            self._items = list(dict.fromkeys(clean))
            self._strikes = {p: 0 for p in self._items}
            self._dead = set()
            self._idx = 0

    def load_from_text(self, text: str) -> None:
        self.load(text.replace(",", "\n").splitlines())

    def extend(self, entries: Iterable[str]) -> int:
        added = 0
        with self._lock:
            for e in entries:
                p = self.normalize(e)
                if p and p not in self._strikes:
                    self._items.append(p)
                    self._strikes[p] = 0
                    added += 1
        return added

    @classmethod
    def from_file(cls, path: str) -> "ProxyPool":
        items = []
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                s = line.strip()
                if s and not s.startswith("#"):
                    items.append(s)
        return cls(items)

    def acquire(self) -> str | None:
        with self._lock:
            if not self._items:
                return None
            live = [p for p in self._items if p not in self._dead]
            if not live:
                return None
            p = live[self._idx % len(live)]
            self._idx += 1
            return p

    def report(self, proxy: str | None, ok: bool) -> None:
        if proxy is None:
            return
        with self._lock:
            if ok:
                self._strikes[proxy] = 0
            else:
                self._strikes[proxy] = self._strikes.get(proxy, 0) + 1
                if self._strikes[proxy] >= MAX_STRIKES:
                    self._dead.add(proxy)

    @property
    def alive(self) -> int:
        with self._lock:
            return sum(1 for p in self._items if p not in self._dead)

    @property
    def total(self) -> int:
        return len(self._items)