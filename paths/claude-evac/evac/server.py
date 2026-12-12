"""Evacuation-overflow server: serves the sim and a live Tavily+Claude conditions feed.

Run:  python -m uv run uvicorn evac.server:app --port 8000   (from repo root)
"""
import json
import os
import re
import time
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Annotated, Literal

import anthropic
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import AnyHttpUrl, BaseModel, Field, StrictStr
from tavily import TavilyClient

ROOT = Path(__file__).resolve().parent
SNAPSHOT = ROOT.parent / "data" / "live_snapshot.json"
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


# ---- schema: nothing reaches the cache, the snapshot or the UI unless it validates ----
class FeedClosure(BaseModel):
    road: StrictStr
    note: StrictStr


class Feed(BaseModel):
    # strict float (no strings), finite, and a physically plausible range for this model
    water_above_normal_ft: Annotated[float, Field(strict=True, allow_inf_nan=False, ge=0, le=30)]
    headline: StrictStr
    advisories: list[StrictStr] = Field(max_length=10)
    closures: list[FeedClosure] = Field(max_length=12)
    confidence: Literal["low", "medium", "high"]


class FeedSource(BaseModel):
    title: StrictStr
    url: AnyHttpUrl


class FeedSnapshot(Feed):
    sources: list[FeedSource] = Field(default_factory=list)
    fetched: StrictStr


def parse_json_object(text: str, schema: type[BaseModel] | None = None) -> dict:
    """First JSON object in text (tolerates prose/code fences) that also satisfies `schema`, if given."""
    dec = json.JSONDecoder()
    for m in re.finditer(r"\{", text):
        try:
            obj, _ = dec.raw_decode(text[m.start():])
        except ValueError:
            continue
        if not isinstance(obj, dict):
            continue
        if schema is None:
            return obj
        try:
            return schema.model_validate(obj).model_dump()
        except ValueError:  # pydantic ValidationError is a ValueError
            continue
    raise ValueError("no matching JSON object in model output")


def load_snapshot(error: str) -> dict | None:
    """Last good snapshot, or None if missing/corrupt/invalid. Never raises."""
    try:
        data = FeedSnapshot.model_validate_json(SNAPSHOT.read_bytes()).model_dump(mode="json")
    except Exception:
        return None
    return {**data, "snapshot": True, "error": error}


def save_snapshot(data: dict) -> None:
    """Atomic: write a temp file in the same folder, then replace. A crash keeps the old snapshot."""
    SNAPSHOT.parent.mkdir(exist_ok=True)
    pending = None
    try:
        with NamedTemporaryFile("w", encoding="utf8", dir=SNAPSHOT.parent, delete=False, suffix=".tmp") as fh:
            pending = Path(fh.name)
            json.dump(data, fh, allow_nan=False)
        pending.replace(SNAPSHOT)
        pending = None
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)


def degraded(error: str) -> dict:
    # water_above_normal_ft is None (not 0): the UI must not offer to apply a placeholder level
    return {"error": error, "degraded": True, "water_above_normal_ft": None, "headline": "Live feed unavailable",
            "advisories": [], "closures": [], "sources": [], "confidence": "low"}


@app.get("/")
def index():
    return FileResponse(ROOT / "index.html")


@app.get("/grid.json")
def grid():
    return FileResponse(ROOT / "grid.json", media_type="application/json")


@app.get("/roads.geojson")
def roads():
    return FileResponse(ROOT / "roads.geojson", media_type="application/json")


@app.get("/zones.geojson")
def zones():
    return FileResponse(ROOT / "zones.geojson", media_type="application/json")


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
        data = FeedSnapshot.model_validate({
            **parse_json_object(text, Feed),
            "sources": sources[:8],
            "fetched": time.strftime("%Y-%m-%d %H:%M:%S"),
        }).model_dump(mode="json")
        _cache.update(t=time.time(), data=data)
        try:
            save_snapshot(data)
        except OSError:
            pass
        return data
    except Exception as e:  # keep the demo alive; invalid output never replaces the last good snapshot
        return load_snapshot(str(e)) or degraded(str(e))
