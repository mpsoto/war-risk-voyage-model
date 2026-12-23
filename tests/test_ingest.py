import json
import re
from pathlib import Path
from datetime import datetime, timezone

from ingest import sources as S
from ingest.common import load_zones, point_in_ring, zone_for
from ingest.common import Result, SourceStatus
from ingest.run import _age_h, carry_forward, dedupe_news, merge_tracks

FIX = Path(__file__).parent / "fixtures"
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


def test_parse_gdelt_real_payload():
    out = S.parse_gdelt(json.loads((FIX / "gdelt_artlist.json").read_text()))
    assert len(out) == 4
    assert all(o["url"].startswith("https://") and o["ts"].startswith("2026-12-") for o in out)
    assert {o["lang"] for o in out} >= {"English", "Arabic"}


def _res(status, items=()):
    return Result(SourceStatus(id="x", name="x", url="u", license="l", status=status, note="boom"), list(items))


def test_carry_forward_keeps_recent_items():
    now = datetime(2026, 12, 20, 6, tzinfo=timezone.utc)
    r = _res("error")
    carry_forward(r, {"status": "ok", "fetched_at": "2026-12-20T03:00:00Z"}, [{"a": 1}], now)
    assert r.status.status == "stale" and r.items == [{"a": 1}] and r.status.last_ok == "2026-12-20T03:00:00Z"
    old = _res("error")
    carry_forward(old, {"status": "error", "last_ok": "2026-12-10T00:00:00Z"}, [{"a": 1}], now)
    assert old.status.status == "error" and old.items == []
    ok = _res("ok", [{"b": 2}])
    carry_forward(ok, {"status": "ok", "fetched_at": "2026-12-20T03:00:00Z"}, [{"a": 1}], now)
    assert ok.items == [{"b": 2}]


def test_http_get_retries_then_succeeds(monkeypatch):
    import io
    import urllib.error
    from ingest import common
    calls = []

    class R(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def fake(req, timeout):
        calls.append(1)
        if len(calls) < 3:
            raise urllib.error.HTTPError(req.full_url, 429, "Too Many", {}, None)
        return R(b"ok")
    monkeypatch.setattr(common.urllib.request, "urlopen", fake)
    monkeypatch.setattr(common.time, "sleep", lambda s: None)
    assert common.http_get("https://x", tries=5, wait=0) == b"ok" and len(calls) == 3


def test_jwc_listed_area_ring():
    from ingest.common import listed_area_for
    a = "jwla_gulf_indian_ocean"
    for lon, lat in [(56.45, 26.55), (50.5, 27.5), (48.8, 29.6), (59.0, 24.0), (38.5, 20.0), (45.0, 12.5),
                     (62.0, 15.0), (50.0, -3.0)]:
        assert listed_area_for(lon, lat) == a, (lon, lat)
    for lon, lat in [(34.0, 27.0), (33.9, 26.5), (63.0, 8.0), (70.0, 20.0), (45.0, -10.0)]:
        assert listed_area_for(lon, lat) is None, (lon, lat)
    # every hand-drawn sub-zone lies inside the listed area
    for z in ZONES:
        assert all(listed_area_for(x, y) == a for x, y in z["ring"]), z["id"]


def test_parse_marine_real_payload():
    sea = json.loads((FIX / "openmeteo_marine.json").read_text())
    wx = json.loads((FIX / "openmeteo_wx.json").read_text())
    [m] = S.parse_marine(sea, wx, 56.45, 26.55)
    assert m["ts"] == "2026-12-20T05:15" and m["wave_m"] == 1.48 and m["wind_kmh"] == 26.6 and m["vis_m"] == 36040


def test_parse_marine_error_payload():
    import pytest
    with pytest.raises(RuntimeError):
        S.parse_marine({"error": True, "reason": "bad"}, {}, 0, 0)


def test_parse_gfw_gaps_keeps_no_identity():
    # Shape from the GFW v3 Events docs example (entries/position/vessel); gap fields assumed.
    p = {"entries": [
        {"id": "abc", "type": "gap", "start": "2026-12-14T02:00:00.000Z", "end": "2026-12-14T20:30:00.000Z",
         "position": {"lat": "24.437", "lon": "59.612"},
         "vessel": {"id": "v1", "name": "SOME SHIP", "ssvid": "123456789", "flag": "PAN"}},
        {"id": "far", "position": {"lat": "10.0", "lon": "70.0"}},
        {"id": "gap2", "start": "x", "position": {"lat": 25.0, "lon": 57.0}, "gap": {"durationHours": 13.2, "intentionalDisabling": True}}],
        "nextOffset": None}
    out = S.parse_gfw_gaps(p)
    assert len(out) == 2
    assert out[0] == {"lat": 24.4, "lon": 59.6, "start": "2026-12-14T02:00:00.000Z", "end": "2026-12-14T20:30:00.000Z",
                      "hours": 18.5, "intentional": None, "flag": "PAN", "kind": "gap"}
    assert out[1]["hours"] == 13.2 and out[1]["intentional"] is True
    assert not any(k in json.dumps(out) for k in ("SOME SHIP", "123456789", '"v1"'))


def test_gfw_body_is_bbox_polygon():
    b = S.gfw_body("2026-12-13", "2026-12-20")
    ring = b["geometry"]["coordinates"][0]
    assert ring[0] == ring[-1] and len(ring) == 5 and b["datasets"] == ["public-global-gaps-events:latest"]


def test_sample_has_gaps():
    assert all(g["kind"] == "gap" for g in build_sample()["gaps"])


def test_gdelt_relevance_filter_on_real_titles():
    out = S.parse_gdelt(json.loads((FIX / "gdelt_artlist.json").read_text()))
    kept = [o["source"] for o in out if S.is_relevant(o["title"])]
    assert "gdnonline.com" in kept and "tribune.com.pk" in kept
    assert not S.is_relevant("Analysis : Stuck at the top : Indonesia inflexible airfares - Academia")


def test_workflow_passes_every_key_the_fetchers_read():
    root = Path(__file__).resolve().parents[1]
    names = set(re.findall(r'env_key\("(\w+)"\)', (root / "ingest" / "sources.py").read_text()))
    workflow = (root / ".github" / "workflows" / "osint-ingest.yml").read_text()
    assert names and all(f"{n}: ${{{{ secrets.{n} }}}}" in workflow for n in names)
