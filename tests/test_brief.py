import json
from datetime import datetime, timezone

from ingest import brief as B


def test_cluster_groups_shared_headlines():
    items = [
        {"title": "Tanker hit by mine east of Strait of Hormuz", "url": "u1", "ts": "2026-12-19T01:00:00Z"},
        {"title": "Mine strikes tanker near Strait of Hormuz, crew safe", "url": "u2", "ts": "2026-12-19T02:00:00Z"},
        {"title": "Oil prices rise on Gulf supply worries", "url": "u3", "ts": "2026-12-19T03:00:00Z"},
    ]
    g = B.cluster(items)
    assert [len(x) for x in g] == [2, 1] and {x["url"] for x in g[0]} == {"u1", "u2"}


def test_build_brief_window_and_labels(tmp_path, monkeypatch):
    monkeypatch.setattr(B, "HISTORY", tmp_path)
    rows = [
        {"kind": "news", "title": "Old item", "url": "old", "logged_at": "2026-12-19T10:00:00Z"},
        {"kind": "news", "title": "Tanker seized in Gulf of Oman", "url": "n1", "ts": "2026-12-20T03:00:00Z", "logged_at": "2026-12-20T03:10:00Z"},
        {"kind": "warning", "id": "NAVAREA IX 1/2026", "title": "Mine danger", "url": "w", "logged_at": "2026-12-20T03:10:00Z"},
        {"kind": "counts", "vessels": 40, "thermal": 3, "gaps": 2, "logged_at": "2026-12-20T03:10:00Z"},
    ]
    (tmp_path / "2026-12-19.jsonl").write_text(json.dumps(rows[0]) + "\n")
    (tmp_path / "2026-12-20.jsonl").write_text("\n".join(json.dumps(r) for r in rows[1:]) + "\n")
    snap = {"sample": False, "sources": [{"name": "NGA", "status": "error"}, {"name": "GDELT", "status": "ok"}]}
    b = B.build_brief(datetime(2026, 12, 20, 5, 0, tzinfo=timezone.utc), snap)
    assert b["edition"] == "morning"  # 09:00 Gulf time
    assert b["counts"] == {"new_news": 1, "new_warnings": 1, "ingest_runs": 1, "max_vessels": 40, "max_thermal": 3, "max_gaps": 2}
    assert b["clusters"][0]["links"][0]["url"] == "n1" and b["sources_down"] == ["NGA"]
    assert "Not written by AI" in b["method"]
