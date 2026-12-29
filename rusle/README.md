# Soil loss in the Upper Tana, 2000-2025

![Modelled soil loss in six periods](soil_loss.png)

This estimates yearly soil loss from rain and surface runoff with the Revised Universal Soil Loss Equation (RUSLE). It covers the 17,649 km² basin above Grand Falls in 250 m cells.

## Results

| Period | Mean soil loss (t/ha/yr) | Median (t/ha/yr) | Land losing over 20 t/ha/yr |
|---|---|---|---|
| 1998-2000 (see note) | 40.7 | 25.0 | 59% |
| 2003-2005 | 13.8 | 9.1 | 20% |
| 2008-2010 | 18.2 | 12.2 | 30% |
| 2013-2015 | 23.8 | 15.4 | 40% |
| 2018-2020 | 32.5 | 20.3 | 51% |
| 2023-2025 | 20.9 | 13.4 | 36% |

- **Modelled loss rose from 2003-2005 to 2018-2020, then fell.** Heavier rain explains this: average greenness stayed roughly level over the same years. It is not evidence that land management got worse.
- **Do not use 1998-2000 as a baseline.** MODIS greenness starts in February 2000, so plant cover for that period comes from a single drought year and soil loss is overstated.
- **Trust the pattern more than the exact numbers.** No soil loss measurements were used to calibrate the model.

## How this compares with field studies

- **The location of the worst erosion is disputed.** This model ranks the drier eastern side highest. Brown et al. (1996) sampled rivers and plots and found the opposite: 100-300 t/km²/yr of sediment from the steep, farmed foothills and 50-100 t/km²/yr from the semi-arid zone. The model probably overstates erosion in dry areas, because it treats low greenness as bare soil. Check both areas before choosing sites.
- **The amounts measure different things.** RUSLE gives soil moved on slopes, about 35 million tonnes a year here in 2023-2025. Much of it settles before it reaches a river. Brown et al. put the sediment entering Masinga reservoir at 0.6-0.9 million tonnes a year for 1981-1988, for the smaller area upstream of the dam. Later studies report several million tonnes.

## Method

Soil loss = R x K x LS x C x P

| Factor | Meaning | Source |
|---|---|---|
| R | Rain erosivity | CHIRPS rainfall, Renard and Freimund (1994) equation |
| K | How easily the soil erodes | OpenLandMap sand, clay and organic carbon, EPIC equation (Williams, 1995) |
| LS | Slope length and steepness | MERIT Hydro at 90 m, upslope-area method; upslope area per metre capped at 300 m |
| C | Plant cover | MODIS greenness, Van der Knijff et al. (2000) equation |
| P | Conservation practice | Set to 1, meaning no terraces or contour farming |

Each assessment year stands for the three years ending in it. Towns, bare land, water and land above 3,000 m are left out. The high land is moorland and rock, where the model is unreliable.

## Limits

- **Terraces are ignored.** Many farms here have them, so loss on those farms is overstated.
- **Only slope erosion is counted.** Gullies, landslides, river banks and roads are not.
- **General equations are used.** None of them were fitted to Kenyan conditions here.
- **Cells are 250 m wide.** Single fields cannot be assessed.

## Run it

Set up Earth Engine as described in the [main README](../README.md#setup), then run this from the repository root:

```
python rusle/upper_tana.py
```

It takes about two minutes and rewrites the outputs in `aoi/`, `terrain/`, `rainfall/`, `lulc/`, `rusle/` and `priorities/`.

| File | Contents |
|---|---|
| [soil_loss_by_period.csv](soil_loss_by_period.csv) | Mean, median, total and share of land in each soil loss class |
| [static_factors.csv](static_factors.csv) | Typical values of the K and LS factors |

## References

- Brown, T., Schneider, H. and Harper, D. (1996). Multi-scale estimates of erosion and sediment yields in the Upper Tana basin, Kenya. IAHS Publication 236. [PDF](https://iahs.info/uploads/dms/10421.49-54-236-Brown.pdf)
- Renard, K. G. and Freimund, J. R. (1994). Using monthly precipitation data to estimate the R-factor in the revised USLE. Journal of Hydrology 157, 287-306.
- Van der Knijff, J. M., Jones, R. J. A. and Montanarella, L. (2000). Soil erosion risk assessment in Europe. European Soil Bureau, EUR 19044 EN.
- Williams, J. R. (1995). The EPIC model. In Computer Models of Watershed Hydrology.
