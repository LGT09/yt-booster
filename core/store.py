from __future__ import annotations

import json
import os
import threading

class ResultStore:
    """Append-only JSON-lines log of completed jobs for later inspection."""

    def __init__(self, path: str = "logs/results.jsonl"):
        self.path = path
        self._lock = threading.Lock()
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
        except OSError:
            pass

    def append(self, record: dict) -> None:
        with self._lock:
            try:
                with open(self.path, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps(record) + "\n")
            except OSError:
                pass