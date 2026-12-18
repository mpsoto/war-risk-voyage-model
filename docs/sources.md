# Open sources

Status: endpoints written from public documentation; licence and rate-limit details to be confirmed and dated in slice 1.

| Source | What it gives | Access | Licence / attribution (to confirm) |
|---|---|---|---|
| GDELT DOC 2.0 API | News articles matching a Hormuz shipping query, last 48h | Keyless | Free use with citation of the GDELT Project |
| NGA MSI broadcast warnings | Active NAVAREA IX navigational warnings, with coordinates | Keyless JSON | US Government work |
| US MARAD MSCI advisories | Maritime security advisories by region | Public web page (link list parse) | US Government work |
| NASA FIRMS (VIIRS NRT) | Thermal detections, last 24h, Gulf bounding box | Free MAP_KEY | NASA open data; cite FIRMS |
| aisstream.io | Live AIS position reports in the bounding box (90s listen per run) | Free API key, websocket | Check terms; terrestrial coverage in the Gulf is partial |
| Open-Meteo | Wave height/period/direction, wind, visibility mid-strait | Keyless | CC BY 4.0, attribution required |
| Natural Earth via world-atlas | 1:10m land polygons for the coastline | Bundled file | Public domain |

## Planned (slice 2), terms to check first

- Global Fishing Watch API: AIS gap ("going dark") events.
- GPSJam / GNSS interference maps: only if terms allow ingestion; otherwise link.
- UKMTO / JMIC advisories, IMB Piracy Reporting Centre: only if terms allow.
- airplanes.live ADS-B: non-commercial use, rounded points.
- Bluesky public API: posts from official maritime-security accounts.
- Not used: scraping X/Twitter (prohibited by X's terms).
