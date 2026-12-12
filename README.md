# Enkai WorldSim

Enkai WorldSim is a Miami evacuation-overflow demo for the Claude Community × Tavily Build Day **Ready for Anything** track. Compare how simulated road closures change exit access, stranded demand, and congestion at the same water level and inflow.

**[Project homepage](https://mn8multimedia.github.io/WORLDSIM/)** · **[Open version 1](https://mn8multimedia.github.io/WORLDSIM/dist/share/)** · **[Watch the demo video](https://drive.google.com/file/d/1ZklcZNlDIbFlCm422Kz27O0xAKDJ-lxj/view?usp=drive_link)**

## Run the judge demo

~~~bash
git clone --branch agent/codex/worldsim-demo --single-branch https://github.com/Mn8multimedia/WORLDSIM.git
cd WORLDSIM
~~~

1. Open [the standalone demo file](dist/share/index.html) in a browser.
2. Select **Run WorldSim surge drill**. Compare exit access and stranded demand between the two columns.
3. Click a **CAM** pin on the OSINT map, then use **Test Turnpike closure** in the public traffic notice to run another what-if.

The file includes a dated OSINT brief and works without API keys. The interactive basemap uses [MapLibre](https://maplibre.org/) and [OpenFreeMap](https://openfreemap.org/) with OpenStreetMap data. Model roads and closures are drawn over the basemap. The basemap, FDOT camera snapshots, and evidence links use the public web.

## Refresh the evidence locally

The server's conditions endpoint uses Tavily Search on official sources and Tavily Extract for source-page context. Claude structures the brief and ties reported closures to retrieved sources. Use an operator-run what-if to test a closure in the simulator.

To run the server locally with the team's own API credentials, install dependencies with uv and run:

~~~bash
uv sync
uv run uvicorn evac.server:app --host 127.0.0.1 --port 8000
~~~

Open [the local app](http://127.0.0.1:8000) and use **Refresh**. A successful refresh writes the validated snapshot. Run `python tools/build_share.py` to regenerate the standalone HTML.

## Tests

~~~bash
node tests/sim_test.mjs
node tests/worldsim_demo_test.mjs
uv run python tests/live_fallback_test.py
~~~

The terrain is synthetic and the road network is approximate. This is an exploratory model, not for real evacuation decisions.

## Tavily Agent Starter

A minimal starter repo for building AI agents with live web access via [Tavily](https://tavily.com).

Every example runs the same agent two ways: without web access, then with Tavily search and extract tools wired in. The whole point is to give you a clean base you can clone, run in two minutes, and fork into whatever you're building.

## Setup (10 minutes)

You need two keys and [uv](https://docs.astral.sh/uv/).

1. **Claude API key:** create one in the [Anthropic Console](https://console.anthropic.com/) → `ANTHROPIC_API_KEY`. At a Build Day, claim your event credits first with the link your host shares, then create the key in that same Console organization.
2. **Tavily API key:** sign up free at [app.tavily.com](https://app.tavily.com/) → `TAVILY_API_KEY`. At a Build Day, redeem the event code your host gives you for extra credits.
3. **Claude Code + the Tavily plugin** (optional, recommended): inside a Claude Code session run `/plugin install tavily --marketplace tavily-ai/skills`.
4. **Clone and install:**

   ```bash
   git clone https://github.com/lakshyaag-tavily/tavily-hackathon-starter
   cd tavily-hackathon-starter
   uv sync
   cp .env.example .env    # paste both keys
   ```

5. **Smoke test:** you should see a cited answer.

   ```bash
   uv run quickstart/claude.py "What shipped in AI this week?"
   ```

No Claude credits yet? One working key per team is enough: pair with a teammate and tell your host.

`quickstart/claude.py`, the Deep Agents script and the notebook all run on Claude with just those two keys. Prefer [Nebius Token Factory](https://tokenfactory.nebius.com/)? Add `NEBIUS_API_KEY` and use `quickstart/agent.py` (Nebius only) or `--provider nebius`.

## Where to start

| Folder / File | What's inside | Best for |
|---|---|---|
| [`quickstart/`](quickstart/) | Plain Python tool-calling loops using `anthropic` (`claude.py`) or `openai` on Nebius (`agent.py`) + `tavily-python` | Dropping into FastAPI, Slack/Discord bots, or custom scripts without an agent framework |
| [`langchain-deepagents/`](langchain-deepagents/) | Interactive Jupyter notebook (`tavily_agent.ipynb`) and CLI script (`agent.py`) built on [LangChain Deep Agents](https://docs.langchain.com/oss/python/deepagents/overview) | Multi-step planning, sub-agents, and live walkthroughs |
| [`IDEAS.md`](IDEAS.md) | The Build Day challenge, three tracks with problem areas, and 6 API examples | Picking a track and scaffolding fast with your coding agent |

More to try once `.env` is ready:

```bash
# Claude + Tavily: the same question without web, then with Tavily
uv run quickstart/claude.py --compare

# LangChain Deep Agents on Claude (multi-step planning)
uv run langchain-deepagents/agent.py
uv run jupyter lab langchain-deepagents/tavily_agent.ipynb

# Nebius Token Factory + Tavily (needs NEBIUS_API_KEY)
uv run quickstart/agent.py --compare
```

## Using Tavily in your coding agent

This repo ships with [`.agents/skills/`](.agents/skills/), [`.mcp.json`](.mcp.json), [`AGENTS.md`](AGENTS.md), and [`CLAUDE.md`](CLAUDE.md), so coding agents already have Tavily SDK docs and MCP config when you open the project.

If you want Tavily set up globally across your coding agents (Claude Code, Cursor, Codex):

```bash
npx @tavily/cli init

# On a remote/SSH VM without a local browser (use SSH port forwarding or set TAVILY_API_KEY):
npx @tavily/cli init --no-browser
```

**Using Claude Code?** You can also install the official plugin directly inside a session to get the skills, hosted MCP server, and session hook together:

```text
/plugin install tavily --marketplace tavily-ai/skills
```

Or from the Anthropic marketplace: `claude plugin install tavily@claude-plugins-official`.

**Want just the skills (or ready-made workflows)?** Browse [skills.tavily.com](https://skills.tavily.com) or install from the CLI:

```bash
npx skills add tavily-ai/skills -y
npx skills add tavily-ai/official-workflows --skill tavily-competitor-analysis -y
```

## License

[MIT](LICENSE)
