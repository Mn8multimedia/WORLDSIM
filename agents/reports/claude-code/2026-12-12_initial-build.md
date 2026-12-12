# Initial build: evacuation overflow MVP
agent: claude-code   task: T1   status: done

## What I did
- Installed Tavily CLI (`@tavily/cli`), logged in via OAuth; installed Tavily skills for Claude Code; installed uv; cloned the starter and synced deps (added fastapi, uvicorn).
- Wrote `.env` keys (names only here: ANTHROPIC_API_KEY, TAVILY_API_KEY). Verified starter smoke test works.
- Built `evac/server.py` (FastAPI, `/api/live` = Tavily search x3 -> Claude -> JSON) and `evac/index.html` (grid 260x300 over lon -81.2..-79.9, lat 24.9..26.4; ~1,543 road cells; synthetic elevation; reaction-diffusion + conservative flow).
- Fixed: Claude response had a thinking block (now join only `text` blocks). Fixed: Gray-Scott decay was destroying evacuees (0 evacuated) -> conserved transport with capacity-limited flow; fixed mass creation from clamping (0.8*b flow cap); retuned inflow.

## What I verified
- `GET /` 200; `/api/live` returns a real JSON with sources (no surge/evac orders at time of test; G20 closures Dec 14).
- Headless Node run of the sim at 0/2/4/6/8/12 ft: efficiency 59/59/59/54/25/0 %, capacity 100/100/96/72/28/8 %, stranded 260 at 12 ft; efficiency never > 100%.
- NOT verified: visual rendering in a browser (extension not connected); `Sweep` button UI; live-panel UI rendering.

## Findings / risks
- Terrain and road geometry are synthetic/approximate. Efficiency is relative to an arbitrary inflow, not real vehicles.
- Cloudflare blocks fetching enkaisystems.com worldsim pages from tools.

## Next step I recommend
T2 (human visual check), T3 (get real data), then T4/T5/T8.

## Needs from others
human: visual check + worldsim data. duet: prioritization.
