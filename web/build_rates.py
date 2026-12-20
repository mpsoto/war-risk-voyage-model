"""Build web/static/rates.json from data/pricing/ap_observations.csv (run after editing the CSV).

Maps each quoted area in the CSV to the estimator's rate areas. The mapping is an
assumption and is written into the output so the page can show it."""
import csv, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "pricing" / "ap_observations.csv"
OUT = ROOT / "web" / "static" / "rates.json"

# estimator rate area -> CSV areas whose quotes apply to it
AREAS = {
    "hormuz": {"label": "Strait of Hormuz / inside the Gulf", "csv": ["hormuz", "persian_gulf", "middle_east_gulf"]},
    "gulf_outside_hormuz": {"label": "Gulf of Oman, not via Hormuz", "csv": ["persian_gulf_not_via_hormuz"]},
    "bab_el_mandeb": {"label": "Bab el-Mandeb / southern Red Sea", "csv": ["bab_el_mandeb", "red_sea"]},
    "red_sea_west_saudi": {"label": "Red Sea off western Saudi Arabia", "csv": ["red_sea_west_saudi"]},
}


def build() -> dict:
    rows = list(csv.DictReader(SRC.open()))
    out = {"generated_from": "data/pricing/ap_observations.csv",
           "note": "Rate areas map CSV areas as listed in 'csv' (assumption). Within an area the estimator uses the most recent observation published on or before the voyage date.",
           "areas": {}}
    for k, a in AREAS.items():
        obs = [{"id": r["obs_id"], "published": r["published"], "observed": r["observed"],
                "low": float(r["low_pct"]), "high": float(r["high_pct"]), "basis": r["basis"],
                "vessel": r["vessel"], "who": r["who"], "quote_status": r["quote_status"], "url": r["url"]}
               for r in rows if r["area"] in a["csv"] and r["vessel"] == "any"]
        obs.sort(key=lambda o: (o["published"], o["id"]))
        out["areas"][k] = {"label": a["label"], "csv": a["csv"], "obs": obs}
    # vessel-type split (BRS, June 2026): clean vs crude tanker mid-points
    t = {r["vessel"]: (float(r["low_pct"]) + float(r["high_pct"])) / 2 for r in rows if r["obs_id"] in ("H02", "H03")}
    out["type_factor"] = {"source": ["H02", "H03"], "clean_over_crude": round(t["clean tanker"] / t["crude tanker"], 3)}
    return out


if __name__ == "__main__":
    data = json.dumps(build(), indent=1)
    if "--check" in sys.argv:
        sys.exit(0 if OUT.exists() and OUT.read_text() == data else "rates.json is out of date: run python web/build_rates.py")
    OUT.write_text(data)
    print(OUT)
