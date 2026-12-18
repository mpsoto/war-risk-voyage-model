import json
from datetime import datetime, timezone

from ingest import sources as S
from ingest.common import load_zones, point_in_ring, zone_for
from ingest.run import _age_h, dedupe_news, merge_tracks
from ingest.sample import build_sample

ZONES = load_zones()


def test_zone_lookup():
    assert zone_for(56.45, 26.55, ZONES) == "hormuz"
    assert zone_for(52.0, 27.0, ZONES) == "persian_gulf"
    assert zone_for(59.0, 24.0, ZONES) == "gulf_of_oman"
    assert zone_for(40.0, 15.0, ZONES) is None


def test_point_in_ring_square():
    sq = [[0, 0], [1, 0], [1, 1], [0, 1]]
    assert point_in_ring(0.5, 0.5, sq) and not point_in_ring(1.5, 0.5, sq)


def test_parse_gdelt():
    p = {"articles": [{"url": "https://x/a", "title": " Tanker seized ", "seendate": "20261217T183000Z",
                       "domain": "x", "language": "English"}, {"url": "", "title": "no url"}]}
    out = S.parse_gdelt(p)
    assert out == [{"title": "Tanker seized", "url": "https://x/a", "source": "x",
                    "ts": "2026-12-17T18:30:00Z", "lang": "English", "kind": "news"}]


def test_parse_coords_and_nga_filter():
    assert S.parse_coords("POSITION 26-33.0N 056-27.0E") == [[56.45, 26.55]]
    p = {"broadcast-warn": [
        {"navArea": "IX", "msgNumber": 12, "msgYear": 2026, "text": "STRAIT OF HORMUZ.\nMINE REPORTED 26-33.0N 056-27.0E.", "issueDate": "171200Z DEC 2026"},
        {"navArea": "IV", "msgNumber": 1, "msgYear": 2026, "text": "CARIBBEAN 18-00.0N 066-00.0W"},
        {"navArea": "IX", "msgNumber": 3, "msgYear": 2026, "text": "RED SEA 15-00.0N 042-00.0E"}]}
    out = S.parse_nga(p)
    assert [w["id"] for w in out] == ["NAVAREA IX 12/2026"]
    assert out[0]["points"] == [[56.45, 26.55]]


def test_parse_marad():
    html = '<a href="/msci/2026-004-persian-gulf">2026-004 - Persian Gulf, Strait of Hormuz - Iranian threats</a><a href="/x">2026-005 - Black Sea</a><a href="/y">About</a>'
    out = S.parse_marad(html)
    assert len(out) == 1 and out[0]["id"] == "MARAD 2026-004" and out[0]["url"].startswith("https://www.maritime.dot.gov/")


def test_parse_firms():
    csv = "latitude,longitude,bright_ti4,acq_date,acq_time,confidence,frp\n26.1,52.3,330,2026-12-17,945,n,12.5\nbad,row,,,,,\n"
    assert S.parse_firms(csv) == [{"lat": 26.1, "lon": 52.3, "frp": 12.5, "conf": "n", "ts": "2026-12-17T09:45:00Z"}]


def test_parse_ais_message():
    m = {"MessageType": "PositionReport", "MetaData": {"MMSI": 1, "ShipName": "A  ", "latitude": 26.5, "longitude": 56.4,
         "time_utc": "2026-12-17 22:00:00.1 +0000 UTC"}, "Message": {"PositionReport": {"Sog": 12.1, "Cog": 300}}}
    assert S.parse_ais_message(m)["name"] == "A"
    m["MetaData"]["latitude"] = 10
    assert S.parse_ais_message(m) is None


def test_age_parsing():
    now = datetime(2026, 12, 17, 23, 0, tzinfo=timezone.utc)
    assert abs(_age_h("2026-12-17T22:00:00Z", now) - 1) < 1e-9
    assert abs(_age_h("2026-12-17 22:00:00.123 +0000 UTC", now) - 1) < 1e-9
    assert _age_h(None, now) > 1e8


def test_merge_tracks_keeps_trail_and_drops_stale():
    now = datetime(2026, 12, 17, 23, 0, tzinfo=timezone.utc)
    prev = [{"mmsi": 1, "lon": 56.0, "lat": 26.5, "ts": "2026-12-17T22:00:00Z", "track": [[55.9, 26.5], [56.0, 26.5]]},
            {"mmsi": 2, "lon": 56.0, "lat": 26.5, "ts": "2026-12-16T00:00:00Z", "track": []}]
    fresh = [{"mmsi": 1, "lon": 56.1, "lat": 26.55, "ts": "2026-12-17T22:55:00Z"}]
    out = merge_tracks(prev, fresh, ZONES, now)
    assert [v["mmsi"] for v in out] == [1]
    assert out[0]["track"][-1] == [56.1, 26.55] and len(out[0]["track"]) == 3


def test_dedupe_news():
    items = [{"title": "Tanker Seized near Hormuz"}, {"title": "tanker  seized near hormuz"}, {"title": "Other"}]
    assert len(dedupe_news(items)) == 2


def test_sample_snapshot_shape():
    s = build_sample()
    assert s["sample"] is True
    for k in ("generated_at", "sources", "vessels", "thermal", "warnings", "news", "marine"):
        assert k in s
    assert all("track" in v and "zone" in v for v in s["vessels"])
    json.dumps(s)
