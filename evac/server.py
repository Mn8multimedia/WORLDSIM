"""Evacuation-overflow server: serves the sim and a live Tavily+Claude conditions feed.

Run:  python -m uv run uvicorn evac.server:app --port 8000   (from repo root)
"""
import json
import os
import re
import time
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse
from tavily import TavilyClient

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT.parent / ".env")

app = FastAPI(title="South Florida evacuation overflow")
_cache: dict = {"t": 0, "data": None}

QUERIES = [
    "Miami-Dade evacuation order zones today",
    "South Florida storm surge tide forecast flooding Miami today",
    "Miami-Dade road closures flooding highways evacuation routes",
]

PROMPT = """You are given web search results about current South Florida flood / evacuation conditions.
Return ONLY a JSON object with these keys:
- "water_above_normal_ft": number, best estimate of current or forecast water level above normal high tide
  (storm surge or king-tide flooding) for Miami-Dade, 0 if nothing is reported
- "headline": one sentence summary of current conditions
- "advisories": list of up to 5 short strings (watches/warnings/evacuation orders in effect)
- "closures": list of up to 6 objects {"road": str, "note": str} of closed or flooded roads/bridges
- "confidence": "low" | "medium" | "high"
Only use facts present in the results. If nothing relevant is found, say so in headline and use 0."""


@app.get("/")
def index():
    return FileResponse(ROOT / "index.html")


@app.get("/api/live")
def live(refresh: bool = False):
    if _cache["data"] and not refresh and time.time() - _cache["t"] < 300:
        return _cache["data"]
    try:
        tv = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
        results, sources = [], []
        for q in QUERIES:
            r = tv.search(q, time_range="week", max_results=5, search_depth="basic")
            for x in r.get("results", []):
                results.append(f"[{x['title']}] ({x['url']})\n{x['content'][:700]}")
                sources.append({"title": x["title"], "url": x["url"]})
        client = anthropic.Anthropic()
        msg = client.messages.create(
            model="claude-sonnet-5-5",
            max_tokens=1200,
            messages=[{"role": "user", "content": PROMPT + "\n\nRESULTS:\n" + "\n\n".join(results)}],
        )
        text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        data = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
        data["sources"] = sources[:8]
        data["fetched"] = time.strftime("%Y-%m-%d %H:%M:%S")
        _cache.update(t=time.time(), data=data)
        return data
    except Exception as e:  # keep the demo alive without live data
        return {"error": str(e), "water_above_normal_ft": 0, "headline": "Live feed unavailable",
                "advisories": [], "closures": [], "sources": [], "confidence": "low"}
