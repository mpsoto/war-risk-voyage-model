"""Synthetic snapshot for local dev and previews. Everything here is fake and
is labelled sample=True so the front page shows a banner."""
from __future__ import annotations

import math
import random
from datetime import datetime, timedelta, timezone

from . import sources as S
import json

from .common import STATIC, SourceStatus, load_zones, point_in_ring, zone_for

# Rough shipping lanes (lon, lat). Illustrative only.
TRUNK_IN = [(60.2, 23.6), (58.6, 24.7), (57.4, 25.55), (56.95, 26.15), (56.62, 26.55),
            (56.25, 26.66), (55.75, 26.5), (54.9, 26.25), (53.6, 26.4)]
BRANCHES = {
    "ras_tanura": [(53.6, 26.4), (52.2, 26.9), (50.9, 27.0), (50.25, 26.7)],
    "kuwait": [(53.6, 26.4), (51.6, 27.6), (49.9, 28.7), (48.4, 29.3)],
    "jebel_ali": [(54.9, 26.25), (55.0, 25.6), (55.0, 25.08)],
    "ras_laffan": [(53.6, 26.4), (52.4, 26.2), (51.65, 25.95)],
}
FUJAIRAH = (56.48, 25.15)


def _interp(path, f):
    seg = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]
    d = f * sum(seg)
    for i, s in enumerate(seg):
        if d <= s:
            t = d / s
            a, b = path[i], path[i + 1]
            return a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360
        d -= s
    a, b = path[-2], path[-1]
    return b[0], b[1], math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360


def _route(name):
    br = BRANCHES[name]
    cut = TRUNK_IN.index(br[0])
    return TRUNK_IN[: cut + 1] + br[1:]


def _on_land(lon, lat, rings):
    return any(point_in_ring(lon, lat, r) for r in rings)


def build_sample(seed: int = 7) -> dict:
    rnd = random.Random(seed)
    now = datetime.now(timezone.utc).replace(microsecond=0)
    zones = load_zones()
    coast = json.loads((STATIC / "coast.json").read_text())["rings"]
    vessels = []
    types = ["Crude tanker", "Product tanker", "LNG carrier", "Container", "Bulk carrier", "LPG carrier"]
    for i in range(64):
        route = _route(rnd.choice(list(BRANCHES)))
        outbound = rnd.random() < 0.5
        if outbound:
            route = route[::-1]
        off = 0.06 if outbound else -0.0  # separate the two directions
        route = [(x, y - off) for x, y in route]
        f = rnd.random()
        lon, lat, cog = _interp(route, f)
        jl, jt = rnd.gauss(0, 0.02), rnd.gauss(0, 0.02)
        if not _on_land(lon + jl, lat + jt, coast):
            lon, lat = lon + jl, lat + jt
        track = [list(map(lambda v: round(v, 4), _interp(route, max(0, f - k * 0.012))[:2])) for k in range(10, 0, -1)]
        dark = rnd.random() < 0.06
        vessels.append({
            "mmsi": 900000000 + i, "name": f"SAMPLE {i:02d}", "type": rnd.choice(types),
            "lat": round(lat, 4), "lon": round(lon, 4), "sog": round(rnd.uniform(9, 14.5), 1),
            "cog": round(cog, 1), "track": track + [[round(lon, 4), round(lat, 4)]],
            "ts": (now - timedelta(hours=rnd.uniform(5, 9) if dark else rnd.uniform(0, 0.5))).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "dark": dark, "zone": zone_for(lon, lat, zones),
        })
    for i in range(14):  # anchorage cluster
        lon, lat = FUJAIRAH[0] + rnd.gauss(0, 0.07), FUJAIRAH[1] + rnd.gauss(0, 0.06)
        while _on_land(lon, lat, coast):
            lon += 0.03
        vessels.append({"mmsi": 900000100 + i, "name": f"SAMPLE A{i:02d}", "type": rnd.choice(types),
                        "lat": round(lat, 4), "lon": round(lon, 4), "sog": 0.1, "cog": rnd.uniform(0, 360),
                        "track": [[round(lon, 4), round(lat, 4)]], "ts": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "dark": False, "zone": zone_for(lon, lat, zones)})

    thermal = [{"lat": round(rnd.uniform(25.5, 30.5), 3), "lon": round(rnd.uniform(48.5, 56.5), 3),
                "frp": round(rnd.uniform(2, 60), 1), "conf": "n",
                "ts": (now - timedelta(hours=rnd.uniform(0, 20))).strftime("%Y-%m-%dT%H:%M:%SZ")}
               for _ in range(40)]
    thermal = [t for t in thermal if _on_land(t["lon"], t["lat"], coast)]

    def item(kind, title, h, **kw):
        return {"kind": kind, "title": title, "ts": (now - timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "url": None, "source": "sample", **kw}

    warnings = [
        item("warning", "[sample] NGA NAVAREA IX warnings for the Gulf appear here, pinned to their coordinates", 2,
             id="SAMPLE-1", points=[[56.55, 26.45]], zone="hormuz"),
        item("advisory", "[sample] Maritime security advisories for the region appear here", 30, id="SAMPLE-2", points=[]),
    ]
    news = [item("news", t, h) for t, h in [
        ("[sample] GDELT headlines about Hormuz shipping stream into this feed", 0.4),
        ("[sample] Each item links to the original article and is tagged by area", 1.2),
        ("[sample] Duplicates across outlets are merged by headline", 3.5),
        ("[sample] News is logged daily so rate moves can be lined up with events", 6),
    ]]
    st = []
    for k, v in S.SOURCES.items():
        s = SourceStatus(id=k, **v)
        s.status, s.fetched_at, s.note = "sample", now.strftime("%Y-%m-%dT%H:%M:%SZ"), "synthetic data"
        st.append(s.dict())
    return {
        "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "sample": True, "sources": st,
        "vessels": vessels, "thermal": thermal, "warnings": warnings, "news": news,
        "gaps": [{"lat": la, "lon": lo, "start": None, "end": None, "hours": h, "intentional": None, "flag": None,
                  "kind": "gap"} for la, lo, h in [(24.4, 59.6, 14.0), (22.9, 60.8, 27.5), (25.9, 53.2, 12.5)]],
        "marine": {"lat": 26.55, "lon": 56.45, "ts": None, "wave_m": 0.6, "wave_dir": 320, "wave_s": 4.1,
                   "wind_kmh": 14, "wind_dir": 315, "vis_m": 18000},
    }
