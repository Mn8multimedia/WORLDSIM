"""Rasterize the public data in data/osint/ onto the sim grid -> evac/grid.json.
Run: python -m uv run --with pillow --with numpy python tools/build_grid.py
Grid: 260 x 300 cells of 0.005 deg over lon -81.2..-79.9, lat 24.9..26.4 (north row first), same as evac/index.html.
Nothing is invented: lanes come from OSM tags (0 = tag missing), elevation from USGS 3DEP, zones from Miami-Dade GIS."""
import json, re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[1]; D = ROOT / "data" / "osint"
LON0, LAT1, STEP, W, H = -81.2, 26.4, 0.005, 260, 300
gx = lambda lon: int(round((lon - LON0) / STEP)); gy = lambda lat: int(round((LAT1 - lat) / STEP))

def cells_of(coords):
    """4-connected cells along a polyline (lon,lat)."""
    out, prev = [], None
    for (lo1, la1), (lo2, la2) in zip(coords, coords[1:]):
        n = max(1, int(max(abs(lo2 - lo1), abs(la2 - la1)) / STEP * 3))
        for i in range(n + 1):
            t = i / n; x, y = gx(lo1 + (lo2 - lo1) * t), gy(la1 + (la2 - la1) * t)
            if not (0 <= x < W and 0 <= y < H): prev = None; continue
            if prev and prev != (x, y):
                if x != prev[0] and y != prev[1]: out.append((prev[0] * 0 + x, prev[1]))  # corner keeps 4-connectivity
            if prev != (x, y): out.append((x, y))
            prev = (x, y)
    return out

# elevation
dem = json.load(open(D / "usgs3dep_dem_260x300.json"))["elevation"]
elev = [(-1.0 if v is None else round(v, 2)) for row in dem for v in row]

# roads
RANK = {"motorway": 4, "trunk": 3, "primary": 2, "motorway_link": 1, "trunk_link": 1}
labels, lab_ix = [], {}
def lab(p):
    s = (p.get("ref") or p.get("name") or "unnamed").split(";")[0].strip()
    if s not in lab_ix: lab_ix[s] = len(labels); labels.append(s)
    return lab_ix[s]
cell = {}  # (x,y) -> [lanes_sum, any_known, rank, label, bridge]
for f in json.load(open(D / "osm_roads.geojson"))["features"]:
    p = f["properties"]; r = RANK.get(p.get("highway"), 0)
    m = re.match(r"\d+", str(p.get("lanes", ""))); ln = int(m.group()) if m else 0
    br = 1 if p.get("bridge") else 0
    for c in set(cells_of(f["geometry"]["coordinates"])):
        e = cell.setdefault(c, [0, 0, 0, 0, 0])
        if ln: e[0] += ln; e[1] = 1
        if r > e[2]: e[2] = r; e[3] = lab(p)
        e[4] |= br
roads = []
for (x, y), (ln, known, rk, lb, br) in cell.items():
    roads += [y * W + x, min(ln, 16) if known else 0, lb, rk, br]
# coastline
coast = sorted({y * W + x for f in json.load(open(D / "osm_coastline.geojson"))["features"] for (x, y) in cells_of(f["geometry"]["coordinates"])})
# evacuation zones A-E (CATEGORY 1-5); draw E..A so A (highest risk) ends on top
im = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(im)
feats = json.load(open(D / "mdc_hurricane_evac_zones.geojson"))["features"]
for cat in (5, 4, 3, 2, 1):
    for f in feats:
        if f["properties"].get("CATEGORY") != cat: continue
        g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            ring = [((lo - LON0) / STEP, (LAT1 - la) / STEP) for lo, la in poly[0]]
            if len(ring) >= 3: dr.polygon(ring, fill=cat)
z = np.array(im).ravel()
rle, run, prev = [], 0, int(z[0])
for v in z:
    v = int(v)
    if v == prev: run += 1
    else: rle += [prev, run]; prev, run = v, 1
rle += [prev, run]
out = {"W": W, "H": H, "lon0": LON0, "lat1": LAT1, "step": STEP, "elev": elev, "labels": labels, "roads": roads, "coast": coast, "zonesRLE": rle,
       "sources": {"elevation": "USGS 3DEP ImageServer, bilinear to grid (m, NAVD88; -1 = water/no data)", "roads": "OpenStreetMap contributors, ODbL (Overpass)",
                   "zones": "Miami-Dade County GIS Hurricane Evacuation Zone (legacy A-E layer)", "built": "tools/build_grid.py from data/osint/"}}
(ROOT / "evac" / "grid.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf8")
nz = {k: int((z == k).sum()) for k in range(6)}
nr = len(roads) // 5; known = sum(1 for i in range(1, len(roads), 5) if roads[i] > 0)
print("grid.json", (ROOT / "evac" / "grid.json").stat().st_size // 1024, "KB | road cells", nr, "| with lanes", known, "(%.0f%%)" % (100 * known / nr),
      "| bridge cells", sum(roads[4::5]), "| labels", len(labels), "| coast cells", len(coast), "| zone cells", nz)

# ---- map layers for the MapLibre view: real OSM polylines (each way linked to the grid cells it covers) and simplified zone polygons ----
def thin(coords, tol):
    out = [coords[0]]
    for c in coords[1:-1]:
        if abs(c[0] - out[-1][0]) > tol or abs(c[1] - out[-1][1]) > tol: out.append(c)
    out.append(coords[-1]); return out
feat, cellsets = [], []
for f in json.load(open(D / "osm_roads.geojson"))["features"]:
    p = f["properties"]
    if p.get("highway") not in RANK: continue
    co = f["geometry"]["coordinates"]
    cs = sorted({y * W + x for (x, y) in cells_of(co)})
    if not cs: continue
    m = re.match(r"\d+", str(p.get("lanes", ""))); ln = int(m.group()) if m else 0
    co = [[round(a, 5), round(b, 5)] for a, b in thin(co, 0.00012)]
    feat.append({"type": "Feature", "id": len(feat), "properties": {"l": min(ln, 12), "r": RANK[p["highway"]], "n": (p.get("ref") or p.get("name") or "")[:30], "b": 1 if p.get("bridge") else 0},
                 "geometry": {"type": "LineString", "coordinates": co}})
    cellsets.append(cs)
(ROOT / "evac" / "roads.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feat, "cells": cellsets}, separators=(",", ":")), encoding="utf8")
zf = []
for f in feats:
    cat = f["properties"].get("CATEGORY")
    if cat not in (1, 2, 3, 4, 5): continue
    g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    out_p = []
    for poly in polys:
        ring = thin(poly[0], 0.0004)
        if len(ring) >= 4: out_p.append([[[round(a, 4), round(b, 4)] for a, b in ring]])
    if out_p: zf.append({"type": "Feature", "properties": {"z": "ABCDE"[cat - 1], "c": cat}, "geometry": {"type": "MultiPolygon", "coordinates": out_p}})
(ROOT / "evac" / "zones.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": zf}, separators=(",", ":")), encoding="utf8")
print("roads.geojson", (ROOT / "evac" / "roads.geojson").stat().st_size // 1024, "KB,", len(feat), "ways | zones.geojson", (ROOT / "evac" / "zones.geojson").stat().st_size // 1024, "KB,", len(zf), "polys")
