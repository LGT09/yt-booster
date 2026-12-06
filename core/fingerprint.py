from __future__ import annotations

import random

_UAS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 Edg/124.0.0.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:126.0) Gecko/20100101 Firefox/126.0",
]

_REFS = [
    "https://www.google.com/",
    "https://duckduckgo.com/",
    "https://www.bing.com/",
    "https://www.reddit.com/",
    "https://twitter.com/",
    "https://www.facebook.com/",
]

_LOCALES = ["en-US,en;q=0.9", "en-GB,en;q=0.8", "en-CA,en;q=0.7"]

_ua_obj = None
_ua_tried = False

def _fb() -> str:
    return random.choice(_UAS)

def user_agent() -> str:
    global _ua_obj, _ua_tried
    if not _ua_tried:
        _ua_tried = True
        try:
            from fake_useragent import UserAgent

            _ua_obj = UserAgent(fallback=_fb())
        except Exception:
            _ua_obj = None
    if _ua_obj is not None:
        try:
            return _ua_obj.random
        except Exception:
            _ua_obj = None
    return _fb()

def headers(rotate_ua: bool, send_ref: bool) -> dict[str, str]:
    h = {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": random.choice(_LOCALES),
        "Cache-Control": "no-cache",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "cross-site" if send_ref else "none",
        "Upgrade-Insecure-Requests": "1",
        "Connection": "keep-alive",
    }
    if rotate_ua:
        h["User-Agent"] = user_agent()
    if send_ref:
        h["Referer"] = random.choice(_REFS)
    return h