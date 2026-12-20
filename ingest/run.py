"""Build web/data/snapshot.json from all OSINT sources.

    python -m ingest.run            # live run (GitHub Actions)
    python -m ingest.run --sample   # synthetic data for local dev / previews
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone

from . import sources as S
from .common import HISTORY, SNAPSHOT, SourceStatus, load_zones, run_source, utcnow, zone_for

STALE_MAX_H = 72      # keep a failed source's last good items this long

# Sources we link to but do not fetch, with the reason (checked from GitHub Actions).
LINK_ONLY = {
    "marad": dict(name="US MARAD MSCI advisories", url="https://www.maritime.dot.gov/msci-advisories",
                  license="US Government work, public domain",
                  note="linked, not fetched: the site's CDN refuses automated requests (HTTP 403, 2026-12-20)"),
    "ukmto": dict(name="UKMTO maritime security alerts", url="https://www.ukmto.org/maritime-security-alerts",
                  license="Open Government Licence (ukmto.org T&Cs para 20); no endorsement implied",
                  note="linked, not fetched: alerts load from an undocumented site API, no published feed (checked 2026-12-20)"),
    "gpsjam": dict(name="GPSJam GNSS interference map", url="https://gpsjam.org/",
                   license="No reuse terms published; data from airplanes.live and ADS-B Exchange",
                   note="linked, not fetched: no licence for reuse (checked 2026-12-20)"),
    "adsb": dict(name="airplanes.live ADS-B (aircraft over the strait)", url="https://globe.airplanes.live/?lat=26.55&lon=56.45&zoom=8",
                 license="Non-commercial use; API rate limit 1 request/s",
                 note="linked, not fetched: API answered 'Missing or invalid API key' (HTTP 403, 2026-12-20)"),
}

TRACK_POINTS = 24      # positions kept per vessel across runs
TRACK_MAX_AGE_H = 12   # drop vessels not seen for this long


def dedupe_news(items: list[dict]) -> list[dict]:
    seen, out = set(), []
    for it in items:
        key = " ".join((it.get("title") or "").lower().split())[:90]
        if key and key not in seen:
            seen.add(key)
            out.append(it)
    return out


def _age_h(ts: str | None, now: datetime) -> float:
    if not ts:
        return 1e9
    # Handles ISO ("2026-12-17T22:00:00Z") and aisstream ("2026-12-17 22:00:00.123 +0000 UTC"); all UTC.
    try:
        t = datetime.strptime(str(ts)[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    except ValueError:
        return 1e9
    return (now - t).total_seconds() / 3600


def merge_tracks(prev: list[dict], fresh: list[dict], zones: list[dict], now: datetime) -> list[dict]:
    """Carry vessel tracks across runs so the front page can draw trails."""
    by = {v["mmsi"]: v for v in prev if v.get("mmsi")}
    for v in fresh:
        old = by.get(v["mmsi"], {})
        track = list(old.get("track", []))
        pt = [v["lon"], v["lat"]]
        if not track or track[-1] != pt:
            track.append(pt)
        by[v["mmsi"]] = {**v, "track": track[-TRACK_POINTS:]}
    out = []
    for v in by.values():
        if _age_h(v.get("ts"), now) <= TRACK_MAX_AGE_H:
            v["zone"] = zone_for(v["lon"], v["lat"], zones)
            out.append(v)
    return out


def append_history(snap: dict) -> None:
    """Keep a dated log of news/warnings for the event timeline and the model."""
    HISTORY.mkdir(parents=True, exist_ok=True)
    day = snap["generated_at"][:10]
    path = HISTORY / f"{day}.jsonl"
    seen = set()
    if path.exists():
        for line in path.read_text().splitlines():
            try:
                seen.add(json.loads(line).get("url") or json.loads(line).get("id"))
            except json.JSONDecodeError:
                pass
    with path.open("a") as f:
        for it in snap["news"] + snap["warnings"]:
            k = it.get("url") if it.get("kind") == "news" else it.get("id")
            if k and k not in seen:
                seen.add(k)
                f.write(json.dumps({**it, "logged_at": snap["generated_at"]}) + "\n")
        f.write(json.dumps({"kind": "counts", "logged_at": snap["generated_at"],
                            "vessels": len(snap["vessels"]), "thermal": len(snap["thermal"]),
                            "gaps": len(snap.get("gaps", []))}) + "\n")


def carry_forward(res, prev_status: dict | None, prev_items: list, now: datetime) -> None:
    """If a source failed this run, keep its last good items (up to STALE_MAX_H old)
    and mark it 'stale', so one outage doesn't blank the page."""
    st = res.status
    if st.status != "error" or not prev_status:
        return
    st.last_ok = prev_status.get("last_ok") or (prev_status.get("fetched_at") if prev_status.get("status") == "ok" else None)
    if prev_items and st.last_ok and _age_h(st.last_ok, now) <= STALE_MAX_H:
        res.items = prev_items
        st.status, st.count = "stale", len(prev_items)
        st.note = f"{st.note} · showing items from {st.last_ok}"[:240]


def build_live() -> dict:
    now = datetime.now(timezone.utc)
    zones = load_zones()
    prev = json.loads(SNAPSHOT.read_text()) if SNAPSHOT.exists() else {}
    if prev.get("sample"):
        prev = {}
    prev_vessels = prev.get("vessels", [])
    prev_st = {s["id"]: s for s in prev.get("sources", [])}
    prev_warn = prev.get("warnings", [])

    st = {k: SourceStatus(id=k, **v) for k, v in S.SOURCES.items()}
    news = run_source(st["gdelt"], S.fetch_gdelt)
    nga = run_source(st["nga"], S.fetch_nga)
    firms = run_source(st["firms"], S.fetch_firms)
    ais = run_source(st["ais"], S.fetch_ais)
    marine = run_source(st["marine"], S.fetch_marine)
    gfw = run_source(st["gfw"], S.fetch_gfw)

    carry_forward(news, prev_st.get("gdelt"), prev.get("news", []), now)
    carry_forward(nga, prev_st.get("nga"), [w for w in prev_warn if w.get("source") == "NGA MSI"], now)
    carry_forward(firms, prev_st.get("firms"), prev.get("thermal", []), now)
    carry_forward(gfw, prev_st.get("gfw"), prev.get("gaps", []), now)
    carry_forward(marine, prev_st.get("marine"), [prev["marine"]] if prev.get("marine") else [], now)
    links = [SourceStatus(id=k, status="link", fetched_at=utcnow(), **v) for k, v in LINK_ONLY.items()]

    for w in nga.items:
        w["zone"] = zone_for(*w["points"][0], zones) if w["points"] else None
    for t in firms.items:
        t["zone"] = zone_for(t["lon"], t["lat"], zones)

    return {
        "generated_at": utcnow(),
        "sample": False,
        "sources": [s.dict() for s in st.values()] + [s.dict() for s in links],
        "vessels": merge_tracks(prev_vessels, ais.items, zones, now),
        "thermal": firms.items,
        "gaps": gfw.items,
        "warnings": nga.items,
        "news": dedupe_news(news.items)[:40],
        "marine": marine.items[0] if marine.items else None,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", action="store_true")
    a = ap.parse_args()
    if a.sample:
        from .sample import build_sample
        snap = build_sample()
    else:
        snap = build_live()
        append_history(snap)
    SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
    SNAPSHOT.write_text(json.dumps(snap, separators=(",", ":")))
    print(f"snapshot: {len(snap['vessels'])} vessels, {len(snap['thermal'])} thermal, {len(snap.get('gaps', []))} AIS-off, "
          f"{len(snap['warnings'])} warnings, {len(snap['news'])} news")
    for s in snap["sources"]:
        print(f"  {s['id']:7s} {s['status']:8s} {s['count']:4d}  {s['note']}")
    return snap


if __name__ == "__main__":
    main()
