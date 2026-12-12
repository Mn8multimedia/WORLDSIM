# TASKS

Format: `ID | owner | status | task | acceptance`

| ID | Owner | Status | Task | Acceptance |
|---|---|---|---|---|
| T1 | claude-code | done | Build sim + live feed MVP in `evac/` | Server runs, `/api/live` returns JSON, headless sweep monotone |
| T2 | human | todo | Open http://localhost:8000, confirm map renders; screenshot to `reports/human/` | Screenshot exists; note any visual bugs |
| T3 | human | todo | Provide Enkai worldsim/miami source or elevation/coastline export (Cloudflare blocks bots) | Files placed in `data/` or link shared |
| T4 | claude-code | todo (depends on T12) | Swap synthetic terrain for real data from T3/T12 (or embed worldsim) | Elevation/coastline from real source; caveat text updated |
| T5 | claude-code | merged into T15 | Add "first chokepoints" ranked table + route labels on map | Table lists top 5 jam cells/roads per scenario |
| T6 | codex | done (report on branch agent/codex/t6-review in the WORLDSIM clone; not yet merged here) | Independent code review of `evac/` (correctness, mass conservation, edge cases); write findings only, no edits to shared files | Report in `reports/codex/` |
| T7 | gemini-antigravity | todo | Research official Miami-Dade evacuation zones/routes/lane capacities; cite sources | Report with URLs and numbers; no invented values |
| T8 | claude-code | todo | Use Tavily research/extract to ground road capacities and zone populations (cited) | Constants in code cite a source in comments |
| T9 | chatgpt | todo | Draft 2-minute pitch + demo script + judge Q&A (uses PROJECT_BRIEF caveats) | `reports/chatgpt/pitch.md` (human pastes it in) |
| T10 | claude-duet | todo | Review reports, re-prioritize this table, assign next phase | Updated TASKS.md + decision records |
| T11 | claude-code | done | Stabilize: local branch `agent/claude-code/mvp` (no push), `tests/sim_test.mjs`, fix closed-origin bug, rerun 0-12 ft sweep | Test passes, sweep table in report |
| T12 | claude-code | done (see reports/claude-code/2026-12-12_T12-repo-inventory.md) | Read-only inventory of our Enkai worldsim / Miami sim / Morphogen sources (local drives, clones, gh if signed in) | Report with paths, contents (coastline, DEM, RD kernel, water render), formats, licence notes; no copying |
| T13 | claude-code | done | Live-feed fallback: save last good `/api/live` to `data/live_snapshot.json`, serve labelled "snapshot" on failure; robust JSON parse | Works with network off |
| T14 | claude-code | done | Demo preset: scenario button using a historical surge level cited via Tavily search/extract, source URL shown | No uncited numbers |
| T15 | claude-code | done | Chokepoints (was T5): top 5 jam cells/roads table per run | Table per run |
| T16 | claude-code | partial (facts file done; lane capacities and zone populations not found) | Tavily depth (part of T8): extract/research Miami-Dade zone/route facts with citations | Citations in code comments + report |
| T17 | claude-code | done | Apply T6 findings 1-5: validate model JSON, safe snapshot (never 500, atomic write), stronger sim tests (mass balance, 10 ft, all exits closed), fix chokepoint test scope + show score, count newly flooded occupants as stranded | All tests pass, new tests cover 1-5, sweep rerun |
| T18 | codex | todo | Page 2: "Miami Ready Brief" in `apps/ready-brief/` (see agents/CODEX_PROMPT_T18.md) | Runs on port 8010, offline tests pass, every fact cited, report + test results |
| T19 | claude-code | in-progress | Page 1 shareable: package the evacuation simulator + collect all test results into `agents/test-results/` and a results page | Shareable page, results file with commands + outputs |
| T20 | human | todo | Decide where to upload/share: push to WORLDSIM? publish pages? (claude-code will not push or publish without your yes) | Decision recorded |
| T21 | codex | done | Enkai WorldSim contest integration on a separate branch | Closure stress test, FDOT traffic cameras, cited OSINT, public HTML verified locally |

