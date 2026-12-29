"""Soil erosion in the Upper Tana basin, Kenya, 2000-2025, with the RUSLE model.

One run fills aoi/, terrain/, rainfall/, lulc/, rusle/ and priorities/. See rusle/README.md for the method and limits.
Usage, from the repository root:  python rusle/upper_tana.py
"""
import itertools, json, os, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import ee
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap, ListedColormap
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]
YEARS = [2000, 2005, 2010, 2015, 2020, 2025]     # each stands for the three years ending in it
OUTLET = 1121150690                              # HydroBASINS level 12 unit at Grand Falls
CELL = 250                                       # metres, UTM 37S
TOP_M = 3000                                     # above this lie moorland and rock in national parks, where RUSLE is unreliable
BASELINE = 2005                                  # MODIS greenness starts in February 2000, a drought year, so 2000 is a poor baseline
INK, MUTED = "#191919", "#666666"
plt.rcParams.update({"figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight", "font.size": 10, "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": "#c2c2c2",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
                     "axes.titlesize": 11, "legend.frameon": False})
ramp = lambda *c: LinearSegmentedColormap.from_list("r", c)
BLUES = ramp("#eef5fe", "#84b9f3", "#1b64be", "#0e3d7e")
BROWNS = ramp("#f7f1e6", "#d9b77e", "#9a6324", "#4d2d0c")


def project_id():
    for f in (ROOT / "ee_project.txt", ROOT / "vegetation/delta_separability/ee_project.txt"):
        if f.exists():
            return os.environ.get("EE_PROJECT") or f.read_text().strip()
    if "EE_PROJECT" not in os.environ:
        raise SystemExit("Set EE_PROJECT, or save your Earth Engine project ID in ee_project.txt in the repository root.")
    return os.environ["EE_PROJECT"]


def retry(f, tries=5):
    for i in range(tries):
        try:
            return f()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(4 * 2 ** i)


def out(folder, name):
    (ROOT / folder).mkdir(exist_ok=True)
    return ROOT / folder / name


ee.Initialize(project=project_id())

# ---------- Basin: every sub-basin that drains through the outlet ----------
units = ee.FeatureCollection("WWF/HydroSHEDS/v1/Basins/hybas_12").filterBounds(ee.Geometry.Rectangle([36.2, -1.8, 38.6, 0.6]))
table = retry(lambda: units.reduceColumns(ee.Reducer.toList(2), ["HYBAS_ID", "NEXT_DOWN"]).getInfo())["list"]
members, grew = {OUTLET}, True
while grew:
    more = {i for i, down in table if down in members} - members
    grew = bool(more)
    members |= more
subs = units.filter(ee.Filter.inList("HYBAS_ID", sorted(members)))
basin = subs.union(100).geometry()
outline = retry(lambda: basin.simplify(200).getInfo())
rings = [p[0] for p in (outline["coordinates"] if outline["type"] == "MultiPolygon" else [outline["coordinates"]])]
ring = max(rings, key=len)

box = np.array(retry(lambda: basin.bounds(100, "EPSG:32737").getInfo())["coordinates"][0])
x0, y1 = np.floor(box[:, 0].min() / CELL) * CELL, np.ceil(box[:, 1].max() / CELL) * CELL
ncol, nrow = int(np.ceil((box[:, 0].max() - x0) / CELL)), int(np.ceil((y1 - box[:, 1].min()) / CELL))


def download(image, tile=256):
    def one(rc):
        r, c = rc
        return rc, retry(lambda: ee.data.computePixels({"expression": image.unmask(-9999, False).toFloat(), "fileFormat": "NUMPY_NDARRAY", "grid": {
            "dimensions": {"width": min(tile, ncol - c), "height": min(tile, nrow - r)}, "crsCode": "EPSG:32737",
            "affineTransform": {"scaleX": CELL, "shearX": 0, "translateX": x0 + CELL * c, "shearY": 0, "scaleY": -CELL, "translateY": y1 - CELL * r}}}))
    result = None
    with ThreadPoolExecutor(4) as pool:
        for (r, c), a in pool.map(one, itertools.product(range(0, nrow, tile), range(0, ncol, tile))):
            if result is None:
                result = {n: np.full((nrow, ncol), np.nan) for n in a.dtype.names}
            for n in result:
                result[n][r:r + a.shape[0], c:c + a.shape[1]] = np.where(a[n] == -9999, np.nan, a[n])
    return result


# ---------- Factors that do not change ----------
GRID = ee.Projection("EPSG:32737").atScale(CELL)
merit = ee.Image("MERIT/Hydro/v1_0_1")
native = merit.select("elv").projection()
mean_250 = lambda im: im.setDefaultProjection(native).reduceResolution(ee.Reducer.mean(), maxPixels=64)

slope = ee.Terrain.slope(merit.select("elv"))
uphill = merit.select("upa").multiply(1e6).divide(90).clamp(45, 300)      # contributing area per metre width; capped
ls = (uphill.divide(22.13).pow(0.4).multiply(slope.multiply(np.pi / 180).sin().divide(0.0896).pow(1.3)).multiply(1.4))

soil = lambda n: ee.Image(f"OpenLandMap/SOL/SOL_{n}_M/v02").select("b0").toFloat()
sand, clay = soil("SAND-WFRACTION_USDA-3A1A1A"), soil("CLAY-WFRACTION_USDA-3A1A1A")
carbon = soil("ORGANIC-CARBON_USDA-6A1C").multiply(0.5)                    # stored as 5 g/kg; to percent
silt = ee.Image(100).subtract(sand).subtract(clay).max(1)
k_factor = ee.Image().expression(                                          # EPIC equation (Williams, 1995), SI units
    "0.1317 * (0.2 + 0.3 * exp(-0.0256 * sa * (1 - si / 100))) * pow(si / (cl + si), 0.3)"
    " * (1 - 0.25 * c / (c + exp(3.72 - 2.95 * c))) * (1 - 0.7 * sn / (sn + exp(-5.51 + 22.9 * sn)))",
    {"sa": sand, "si": silt, "cl": clay, "c": carbon, "sn": ee.Image(1).subtract(sand.divide(100))})

static = ee.Image.cat([mean_250(merit.select("elv")), mean_250(slope), mean_250(ls), k_factor,
                       subs.reduceToImage(["HYBAS_ID"], ee.Reducer.first()).subtract(1121000000).divide(100)]).rename(["elev", "slope", "ls", "k", "unit"])


# ---------- Factors that change: the three years ending in each assessment year ----------
def yearly(y):
    start, end = f"{y - 2}-01-01", f"{y + 1}-01-01"
    # Smooth each image before adding them up: a summed image has lost its 5 km grid and would blur over a whole degree.
    rain = ee.ImageCollection("UCSB-CHG/CHIRPS/PENTAD").filterDate(start, end).map(lambda im: im.resample("bilinear")).sum().divide(3)
    ndvi = ee.ImageCollection("MODIS/061/MOD13Q1").filterDate(start, end).select("NDVI").mean().multiply(1e-4)
    land = ee.ImageCollection("MODIS/061/MCD12Q1").filterDate(f"{max(y, 2001)}-01-01", f"{max(y, 2001) + 1}-01-01").first().select("LC_Type1")
    return ee.Image.cat([rain, ndvi, land]).rename(["rain", "ndvi", "land"])


with ThreadPoolExecutor(3) as pool:
    jobs = [pool.submit(download, static)] + [pool.submit(download, yearly(y)) for y in YEARS]
    S, *T = [j.result() for j in jobs]
T = dict(zip(YEARS, T))

unit_ids = [str(i) for i in sorted(members)]
inside = np.isfinite(S["unit"])
unit_raster = np.where(inside, np.round(np.nan_to_num(S["unit"]) * 100 + 1121000000), 0)
extent = [x0 / 1000, (x0 + CELL * ncol) / 1000, (y1 - CELL * nrow) / 1000, y1 / 1000]
km2 = CELL ** 2 / 1e6


def erosivity(p):
    """R from annual rainfall (Renard and Freimund, 1994), MJ mm per ha per h per year."""
    return np.where(p < 850, 0.0483 * p ** 1.61, 587.8 - 1.219 * p + 0.004105 * p ** 2)


loss = {}
for y in YEARS:
    t = T[y]
    v = np.clip(t["ndvi"], 0, .95)
    cover = np.exp(-2 * v / (1 - v))              # C from greenness (Van der Knijff et al., 2000)
    a = erosivity(t["rain"]) * S["k"] * S["ls"] * cover
    loss[y] = np.where(inside & ~np.isin(t["land"], [13, 15, 16, 17]) & (S["elev"] < TOP_M), a, np.nan)   # skip towns, bare land, ice, water, high mountain


def frame(ax, im, title, **kw):
    h = ax.imshow(np.where(inside, im, np.nan), extent=extent, interpolation="nearest", **kw)
    ax.contour(np.linspace(extent[0], extent[1], ncol), np.linspace(extent[3], extent[2], nrow), inside, [.5], colors=INK, linewidths=.8)
    ax.set_title(title); ax.set(xticks=[], yticks=[]); ax.spines[:].set_visible(False)
    return h


def scale_bar(ax):
    x, yb = extent[0] + 3, extent[2] + 3
    ax.plot([x, x + 50], [yb, yb], color=INK, lw=2.5, solid_capstyle="butt"); ax.text(x + 25, yb + 3, "50 km", ha="center", fontsize=9)


def save(fig, folder, name):
    fig.savefig(out(folder, name)); plt.close(fig)


# ---------- aoi ----------
area = inside.sum() * km2
out("aoi", "upper_tana.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [{
    "type": "Feature", "properties": {"name": "Upper Tana basin above Grand Falls", "area_km2": round(area), "source": "Derived from HydroBASINS v1"},
    "geometry": {"type": "Polygon", "coordinates": [np.round(ring, 4).tolist()]}}]}))

# ---------- terrain ----------
fig, ax = plt.subplots(1, 2, figsize=(12, 5))
fig.colorbar(frame(ax[0], S["elev"], "Elevation", cmap=BROWNS), ax=ax[0], label="metres", shrink=.8)
fig.colorbar(frame(ax[1], S["slope"], "Slope", cmap=BLUES, vmax=30), ax=ax[1], label="degrees (30 or more is darkest)", shrink=.8)
scale_bar(ax[0]); save(fig, "terrain", "elevation_slope.png")
s = S["slope"][inside]
pd.DataFrame([("Basin area, km2", area), ("Lowest cell, m", np.nanmin(S["elev"][inside])), ("Highest cell, m", np.nanmax(S["elev"][inside])),
              ("Mean elevation, m", np.nanmean(S["elev"][inside])), ("Mean slope, degrees", np.nanmean(s)),
              *((f"Share with slope {a}-{b} degrees, %" if b < 91 else f"Share with slope over {a} degrees, %", 100 * ((s >= a) & (s < b)).mean())
                for a, b in ((0, 5), (5, 15), (15, 91)))], columns=["measure", "value"]).round(1).to_csv(out("terrain", "terrain_summary.csv"), index=False)

# ---------- rainfall ----------
fig, axes = plt.subplots(2, 3, figsize=(12, 7.4))
top = np.nanpercentile([T[y]["rain"][inside] for y in YEARS], 99)
for ax, y in zip(axes.flat, YEARS):
    h = frame(ax, T[y]["rain"], f"{y - 2}-{y}", cmap=BLUES, vmin=300, vmax=top)
fig.colorbar(h, ax=axes, label="mean annual rainfall, mm", shrink=.7); scale_bar(axes[0][0]); save(fig, "rainfall", "annual_rainfall.png")
rain = pd.DataFrame([{"period": f"{y - 2}-{y}", "mean_mm": np.nanmean(T[y]["rain"][inside]), "driest_cell_mm": np.nanmin(T[y]["rain"][inside]),
                      "wettest_cell_mm": np.nanmax(T[y]["rain"][inside]), "mean_erosivity_R": np.nanmean(erosivity(T[y]["rain"][inside]))} for y in YEARS])
rain.round(0).to_csv(out("rainfall", "rainfall_by_period.csv"), index=False)

# ---------- lulc ----------
GROUPS = {"Forest": ([1, 2, 3, 4, 5], "#1f7a3d"), "Shrub and savanna": ([6, 7, 8, 9], "#b9c46a"), "Grassland": ([10], "#f0dc9a"),
          "Cropland": ([12, 14], "#e08a2e"), "Wetland and water": ([11, 17], "#2a9fd6"), "Town and bare land": ([13, 15, 16], "#8c8c8c")}
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
for a, y in zip(ax, (2000, 2025)):
    im = np.full((nrow, ncol), np.nan)
    for i, (codes, _) in enumerate(GROUPS.values()):
        im[np.isin(T[y]["land"], codes)] = i
    frame(a, im, str(max(y, 2001)), cmap=ListedColormap([c for _, c in GROUPS.values()]), vmin=-.5, vmax=len(GROUPS) - .5)
ax[1].legend(handles=[Patch(color=c, label=n) for n, (_, c) in GROUPS.items()], loc="center left", bbox_to_anchor=(1, .5))
scale_bar(ax[0]); save(fig, "lulc", "land_cover.png")
pd.DataFrame([{"year": max(y, 2001), **{f"{n}_km2": (np.isin(T[y]["land"], c) & inside).sum() * km2 for n, (c, _) in GROUPS.items()}}
              for y in YEARS]).round(0).to_csv(out("lulc", "land_cover_by_year.csv"), index=False)

# ---------- rusle ----------
EDGES = [0, 2, 5, 10, 20, 50, 1e9]
NAMES = ["Under 2", "2-5", "5-10", "10-20", "20-50", "Over 50"]
STEPS = ["#fdf3e3", "#f9d9a8", "#f0ac5f", "#d9772b", "#a8431a", "#5c1a0b"]
fig, axes = plt.subplots(2, 3, figsize=(12, 7.4))
for ax, y in zip(axes.flat, YEARS):
    frame(ax, loss[y], f"{y - 2}-{y}  (mean {np.nanmean(loss[y]):.1f} t/ha/yr)", cmap=ListedColormap(STEPS), norm=BoundaryNorm(EDGES, 6))
fig.legend(handles=[Patch(facecolor=c, edgecolor="#cccccc", lw=.5, label=n) for c, n in zip(STEPS, NAMES)], title="Soil loss, t/ha/yr",
           loc="center left", bbox_to_anchor=(.92, .5))
scale_bar(axes[0][0]); save(fig, "rusle", "soil_loss.png")
rows = []
for y in YEARS:
    a = loss[y][np.isfinite(loss[y])]
    rows.append({"period": f"{y - 2}-{y}", "mean_t_ha_yr": a.mean(), "median_t_ha_yr": np.median(a), "total_million_t_yr": a.sum() * km2 * 100 / 1e6,
                 **{f"share_{n.lower().replace(' ', '_')}_pct": 100 * ((a >= lo) & (a < hi)).mean() for n, lo, hi in zip(NAMES, EDGES, EDGES[1:])},
                 "mean_ndvi": np.nanmean(T[y]["ndvi"][inside]),
                 "note": "Greenness from Feb-Dec 2000 only, a drought year" if y == 2000 else ""})
soil_table = pd.DataFrame(rows)
soil_table.round(2).to_csv(out("rusle", "soil_loss_by_period.csv"), index=False)
pd.DataFrame([{"factor": n, "mean": np.nanmean(v[inside]), "p5": np.nanpercentile(v[inside], 5), "p95": np.nanpercentile(v[inside], 95)}
              for n, v in (("K", S["k"]), ("LS", S["ls"]))]).round(4).to_csv(out("rusle", "static_factors.csv"), index=False)

# ---------- priorities: rank sub-basins by how much soil they lose per hectare now ----------
recent, first = loss[2025], loss[BASELINE]
rows = []
for u in np.unique(unit_raster[unit_raster > 0]):
    m = (unit_raster == u) & np.isfinite(recent)
    if m.sum() * km2 < 5:
        continue
    cc, rr = np.nonzero(m)[1].mean(), np.nonzero(m)[0].mean()
    rows.append({"sub_basin": int(u), "area_km2": m.sum() * km2, "soil_loss_2023_2025": recent[m].mean(), "soil_loss_2003_2005": np.nanmean(first[m]),
                 "share_over_20_t_ha_pct": 100 * (recent[m] > 20).mean(), "mean_slope_deg": np.nanmean(S["slope"][m]), "mean_elevation_m": np.nanmean(S["elev"][m]), "mean_ndvi": np.nanmean(T[2025]["ndvi"][m]),
                 "easting_km": (x0 + CELL * cc) / 1000, "northing_km": (y1 - CELL * rr) / 1000})
P = pd.DataFrame(rows).sort_values("soil_loss_2023_2025", ascending=False).reset_index(drop=True)
P.insert(0, "rank", P.index + 1)
P["change"] = P.soil_loss_2023_2025 - P.soil_loss_2003_2005
P["share_of_basin_soil_loss_pct"] = 100 * P.soil_loss_2023_2025 * P.area_km2 / (P.soil_loss_2023_2025 * P.area_km2).sum()
P.round({"mean_ndvi": 2}).round(2).to_csv(out("priorities", "priority_sub_basins.csv"), index=False)
im = np.full((nrow, ncol), np.nan)
for r in P.itertuples():
    im[unit_raster == r.sub_basin] = r.soil_loss_2023_2025
fig, ax = plt.subplots(figsize=(8.5, 6.4))
h = frame(ax, im, "Sub-basins by mean soil loss, 2023-2025 (numbers = the ten highest)", cmap=ramp(*STEPS), vmin=0, vmax=np.nanpercentile(im, 98))
fig.colorbar(h, ax=ax, label="t/ha/yr", shrink=.75)
for r in P.head(10).itertuples():
    ax.text(r.easting_km, r.northing_km, r.rank, ha="center", va="center", fontsize=8, weight="bold",
            bbox={"boxstyle": "circle,pad=.25", "fc": "white", "ec": INK, "lw": .7})
scale_bar(ax); save(fig, "priorities", "priority_sub_basins.png")

print(f"Basin {area:,.0f} km2 in {len(P)} sub-basins\n", rain.round(0).to_string(index=False), "\n", soil_table.round(2).to_string(index=False), "\n", P.head(10).round(1).to_string(index=False))
print("Factors: K", np.nanmean(S["k"][inside]).round(4), "LS", np.nanmean(S["ls"][inside]).round(2))
