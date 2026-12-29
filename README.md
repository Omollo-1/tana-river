# Tana River Soil Erosion, Restoration and Vegetation Workflow

Two linked pieces of work on Kenya's Tana River:

1. **Upper Tana:** soil erosion and restoration priorities (folders set up, analysis not yet added).
2. **Lower Tana and delta:** whether satellite spectra can separate forest and wetland types ([notebook and results](vegetation/delta_separability/)).

## Results so far

![Map of predicted forest and wetland types in the lower Tana River and delta](vegetation/delta_separability/outputs/final_map.png)

In the lower Tana and delta, NASA's EMIT hyperspectral sensor separated riverine forest, mangrove, floodplain wetland and dry woodland better than Sentinel-2 did (macro F1 0.96 against 0.89, where 1 is perfect). The scores come from held-out areas, but the labels are rules built from existing maps, not field data. The map covers only what EMIT saw clearly on 16 October 2024. The [study README](vegetation/delta_separability/) has the full results and limits.

## Project area and period

| | Upper Tana workflow | Delta separability study |
|---|---|---|
| **Area of interest (AOI)** | Upper Tana River Basin | Lower Tana and delta, 40.00-40.60 E, 2.75-1.80 S |
| **Coordinate reference system (CRS)** | WGS 84 (EPSG:4326) | Sampled on a 60 m grid in UTM 37S (EPSG:32737) |
| **Period** | 2000–2025, assessed at five-year intervals (2000, 2005, 2010, 2015, 2020, and 2025) | One EMIT date, 16 October 2024, chosen from scenes since August 2022 |

The two areas do not overlap, so delta results should not be applied to the upper basin without testing them there.

## Folders

| Folder | Topic | Status |
|---|---|---|
| `aoi/` | Study area boundaries | Empty |
| `terrain/` | Elevation and slope | Empty |
| `rainfall/` | Rainfall | Empty |
| `lulc/` | Land use and land cover | Empty |
| `vegetation/` | Vegetation | [Delta separability study](vegetation/delta_separability/) |
| `rusle/` | Soil loss (Revised Universal Soil Loss Equation) | Empty |
| `connectivities/` | Connectivity | Empty |
| `scenarios/` | Scenarios | Empty |
| `priorities/` | Restoration priorities | Empty |
| `validations/` | Validation, including `dashboard/` | Empty |

Each analysis gets its own subfolder in the matching topic, holding its notebook, a README and an `outputs/` folder.

## Setup

Python 3.11 or later:

```
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS or Linux: source .venv/bin/activate
pip install -r requirements.txt
earthengine authenticate
```

Real-data runs need a Google Cloud project registered for Earth Engine. Set its ID in the `EE_PROJECT` environment variable, or save it in `ee_project.txt` beside the notebook (git ignores that file). Do not commit it. See the [delta study README](vegetation/delta_separability/) for run commands.
