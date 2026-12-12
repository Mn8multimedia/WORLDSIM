# South Florida Evacuation Overflow

**Tavily x Claude Build Day, Track 3 "Ready for Anything" (Miami / South Florida).**
Where do South Florida's evacuation roads overflow as sea level rises, and what does the web say is happening right now?

> **Real elevation and roads (USGS 3DEP, OpenStreetMap, Miami-Dade GIS); exploratory model, not for real evacuation decisions.**
> Demand, road-deck height and capacity per lane are modelling assumptions. The "clearance index" is relative to the chosen inflow, not a real-world rate.

## What it does
- A MapLibre GL map on USGS National Map imagery (public domain; dark CARTO and OSM street basemaps via a selector) showing the real OSM road polylines (motorway / trunk / primary, line width = lane count) coloured per segment by the sim: grey idle, green flowing, yellow-to-orange jammed, dark red closed by flooding. A smoothed blue flood overlay comes from USGS 3DEP elevation; Miami-Dade evacuation zones A-E are a toggle. The sim itself runs on a 0.5 km grid (3,718 road cells).
- Drag **water above normal (0-12 ft)**: land floods if it is below the water level *and connected to open water*; road capacity fades as the water reaches the road deck (assumed 0.8 m above ground).
- A **reaction-diffusion model** runs on the roads: `A` = remaining road capacity (scaled by the OSM lane count), `B` = evacuee density. `A` is consumed by congestion (`A·ρ²`), diffuses to neighbours and recovers; evacuees are conserved and flow toward the nearest reachable exit at a rate limited by `A`. Jams form and spread; cut-off evacuees are counted as stranded.
- **Metrics:** flooded road cells, remaining network capacity, congested cells, stranded and evacuated evacuees, a relative clearance index, a one-click **0-12 ft sweep**, and a **chokepoint table** that ranks real OSM roads by how long they stay jammed.
- **Live conditions panel (Tavily + Claude):** current advisories, closures and a water-level estimate with source links; "Apply live water level" sets the slider. **Irma presets** (4 and 6 ft, NHC Tropical Cyclone Report) are cited.

## How Tavily and Claude are used
| Where | What |
|---|---|
| `evac/server.py` `GET /api/live` | **Tavily `search`** (the only Tavily API this app calls), 3 queries: Miami-Dade evacuation orders, South Florida surge/tide/flooding, Miami-Dade road closures. Parameters in the code: `time_range="week"`, `max_results=5`, `search_depth="basic"`. |
| same | **Claude (`claude-sonnet-5-5`, one `messages.create` call)** turns up to 15 search snippets (3 queries x 5 results) into a strict JSON object (water level, headline, advisories, closures, confidence). The server validates it against a schema (finite number 0-30 ft, strict types) before it is shown or saved; invalid output never replaces the last good snapshot, and the page offers "apply" only for a real number. |
| `data/live_snapshot.json` | Last valid feed, served and labelled "SNAPSHOT" if the live call fails (works offline). |
| Development time (not in the app) | We used Tavily search while building to find the official datasets and numbers cited below (`data/miami_dade_facts.md`, the Irma figure). Those throw-away scripts are not in this repo. |

The app code does **not** call Tavily `extract`, `research`, `map` or `crawl`. (The starter's `quickstart/claude.py` demonstrates search + extract; it is the unmodified starter example.)

## Data sources (all public, fetched with `tools/`; details in `data/osint/SOURCES.md`)
| Layer | Source | Terms |
|---|---|---|
| Basemap imagery | USGS National Map, https://basemap.nationalmap.gov (USGSImageryOnly); optional CARTO dark / OSM tiles | public domain / (c) OSM contributors, CARTO |
| Roads, lane counts, bridges, coastline | OpenStreetMap via Overpass API, https://www.openstreetmap.org/copyright | ODbL 1.0, (c) OpenStreetMap contributors |
| Elevation | USGS 3DEP, https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer | US Government work, public domain |
| Evacuation zones A-E | Miami-Dade County Open Data Hub, "Hurricane Evacuation Zone" (legacy layer), https://gis-mdc.opendata.arcgis.com/datasets/cb44c8fd35474a9d8b8ec35eda9ee40f_0 | County "as is" disclaimer; approximate |
| Broward evacuation routes (fetched, not yet used by the model) | https://services.arcgis.com/JMAJrTsHNLrSsWf5/ArcGIS/rest/services/Evacuation_Zone_Routes/FeatureServer/2 | not stated |
| Historical surge for the Irma preset | NHC Tropical Cyclone Report, Hurricane Irma, https://www.nhc.noaa.gov/data/tcr/AL112017_Irma.pdf (4 to 6 ft above ground in parts of Miami-Dade) | public |
| Keys clearance target (context, not a model input) | Monroe County Land Development Code, 24-hour clearance time; see `data/miami_dade_facts.md` | public |

## Run it (Python 3.12, a browser with internet access for the map libraries and tiles (MapLibre from unpkg), [uv](https://docs.astral.sh/uv/), Node 20+ for the tests)
```bash
uv sync
cp .env.example .env            # add ANTHROPIC_API_KEY and TAVILY_API_KEY (never commit .env)
uv run uvicorn evac.server:app --port 8000     # open http://localhost:8000
```
Without keys the page still works: the sim runs on the bundled data and the live panel shows the saved snapshot.
Rebuild the data layer: `python tools/fetch_osint.py roads|coast`, `python tools/fetch_dem.py`, `python tools/fetch_gis.py`, then `uv run --with pillow --with numpy python tools/build_grid.py` (writes `evac/grid.json`).

## Tests (results in `TEST_RESULTS.md`)
```bash
node tests/sim_test.mjs                       # mass balance at 0-12 ft, forced all-exits-closed, sabotage self-check, flood-while-paused, chokepoints at 6 ft
uv run python tests/live_fallback_test.py     # offline: schema validation, malformed snapshots never 500, atomic snapshot write
```

## Honest limitations
- Bathtub flooding with connectivity on a 0.5 km grid: no rainfall, drainage, pumps, waves, barrier-island dynamics or bathymetry. 3DEP smooths narrow ridges, so coastal elevations are low-biased.
- Bridges and causeways are at ground level + 0.8 m (no deck heights fetched); they close earlier than real bridges would.
- Capacity is proportional to OSM lane count (relative units); no vehicles-per-hour numbers are claimed. Missing lane tags are shown on the page and treated as 1 lane.
- Demand is spread evenly over road cells in Zone A plus a Keys terminal (slider); there is no population data yet.
- The evacuation-zone layer is the county's legacy A-E layer, not the current Storm Surge Planning Zones. Official evacuation-route geometry is available for Broward only and is not used yet.
- Informational demo, not an emergency notice. Follow Miami-Dade Emergency Management and the National Weather Service.

Built on the [Tavily hackathon starter](docs/STARTER_README.md) (MIT).
