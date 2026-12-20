# Input needed from Miguel

## Review before slice 6 (premium estimator assumptions, 2026-12-20)

The estimator (`web/model.js`, "War-risk premium estimate" section of the page) is built; slices 6+ wait on your review of these choices:

1. **Formula:** AP = rate × vessel factor × exposure multiplier × hull value × number of 7-day periods inside the JWC listed area. A voyage pays at the **highest** quoted rate among the areas it touches, once per 7 days (not per sub-area). Is that how you want it, or should each sub-area be charged separately?
2. **Base rate:** the most recent dated observation per area on or before the voyage date (`data/pricing/ap_observations.csv` → `web/static/rates.json` via `web/build_rates.py`). Today: Hormuz 7% (McGill & Partners via Bloomberg, 18 Dec 2026); Gulf of Oman not via Hormuz "up to 1%" (March 2026, 290+ days old); Bab el-Mandeb 0.5% (Marsh, July 2026); Red Sea off western Saudi 0.1% (July 2026). Old quotes are flagged on the page, not adjusted. Should stale areas instead be scaled by the Hormuz move since that date (an assumption), or left as is?
3. **Area mapping:** the "hormuz" rate area also takes older generic "Persian Gulf"/"Middle East Gulf" quotes (2025, Feb 2026), and "bab_el_mandeb" takes the 2024 Red Sea quotes. OK?
4. **Vessel factor:** clean tanker ×1.488 (BRS June 2026 clean 7-9% vs crude 5-5.75% mid-points), crude and other ×1.0. No source for containers, bulkers, LNG.
5. **Exposure multiplier:** user input, default 1. Sources say linked ships pay more but give no number; nothing invented.
6. **Routes:** three illustrative Asia-bound tanker loadings: Ras Tanura via Hormuz vs Fujairah vs Yanbu (via Bab el-Mandeb). Hand-picked waypoints, great-circle distances (Ras Tanura–Singapore comes out at 3,728 nm). Cargo availability at Fujairah/Yanbu (pipelines) is assumed, not modelled. Would you rather compare Europe-bound routes too (Yanbu via Suez vs Cape)?
7. **Crew bonus:** IBF warlike area = legs tagged Persian Gulf/Hormuz; basic wage × max(5, days inside); wage is a user input (default 0, no wage figure sourced). Gulf of Oman waters excluded (bonus only if attacked).
8. **Defaults:** hull $100m (Bloomberg's illustration), 13 knots (assumption), date = today.
9. **Not in the estimate:** P&I war, cargo war, loss of hire, K&R (no dated prices found; see the gaps in `docs/pricing.md`).
10. **Stack decision:** kept the model in the static page (plain JS, tested under Node) rather than Streamlit, because the maths is light and the page stays one fast file. Say if you'd prefer Streamlit like the MSR project.

## Other items

1. **NASA FIRMS key** (Settings → Secrets and variables → Actions → `FIRMS_MAP_KEY`). Free: request at https://firms.modaps.eosdis.nasa.gov/api/map_key/. The ingest skips it cleanly until set.
2. **AIS source (decision).** aisstream.io is closing: "The free WebSocket stream at stream.aisstream.io ends on 31 December 2026" and it no longer issues keys (its homepage, read 2026-12-20). So there is no point adding `AISSTREAM_API_KEY`. Options, none free without strings: AISHub (free key only if you run and share an AIS receiver), a paid AIS API (Spire, MarineTraffic, Datalastic, etc.), or Global Fishing Watch (item 4) for gap events only, without live positions. Until then the map shows no live vessels; the code path stays and skips.
3. **Hosting:** decided. The page is served as a free Render static site (`mpsoto-war-risk-voyage-model`, publish path `web/`) from the resume-site Blueprint; it redeploys on each snapshot commit. Sync the Blueprint in Render (and give Render's GitHub app access to this repo) for the link to go live.
4. **Global Fishing Watch token** (slice 2, AIS-off events): free, but its terms are CC BY-NC 4.0, non-commercial, the token must never appear in a public page (it would live only in Actions secrets), and registration asks for an organisation that "supports the sustainable use of ocean resources". Your call whether an educational portfolio project fits; if yes, add `GFW_API_TOKEN` as a secret.
5. **airplanes.live:** its guide mentions no key, but the API answered `Missing or invalid API key` (HTTP 403) from Actions on 2026-12-20. Only if you want the ADS-B count: get a key (non-commercial) and add `AIRPLANES_LIVE_KEY`. Otherwise it stays a link.
6. **AI-written brief (optional):** the twice-daily brief is automatic (counts + headline clusters with links) and labelled as not AI-written. If you want a short model-written paragraph on top, add an `ANTHROPIC_API_KEY` secret and say so; it would cost a few cents a day and be labelled AI-generated.
7. **Optional:** X API key only if you want X posts in the feed.

Known outages (no action needed): NGA MSI portal answered HTTP 503 "under maintenance" on 2026-12-20; US MARAD's site refuses automated requests (HTTP 403), so it is linked, not fetched.
