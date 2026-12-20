# CLAUDE.md: war-risk voyage model

Brief for unattended cloud runs. Read this first, then `INPUT_NEEDED.md`, then `git log --oneline -15`.

## Goal

An educational app that answers one question for a ship and a voyage: **what does it cost to insure this transit through a high-risk area, and is it cheaper to go around?** The front page is a live open-source (OSINT) monitor of the area, so every number in the model can be explained by what is happening on the water and in the news.

Start with the Strait of Hormuz / Persian Gulf / Gulf of Oman. Later: Red Sea and Bab el-Mandeb, Gulf of Aden, Gulf of Guinea, Black Sea, and the other JWC Listed Areas. "Dark" areas are zones where AIS coverage drops, ships go silent, or GPS jamming is reported.

Owner: Miguel Soto, MSR analyst with a software background. Portfolio piece: it should read like someone who understands pricing, hedging and scenario analysis built it. Reference for the monitoring feel: tomahawk-technology.com (twice-daily AI news summaries, a VesselFinder AIS embed of Hormuz, an airplanes.live ADS-B link, a NASA FIRMS thermal map). Take inspiration only; copy no code, text or branding.

## Current state

- **Slice 0 (done):** `ingest/` OSINT fetchers → `web/data/snapshot.json` + dated log in `data/history/*.jsonl`; `--sample` mode; `.github/workflows/osint-ingest.yml` every 3 h; static front page `web/index.html` (one canvas: coastline, zones, tracks, thermal, warnings; feeds, source table); `web/build_preview.py`.
- **Slice 1 (done 2026-12-20):** verified live from GitHub Actions (probe runs on a throwaway branch). Results: Open-Meteo OK; GDELT OK only after retries (shared-IP 429s, now retried with back-off); NGA MSI down for maintenance (HTTP 503), parser still unverified live; US MARAD blocks automated requests (403) → now link-only (`LINK_ONLY` in `ingest/run.py`), not fetched; FIRMS has no key; **aisstream.io closes 2026-12-31** and issues no keys (needs Miguel's decision). A failed source now keeps its last good items for up to 72 h, marked `stale`. Real-payload fixtures in `tests/fixtures/` (GDELT, Open-Meteo). `docs/sources.md` has dated terms, limits and live results for every source and the slice-2 candidates. `web/static/zones.json` now carries the JWC listed area from **JWLA-035 (16 Sep 2026)** as `listed_areas` (water vertices from the circular, land vertices arbitrary); the three hand-drawn sub-zones stay for counting and are labelled as such. Front page credits/links GDELT, Open-Meteo, JWLA-035.
- **Slice 2 (partly done 2026-12-20):** Global Fishing Watch AIS-off fetcher (`fetch_gfw`, POST with the bbox polygon, skips until `GFW_API_TOKEN`), stored without any vessel identity (rounded 0.1° position, times, hours, flag) as `snapshot.gaps`, drawn as violet diamonds; UKMTO, GPSJam and airplanes.live are link-only rows (reasons in `docs/sources.md`). AIS source skips with the aisstream closure note. Not done: Bluesky (403), IMB, any live ADS-B or GNSS layer (blocked on keys/terms).
- **Slice 3 (done 2026-12-20, deterministic version):** `ingest/brief.py` → `web/data/brief.json`, run by `.github/workflows/brief.yml` at 03:41 and 15:41 UTC (07:41 / 19:41 Gulf time): last-12h counts from `data/history`, new warnings, up to 5 news clusters grouped by headline-word overlap, each linking to originals, and which sources were down. Labelled "Not written by AI" because no model writes it; an AI-written summary needs an API key (in `INPUT_NEEDED.md`). Shown at the top of the feeds band. GDELT headlines now pass a relevance filter (`is_relevant`) because body matches pulled in off-topic articles. Both workflows `git pull --rebase` before pushing.
- **Slice 4 (done 2026-12-20):** `docs/pricing.md` (covers, who buys them, how AP is quoted, notices of cancellation, crew war bonus, what moves the price, gaps) and `data/pricing/ap_observations.csv` (20 dated, cited AP observations: Gulf/Hormuz 2025-2026, Red Sea for comparison; `quote_status` says whether the figure was read verbatim or only via a page summary). Latest: Hormuz ~7% of hull value on 2026-12-18 (McGill & Partners via Bloomberg). Gaps listed at the end of the doc.
- **Slice 5 (done 2026-12-20, paused for review):** premium estimator in the static page (decision: plain JS, no Streamlit, because the maths is light). `web/model.js` (pure functions, also `require`-able by Node): great-circle leg distances, share inside the JWLA-035 ring, AP = rate × vessel factor × exposure multiplier × hull × 7-day periods at the highest rate among touched areas, crew war bonus for IBF legs. `web/static/routes.json` (Ras Tanura via Hormuz, Fujairah, Yanbu → Singapore), `web/static/rates.json` built from the CSV by `web/build_rates.py` (test fails if stale). UI section under the model teaser with inputs, per-route table citing the observation used and flagging quotes over 60 days old. `tests/test_estimator.py` runs the model under Node (skips without Node). `web/build_preview.py` inlines model.js, routes and rates. **Waiting on Miguel's review of the assumptions in `INPUT_NEEDED.md` before slice 6.**
- Artifacts from Actions can't be downloaded here (blob host blocked) and pushes containing scanned "secrets" are refused: to read a real payload, print it in the job log.

## Next slices

1. **Live verification + sources.** Trigger the ingest workflow (or read its latest run), fix any parser that fails against real responses, add response fixtures from real payloads to `tests/fixtures/`. Fill `docs/sources.md`: license, rate limits, attribution for each source, with dates. Replace `web/static/zones.json` with the boundaries from the current JWC Listed Areas circular (cite it).
2. **More OSINT layers** (each one: fetcher + parser test + map layer + status row): AIS gap / "went dark" events (Global Fishing Watch API, free key), GNSS jamming (check GPSJam terms first; only ingest if allowed, otherwise link), UKMTO / JMIC advisories (check terms; RSS or page parse), IMB piracy reports if terms allow, airplanes.live ADS-B count over the strait (non-commercial terms, rounded point only), Bluesky public search for official maritime-security accounts. **No X/Twitter scraping**; official X API only if a key is provided.
3. **Twice-daily brief.** A scheduled summary (morning/evening) of the last 12h per area: counts, notable warnings, 3-5 news clusters with links to originals. Label it as AI-generated and link every source. Show it at the top of the feeds band.
4. **War-risk pricing research.** `docs/pricing.md`: how H&M war additional premium (AP, % of hull value per transit, usually 7-day validity), P&I war, cargo war, crew war bonus, K&R and loss of hire are priced, with **dated, cited** AP observations per area and how they moved after incidents. No numbers from memory.
5. **Voyage builder + premium estimator.** Risk-area polygons, vessel inputs (type, DWT, hull value, flag, ownership-link flag, speed), route options (direct vs Cape diversion), time in each zone. `AP = base_rate(area, date) × Π(multipliers) × hull_value` plus add-ons; every multiplier links to a source or is labelled an assumption. Tests. **Pause: write a short assumptions summary to `INPUT_NEEDED.md` for Miguel's review before slice 6.**
6. **Transit vs divert.** Total cost per route (premium + expected uninsured loss + fuel + charter hire + fees) and a breakeven chart (AP at which diverting wins). Bunker/charter/oil inputs from public sources (FRED where possible).
7. **Loss model + scenarios.** Monte Carlo of incidents per day per zone from the logged incident and traffic counts; severity distribution; shock presets ("area closed 2 weeks", "AP doubles", "bunker +30%"), mirroring the MSR simulator's scenario handling.
8. **Event timeline.** Per-area chart lining up logged news/warnings with the dated AP observations.
9. Red Sea / Bab el-Mandeb, then other listed areas. Then a write-up page for the resume site.

## Stack

Python 3.12, stdlib-first ingest (only `websockets` extra), static front page (vanilla JS + canvas, no build step). Add DuckDB/geopandas/h3 only when the model slices need them. Model UI may be Streamlit like the MSR project, or stay in the static page if the math is light; decide in slice 5 and note why.

## Rules

- Commit as **Miguel Soto** `<99239279+mpsoto@users.noreply.github.com>`. Minimal commit messages. Self-merge to `main` when tests pass.
- Keep going until Miguel's input is truly required; log those items in `INPUT_NEEDED.md` (keys, paid sources, judgment calls) and move to the next slice you can do.
- Every number shown traces to a cited source or a labelled assumption. No invented premiums, incidents or headlines. Sample data stays visibly labelled.
- Educational only: not a quote, not insurance advice, not a navigational aid.
- Dark-activity detection is a **pricing risk signal only**. Build nothing that helps a vessel avoid detection, evade sanctions or hide its position, and don't single out individual vessels as wrongdoers.
- Respect every source's terms, rate limits and attribution. Prefer official APIs and feeds over scraping; never scrape sites whose terms forbid it.
- Keep the front page fast on a phone: one canvas, no heavy map library unless it earns its weight.
- No paid APIs (LLM or data) without Miguel's approval: the twice-daily brief stays deterministic unless he approves a paid model in `INPUT_NEEDED.md`.
- A source that refuses automated requests (e.g. MARAD's HTTP 403) is dropped or replaced by its official feed, never worked around (no header spoofing, proxies or retries past a refusal).
- Vessels without a recent position, and AIS-off events, stay unnamed on the page.
- Front-page look: printed nautical chart (white sea, buff land, shallow-water tint, magenta analysis zones, brown JWC listed-area line, scaled neatline border, Barlow type), light and dark themes from CSS variables that the canvas reads. Keep it; it was chosen to stay clearly different from the tomahawk-technology.com reference.
