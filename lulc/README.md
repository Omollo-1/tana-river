# Land cover in the Upper Tana

![Land cover in 2001 and 2025](land_cover.png)

Areas for each assessment year are in [land_cover_by_year.csv](land_cover_by_year.csv).

**Do not read the cropland figures as real farmland area.** MODIS cells are 500 m wide, much larger than most farms here, so mixed smallholder land often appears as "shrub and savanna" or "grassland". Changes between years can also come from the classification rather than the ground.

- Data: MODIS MCD12Q1, IGBP classes grouped into six. The record starts in 2001, so 2001 stands in for 2000.
- Use in the soil loss model: only to leave out towns, bare land and water. Plant cover comes from MODIS greenness instead.
- Made by [rusle/upper_tana.py](../rusle/upper_tana.py)

A finer map, such as ESA WorldCover at 10 m, would be the next step for farmland area.
