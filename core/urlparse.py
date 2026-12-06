from __future__ import annotations

import re
from urllib.parse import parse_qs, urlparse

_ID = r"[A-Za-z0-9_-]{11}"
_SHORTS_RE = re.compile(rf"/shorts/({_ID})")
_EMBED_RE = re.compile(rf"/embed/({_ID})")
_LIVE_RE = re.compile(rf"/live/({_ID})")
_V_RE = re.compile(rf"(?:^|[?&]v=)({_ID})(?:[&#]|$)")
_BARE_RE = re.compile(rf"^{_ID}$")
_YOUTU_RE = re.compile(rf"youtu\.be/({_ID})")

def _clean(raw: str) -> str:
    return (raw or "").strip().strip("<>\"' ").split("#", 1)[0]

def extract_video_id(raw: str) -> str:
    s = _clean(raw)
    if not s:
        raise ValueError("link is empty")
    if _BARE_RE.match(s):
        return s

    low = s.lower()
    if "youtube" not in low and "youtu.be" not in low and "://" not in low:
        m = re.search(_ID, s)
        if m:
            return m.group(0)
        raise ValueError("not a recognizable YouTube link")

    if "://" not in s:
        s = "https://" + s
    try:
        parsed = urlparse(s)
    except ValueError as exc:
        raise ValueError(f"unparseable link: {exc}") from exc

    host = (parsed.netloc or "").lower()
    if "youtube" not in host and "youtu.be" not in host:
        raise ValueError("host is not YouTube")

    for rx in (_SHORTS_RE, _EMBED_RE, _LIVE_RE, _YOUTU_RE):
        m = rx.search(parsed.path) or rx.search(s)
        if m:
            return m.group(1)

    q = parse_qs(parsed.query)
    if q.get("v") and _BARE_RE.match(q["v"][0]):
        return q["v"][0]

    m = _V_RE.search(s)
    if m:
        return m.group(1)

    raise ValueError("could not find an 11-char video id")

def watch_url(video_id: str) -> str:
    return f"https://www.youtube.com/watch?v={video_id}"

def shorts_url(video_id: str) -> str:
    return f"https://youtube.com/shorts/{video_id}"

def target_url(video_id: str, kind: str = "watch") -> str:
    return shorts_url(video_id) if kind == "shorts" else watch_url(video_id)