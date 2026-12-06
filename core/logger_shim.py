from __future__ import annotations

import logging
import os
import sys

_LOG_DIR = os.getenv("YT_LOG_DIR", "logs")
try:
    os.makedirs(_LOG_DIR, exist_ok=True)
except OSError:
    pass

log = logging.getLogger("ytbooster")
if not log.handlers:
    log.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s | %(levelname)-7s | %(message)s")
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    log.addHandler(sh)
    try:
        fh = logging.FileHandler(os.path.join(_LOG_DIR, "run.log"), encoding="utf-8")
        fh.setFormatter(fmt)
        log.addHandler(fh)
    except OSError:
        pass