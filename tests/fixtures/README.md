# Fixtures

Real payloads fetched from GitHub Actions (the build sandbox cannot reach these hosts).

| File | Source | Fetched (UTC) | Notes |
|---|---|---|---|
| `gdelt_artlist.json` | GDELT DOC 2.0 `mode=artlist` | 2026-12-20 05:15 | 4 of 13 articles kept; `_fixture` key added |
| `openmeteo_marine.json` | Open-Meteo marine API, 26.55N 56.45E, `current=wave_height,wave_direction,wave_period` | 2026-12-20 05:3x | unmodified |
| `openmeteo_wx.json` | Open-Meteo forecast API, same point, `current=wind_speed_10m,wind_direction_10m,visibility` | 2026-12-20 05:3x | unmodified |

No live NGA, FIRMS or AIS payload yet: NGA MSI was under maintenance (HTTP 503) and FIRMS/AIS have no keys.
