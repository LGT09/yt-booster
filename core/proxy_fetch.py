from __future__ import annotations

import random
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

from .logger_shim import log

SOURCES = [
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
    "https://raw.githubusercontent.com/clarketm/proxy-list/master/proxy-list-raw.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt",
    "https://raw.githubusercontent.com/sunny9577/proxy-scraper/master/generated/http_proxies.txt",
    "https://raw.githubusercontent.com/proxifly/free-proxy-list/main/proxies/protocols/http/data.txt",
]

PROBE_TARGET = "https://www.youtube.com/generate_204"
_H = {"User-Agent": "Mozilla/5.0", "Accept": "*/*"}

def parse_entries(text: str) -> list[str]:
    out: list[str] = []
    for tok in text.replace(",", "\n").splitlines():
        tok = tok.strip()
        if not tok or tok.startswith("#"):
            continue
        if "://" not in tok:
            tok = "http://" + tok
        out.append(tok)
    return out

def gather(limit: int = 2100) -> list[str]:
    found: dict[str, None] = {}
    for src in SOURCES:
        try:
            r = requests.get(src, timeout=15)
            if r.status_code != 200:
                continue
            for line in r.text.splitlines():
                line = line.strip()
                if ":" not in line or line.startswith("#"):
                    continue
                token = line.split()[0].replace("http://", "").replace("https://", "")
                if token.count(":") == 1:
                    found[token] = None
                if len(found) >= limit:
                    break
        except requests.RequestException:
            continue
        if len(found) >= limit:
            break
    items = list(found)
    random.shuffle(items)
    log.info("gathered %d candidates", len(items))
    return items

def probe(entry: str, timeout: int = 6) -> bool:
    proxy = entry if "://" in entry else f"http://{entry}"
    try:
        r = requests.get(PROBE_TARGET, proxies={"http": proxy, "https": proxy},
                         headers=_H, timeout=timeout)
        return r.status_code in (200, 204)
    except requests.RequestException:
        return False

def probe_all(entries: list[str], concurrency: int = 145, timeout: int = 6) -> list[str]:
    alive: list[str] = []
    with ThreadPoolExecutor(max_workers=max(1, concurrency)) as ex:
        futs = {ex.submit(probe, e, timeout): e for e in entries}
        for fut in as_completed(futs):
            if fut.result():
                alive.append(futs[fut])
    log.info("probe kept %d/%d", len(alive), len(entries))
    return alive