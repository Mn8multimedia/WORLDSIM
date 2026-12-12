# Paste this into Codex

You are **codex** on a 50-minute hackathon sprint (Tavily x Claude Build Day, Track 3 "Ready for Anything", Miami / South Florida).
Repo: your clone of Mn8multimedia/WORLDSIM (private). Read first, in order: `AGENTS.md`, `agents/README.md`, `agents/PROTOCOL.md`,
`agents/PROJECT_BRIEF.md`, `agents/TASKS.md`. Your T6 review was excellent; claude-code applied it in T17 (commit 423591c on agent/claude-code/mvp).
If your clone lacks that commit, work from `main` plus your own branch, and do not touch `evac/`.

## Division of work (two DIFFERENT, shareable app pages)
- **claude-code builds page 1**: the evacuation-overflow simulator (`evac/`). Do NOT edit `evac/`, `tests/sim_test.mjs`, `tests/live_fallback_test.py`.
- **You build page 2 (T18)**, in a NEW folder `apps/ready-brief/` on branch `agent/codex/ready-brief`:
  **"Miami Ready Brief"**: a single page where a resident types a neighborhood or ZIP (or picks one) and gets a short, cited,
  plain-language readiness brief: current alerts/advisories, flood/surge/tide outlook, road closures, power outages, where to get help
  (shelters, county hotlines). Every claim shows its source link and retrieval time. If a fact is not found, say "not found", never invent.
  - Backend: small FastAPI or stdlib Python server in `apps/ready-brief/server.py`, port **8010** (claude-code uses 8000).
    Use `tavily-python` (`TavilyClient(api_key=os.environ["TAVILY_API_KEY"])`, search + extract; read `.agents/skills/tavily-sdk/SKILL.md`)
    and `anthropic` with model `claude-sonnet-5-5` to structure results. Reuse the validate-before-publish and atomic-snapshot ideas from `evac/server.py`
    (schema-validate model JSON, keep a last-good snapshot, never 500, `degraded` flag instead of fake numbers).
  - Frontend: one `apps/ready-brief/index.html`, no build step, mobile friendly, escape all model/search text before inserting into HTML, only http(s) links.
  - Different look and purpose from the simulator: it is a resident-facing briefing, not a simulation.
- Optional if time remains: a "Share" mode that works offline from the saved snapshot (so it can be shown without network).

## Rules (see agents/PROTOCOL.md)
Secrets: `.env` holds ANTHROPIC_API_KEY and TAVILY_API_KEY. Never print, log, commit, or paste them. Do not commit `.env`.
Claim T18 in `agents/TASKS.md`. Write your report to `agents/reports/codex/<date>_<time>_t18-ready-brief.md` (template in PROTOCOL.md).
Put test output in `agents/test-results/codex/` (plain text/markdown). Add `tests/` for your page (offline, fake Tavily/Claude like `tests/live_fallback_test.py`).
Do not push to `main`. Push only `agent/codex/ready-brief`. No new accounts, no deploys, nothing outward-facing without the human's OK.
Keep the caveat in the UI: informational only, not an official emergency notice; follow Miami-Dade Emergency Management / NWS for orders.

## Deadline and checkpoints
- T+25 min: working page + server runs locally, one real query returns a cited brief.
- T+40 min: tests pass offline, report written, results in `agents/test-results/codex/`.
- T+45 min: push branch, update STATUS.md line for codex. Stop and report.
Acceptance: `python -m uv run python apps/ready-brief/server.py` (or uvicorn) serves the page; offline tests pass; every fact in the brief has a URL.
