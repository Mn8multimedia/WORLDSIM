# T12 inventory of our own repos (read-only, nothing copied)
agent: claude-code   task: T12   status: done
Method: filesystem search of C:\ and D:\ (gh CLI is not installed, so no GitHub listing; no network used).

## Where things are
- `C:\ENKAI` is the main working tree. `D:\enkai-node` is a mirror/backup of the same tree (same relative paths). Also `D:\D_PROJECTS\LittleBear`, `D:\D_PROJECTS\ENKAILABS`, `D:\ENKAI_INTERACTIVE`, various `C:\ENKAI_*` backup/recovery dirs (not opened). No .git remotes found under the user profile except a codex plugin dir.
- package.json: `"private": true`, `"license": "ISC"` (C:\ENKAI). No LICENSE file seen. Treat as internal/our own code; confirm before publishing anything derived.

## Candidates, ranked for this project
1. **Miami canonical coastal package** (`C:\ENKAI\artifacts\miami\exports\`, manifest `C:\ENKAI\manifests\canonical\coastal-miami.json`, docs `docs\simulation\MIAMI_CANONICAL_PACKAGE.md`):
   `coastal_scenario.json` (18 KB), `terrain.json` (9.8 KB), `inundation-cat4.bin` (393 KB), `inundation_frames.json` (24 frames, water 0.30 -> 0.77 m, `frame_NNNN.bin` refs not present), `routes.geojson` (7 LineStrings), `choke_points.json` (6), `high_ground.json` (4 zones), `extraction.json` (5), `sector_exposure.json` (8 sectors with population, min/max elevation).
   Scenario `miami_cat4_v1`, seed 42, grid 1024x1024, 1000 steps, run `omega_coastal_miami_20260308_091612_31ui2d`, produced by node OMEGA, determinism hash recorded.
   **Bounds only N25.82 S25.70 E-80.10 W-80.30** (central Miami / Beach / Biscayne, ~20 x 13 km), NOT all of South Florida.
2. **ReactionDiffusionEngine** (`D:\D_PROJECTS\LittleBear\packages\modsim-physics\src\physics\modules\ReactionDiffusionEngine.ts` + `core\enkai_compute.wgsl`, `EnkaiSimulationKernel.ts`): Gray-Scott parameter facade (presets F/k/Du/Dv, e.g. default F 0.037 k 0.060 Du 0.16 Dv 0.08) feeding a WGSL compute kernel. Only parameters, shader is separate.
3. **Morphogen** (`D:\enkai-node\src\pages\morphogen\MorphogenPage.tsx` 267 KB, `MorphogenController.tsx`; docs `docs\architecture\MORPHOGEN_FIELD_DOCTRINE.md`, `docs\unreal\MORPHOGEN_IN_UNREAL.md`; many reports in `C:\ENKAI\ops\ai\reports\`). Not opened beyond file names.
4. **Worldsim** (docs only found locally): `C:\ENKAI\ops\ai\reports\2026-06-06-worldsim-*.md` (build truth, demo pack, globe experience, OSINT), `.claude\commands\worldsim-ops.md`, `docs\worldsim-maritime-dossier-notes.md`, `public\data\osint-miami-drone-vessel-demo.json`. I did NOT find the worldsim page source or a `/wargames/worldsim/miami` route locally (`src\wargames` holds only `vfx`). The live site is the likely source of truth.
5. Other: `scripts\generate-miami-realistic.js`, `generate-miami-assets.js`, `extract-miami-from-braw.js` (Miami asset generation, not opened).

## Honest assessment of the Miami package (important)
- Coordinates and names look PROCEDURALLY GENERATED, not surveyed: choke point "Miami Beach Tunnel" is at 25.734, -80.157 (no such tunnel); "Brickell Narrow Road" at lon -80.221 is inland of Brickell; sample route names ("Rickenbacker...") are plausible but unverified. Population per sector and elevations (e.g. Downtown max 17 m) are not credible as real GIS values.
- So it is a good SCHEMA and demo scenario (routes, choke points, high ground, sectors, inundation frames), not verified real coastline/DEM. Importing it would NOT remove the "synthetic" caveat. I have not opened `terrain.json` / `inundation-cat4.bin` to judge them.

## Options for duet (my recommendation: B, then A as fallback)
A. Use the Miami package as the scenario layer on top of our map (overlay choke points/high ground/extraction), keeping the synthetic caveat.
B. Get REAL elevation/coastline from public sources and cite them (USGS 3DEP / NOAA SLR viewer DEM tiles, Census TIGER roads, OSM roads via Overpass), fetched with the human's OK. Heavier but removes the biggest accuracy risk.
C. Embed the live worldsim iframe/link (needs the human; Cloudflare blocks bots, and no local source found).

## Not done / needs
- No files copied. Human: confirm whether any of `C:\ENKAI` / `D:\enkai-node` may be copied into this repo (it is private; this repo may become public).
