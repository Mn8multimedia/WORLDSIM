"""Fetch public OSINT layers for South Florida into data/osint/. No accounts, no keys.
Usage: python tools/fetch_osint.py roads|coast
Bounds match the sim grid: lon -81.2..-79.9, lat 24.9..26.4. Data (c) OpenStreetMap contributors, ODbL."""
import json, sys, time, urllib.request, urllib.parse
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "data" / "osint"
S, W, N, E = 24.9, -81.2, 26.4, -79.9
UA = {"User-Agent": "evac-hackathon-osint/0.1 (public data fetch)"}
ENDPOINTS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]

def overpass(q, tries=4):
    last = None
    for n in range(tries):
        try:
            req = urllib.request.Request(ENDPOINTS[0], data=urllib.parse.urlencode({"data": q}).encode(), headers=UA)
            with urllib.request.urlopen(req, timeout=240) as r:
                body = r.read()
            if not body.lstrip().startswith(b"{"):
                raise ValueError("non-JSON reply: " + body[:160].decode("utf8", "replace").replace("\n", " "))
            return json.loads(body), ENDPOINTS[0]
        except Exception as e:
            last = e; print("  retry", n + 1, repr(e)[:200], file=sys.stderr); time.sleep(8 * (n + 1))
    raise last

def tiles(nlat=3, nlon=4):
    dl, dn = (N - S) / nlat, (E - W) / nlon
    for i in range(nlat):
        for j in range(nlon):
            yield (round(S + i * dl, 4), round(W + j * dn, 4), round(S + (i + 1) * dl, 4), round(W + (j + 1) * dn, 4))

def overpass_tiled(filter_expr):
    seen, els, base = set(), [], None
    for (s_, w_, n_, e_) in tiles():
        data, ep = overpass(f'[out:json][timeout:120];way{filter_expr}({s_},{w_},{n_},{e_});out geom tags;')
        base = data.get("osm3s", {}).get("timestamp_osm_base") or base
        for el in data["elements"]:
            if el["id"] not in seen:
                seen.add(el["id"]); els.append(el)
        print(f"  tile {s_},{w_} -> {len(data['elements'])} ways (total unique {len(els)})")
        time.sleep(2)
    return {"elements": els, "osm3s": {"timestamp_osm_base": base}}, ENDPOINTS[0]

def lines_geojson(elements, keep):
    feats = []
    for el in elements:
        if el["type"] != "way" or "geometry" not in el: continue
        t = el.get("tags", {})
        props = {k: t[k] for k in keep if k in t}; props["osm_id"] = el["id"]
        coords = [[round(p["lon"], 5), round(p["lat"], 5)] for p in el["geometry"]]
        feats.append({"type": "Feature", "properties": props, "geometry": {"type": "LineString", "coordinates": coords}})
    return {"type": "FeatureCollection", "features": feats}

what = sys.argv[1]
if what == "roads":
    data, ep = overpass_tiled('["highway"~"^(motorway|trunk|primary|motorway_link|trunk_link)$"]')
    gj = lines_geojson(data["elements"], ["highway", "name", "ref", "lanes", "maxspeed", "oneway", "bridge", "tunnel", "layer"])
    gj["source"] = {"endpoint": ep, "osm_base": data.get("osm3s", {}).get("timestamp_osm_base"), "license": "ODbL 1.0, (c) OpenStreetMap contributors"}
    (OUT / "osm_roads.geojson").write_text(json.dumps(gj, separators=(",", ":")), encoding="utf8")
    print("roads:", len(gj["features"]), "ways", (OUT / "osm_roads.geojson").stat().st_size // 1024, "KB", gj["source"])
elif what == "coast":
    data, ep = overpass_tiled('["natural"="coastline"]')
    gj = lines_geojson(data["elements"], ["natural"])
    gj["source"] = {"endpoint": ep, "osm_base": data.get("osm3s", {}).get("timestamp_osm_base"), "license": "ODbL 1.0, (c) OpenStreetMap contributors"}
    (OUT / "osm_coastline.geojson").write_text(json.dumps(gj, separators=(",", ":")), encoding="utf8")
    print("coast:", len(gj["features"]), "ways", (OUT / "osm_coastline.geojson").stat().st_size // 1024, "KB", gj["source"])
