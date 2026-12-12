"""Public ArcGIS REST layers -> GeoJSON in data/osint/. No accounts/keys. Usage: python tools/fetch_gis.py"""
import json, urllib.parse, urllib.request
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "data" / "osint"
UA = {"User-Agent": "evac-hackathon-osint/0.1 (public data fetch)"}
def get(u, t=120):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t) as r: return json.load(r)
LAYERS = {
  "mdc_hurricane_evac_zones.geojson": "https://services.arcgis.com/8Pc9XBTAsYuxx9Ny/arcgis/rest/services/HurricaneEvacZone_gdb/FeatureServer/0",
  "broward_evac_routes.geojson": "https://services.arcgis.com/JMAJrTsHNLrSsWf5/ArcGIS/rest/services/Evacuation_Zone_Routes/FeatureServer/2",
}
for name, url in LAYERS.items():
    info = get(url + "?f=json")
    print(name, "| layer:", info.get("name"), "| geom:", info.get("geometryType"), "| maxRecordCount:", info.get("maxRecordCount"),
          "| fields:", [f["name"] for f in info.get("fields", [])][:14])
    feats, off, page = [], 0, int(info.get("maxRecordCount") or 1000)
    while True:
        q = {"where": "1=1", "outFields": "*", "outSR": 4326, "f": "geojson", "resultOffset": off, "resultRecordCount": page,
             "geometryPrecision": 4, "maxAllowableOffset": 0.0004}
        g = get(url + "/query?" + urllib.parse.urlencode(q))
        got = g.get("features", [])
        feats += got; off += len(got)
        if len(got) < page or not got: break
    gj = {"type": "FeatureCollection", "features": feats, "source": {"url": url, "copyright": info.get("copyrightText"), "fetched": __import__("time").strftime("%Y-%m-%d")}}
    (OUT / name).write_text(json.dumps(gj, separators=(",", ":")), encoding="utf8")
    print("  ->", len(feats), "features,", (OUT / name).stat().st_size // 1024, "KB")
