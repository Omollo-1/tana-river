# Tana River Soil Erosion, Restoration and Vegetation Workflow

Two linked pieces of work on Kenya's Tana River, both built on satellite data in Google Earth Engine:

1. **Upper Tana:** how much soil the land loses, how that changed from 2000 to 2025, and where to look first for restoration.
2. **Lower Tana and delta:** where riverine forest, mangrove, floodplain wetland and dry woodland are, and how well satellites tell them apart.

Neither has been checked against new field data. Use the results for screening, and visit sites before acting on them.

## Upper Tana: soil loss

![Modelled soil loss in six periods](rusle/soil_loss.png)

- Modelled soil loss averaged 21 t/ha/yr in 2023-2025, up from 14 in 2003-2005. Heavier rainfall explains the rise.
- The model ranks the dry eastern side highest, but [field studies](rusle/README.md#how-this-compares-with-field-studies) found more sediment coming from the farmed foothills. Check both.

See the [soil loss README](rusle/) for the method and limits, and [priorities](priorities/) for the sub-basin ranking.

## Lower Tana and delta: forest and wetland types

![Map of forest and wetland types in the lower Tana River and delta](vegetation/delta_separability/outputs/final_map.png)

@@DELTA@@

See the [delta study README](vegetation/delta_separability/) for scores, checks and limits.

## Study areas and periods

| | Upper Tana | Lower Tana and delta |
|---|---|---|
| **Area** | 17,649 km² above Grand Falls | @@AREA@@ km² around the river and delta |
| **Boundary file** | [upper_tana.geojson](aoi/upper_tana.geojson) | [study_boundary.geojson](vegetation/delta_separability/outputs/study_boundary.geojson) |
| **Grid** | 250 m, UTM 37S (EPSG:32737) | 60 m, UTM 37S (EPSG:32737) |
| **Period** | 2000, 2005, 2010, 2015, 2020 and 2025, each using the three years ending in it | 2024 |

The two areas do not overlap, so do not apply results from one to the other.

## Folders

| Folder | Contents |
|---|---|
| [aoi/](aoi/) | Study area boundaries |
| [terrain/](terrain/) | Elevation and slope, Upper Tana |
| [rainfall/](rainfall/) | Rainfall and its erosive power, Upper Tana |
| [lulc/](lulc/) | Land cover, Upper Tana |
| [rusle/](rusle/) | Soil loss model, and the script behind all Upper Tana folders |
| [priorities/](priorities/) | Sub-basins ranked by soil loss, Upper Tana |
| [vegetation/delta_separability/](vegetation/delta_separability/) | Forest and wetland study, lower Tana and delta |

## Setup

You need Python 3.11 or later and a Google Cloud project registered for Earth Engine.

```
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS or Linux: source .venv/bin/activate
pip install -r requirements.txt
earthengine authenticate
```

Give the code your project ID in one of two ways. Do not commit it.

- Set the `EE_PROJECT` environment variable.
- Save the ID in a file called `ee_project.txt`, in the repository root for the Upper Tana script or beside the notebook for the delta study. Git ignores these files.

Then run `python rusle/upper_tana.py`, or open the [delta notebook](vegetation/delta_separability/tana_delta_separability.ipynb).
