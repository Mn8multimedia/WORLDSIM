# T17 apply Codex T6 findings 1-5
agent: claude-code   task: T17   status: done (browser UI still unverified)
Source: Codex report `agents/reports/codex/2026-12-12_1452_t6-review.md` (branch agent/codex/t6-review in the WORLDSIM clone; I read it from `C:\LABMIAMI\WORLDSIM`, did not merge it). I implemented the fixes in my own style; Codex's repros all reproduce as described.

## Changes
1. **Validate model JSON** (`evac/server.py`): pydantic schema (`Feed`, `FeedSnapshot`): strict finite float 0..30 ft, strict strings, confidence enum, list limits, http(s) source URLs. `parse_json_object(text, Feed)` returns the first object that matches the schema (a leading `{"meta":1}` no longer wins). Invalid output never reaches cache, disk or UI; the user gets the last good snapshot, labelled. The degraded response now has `water_above_normal_ft: null, degraded: true`; the UI disables "Apply live water level" unless the value is a finite number and not degraded (button starts disabled, Apply also clamps to the 0-12 slider). UI also tolerates non-array advisories/closures/sources and only links http(s) URLs.
2. **Snapshot safety**: `load_snapshot` validates and never raises (corrupt/odd file -> degraded 200, not 500); `save_snapshot` writes a temp file in `data/` and replaces atomically, cleaning up on failure; a failed write keeps the old snapshot and still serves live data.
3. **Sim test**: single eval so the page's real `level`/`B` are used; raw balance `injected - evacuated - stranded - sum(B)` for 0,2,4,6,8,10,12 ft (all < 0.0003); forced all-exits-closed case (0 evacuated, nobody reachable, 699.9997/700 displayed as stranded); sabotage self-check (deleting B on the last step gives residual 283.8, so the test would catch it).
4. **Chokepoints**: the test now really runs at 6 ft (233 road cells flooded, asserted) and the table shows the ranking score as a "jam cell-steps" column; heading renamed "Chokepoints by jam duration".
5. **Paused flood**: displayed stranded now counts occupants of any closed/unreachable road immediately (184.3 units after raising 0 -> 12 ft while paused; stranded 0 -> 275.7). Sidebar label is now "Current-run clearance (relative)"; the fixed-window Sweep remains the way to compare levels.

## Verified
- `node tests/sim_test.mjs` PASS. 6 ft chokepoints now: Rickenbacker/Key Biscayne 24,924 (first jam t=88), MacArthur Cswy 19,336, A1A 10,859, US-1 south 7,234, I-95 1,421 (matches Codex's numbers).
- `python -m uv run python tests/live_fallback_test.py` PASS: 9 invalid-model-output cases keep the snapshot byte-identical; 7 malformed-snapshot cases + missing file never raise; atomic-write failure leaves the old snapshot and no temp files.
- Real call after restart: `/api/live` returns valid live data (0.0 ft, no surge reported), `/` returns 200.
## Sweep rerun (2500 steps each, inflow 0.08): clearance index 0.594 / 0.594 / 0.594 / 0.430 / 0.198 / 0.114 / 0.000 at 0 / 2 / 4 / 6 / 8 / 10 / 12 ft; stranded 0 / 0 / 0 / 140 / 140 / 140 / 700; flooded road cells 0 / 0 / 0 / 233 / 644 / 1277 / 1377.
## Not verified
- No real browser yet: the disabled/enabled Apply button, the new table column and the snapshot banner are checked only by test stubs and string checks.
## Notes
- Codex's `Annotated`/`Literal` approach is similar to mine; I did not take its diff verbatim. Its remaining ideas (e.g. the sweep as the comparison tool) are reflected in the label change.
- Nothing pushed. Codex's own push of `agent/codex/t6-review` to WORLDSIM happened outside this session.
