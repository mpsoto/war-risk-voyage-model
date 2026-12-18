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
                            "vessels": len(snap["vessels"]), "thermal": len(snap["thermal"])}) + "\n")


def build_live() -> dict:
    now = datetime.now(timezone.utc)
    zones = load_zones()
    prev = json.loads(SNAPSHOT.read_text()) if SNAPSHOT.exists() else {}
    prev_vessels = [] if prev.get("sample") else prev.get("vessels", [])

    st = {k: SourceStatus(id=k, **v) for k, v in S.SOURCES.items()}
    news = run_source(st["gdelt"], S.fetch_gdelt)
    nga = run_source(st["nga"], S.fetch_nga)
    marad = run_source(st["marad"], S.fetch_marad)
    firms = run_source(st["firms"], S.fetch_firms)
    ais = run_source(st["ais"], S.fetch_ais)
    marine = run_source(st["marine"], S.fetch_marine)

    for w in nga.items:
        w["zone"] = zone_for(*w["points"][0], zones) if w["points"] else None
    for t in firms.items:
        t["zone"] = zone_for(t["lon"], t["lat"], zones)

    return {
        "generated_at": utcnow(),
        "sample": False,
        "sources": [s.dict() for s in st.values()],
        "vessels": merge_tracks(prev_vessels, ais.items, zones, now),
        "thermal": firms.items,
        "warnings": nga.items + marad.items,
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
    print(f"snapshot: {len(snap['vessels'])} vessels, {len(snap['thermal'])} thermal, "
          f"{len(snap['warnings'])} warnings, {len(snap['news'])} news")
    for s in snap["sources"]:
        print(f"  {s['id']:7s} {s['status']:8s} {s['count']:4d}  {s['note']}")


if __name__ == "__main__":
    main()
