# data/osint sources
All fetched 2026-12-12 from public endpoints, no accounts or API keys. Scripts: `tools/fetch_osint.py`, `tools/fetch_dem.py`, `tools/fetch_gis.py`.
Study area = the sim grid: lon -81.2..-79.9, lat 24.9..26.4 (Miami-Dade, Broward south, Monroe/Keys, Collier east edge).
NOTHING here drives the model yet. The "synthetic terrain, exploratory" caveat stays until it does.

| File | What | Source (URL) | Date | Licence / terms | Size |
|---|---|---|---|---|---|
| `osm_roads.geojson` | 26,550 OSM ways: motorway, trunk, primary (+ motorway/trunk links), with name, ref, lanes, maxspeed, oneway, bridge, tunnel. 26,112 have a `lanes` tag. | OpenStreetMap via Overpass API https://overpass-api.de/api/interpreter (query filter in `tools/fetch_osint.py`) | OSM base 2026-12-12T20:22Z | ODbL 1.0, attribution "(c) OpenStreetMap contributors" required; derived databases must stay ODbL | 7.9 MB |
| `usgs3dep_dem_260x300.json` | Elevation (m, NAVD88) resampled bilinear to our 260x300 grid, north row first, null = no data. Median land cell 2.1 m; ocean cells read 0 (no bathymetry). Coarse: ~0.5 km cells smooth out the real ridge. | USGS 3DEP ImageServer https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer | 2026-12-12 | US Government work, public domain; credit USGS 3DEP | 0.36 MB |
| `mdc_hurricane_evac_zones.geojson` | Miami-Dade "Hurricane Evacuation Zone" polygons, 2,147 features, ZONEID A-E (CATEGORY 1-5; CATEGORY 0 = not an evacuation zone), geometry simplified (~40 m). LEGACY layer: the county now publishes "Storm Surge Planning Zones" (https://www.miamidade.gov/global/emergency/hurricane/storm-surge-zones.page), not fetched yet. | Miami-Dade County Open Data Hub, dataset cb44c8fd35474a9d8b8ec35eda9ee40f_0 https://gis-mdc.opendata.arcgis.com/datasets/cb44c8fd35474a9d8b8ec35eda9ee40f_0 -> service https://services.arcgis.com/8Pc9XBTAsYuxx9Ny/arcgis/rest/services/HurricaneEvacZone_gdb/FeatureServer/0 | service modified per hub metadata; fetched 2026-12-12 | County states data is "as is", approximate, not for site-specific decisions; no open licence text seen, cite the county | 1.4 MB |
| `broward_evac_routes.geojson` | 32 hurricane evacuation route segments, Broward extent only (A1A, US-1, I-95, Turnpike, I-75, US-27, SR-814/84/842/816/838/870 ...). Found via Tavily search. Publisher/owner of the ArcGIS org not verified. | https://services.arcgis.com/JMAJrTsHNLrSsWf5/ArcGIS/rest/services/Evacuation_Zone_Routes/FeatureServer/2 (description: source EOC.EvacuationRoutes, clipped to Broward) | 2026-12-12 | not stated in service metadata | 0.04 MB |
| `osm_coastline.geojson` | 3,385 OSM natural=coastline ways (206k points): Atlantic coast, Biscayne Bay islands, Keys, Florida Bay | Overpass (as above) | OSM base 2026-12-12T20:30:35Z | ODbL, attribution required | 4.7 MB |

## Not fetched / gaps (do not invent)
- Census population: `api.census.gov` (2020 PL P1_001N for counties 011, 025, 087) returned a non-JSON reply on the first try; not retried.
- Miami-Dade and Monroe official evacuation ROUTE geometry: not found (only Broward). FDEP "Transportation and Evacuation Routes" layer exists (https://geodata.dep.state.fl.us/datasets/FDEP::transportation-and-evacuation-routes?layer=52) but its service URL was not resolved.
- Current Miami-Dade Storm Surge Planning Zones layer (Open Data Hub / "Know Your Zone" app https://experience.arcgis.com/experience/2ec553211f1e499f859618eee356f879 ).
- Lane capacities (vehicles/hour) and zone populations: OSM gives lane COUNTS, not capacity per lane. Do not convert to veh/h without a cited per-lane figure.
- Evacuation-zone polygons here are not the same as OSM roads; roads are NOT yet classified by zone or by official route status.
