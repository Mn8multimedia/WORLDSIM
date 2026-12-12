"""USGS 3DEP elevation resampled to the sim grid (260 x 300, lon -81.2..-79.9, lat 24.9..26.4).
Source service: https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer (public, no key). Metres, NAVD88.
Output: data/osint/usgs3dep_dem_260x300.json  (row-major, north row first, null = no data)."""
import io, json, sys, urllib.parse, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image
OUT = Path(__file__).resolve().parents[1] / "data" / "osint"
W_, S_, E_, N_ = -81.2, 24.9, -79.9, 26.4
NX, NY = 260, 300
base = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage"
q = {"bbox": f"{W_},{S_},{E_},{N_}", "bboxSR": 4326, "imageSR": 4326, "size": f"{NX},{NY}", "format": "tiff", "pixelType": "F32",
     "interpolation": "RSP_BilinearInterpolation", "f": "image"}
url = base + "?" + urllib.parse.urlencode(q)
req = urllib.request.Request(url, headers={"User-Agent": "evac-hackathon-osint/0.1 (public data fetch)"})
with urllib.request.urlopen(req, timeout=180) as r:
    ctype, body = r.headers.get("content-type"), r.read()
print("content-type:", ctype, "bytes:", len(body))
if not ctype or "tif" not in ctype and "image" not in ctype:
    print(body[:400]); sys.exit(1)
im = Image.open(io.BytesIO(body)); a = np.array(im, dtype="float32")
print("shape", a.shape, "min", np.nanmin(a), "max", np.nanmax(a))
a[(a < -100) | (a > 500) | ~np.isfinite(a)] = np.nan
ok = ~np.isnan(a)
print("valid cells: %.1f%%" % (100 * ok.mean()), "| land-ish (>0 m): %.1f%%" % (100 * (a > 0).mean()), "| median land elev (m): %.2f" % np.nanmedian(a[a > 0]))
rows = [[None if np.isnan(v) else round(float(v), 2) for v in row] for row in a]
meta = {"source": "USGS 3DEP ImageServer exportImage (bilinear resample)", "url": base, "bbox": [W_, S_, E_, N_], "size": [NX, NY],
        "units": "metres (NAVD88)", "note": "Seaward/no-data cells are null. 3DEP over water is not bathymetry.", "elevation": rows}
(OUT / "usgs3dep_dem_260x300.json").write_text(json.dumps(meta, separators=(",", ":")), encoding="utf8")
print("wrote", (OUT / "usgs3dep_dem_260x300.json").stat().st_size // 1024, "KB")
