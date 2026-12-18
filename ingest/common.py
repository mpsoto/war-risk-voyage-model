"""Shared helpers: HTTP, geofence, source status records."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "web" / "static"
SNAPSHOT = ROOT / "web" / "data" / "snapshot.json"
HISTORY = ROOT / "data" / "history"

# Monitoring window: Persian Gulf, Strait of Hormuz, Gulf of Oman.
BBOX = {"w": 47.0, "s": 20.5, "e": 62.5, "n": 31.5}

USER_AGENT = "war-risk-voyage-model/0.1 (educational OSINT monitor; github.com/mpsoto)"


def utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def http_get(url: str, params: dict | None = None, timeout: int = 30) -> bytes:
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def http_json(url: str, params: dict | None = None, timeout: int = 30):
    return json.loads(http_get(url, params, timeout))


@dataclass
class SourceStatus:
    id: str
    name: str
    url: str
    license: str
    status: str = "pending"  # ok | error | skipped | pending
    fetched_at: str | None = None
    count: int = 0
    note: str = ""

    def dict(self):
        return asdict(self)


@dataclass
class Result:
    status: SourceStatus
    items: list = field(default_factory=list)


def run_source(status: SourceStatus, fn, *args) -> Result:
    """Run one fetcher; never let one failing source break the snapshot."""
    t0 = time.time()
    try:
        items = fn(*args)
        status.status, status.count = "ok", len(items)
        status.fetched_at = utcnow()
        status.note = status.note or f"{time.time() - t0:.1f}s"
        return Result(status, items)
    except SkipSource as e:
        status.status, status.note = "skipped", str(e)
    except Exception as e:  # noqa: BLE001 - recorded, not raised
        status.status, status.note = "error", f"{type(e).__name__}: {e}"[:200]
    status.fetched_at = utcnow()
    return Result(status, [])


class SkipSource(Exception):
    """Raised when a source is deliberately not run (e.g. missing API key)."""


def env_key(name: str) -> str:
    v = os.environ.get(name, "").strip()
    if not v:
        raise SkipSource(f"{name} not set (add it as a repo secret)")
    return v


def in_bbox(lon: float, lat: float, b: dict = BBOX) -> bool:
    return b["w"] <= lon <= b["e"] and b["s"] <= lat <= b["n"]


def point_in_ring(lon: float, lat: float, ring: list) -> bool:
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def load_zones() -> list[dict]:
    return json.loads((STATIC / "zones.json").read_text())["zones"]


def zone_for(lon: float, lat: float, zones: list[dict]) -> str | None:
    """First matching zone wins; zones.json is ordered most specific first."""
    for z in zones:
        if point_in_ring(lon, lat, z["ring"]):
            return z["id"]
    return None
