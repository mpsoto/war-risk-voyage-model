# Input needed from Miguel

1. **Repo secrets** (Settings → Secrets and variables → Actions). Both are free; the ingest skips them cleanly until set.
   - `FIRMS_MAP_KEY`: request at https://firms.modaps.eosdis.nasa.gov/api/map_key/
   - `AISSTREAM_API_KEY`: sign in at https://aisstream.io and create a key.
2. **Hosting:** decided. The page is served as a free Render static site (`mpsoto-war-risk-voyage-model`, publish path `web/`) from the resume-site Blueprint; it redeploys on each snapshot commit. Sync the Blueprint in Render (and give Render's GitHub app access to this repo) for the link to go live.
3. **Optional later:** Global Fishing Watch API token (AIS gap events, slice 2); X API key only if you want X posts in the feed.
