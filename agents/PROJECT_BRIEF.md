# Project brief

## Event
Tavily x Claude "Build Day" hackathon. Starter: https://github.com/lakshyaag-tavily/tavily-hackathon-starter (MIT).
Challenge: combine Claude's latest model and reasoning with Tavily's real-time web search/extract/research to turn a
local problem into a working solution. Best projects stack 2-3 Tavily skills.

## Our track
**Track 3, "Ready for Anything"**: up-to-date, city-wide information on weather, disasters and similar
(storms, heat, outages, road closures, where to get help). City: Miami / South Florida.

## Our project: South Florida Evacuation Overflow
Evaluate where evacuation routes overflow as rising water levels force a South Florida evacuation.
- Reaction-diffusion model on the evacuation road network. A = road capacity, B = evacuee density.
  A diffuses, recovers, and is consumed by congestion (A*B^2); evacuees flow (conserved) toward the nearest
  reachable exit, throttled by A. Flooding removes/reduces road capacity as the water level slider rises.
- Live conditions: Tavily searches (alerts, surge/tides, closures) -> Claude turns results into JSON
  (water level above normal, advisories, closures, sources) -> optionally applied to the sim.
- Prior work by the team (not in this repo; Cloudflare blocks automated reads): fluid/coastline simulators
  https://enkaisystems.com/wargames/worldsim and https://enkaisystems.com/wargames/worldsim/miami (Enkai Systems).
  Goal: replace our synthetic terrain with their real coastline/flood/elevation data, or embed/link them.
  AB reaction-diffusion work references "Morphogen".

## Where everything is (repo root = C:\LABMIAMI\tavily-hackathon-starter)
| Path | What |
|---|---|
| `evac/server.py` | FastAPI app. `GET /` serves the UI, `GET /api/live[?refresh=true]` Tavily + Claude feed (5 min cache) |
| `evac/index.html` | Entire front end + simulation (single file, canvas, no build step) |
| `quickstart/claude.py` | Starter Claude + Tavily tool loop (reference) |
| `langchain-deepagents/` | Starter Deep Agents example (reference) |
| `IDEAS.md` | Official tracks and example ideas (examples are NOT our project) |
| `.agents/skills/` | Tavily skills (search, research, list, entity, monitor, sdk) |
| `.env` | Secrets: ANTHROPIC_API_KEY, TAVILY_API_KEY. Gitignored. NEVER print, log, commit or paste. |
| `agents/` | This coordination workspace |

## Run it
```
cd C:\LABMIAMI\tavily-hackathon-starter
python -m uv run uvicorn evac.server:app --port 8000      # then open http://localhost:8000
```
`uv` is installed via `pip --user`, so use `python -m uv ...` if `uv` is not on PATH.
Tavily CLI `tvly` is installed and logged in (OAuth). Tavily skills are installed for Claude Code.

## Current state (update STATUS.md, not this section)
- Working: sim, flood/capacity model, sweep, metrics, live Tavily+Claude panel (verified by curl; sim verified headless in Node).
- Not yet verified: visual render in a real browser (Chrome extension was not connected).
- Terrain/elevation is SYNTHETIC; road geometry is approximate. Do not claim real-world accuracy.
  Outputs are exploratory, not for real evacuation decisions. Say this in any demo/pitch.

## Known gaps / ideas
1. Real elevation (DEM) and coastline from the Enkai worldsim data.
2. Use Tavily `research`/`extract` for official evac zone + route data (Miami-Dade) instead of hand-drawn roads.
3. Calibrate with real numbers (lane capacities, evac zone populations) pulled and cited via Tavily.
4. Pitch: 2 minute script, demo flow (live feed -> apply level -> sweep -> show overflow chokepoints).
5. Show chokepoints ranked (which road cells jam first) as a table.

## Conventions
Python via uv. Keep code short and hackable. Single-file front end unless there is a strong reason.
Default model: `claude-sonnet-5-5` (also `claude-opus-5-5`). Windows 11, PowerShell/Git Bash.
