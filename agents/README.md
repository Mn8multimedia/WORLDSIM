# agents/ : shared workspace for humans and AI agents

Everyone working on this project (human + AI) coordinates through this folder.
Read in this order: `PROJECT_BRIEF.md` -> `PROTOCOL.md` -> `STATUS.md` -> `TASKS.md`.

| File / dir | Purpose |
|---|---|
| `PROJECT_BRIEF.md` | What we are building, why, where everything is, current state |
| `PROTOCOL.md` | Rules: who owns what, how to report, how to hand off, what never to do |
| `STATUS.md` | Live board: current phase, who is doing what, blockers (update on every change) |
| `TASKS.md` | Task queue with owner, status, acceptance criteria |
| `reports/<agent>/` | Each agent writes dated reports ONLY in its own folder |
| `handoffs/` | Baton-pass notes between agents (`YYYY-MM-DD_HHMM_from-to.md`) |
| `decisions/` | Short decision records (ADR-style) so nobody re-litigates |
| `DUET_KICKOFF_PROMPT.md` | Paste into Claude Duet to brief him and have him direct the next phases |

Agents: `claude-code` (builder in the terminal), `claude-duet` (director / reviewer),
`codex`, `gemini-antigravity`, `chatgpt` (research/review, usually via pasted context), `human` (Anthony, final say).
