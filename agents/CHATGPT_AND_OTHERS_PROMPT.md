# Context pack for agents without repo access (ChatGPT, or any chat-only model)
Paste `agents/PROJECT_BRIEF.md` + `agents/PROTOCOL.md` + the task row from `agents/TASKS.md`, then say:
"You are `<agent-name>` on this team. Do only the task below. Return a markdown report in the template from PROTOCOL.md.
Do not invent data: cite sources for every number. Never ask for or include API keys. Task: <paste task>"
The human saves the reply into `agents/reports/<agent-name>/`.

# Codex (CLI / IDE)
Open the repo root. Codex reads `AGENTS.md` automatically, which points to `agents/`. Suggested first message:
"Read agents/README.md and follow it. You are `codex`. Take task T6 from agents/TASKS.md: review evac/ and write findings to agents/reports/codex/. Do not edit evac/ files."

# Antigravity (Gemini)
Open the repo root. It reads `GEMINI.md`. Suggested first message:
"Follow GEMINI.md. You are `gemini-antigravity`. Take task T7 from agents/TASKS.md and write your report to agents/reports/gemini-antigravity/."
