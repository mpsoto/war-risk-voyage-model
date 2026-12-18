# Input needed from Miguel

1. **Repo secrets** (Settings → Secrets and variables → Actions). Both are free; the ingest skips them cleanly until set.
   - `FIRMS_MAP_KEY`: request at https://firms.modaps.eosdis.nasa.gov/api/map_key/
   - `AISSTREAM_API_KEY`: sign in at https://aisstream.io and create a key.
2. **Hosting for the front page.** GitHub Pages needs a public repo (or a paid plan for private). Options: make this repo public, use Cloudflare Pages / Netlify free tier from the private repo, or embed it in `resume-site`. Until decided, the page runs from `web/` locally (`python -m http.server -d web`).
3. **Optional later:** Global Fishing Watch API token (AIS gap events, slice 2); X API key only if you want X posts in the feed.
