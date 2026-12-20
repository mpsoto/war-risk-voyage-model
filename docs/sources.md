# Open sources

Live status, checked from GitHub Actions on 2026-12-20 (the build sandbox cannot reach these hosts). Terms were read on the provider's own pages on 2026-12-19/20 unless noted. Re-check terms before adding a paid tier, a new use, or anything commercial.

## In use

| Source | What it gives | Access and limits | Licence / attribution | Live check (2026-12-20) |
|---|---|---|---|---|
| [GDELT DOC 2.0 API](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) | News articles matching a Hormuz shipping query, last 48h, English sources | Keyless. Up to 75 records by default (250 max), rolling 3-month window. The server answers HTTP 429 with "Please limit requests to one every 5 seconds"; GitHub runners share IPs, so the fetcher retries with back-off (8, 16, 32, 64 s). Headlines must name the area or a shipping/security term (`is_relevant`), because GDELT matches article bodies. | "Unlimited and unrestricted use for any academic, commercial, or governmental use of any kind without fee"; any use or redistribution "must include a citation to the GDELT Project and a link to" gdeltproject.org ([terms](https://www.gdeltproject.org/about.html)). | First call 429 on both runs; succeeded on retry in the probe (13 articles in 72h). Parser verified against a real payload (`tests/fixtures/gdelt_artlist.json`). |
| [NGA MSI broadcast warnings](https://msi.nga.mil/NavWarnings) | Active NAVAREA IX navigational warnings, with coordinates | Keyless JSON, `api/publications/broadcast-warn?output=json&status=A`. No published rate limit. | US Government work (public domain). | **Down:** HTTP 503 on every try, Akamai page "MSI IS CURRENTLY UNDER MAINTENANCE". Parser still unverified against a live payload. The snapshot keeps the last good warnings for up to 72 h when a source fails. |
| [NASA FIRMS](https://firms.modaps.eosdis.nasa.gov/api/area/) (VIIRS S-NPP NRT) | Thermal detections, last 24h, Gulf bounding box | Free MAP_KEY ([request](https://firms.modaps.eosdis.nasa.gov/api/map_key/)). "MAP_KEY limit is 5000 transactions / 10-minute interval"; area API `DAY_RANGE: 1 .. 10`. One call per run. | NASA open data. The API pages state no citation requirement; the page credits "NASA FIRMS" anyway. | Skipped: `FIRMS_MAP_KEY` secret not set. |
| [aisstream.io](https://aisstream.io/) | Live AIS position reports in the bounding box (90 s listen per run) | Free API key, websocket. **Closing:** "The free WebSocket stream at stream.aisstream.io ends on 31 December 2026"; no new keys are issued (homepage, read 2026-12-20). | No terms, licence or rate limits published. | Skipped: no key, and none can be issued now. Needs a replacement (see `INPUT_NEEDED.md`). |
| [Open-Meteo](https://open-meteo.com/en/docs/marine-weather-api) marine + forecast | Wave height/period/direction, wind, visibility mid-strait | Keyless. Free tier is non-commercial only: 600 calls/min, 5,000/hour, 10,000/day, 300,000/month ([terms](https://open-meteo.com/en/terms)). Two calls per run. | CC BY 4.0 ([licence](https://open-meteo.com/en/licence)): credit with a link, e.g. "Weather data by Open-Meteo.com", next to where the data is shown. The marine docs say the data "is not suitable for coastal navigation". | OK (1 reading, 0.5 s). |
| [Global Fishing Watch Events API](https://globalfishingwatch.org/our-apis/documentation/docs/v3/events) | AIS-off ("gap") events in the bounding box, last 7 days, dataset `public-global-gaps-events:latest`, POST with a GeoJSON polygon | Token (`GFW_API_TOKEN`), 50,000 requests/day; token must never reach a public page. Up to 10 pages of 200 per run. | CC BY-NC 4.0, non-commercial; credit "Powered by Global Fishing Watch." with a link. GFW counts every gap over 6 h; only gaps of 12 h or more, starting 50 nm or more offshore with good satellite reception, can be read as possible intentional disabling, so most gaps inside the Gulf are not that signal ([caveats](https://globalfishingwatch.org/our-apis/documentation/docs/v3/general-api-doc/data-caveats)). We store rounded position (0.1°), times, duration and flag only: no vessel name or identifier. | Skipped: no token. Written from the docs; the docs give no gap example, so the gap fields (`gap.durationHours`, `gap.intentionalDisabling`) are assumptions to verify on the first live run. |
| Natural Earth via world-atlas | 1:10m land polygons for the coastline | Bundled file | Public domain | n/a |

## Linked, not fetched

| Source | Why | Licence |
|---|---|---|
| [US MARAD MSCI advisories](https://www.maritime.dot.gov/msci-advisories) | The site's CDN (Akamai) answers every automated request with HTTP 403 "Access Denied", including `robots.txt`. We do not work around that; the page is linked in the source table. | US Government work |
| [UKMTO alerts](https://www.ukmto.org/maritime-security-alerts) | Alerts load in the browser from a Sitecore content API (`sccd.royalnavy.mod.uk/sitecore/api/graph/edge`), not a published feed. Content is OGL, but we don't call an undocumented API. | Open Government Licence; MoD marks not used |
| [GPSJam](https://gpsjam.org/) | No licence or reuse terms published. | none stated |
| [airplanes.live](https://globe.airplanes.live/?lat=26.55&lon=56.45&zoom=8) | API now answers "Missing or invalid API key" (403). | Non-commercial |

## Boundaries

- **JWC Listed Areas:** circular **JWLA-035**, 16 September 2026 ([PDF](https://lmalloyds.com/wp-content/uploads/2026/09/JWLA-035-Black-Sea.pdf), via the [LMA listed-areas page](https://lmalloyds.com/specialist-areas/underwriting/listed-areas/), which on 2026-12-19 said the committee "last reviewed the areas in September 2026"). It restates the whole list; the Gulf entry is "Persian/Arabian Gulf, Gulf of Oman, Indian Ocean, Gulf of Aden and Southern Red Sea", bounded on the northwest by the Red Sea south of 25.5°N (not including Egyptian territorial waters), on the northeast from the Pakistan coastline at 25°19'15"N 65°E, on the east by 10°48'N 65°E → 10°48'N 60°15'E → 6°45'S 48°45'E, and on the southwest by the Somalia border at 1°40'S 41°34'E. Named countries in the region (Bahrain, Iran, Iraq incl. offshore terminals, Kuwait, Oman, Qatar, Saudi Arabia, UAE, Yemen; Djibouti, Eritrea, Somalia) are listed with ports and 12 nm waters.
  - Previous circular JWLA-033 (3 March 2026, [Skuld copy](https://www.skuld.com/493346/contentassets/ff2fb147fe834e62bd931883ebe2a2d5/jwc-listed-areas---hull-war-piracy-terrorism-and-related-perils---3-march-26.pdf)) added Bahrain, Djibouti, Kuwait, Oman and Qatar after the strikes on Iran ([Insurance Day, 3 March 2026](https://www.i-law.com/ilaw/doc/view.htm?id=451626)); its Red Sea limit was 18°N. JWLA-034 was not found.
  - `web/static/zones.json` traces this as a ring: water-side vertices are the circular's coordinates; land-side vertices are arbitrary and only close the ring; the Egyptian territorial-waters cut is approximated. The whole map window lies inside it. Check against the PDF before any use beyond this demo.
- The Strait / Persian Gulf / Gulf of Oman outlines in the same file are hand-drawn analysis sub-zones for counting, not JWC boundaries.

## Not used yet

| Source | Finding (2026-12-19/20) |
|---|---|
| Bluesky public search (`public.api.bsky.app`) | HTTP 403 from the CDN for `searchPosts` from Actions on 2026-12-20. No official maritime-security accounts identified yet. |
| IMB Piracy Reporting Centre | Not checked in depth; the Gulf is not its main area. |
| X / Twitter | Scraping prohibited by X's terms. Not used; official API only if Miguel provides a key. |
