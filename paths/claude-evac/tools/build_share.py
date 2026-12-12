"""Build a self-contained, backend-free copy of evac/index.html for sharing as a static page.
Run: python tools/build_share.py   -> dist/share/index.html
The live panel shows the last saved /api/live snapshot, clearly labelled as static."""
import html, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "evac" / "index.html").read_text(encoding="utf8")
snap = json.loads((ROOT / "data" / "live_snapshot.json").read_text(encoding="utf8"))
snap["snapshot"] = True; snap.pop("error", None)
results = (ROOT / "TEST_RESULTS.md").read_text(encoding="utf8")

def sub(old, new, s):
    assert old in s, old
    return s.replace(old, new, 1)

out = src
grid = (ROOT / "evac" / "grid.json").read_text(encoding="utf8").replace("</", "<\\/")
out = sub("await (await fetch('grid.json')).json()", "(" + grid + ")", out)
embedded = json.dumps(snap).replace("</", "<\\/")
out = sub("await fetch('/api/live'+(refresh?'?refresh=true':''))", "({json:async()=>(" + embedded + ")})", out)
out = sub("SNAPSHOT from ${esc(r.fetched||'earlier')} (live feed failed)", "STATIC SHARE: live feed captured ${esc(r.fetched||'earlier')}; this page does not update", out)
out = sub('<button id="refresh">Refresh</button>', "", out)
out = sub("$('refresh').onclick=()=>loadLive(true);", "", out)
out = sub("<h2>Legend</h2>", "<h2>Test results</h2><details><summary>latest run (node + python suites)</summary><pre style=\"font-size:11px;white-space:pre-wrap\">" + html.escape(results) + "</pre></details>\n<h2>Legend</h2>", out)
out = sub("<title>South Florida Evacuation Overflow</title>",
          "<title>South Florida Evacuation Overflow (static share)</title>\n<meta name=\"claude:search\" content=\"Interactive map simulation of evacuation-route overflow in South Florida as sea level rises. Drag the water-level slider or use the Irma presets, then watch road capacity drop and evacuee jams form; run the 0 to 12 ft sweep and read the chokepoint table. Dark map-style tool: an exploratory reaction-diffusion traffic model on real OpenStreetMap roads and USGS elevation.\">", out)
(ROOT / "dist" / "share").mkdir(parents=True, exist_ok=True)
(ROOT / "dist" / "share" / "index.html").write_text(out, encoding="utf8")
print("wrote dist/share/index.html", len(out), "bytes; external URLs:", sorted(set(re.findall(r"(?:src|href)=\"(https?://[^\"]+)\"", out)))[:5])
