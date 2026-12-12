# STATUS (update on every change)

**Phase:** 2 - stabilize + adapt from our repos (see decisions/001)
**Last updated:** 2026-12-12 by codex (contest integration)
**Shared-file editor (evac/index.html, evac/server.py):** claude-code, until it hands off

| Agent | Doing now | Files held | Last report |
|---|---|---|---|
| claude-code | T11-T16 done/partial, stopped and waiting for duet's choice from T12 | evac/index.html, evac/server.py, tests/ | reports/claude-code/2026-12-12_initial-build.md |
| claude-duet | to be briefed (see DUET_KICKOFF_PROMPT.md) | - | - |
| codex | T21 Enkai WorldSim contest integration and submission handoff | agent/codex/worldsim-demo | reports/codex/2026-12-12_1536_worldsim-demo.md |
| gemini-antigravity | not started | - | - |
| chatgpt | not started | - | - |
| human | getting agents set up, hackathon late arrival | - | - |

**Server:** `python -m uv run uvicorn evac.server:app --port 8000` (started by claude-code; may need restart)
**Blockers:** (1) duet/human must choose what to adapt from T12 (options A/B/C in the T12 report). (2) human: allow copying from C:\ENKAI? (3) human: open http://localhost:8000 and confirm the UI renders (never seen in a browser).
**Old blockers:** Enkai worldsim pages return Cloudflare 403 to automated fetches -> need source/DEM export from human. Browser render unverified.
