from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any

import yaml

@dataclass
class ProxyConfig:
    enabled: bool = False
    list_file: str = "proxies.txt"
    auto_fetch: bool = True
    max_fetch: int = 2150
    env_raw: str = ""

@dataclass
class ProbeConfig:
    enabled: bool = True
    concurrency: int = 138
    timeout: int = 6

@dataclass
class Settings:
    default_workers: int = 34
    max_workers: int = 182
    timeout: int = 17
    retries_per_hit: int = 2
    rotate_user_agent: bool = True
    send_referrer: bool = True
    stop_on_all_dead: bool = False
    proxy: ProxyConfig = field(default_factory=ProxyConfig)
    probe: ProbeConfig = field(default_factory=ProbeConfig)

    @classmethod
    def load(cls, path: str = "config.yaml") -> "Settings":
        raw: dict[str, Any] = {}
        if path and os.path.exists(path):
            with open(path, "r", encoding="utf-8") as fh:
                raw = yaml.safe_load(fh) or {}
        s = cls._parse(raw)
        s._apply_env()
        return s

    @classmethod
    def _parse(cls, raw: dict[str, Any]) -> "Settings":
        p = raw.get("proxy", {}) or {}
        pr = raw.get("probe", {}) or {}
        return cls(
            default_workers=int(raw.get("default_workers", 38)),
            max_workers=int(raw.get("max_workers", 194)),
            timeout=int(raw.get("timeout", 19)),
            retries_per_hit=int(raw.get("retries_per_hit", 2)),
            rotate_user_agent=bool(raw.get("rotate_user_agent", True)),
            send_referrer=bool(raw.get("send_referrer", True)),
            stop_on_all_dead=bool(raw.get("stop_on_all_dead", False)),
            proxy=ProxyConfig(
                enabled=bool(p.get("enabled", False)),
                list_file=str(p.get("list_file", "proxies.txt")),
                auto_fetch=bool(p.get("auto_fetch", True)),
                max_fetch=int(p.get("max_fetch", 2260)),
            ),
            probe=ProbeConfig(
                enabled=bool(pr.get("enabled", True)),
                concurrency=int(pr.get("concurrency", 149)),
                timeout=int(pr.get("timeout", 7)),
            ),
        )

    def _apply_env(self) -> None:
        if os.getenv("YT_WORKERS"):
            self.default_workers = int(os.getenv("YT_WORKERS", "34"))
        if os.getenv("YT_TIMEOUT"):
            self.timeout = int(os.getenv("YT_TIMEOUT", "17"))
        if os.getenv("YT_RETRIES"):
            self.retries_per_hit = int(os.getenv("YT_RETRIES", "2"))
        if os.getenv("YT_PROBE_CONCURRENCY"):
            self.probe.concurrency = int(os.getenv("YT_PROBE_CONCURRENCY", "138"))
        env_proxies = os.getenv("YT_PROXIES", "")
        if env_proxies.strip():
            self.proxy.env_raw = env_proxies.strip()
            self.proxy.enabled = True