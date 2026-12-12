"""Run: python -m uv run python tests/live_fallback_test.py   (no network, no keys needed)"""
import json, os, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("TAVILY_API_KEY", "test"); os.environ.setdefault("ANTHROPIC_API_KEY", "test")
from evac import server

GOOD = {"water_above_normal_ft": 1.5, "headline": "last good", "advisories": ["a"], "closures": [{"road": "R", "note": "n"}],
        "confidence": "medium", "sources": [{"title": "t", "url": "https://example.com/x"}], "fetched": "2026-12-12 10:00:00"}
tmpdir = Path(tempfile.mkdtemp()); snap = tmpdir / "snap.json"; server.SNAPSHOT = snap

class FakeTavily:
    def __init__(self, *a, **k): pass
    def search(self, q, **k):
        return {"results": [
            {"title": "Official", "url": f"https://{k['include_domains'][0]}/a", "content": "x"},
            {"title": "Unapproved", "url": "https://example.com/a", "content": "x"},
        ]}
    def extract(self, urls, **k):
        return {"results": [{"url": urls[0], "raw_content": "Extracted official text"}]}
def fake_claude(text):
    class Blk:  # includes a thinking block with no .text, like the real API
        pass
    class Think: type = "thinking"
    class Text:
        type = "text"
        def __init__(s, t): s.text = t
    class Msg: content = [Think(), Text(text)]
    class Messages:
        def create(self, **k): return Msg()
    class Client:
        def __init__(s, *a, **k): s.messages = Messages()
    return Client
def run(text=None, tavily=FakeTavily):
    server.TavilyClient = tavily
    if text is not None: server.anthropic.Anthropic = fake_claude(text)
    server._cache.update(t=0, data=None)
    return server.live(refresh=True)
class Boom:
    def __init__(self, *a, **k): raise RuntimeError("internal provider detail")

VALID = json.dumps({"water_above_normal_ft": 2, "headline": "h", "advisories": ["x"], "closures": [{"road": "r", "note": "n", "source_id": 1}], "confidence": "high"})

# 1 parsing: first object that matches the schema, not just the first object
assert server.parse_json_object('x {"meta":1}\n' + VALID, server.Feed)["water_above_normal_ft"] == 2
assert server.parse_json_object('```json\n{"a": {"b": 1}}\n```')["a"]["b"] == 1
for bad in ['{"closures":[{"road":"E","note":"F"}]', 'nothing', '{"meta":1}']:
    try: server.parse_json_object(bad, server.Feed); raise SystemExit(f"FAIL parse accepted {bad!r}")
    except ValueError: pass

# 2 valid model output -> published, snapshot written atomically, no temp files left
r = run(VALID)
assert r["headline"] == "h" and "snapshot" not in r and r["fetched"]
assert r["sources"][0]["method"] == "extract" and r["closures"][0]["source_id"] == 1
assert not any("example.com" in source["url"] for source in r["sources"])
assert json.loads(snap.read_text())["headline"] == "h" and not list(tmpdir.glob("*.tmp"))

# 3 invalid model output never replaces the last good snapshot; user gets the labelled snapshot
snap.write_text(json.dumps(GOOD)); before = snap.read_text()
invalid = {
  "string level": VALID.replace('"water_above_normal_ft": 2', '"water_above_normal_ft": "2"'),
  "advisories string": VALID.replace('"advisories": ["x"]', '"advisories": "notice"'),
  "NaN level": VALID.replace('"water_above_normal_ft": 2', '"water_above_normal_ft": NaN'),
  "negative level": VALID.replace('"water_above_normal_ft": 2', '"water_above_normal_ft": -3'),
  "absurd level": VALID.replace('"water_above_normal_ft": 2', '"water_above_normal_ft": 900'),
  "bool level": VALID.replace('"water_above_normal_ft": 2', '"water_above_normal_ft": true'),
  "bad confidence": VALID.replace('"high"', '"certain"'),
    "unverified closure source": VALID.replace('"source_id": 1', '"source_id": 8'),
  "missing key": json.dumps({"headline": "only"}),
  "no json": "I could not find anything.",
}
for name, text in invalid.items():
    r = run(text)
    assert r.get("snapshot") is True and r["headline"] == "last good", (name, r)
    assert snap.read_text() == before, f"snapshot changed by invalid output: {name}"

# 4 malformed snapshots must never raise (HTTP 500); response is degraded with NO applicable level
for name, content in {"empty list": "[]", "null": "null", "bad json": "{oops", "NaN": '{"water_above_normal_ft": NaN}',
                      "string level": json.dumps({**GOOD, "water_above_normal_ft": "high"}),
                      "wrong types": json.dumps({**GOOD, "advisories": "x"}), "empty file": ""}.items():
    snap.write_text(content)
    r = run(tavily=Boom)
    assert r["degraded"] is True and r["water_above_normal_ft"] is None and "snapshot" not in r, (name, r)
snap.unlink()
r = run(tavily=Boom)
assert r["degraded"] is True and r["water_above_normal_ft"] is None, r   # missing file

# 5 valid snapshot + provider down -> labelled snapshot
snap.write_text(json.dumps(GOOD))
r = run(tavily=Boom)
assert r["snapshot"] is True and r["water_above_normal_ft"] == 1.5 and r["error"] == "Live conditions unavailable."

# 6 interrupted write keeps the previous snapshot (atomic replace)
before = snap.read_text()
orig = Path.replace
def broken(self, target): raise OSError("disk full")
Path.replace = broken
try:
    r = run(VALID, tavily=FakeTavily)
    assert r["headline"] == "h"          # live data still served
finally:
    Path.replace = orig
assert snap.read_text() == before and not list(tmpdir.glob("*.tmp")), "previous snapshot damaged or temp file left"
print("PASS")
