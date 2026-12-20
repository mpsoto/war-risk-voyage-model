"""One-off: fetch each OSINT endpoint from Actions and save raw responses."""
import json, time, urllib.request, urllib.error, pathlib
OUT = pathlib.Path("probe_out"); OUT.mkdir(exist_ok=True)
UA = "war-risk-voyage-model/0.1 (educational OSINT monitor; github.com/mpsoto)"
def get(name, url, hdr=None, tries=1, wait=0):
    for i in range(tries):
        if i: time.sleep(wait)
        req = urllib.request.Request(url, headers={"User-Agent": UA, **(hdr or {})})
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                body, code, h = r.read(), r.status, dict(r.headers)
        except urllib.error.HTTPError as e:
            body, code, h = e.read(), e.code, dict(e.headers)
        except Exception as e:
            body, code, h = repr(e).encode(), -1, {}
        print(f"{name} try{i} {code} {len(body)}B ct={h.get('Content-Type')} server={h.get('Server')}")
        print("   ", body[:300])
        (OUT / f"{name}.{i}.bin").write_bytes(body[:2_000_000])
        (OUT / f"{name}.{i}.hdr.json").write_text(json.dumps({"url": url, "code": code, "headers": h}, indent=1))
        if code == 200: return
import os
if os.environ.get("ROUND") == "2":
    get("om_marine", "https://marine-api.open-meteo.com/v1/marine?latitude=26.55&longitude=56.45&current=wave_height,wave_direction,wave_period")
    get("om_wx", "https://api.open-meteo.com/v1/forecast?latitude=26.55&longitude=56.45&current=wind_speed_10m,wind_direction_10m,visibility")
    get("nga", "https://msi.nga.mil/api/publications/broadcast-warn?output=json&status=A", {"Accept": "application/json"})
    get("ukmto_page", "https://www.ukmto.org/_next/static/chunks/pages/%5B%5B...path%5D%5D-7ab1a0549dad6146.js")
    get("ukmto_46", "https://www.ukmto.org/_next/static/chunks/46-171999d33f83924b.js")
    get("ukmto_670", "https://www.ukmto.org/_next/static/chunks/670-ae9317776179a5ca.js")
    get("ukmto_app", "https://www.ukmto.org/_next/static/chunks/pages/_app-4fab683a7dd5c70e.js")
    raise SystemExit
q = '("Strait of Hormuz" OR "Gulf of Oman" OR "Persian Gulf") (tanker OR vessel OR shipping OR seized OR attack OR drone OR mine OR "war risk") sourcelang:english'
import urllib.parse as up
time.sleep(0)
get("gdelt", "https://api.gdeltproject.org/api/v2/doc/doc?" + up.urlencode({"query": q, "mode": "artlist", "maxrecords": 75, "format": "json", "timespan": "48h", "sort": "datedesc"}), tries=4, wait=12)
get("nga", "https://msi.nga.mil/api/publications/broadcast-warn?output=json&status=A", {"Accept": "application/json"}, tries=3, wait=10)
get("nga_area", "https://msi.nga.mil/api/publications/broadcast-warn?navArea=9&status=A&output=json", {"Accept": "application/json"}, tries=2, wait=10)
get("nga_home", "https://msi.nga.mil/NavWarnings")
get("marad", "https://www.maritime.dot.gov/msci-advisories", tries=2, wait=5)
get("marad_robots", "https://www.maritime.dot.gov/robots.txt")
get("marad_rss", "https://www.maritime.dot.gov/rss.xml")
get("ukmto", "https://www.ukmto.org/")
get("ukmto_robots", "https://www.ukmto.org/robots.txt")
get("ukmto_alerts", "https://www.ukmto.org/recent-incidents")
get("ukmto_terms", "https://www.ukmto.org/terms-and-conditions")
get("gdelt_wide", "https://api.gdeltproject.org/api/v2/doc/doc?" + up.urlencode({"query": "(hormuz OR \"gulf of oman\" OR \"persian gulf\") (tanker OR shipping OR vessel)", "mode": "artlist", "maxrecords": 75, "format": "json", "timespan": "72h", "sort": "datedesc"}), tries=4, wait=12)
get("gfw", "https://gateway.api.globalfishingwatch.org/v3/")
get("adsb", "https://api.airplanes.live/v2/point/26.55/56.45/60", tries=2, wait=3)
get("bsky", "https://public.api.bsky.app/xrpc/app.bsky.feed.searchPosts?q=Hormuz&limit=5")
get("gpsjam", "https://gpsjam.org/")
