"""Twice-daily brief: what was new in the last 12 hours, from data/history/*.jsonl.

    python -m ingest.brief            # writes web/data/brief.json

Deterministic: counts, new warnings, and news grouped by shared headline words.
No language model writes any of it; every line links to its original source.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone

from .common import HISTORY, ROOT, SNAPSHOT, utcnow

BRIEF = ROOT / "web" / "data" / "brief.json"
WINDOW_H = 12
GULF_UTC_OFFSET_H = 4  # Gulf Standard Time, for naming the edition
MAX_CLUSTERS = 5
JOIN = 0.25  # Jaccard overlap of headline words needed to join a cluster

STOP = set("""a an and are as at be by for from has have in into is it its of on or over says say said the to
than that this was were will with after amid about new news world update live more what why how who week
""".split())


def _ts(s: str | None) -> datetime | None:
    if not s:
        return None
    try:
        return datetime.strptime(str(s)[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def words(title: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", (title or "").lower()) if len(w) > 2 and w not in STOP}


def cluster(items: list[dict]) -> list[list[dict]]:
    """Greedy single-pass grouping by headline-word overlap, newest items first."""
    groups: list[tuple[set, list]] = []
    for it in sorted(items, key=lambda x: x.get("ts") or "", reverse=True):
        w = words(it.get("title", ""))
        if not w:
            continue
        best, score = None, 0.0
        for g in groups:
            j = len(w & g[0]) / len(w | g[0])
            if j > score:
                best, score = g, j
        if best is not None and score >= JOIN:
            best[0].update(w)
            best[1].append(it)
        else:
            groups.append((set(w), [it]))
    out = [g[1] for g in groups]
    out.sort(key=lambda g: (-len(g), -(max((_ts(x.get("ts")) or datetime.min.replace(tzinfo=timezone.utc)).timestamp() for x in g))))
    return out


def read_history(since: datetime, until: datetime) -> list[dict]:
    rows = []
    day = since.date()
    while day <= until.date():
        p = HISTORY / f"{day.isoformat()}.jsonl"
        if p.exists():
            for line in p.read_text().splitlines():
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                t = _ts(r.get("logged_at"))
                if t and since <= t <= until:
                    rows.append(r)
        day += timedelta(days=1)
    return rows


def build_brief(now: datetime | None = None, snapshot: dict | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    since = now - timedelta(hours=WINDOW_H)
    rows = read_history(since, now)
    news = [r for r in rows if r.get("kind") == "news"]
    warns = [r for r in rows if r.get("kind") in ("warning", "advisory")]
    counts = [r for r in rows if r.get("kind") == "counts"]
    snap = snapshot if snapshot is not None else (json.loads(SNAPSHOT.read_text()) if SNAPSHOT.exists() else {})
    local_h = (now + timedelta(hours=GULF_UTC_OFFSET_H)).hour
    clusters = []
    for g in cluster(news)[:MAX_CLUSTERS]:
        clusters.append({"headline": g[0]["title"], "size": len(g),
                         "links": [{"title": x["title"], "url": x["url"], "source": x.get("source"), "ts": x.get("ts")}
                                   for x in g[:3]]})
    return {
        "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "edition": "morning" if local_h < 12 else "evening",
        "window": {"from": since.strftime("%Y-%m-%dT%H:%M:%SZ"), "to": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "hours": WINDOW_H},
        "area": "Strait of Hormuz, Persian Gulf, Gulf of Oman",
        "method": "Automatic: counts and headline-word grouping of the logged feeds. Not written by AI; every item links to its source.",
        "sample": bool(snap.get("sample")),
        "counts": {
            "new_news": len(news),
            "new_warnings": len(warns),
            "ingest_runs": len(counts),
            "max_vessels": max((c.get("vessels", 0) for c in counts), default=0),
            "max_thermal": max((c.get("thermal", 0) for c in counts), default=0),
            "max_gaps": max((c.get("gaps", 0) for c in counts), default=0),
        },
        "sources_down": [s["name"] for s in snap.get("sources", []) if s.get("status") in ("error", "stale")],
        "warnings": [{"id": w.get("id"), "title": w.get("title"), "url": w.get("url"), "source": w.get("source")} for w in warns[:8]],
        "clusters": clusters,
    }


def main() -> None:
    b = build_brief()
    BRIEF.parent.mkdir(parents=True, exist_ok=True)
    BRIEF.write_text(json.dumps(b, separators=(",", ":")))
    print(f"brief ({b['edition']}): {b['counts']}, {len(b['clusters'])} clusters, generated {utcnow()}")


if __name__ == "__main__":
    main()
