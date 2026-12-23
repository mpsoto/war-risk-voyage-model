"""Estimator tests: rates.json is in sync with the CSV, and model.js behaves (run under Node)."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"


def test_rates_json_up_to_date():
    r = subprocess.run([sys.executable, str(WEB / "build_rates.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_routes_are_well_formed():
    routes = json.loads((WEB / "static" / "routes.json").read_text())["routes"]
    rates = json.loads((WEB / "static" / "rates.json").read_text())
    kinds = {r["kind"] for r in routes}
    assert "transit" in kinds and "divert" in kinds
    for r in routes:
        for a, b in zip(r["legs"], r["legs"][1:]):
            assert a["pts"][-1] == b["pts"][0], r["id"]  # legs join up
        for leg in r["legs"]:
            assert leg["rate_area"] is None or leg["rate_area"] in rates["areas"]


JS = r"""
const M = require(process.argv[1]); const fs = require('fs'); const W = process.argv[2];
const routes = JSON.parse(fs.readFileSync(W + '/static/routes.json')).routes;
const rates = JSON.parse(fs.readFileSync(W + '/static/rates.json'));
const ring = JSON.parse(fs.readFileSync(W + '/static/zones.json')).listed_areas[0].ring;
const base = {date: '2026-12-19', hullUsd: 1e8, speedKn: 13, vessel: 'crude', linkFactor: 1, point: 'mid', crewWagesPerDay: 0};
const out = {};
for (const r of routes) out[r.id] = M.estimate(r, base, rates, ring);
out.clean = M.estimate(routes[0], {...base, vessel: 'clean'}, rates, ring);
out.slow = M.estimate(routes[0], {...base, speedKn: 2}, rates, ring);
out.crew = M.estimate(routes[0], {...base, crewWagesPerDay: 1000}, rates, ring);
out.early = M.estimate(routes[0], {...base, date: '2025-06-20'}, rates, ring);
out.none = M.estimate(routes[0], {...base, date: '2020-01-01'}, rates, ring);
out.gc = M.gcNm([0, 0], [0, 1]);
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def res():
    node = shutil.which("node")
    if not node:
        pytest.skip("node not installed")
    r = subprocess.run([node, "-e", JS, str(WEB / "model.js"), str(WEB)], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def test_great_circle(res):
    assert abs(res["gc"] - 60.04) < 0.1  # one degree of latitude is about 60 nm


def test_hormuz_transit_uses_latest_hormuz_quote(res):
    e = res["rt_sin"]
    assert e["rateArea"] == "hormuz" and e["obs"]["id"] == "H09" and e["ratePct"] == 7
    assert e["periods"] == 1 and e["apUsd"] == pytest.approx(7_000_000)
    assert 3500 < e["totalNm"] < 4000 and 0 < e["listedNm"] < e["totalNm"]


def test_diversions_use_their_own_area_quotes(res):
    assert res["fuj_sin"]["obs"]["id"] == "G06" and res["fuj_sin"]["obsAgeDays"] > 200
    assert res["ynb_sin"]["rateArea"] == "bab_el_mandeb" and res["ynb_sin"]["obs"]["id"] == "R04"
    assert res["ynb_sin"]["apUsd"] < res["rt_sin"]["apUsd"]


def test_factors_periods_and_crew(res):
    assert res["clean"]["apUsd"] == pytest.approx(7_000_000 * res["clean"]["typeFactor"])
    assert res["slow"]["periods"] > 1 and res["slow"]["apUsd"] == pytest.approx(res["slow"]["periods"] * 7_000_000)
    assert res["crew"]["crewBonusUsd"] == 5000  # under five days in the IBF area still pays five
    assert res["early"]["obs"]["id"] == "G02"  # date filter picks the quote valid then
    assert res["none"]["obs"] is None and res["none"]["apUsd"] is None and res["none"]["totalUsd"] is None  # unknown, not free
