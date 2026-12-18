# War-risk voyage model

Educational model of war-risk insurance costs for ships crossing high-risk areas, starting with the Strait of Hormuz, with a live open-source monitor of the area on its front page.

```bash
python -m ingest.run --sample        # synthetic snapshot
python -m ingest.run                 # live (set FIRMS_MAP_KEY / AISSTREAM_API_KEY to enable those sources)
python -m http.server -d web 8000    # open http://localhost:8000
python -m pytest -q
```

Data refreshes every 3 hours via `.github/workflows/osint-ingest.yml`. See `CLAUDE.md` for the build plan and `docs/sources.md` for sources and terms.

Not insurance advice, a quote, or a navigational aid.
