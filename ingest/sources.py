"""OSINT fetchers. Each returns a list of plain dicts and raises on failure.

Every source here is public and either keyless or free-key. Endpoint formats
were written from each provider's public docs; slice 1 verifies them live from
GitHub Actions (the build sandbox cannot reach these hosts) and records terms
in docs/sources.md.
"""
from __future__ import annotations

import asyncio
import csv
import io
import json
import re
import urllib.error

from .common import BBOX, SkipSource, env_key, http_get, http_json, in_bbox

# ---------------------------------------------------------------- registry
SOURCES = {
    "gdelt": dict(name="GDELT DOC 2.0 news", url="https://api.gdeltproject.org/api/v2/doc/doc",
                  license="GDELT: unrestricted use without fee; cite and link gdeltproject.org"),
    "nga": dict(name="NGA MSI broadcast warnings (NAVAREA IX)", url="https://msi.nga.mil/api/publications/broadcast-warn",
                license="US Government work, public domain"),
    "firms": dict(name="NASA FIRMS VIIRS thermal (24h)", url="https://firms.modaps.eosdis.nasa.gov/api/area/",
                  license="NASA open data; free MAP_KEY (5,000 calls / 10 min)"),
    "ais": dict(name="aisstream.io AIS positions", url="wss://stream.aisstream.io/v0/stream",
                license="aisstream.io free tier (no published terms); service ends 2026-12-31"),
    "marine": dict(name="Open-Meteo marine + wind", url="https://marine-api.open-meteo.com/v1/marine",
                   license="CC BY 4.0, non-commercial free tier; not for navigation"),
}

NEWS_QUERY = '("Strait of Hormuz" OR "Gulf of Oman" OR "Persian Gulf") (tanker OR vessel OR shipping OR seized OR attack OR drone OR mine OR "war risk")'


# ---------------------------------------------------------------- GDELT
def parse_gdelt(payload: dict) -> list[dict]:
    out = []
    for a in payload.get("articles", []) or []:
        out.append({
            "title": (a.get("title") or "").strip(),
            "url": a.get("url"),
            "source": a.get("domain"),
            "ts": _gdelt_ts(a.get("seendate", "")),
            "lang": a.get("language"),
            "kind": "news",
        })
    return [x for x in out if x["url"] and x["title"]]


def _gdelt_ts(s: str) -> str | None:
    m = re.match(r"(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})Z", s or "")
    return f"{m[1]}-{m[2]}-{m[3]}T{m[4]}:{m[5]}:{m[6]}Z" if m else None


def fetch_gdelt() -> list[dict]:
    # GDELT allows one request per 5 s per IP; GitHub runners share IPs, so a
    # first-try 429 is normal (seen 2026-12-20). Back off and retry.
    raw = http_get(SOURCES["gdelt"]["url"], {
        "query": NEWS_QUERY + " sourcelang:english", "mode": "artlist",
        "maxrecords": 75, "format": "json", "timespan": "48h", "sort": "datedesc"},
        tries=5, wait=8)
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as e:  # GDELT answers query errors in plain text
        raise RuntimeError(raw[:160].decode("utf-8", "replace")) from e
    return parse_gdelt(payload)


# ---------------------------------------------------------------- NGA
_COORD = re.compile(r"(\d{1,2})-(\d{2}(?:\.\d+)?)([NS])\s+0?(\d{2,3})-(\d{2}(?:\.\d+)?)([EW])")


def parse_coords(text: str) -> list[list[float]]:
    pts = []
    for d1, m1, ns, d2, m2, ew in _COORD.findall(text or ""):
        lat = (int(d1) + float(m1) / 60) * (1 if ns == "N" else -1)
        lon = (int(d2) + float(m2) / 60) * (1 if ew == "E" else -1)
        pts.append([round(lon, 4), round(lat, 4)])
    return pts


def parse_nga(payload: dict) -> list[dict]:
    out = []
    for w in payload.get("broadcast-warn", []) or []:
        if str(w.get("navArea", "")).upper() not in {"9", "IX"}:
            continue
        text = w.get("text", "")
        pts = [p for p in parse_coords(text) if in_bbox(*p)]
        if not pts and not re.search(r"HORMUZ|PERSIAN GULF|GULF OF OMAN|ARABIAN GULF", text.upper()):
            continue
        out.append({
            "id": f"NAVAREA IX {w.get('msgNumber')}/{w.get('msgYear')}",
            "title": text.strip().split("\n")[0][:140],
            "text": text.strip()[:1200],
            "ts": w.get("issueDate"),
            "points": pts,
            "source": "NGA MSI",
            "url": "https://msi.nga.mil/NavWarnings",
            "kind": "warning",
        })
    return out


def fetch_nga() -> list[dict]:
    try:
        raw = http_get(SOURCES["nga"]["url"], {"output": "json", "status": "A"},
                       tries=3, wait=10, headers={"Accept": "application/json"})
    except urllib.error.HTTPError as e:
        body = e.read()[:30000].decode("utf-8", "replace") if e.fp else ""
        if "UNDER MAINTENANCE" in body.upper():
            raise RuntimeError(f"HTTP {e.code}: MSI portal under maintenance") from e
        raise
    return parse_nga(json.loads(raw))


# ---------------------------------------------------------------- FIRMS
def parse_firms(csv_text: str) -> list[dict]:
    out = []
    for r in csv.DictReader(io.StringIO(csv_text)):
        try:
            lat, lon = float(r["latitude"]), float(r["longitude"])
        except (KeyError, ValueError):
            continue
        t = r.get("acq_time", "0000").zfill(4)
        out.append({"lat": lat, "lon": lon, "frp": float(r.get("frp") or 0),
                    "conf": r.get("confidence"), "ts": f"{r.get('acq_date')}T{t[:2]}:{t[2:]}:00Z"})
    return out


def fetch_firms() -> list[dict]:
    key = env_key("FIRMS_MAP_KEY")
    area = f"{BBOX['w']},{BBOX['s']},{BBOX['e']},{BBOX['n']}"
    text = http_get(f"{SOURCES['firms']['url']}csv/{key}/VIIRS_SNPP_NRT/{area}/1").decode()
    if text.lower().startswith("invalid"):
        raise RuntimeError(text[:120])
    return parse_firms(text)


# ---------------------------------------------------------------- AIS
def parse_ais_message(msg: dict) -> dict | None:
    if msg.get("MessageType") != "PositionReport":
        return None
    meta, pr = msg.get("MetaData", {}), msg.get("Message", {}).get("PositionReport", {})
    lat, lon = meta.get("latitude"), meta.get("longitude")
    if lat is None or lon is None or not in_bbox(lon, lat):
        return None
    return {"mmsi": meta.get("MMSI"), "name": (meta.get("ShipName") or "").strip(),
            "lat": round(lat, 5), "lon": round(lon, 5), "sog": pr.get("Sog"),
            "cog": pr.get("Cog"), "ts": meta.get("time_utc")}


def fetch_ais(seconds: int = 90) -> list[dict]:
    key = env_key("AISSTREAM_API_KEY")
    try:
        import websockets  # type: ignore
    except ImportError as e:
        raise SkipSource("websockets not installed") from e

    async def listen():
        latest: dict = {}
        sub = {"APIKey": key, "BoundingBoxes": [[[BBOX["s"], BBOX["w"]], [BBOX["n"], BBOX["e"]]]],
               "FilterMessageTypes": ["PositionReport"]}
        async with websockets.connect(SOURCES["ais"]["url"]) as ws:
            await ws.send(json.dumps(sub))
            loop = asyncio.get_event_loop()
            end = loop.time() + seconds
            while loop.time() < end:
                try:
                    raw = await asyncio.wait_for(ws.recv(), timeout=max(1, end - loop.time()))
                except asyncio.TimeoutError:
                    break
                v = parse_ais_message(json.loads(raw))
                if v and v["mmsi"]:
                    latest[v["mmsi"]] = v
        return list(latest.values())

    return asyncio.run(listen())


# ---------------------------------------------------------------- Open-Meteo
MARINE_POINT = (56.45, 26.55)  # mid-strait


def fetch_marine() -> list[dict]:
    lon, lat = MARINE_POINT
    sea = http_json(SOURCES["marine"]["url"], {"latitude": lat, "longitude": lon,
                                               "current": "wave_height,wave_direction,wave_period"})
    wx = http_json("https://api.open-meteo.com/v1/forecast", {"latitude": lat, "longitude": lon,
                                                             "current": "wind_speed_10m,wind_direction_10m,visibility"})
    return parse_marine(sea, wx, lon, lat)


def parse_marine(sea: dict, wx: dict, lon: float, lat: float) -> list[dict]:
    c, w = sea.get("current") or {}, wx.get("current") or {}
    if not c and not w:
        raise RuntimeError(str(sea.get("reason") or wx.get("reason") or "no current values")[:160])
    return [{"lat": lat, "lon": lon, "ts": c.get("time"), "wave_m": c.get("wave_height"),
             "wave_dir": c.get("wave_direction"), "wave_s": c.get("wave_period"),
             "wind_kmh": w.get("wind_speed_10m"), "wind_dir": w.get("wind_direction_10m"),
             "vis_m": w.get("visibility")}]
