from __future__ import annotations

import threading
from dataclasses import dataclass, field

@dataclass
class Stats:
    attempted: int = 0
    ok: int = 0
    failed: int = 0
    blocked: int = 0
    proxy_miss: int = 0
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def record(self, outcome: str) -> None:
        with self._lock:
            self.attempted += 1
            if outcome == "ok":
                self.ok += 1
            elif outcome == "blocked":
                self.blocked += 1
            elif outcome == "proxy":
                self.proxy_miss += 1
            else:
                self.failed += 1

    def snapshot(self) -> dict[str, int]:
        with self._lock:
            return {"attempted": self.attempted, "ok": self.ok, "failed": self.failed,
                    "blocked": self.blocked, "proxy_miss": self.proxy_miss}