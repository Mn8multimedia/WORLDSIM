"""Run: python -m uv run python tests/live_fallback_test.py   (no network needed)"""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evac import server

# 1. robust parse
assert server.parse_json_object('Sure!\n```json\n{"a": {"b": 1}, "c": [1,2]}\n```\nthanks')["a"]["b"] == 1
assert server.parse_json_object('x {not json} {"ok": true}')["ok"] is True
try: server.parse_json_object("nothing here"); raise SystemExit("FAIL parse")
except ValueError: pass

# 2. failure with no snapshot -> degraded response; with snapshot -> labelled snapshot
tmp = Path(tempfile.mkdtemp()) / "snap.json"
server.SNAPSHOT = tmp
class Boom:
    def __init__(self, *a, **k): raise RuntimeError("network down")
server.TavilyClient = Boom
server._cache.update(t=0, data=None)
r = server.live(refresh=True)
assert r["headline"] == "Live feed unavailable" and "snapshot" not in r, r
tmp.write_text(json.dumps({"headline": "last good", "water_above_normal_ft": 1.5, "fetched": "2026-12-12 10:00:00"}))
r = server.live(refresh=True)
assert r["snapshot"] is True and r["headline"] == "last good" and r["water_above_normal_ft"] == 1.5, r
print("PASS")
