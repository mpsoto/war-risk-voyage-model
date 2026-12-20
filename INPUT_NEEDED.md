# Input needed from Miguel

1. **NASA FIRMS key** (Settings → Secrets and variables → Actions → `FIRMS_MAP_KEY`). Free: request at https://firms.modaps.eosdis.nasa.gov/api/map_key/. The ingest skips it cleanly until set.
2. **AIS source (decision).** aisstream.io is closing: "The free WebSocket stream at stream.aisstream.io ends on 31 December 2026" and it no longer issues keys (its homepage, read 2026-12-20). So there is no point adding `AISSTREAM_API_KEY`. Options, none free without strings: AISHub (free key only if you run and share an AIS receiver), a paid AIS API (Spire, MarineTraffic, Datalastic, etc.), or Global Fishing Watch (item 4) for gap events only, without live positions. Until then the map shows no live vessels; the code path stays and skips.
3. **Hosting:** decided. The page is served as a free Render static site (`mpsoto-war-risk-voyage-model`, publish path `web/`) from the resume-site Blueprint; it redeploys on each snapshot commit. Sync the Blueprint in Render (and give Render's GitHub app access to this repo) for the link to go live.
4. **Global Fishing Watch token** (slice 2, AIS-off events): free, but its terms are CC BY-NC 4.0, non-commercial, the token must never appear in a public page (it would live only in Actions secrets), and registration asks for an organisation that "supports the sustainable use of ocean resources". Your call whether an educational portfolio project fits; if yes, add `GFW_API_TOKEN` as a secret.
5. **airplanes.live:** its guide mentions no key, but the API answered `Missing or invalid API key` (HTTP 403) from Actions on 2026-12-20. Only if you want the ADS-B count: get a key (non-commercial) and add `AIRPLANES_LIVE_KEY`. Otherwise it stays a link.
6. **Optional:** X API key only if you want X posts in the feed.

Known outages (no action needed): NGA MSI portal answered HTTP 503 "under maintenance" on 2026-12-20; US MARAD's site refuses automated requests (HTTP 403), so it is linked, not fetched.
