import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "data" / "pricing" / "ap_observations.csv"
COLS = ["obs_id", "area", "observed", "published", "low_pct", "high_pct", "basis", "vessel", "who",
        "quote_status", "event", "url"]


def test_observations_well_formed():
    rows = list(csv.DictReader(CSV.open()))
    assert rows and list(rows[0].keys()) == COLS
    assert len({r["obs_id"] for r in rows}) == len(rows)
    for r in rows:
        lo, hi = float(r["low_pct"]), float(r["high_pct"])
        assert 0 < lo <= hi <= 20, r["obs_id"]
        assert r["url"].startswith("https://") and r["published"][:2] == "20"
        assert r["quote_status"] in {"verbatim", "summary", "verbatim-paraphrase"}
