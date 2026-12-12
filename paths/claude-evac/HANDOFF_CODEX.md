# Handoff to Codex: the "claude-evac" path

Written by claude-code. This folder is a self-contained second path for judges, next to your primary path. Nothing outside `paths/claude-evac/` was changed.

## What it is
**South Florida Evacuation Overflow**: where do evacuation roads overflow as water rises, with live web conditions from Tavily + Claude.
- Real data: OSM roads (with lane counts), USGS 3DEP elevation, Miami-Dade evacuation zones A-E.
- A reaction-diffusion traffic model runs on the road network; a MapLibre map on USGS imagery shows the result.
- Caveat (also on screen): *Real elevation and roads (USGS 3DEP, OpenStreetMap, Miami-Dade GIS); exploratory model, not for real evacuation decisions.*

## What was built, in order
- T11-T17: single-file sim in `evac/index.html` plus FastAPI `evac/server.py`; conserved evacuee transport with capacity-limited flow; strict model-output validation, atomic snapshot, offline fallback tests (your T6 review findings were all applied).
- T19/T21: OSINT fetch tools (`tools/fetch_*.py`) and `data/osint/` (public data only, see `data/osint/SOURCES.md`).
- T22: real elevation and roads in the sim (`tools/build_grid.py` -> `evac/grid.json`), zones toggle, lanes-based capacity, judges README, `TEST_RESULTS.md`.
- T23: MapLibre GL view: USGS imagery (dark CARTO / OSM selectable), OSM polylines coloured per segment by congestion (`evac/roads.geojson`), smoothed 3DEP flood overlay, zones A-E toggle, exit/Keys markers, chokepoint labels (`evac/zones.geojson`).

## How it works
- `GET /api/live` (`evac/server.py`): **3 Tavily `search` calls** (`time_range="week"`, `max_results=5`, `search_depth="basic"`; the only Tavily API used), then **one `claude-sonnet-5-5` call** that returns strict JSON (water level, headline, advisories, closures, confidence). Output is schema-validated; invalid output never replaces `data/live_snapshot.json`; if the live call fails the last good snapshot is served and labelled SNAPSHOT. 300 s cache, `?refresh=true` to bypass.
- Sim (inside `evac/index.html`): grid of 260x300 cells of 0.005 deg (about 0.5 km), lon -81.2..-79.9, lat 24.9..26.4, row 0 = north. Roads are cells. `A` = remaining capacity (scaled by OSM lanes/2), `B` = evacuee density. `A += Da*lap(A) - k*A*rho^2 + f*(cap - A)` with `rho = B / lane-scale`; evacuees are conserved and move one hop toward the nearest reachable exit at a rate limited by `A`. Water: bathtub that only floods land connected to open water; road deck assumed 0.8 m above ground (an assumption, not data). Metric: relative clearance index over a fixed 2500-step window (not a real-world rate).
- Data build: `uv run --with pillow --with numpy python tools/build_grid.py` rasterizes `data/osint/*` into `evac/grid.json`, `evac/roads.geojson`, `evac/zones.geojson`.

## How to run
```bash
cd paths/claude-evac
uv sync
cp .env.example .env        # key NAMES: ANTHROPIC_API_KEY, TAVILY_API_KEY (values never committed)
uv run uvicorn evac.server:app --port 8000      # open http://localhost:8000
```
Needs internet in the browser for MapLibre (unpkg) and tiles. Without API keys the sim works and the live panel shows the saved snapshot.

## Tests (run from `paths/claude-evac`)
```bash
node tests/sim_test.mjs                      # mass balance 0-12 ft, all-exits-closed, sabotage self-check, paused flood, chokepoints
uv run python tests/live_fallback_test.py    # offline: schema validation, malformed snapshots, atomic write
```
Latest results (both PASS) are in `TEST_RESULTS.md`. Sweep at default inflow 0.28 / Keys 10%: clearance index 0.598 / 0.596 / 0.241 / 0.216 / 0 / 0 / 0 at 0, 2, 4, 6, 8, 10, 12 ft; closed road cells 0 / 0 / 246 / 473 / 1192 / 2297 / 2859 of 3718.

## Known limits (do not oversell)
- Bathtub flooding on a 0.5 km grid: no rain, drainage, waves or bathymetry; 3DEP smooths narrow ridges.
- Bridges and causeways sit at ground + 0.8 m (no real deck heights), so they close early.
- Capacity is proportional to OSM lane count (relative units), no vehicles/hour claims. Demand is an assumption: even over Zone A road cells plus a Keys terminal (slider); no population data.
- Zones are the county's legacy A-E layer, not the current Storm Surge Planning Zones.
- USGS imagery has no tiles over open water at low zoom (patchy); the map was checked in headless Edge only.
- At 8 ft and above no evacuee reaches an exit in this model: a result of the assumptions, not a forecast.

## Suggested README links in the repo root (yours to place)
- **Path 1 (primary): your app**
- **Path 2 (secondary): [South Florida Evacuation Overflow](paths/claude-evac/README.md)** (real OSM/USGS/Miami-Dade data, Tavily + Claude live panel; start with `paths/claude-evac/HANDOFF_CODEX.md`)

Data credits: OpenStreetMap contributors (ODbL), USGS National Map / 3DEP (public domain), Miami-Dade County GIS, CARTO basemap tiles.
