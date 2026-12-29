# Can satellite spectra separate forest and wetland types in the Tana Delta?

This study tests whether riverine forest, mangrove, floodplain wetland and dry woodland can be told apart from space in the lower Tana River and delta, Kenya. It also asks whether a hyperspectral sensor (NASA EMIT) does this better than a multispectral one (Sentinel-2). It adapts the design of Muthee & Dabiri (AGIT 2026 poster, Brazilian Amazon), and all data come from Google Earth Engine.

![Map of predicted riverine forest, mangrove, floodplain wetland and dry woodland in the lower Tana River and delta](outputs/final_map.png)

*Predicted class for each 60 m cell inside the study boundary, 2024. The map uses Sentinel-2 and radar, because EMIT could not see the whole area.*

## Main findings

The sensor comparison uses the EMIT scene of 16 October 2024 and 1,600 labelled points (400 per class) in 77 spatial blocks of 5 km. All scores are measured on places held out from training.

1. **The four classes can be separated well against the proxy labels.** A linear discriminant on EMIT alone reaches a macro F1 of 0.96 (90% interval 0.88-0.97).
2. **EMIT classifies better than Sentinel-2.** The macro F1 gain is 0.064 with a linear discriminant (90% interval 0.034-0.100) and 0.034 with a random forest (0.005-0.068).
3. **The gain comes from using the whole spectrum, not from one special narrow band.** When EMIT is averaged into Sentinel-2's bands, 30 of 36 separability tests show no clear difference from full EMIT.
4. **Mangrove is the easiest class to separate, using shortwave infrared near 1,300 and 1,600 nm.** Floodplain wetland and dry woodland are the hardest pair in any single band (Jeffries-Matusita 0.71 for EMIT and 0.49 for Sentinel-2, out of 2).
5. **Radar adds little to EMIT** (macro F1 0.959 with Sentinel-1, 0.957 without).

The labels are rules applied to existing maps, not field observations. These scores show agreement with those rules, not accuracy on the ground. See [Limits](#limits).

### Classification scores

| Inputs | Linear discriminant, macro F1 (90% interval) | Random forest, macro F1 (90% interval) |
|---|---|---|
| EMIT + radar | 0.959 (0.899-0.972) | 0.925 (0.873-0.943) |
| EMIT | 0.957 (0.883-0.971) | 0.920 (0.856-0.937) |
| Sentinel-2 + radar | 0.899 (0.842-0.932) | 0.900 (0.863-0.925) |
| Sentinel-2 simulated from EMIT | 0.895 (0.846-0.918) | 0.896 (0.841-0.912) |
| Sentinel-2 | 0.889 (0.829-0.919) | 0.879 (0.840-0.906) |

Macro F1 is the average of the per-class F1 scores; 1 is perfect.

![Share of each labelled class assigned to each predicted class](outputs/fig6_confusion.png)

### Separability by class pair

Median Jeffries-Matusita distance on held-out areas, from 0 (identical) to 2 (fully separable). "Best band" picks one band on half of the blocks and scores it on the other half. "Five components" uses several bands together.

| Pair | EMIT, best band | Sentinel-2, best band | EMIT, five components | Sentinel-2, five components |
|---|---|---|---|---|
| Riverine forest vs mangrove | 1.96 | 1.96 | 2.00 | 2.00 |
| Mangrove vs dry woodland | 1.95 | 1.99 | 2.00 | 2.00 |
| Mangrove vs floodplain wetland | 1.82 | 1.51 | 1.99 | 1.98 |
| Riverine forest vs dry woodland | 1.30 | 1.26 | 1.76 | 1.74 |
| Riverine forest vs floodplain wetland | 1.26 | 1.03 | 1.75 | 1.68 |
| Floodplain wetland vs dry woodland | 0.71 | 0.49 | 1.59 | 1.39 |

![Separability of each class pair for the three sensors](outputs/fig5_sensor_comparison.png)

### Final map

EMIT had no clear view of 46% of the vegetation in the original rectangle, and adding every other EMIT date still left gaps. The final map therefore uses a random forest on three seasons of Sentinel-2 plus Sentinel-1 radar. Only 0.2% of the vegetation inside the study boundary is now unmapped.

The map covers a boundary drawn around the river and delta, not a rectangle: land within 5 km of the main channel, plus the connected delta lowland below 15 m. It contains 93% of the land in the Tana River Delta Ramsar site. The 15 m limit was chosen by comparing limits with that site, so the match is a design choice, not an independent test.

| Class | Inside the study boundary (km²) | Of which in the Ramsar site (km²) |
|---|---|---|
| Riverine forest | 436 | 263 |
| Mangrove | 36 | 33 |
| Floodplain wetland | 319 | 232 |
| Dry woodland | 813 | 415 |
| Other grassland (not classified) | 333 | 250 |
| Other land cover and water | 165 | 100 |
| Vegetation with no data | 3 | 3 |
| **Total** | **2,105** | **1,295** |

These are pixel counts, not accuracy-adjusted estimates.

#### How reliable is it?

Scores are F1 on held-out 5 km blocks, against the proxy labels.

| Tested on | Points | Macro F1 | Riverine forest | Mangrove | Floodplain wetland | Dry woodland |
|---|---|---|---|---|---|---|
| All labelled points | 3,861 | 0.93 | 0.90 | 0.97 | 0.93 | 0.91 |
| Inside the study boundary | 2,848 | 0.79 | 0.93 | 0.97 | 0.94 | **0.33** |
| Inside the boundary, missed by EMIT | 486 | 0.73 | 0.90 | 0.77 | 0.91 | **0.33** |

- **Dry woodland is the weak class.** It is the largest class on the map, but only 53 labelled points fall inside the boundary, because the label rule needs land far from the river. Its low score there is itself uncertain, but do not rely on the dry woodland area.
- **The map and EMIT agree on 74% of the cells EMIT saw.** Agreement is lowest for cells mapped as floodplain wetland (47%).
- **Mangrove is mapped more widely than in Global Mangrove Watch 2020.** The map finds 72% of that dataset's mangrove, but only 49% of the mangrove mapped here appears in it.
- **"Riverine forest" means similar to the labelled riverine forest.** Some, such as the dense cover along the coast, is probably another type of forest or thicket.
- **Cropland, dry grassland, bare and built land are not classified,** because no class was defined for them.

### Comparison with published figures

![Mapped area of each class beside published figures](outputs/fig7_literature.png)

| Class | This map (km²) | Published (km²) |
|---|---|---|
| Riverine forest | 436 | 323 ([Land Use Plan 2014][lup]); 37 in about 71 separate patches ([KBA 6413][kba1]) |
| Mangrove | 36 | 84 ([Land Use Plan 2014][lup]); 25 inside this boundary ([Global Mangrove Watch 2020][gmw]) |
| Floodplain wetland | 319 | 508 floodplain grassland ([Land Use Plan 2014][lup]); about 670 seasonally flooded grassland ([KBA 6412][kba2]); over 300 flooded in non-extreme years ([Leauthaud et al. 2013][flood]) |
| Dry woodland | 813 | 400 thicket and scrub ([Land Use Plan 2014][lup]) |

Years, boundaries and class definitions differ, so only the general size is comparable. The Land Use Plan covers 2,250 km² and its figures come from a later project document that reproduces them.

- **Floodplain wetland** is close to the flood-extent study and below the grassland figures. Much of the difference may be the 333 km² of grassland left unclassified here.
- **Riverine forest** is above both published figures, which suggests this map includes other dense tree cover.
- **Mangrove** falls between the two published figures.
- **Dry woodland** is twice the published figure. The boundary here includes more dry land upstream, and this is also the least reliable class.

[lup]: https://cdn.climatepolicyradar.org/navigator/KEN/2016/enhancing-integrated-natural-resource-management-to-arrest-and-reverse-current-trends-in-biodiversity-loss-and-land-degradation-for-increased-ecosystem-services-in-the-tana-delta-kenya_095e3c2f56888b4b6759d1400d8e4640.pdf
[kba1]: https://www.keybiodiversityareas.org/site/factsheet/6413
[kba2]: https://www.keybiodiversityareas.org/site/factsheet/6412
[gmw]: https://doi.org/10.3390/rs14153657
[flood]: https://doi.org/10.5194/hess-17-3059-2013

## Method

| Step | What is done |
|---|---|
| Sampling area | 40.00-40.60 E, 2.75-1.80 S, on a 60 m grid in UTM 37S (EPSG:32737) |
| Map area | Within 5 km of the main channel, plus connected lowland below 15 m, smoothed |
| Labels | Rules on ESA WorldCover 2021, MERIT Hydro, JRC Global Surface Water and Landsat mangroves |
| EMIT date | The date with enough clear points in the most classes; 37 dates were checked |
| Sentinel-2 | Cloud-masked median, 45 days either side of the EMIT date, averaged to 60 m |
| Sentinel-1 | Dry-season and wet-season median backscatter, used only in classification |
| Separability | M-statistic, Bhattacharyya, Jeffries-Matusita and Transformed Divergence |
| Final map | A random forest on three seasons of Sentinel-2 plus Sentinel-1, trained on all labelled points and applied to trees, shrubs, wetland, mangrove and flood-prone grassland |
| Validation | Whole 5 km blocks are held out, so nearby pixels never sit in both training and test sets |

Label rules:

| Class | Rule |
|---|---|
| Riverine forest | Tree cover within 2 km of the main river and under 5 m above the nearest drainage |
| Mangrove | Mangrove in both WorldCover 2021 and the Landsat 2000 map |
| Floodplain wetland | Herbaceous wetland, or low-lying grassland that has been under water |
| Dry woodland | Trees or shrubs more than 5 km from the river and over 10 m above drainage |

## Run it

Install the packages and sign in to Earth Engine first, as described in the [main README](../../README.md#setup). Then give the notebook your Google Cloud project ID in one of two ways:

- set the `EE_PROJECT` environment variable, or
- save the ID in a file called `ee_project.txt` in this folder. Git ignores this file.

Open [tana_delta_separability.ipynb](tana_delta_separability.ipynb) and run all cells, or run this from this folder:

```
python -m nbconvert --to notebook --execute --inplace tana_delta_separability.ipynb
```

A full run takes about 20 minutes, or longer when Earth Engine is busy or your project is over its free quota. Results are saved to `outputs/`, replacing the files already there.

To try the code without an Earth Engine account, set `TANA_SOURCE=demo`. This uses invented data, writes to `outputs_demo/` and stamps every figure SYNTHETIC. The final map is skipped in this mode.

If you see "Caller does not have required permission to use project", the signed-in account cannot use that Cloud project. Check the project ID, or ask the project owner for the Service Usage Consumer role.

## Outputs

| File in `outputs/` | Contents |
|---|---|
| `final_map.png` | Predicted class inside the study boundary |
| `study_boundary.geojson` | The study boundary |
| `map_areas.csv` | Mapped area per class, in the boundary and in the Ramsar site |
| `map_validation.csv` | Held-out scores for the map model |
| `map_checks.csv` | Coverage, and agreement with EMIT and Global Mangrove Watch |
| `literature_comparison.csv`, `fig7_literature.png` | Mapped areas beside published figures |
| `fig1_map.png` | Labelled sample points over a Sentinel-2 false-colour image |
| `fig2_spectra.png` | Mean spectrum of each class |
| `fig3_emit_heatmap.png`, `fig4_s2_heatmap.png` | Separability at each wavelength |
| `fig5_sensor_comparison.png` | Held-out separability for each sensor |
| `fig6_confusion.png` | Confusion matrices |
| `emit_dates.csv` | Clear points per class on each EMIT date |
| `sample_sizes.csv` | Points and spatial blocks per class |
| `separability_by_band.csv` | Every metric at every band, with 90% intervals |
| `separability_held_out.csv` | Held-out separability scores |
| `sensor_differences.csv` | Paired differences between sensors |
| `classification.csv` | F1 scores for each input and model |

## Limits

- **Proxy labels.** No field data are used. WorldCover has its own errors, and mango or other tree crops may be labelled as riverine forest. WorldCover was itself made from Sentinel-1 and Sentinel-2, which may favour those sensors.
- **Few independent mangrove sites.** The 400 mangrove points sit in only 6 blocks, so mangrove scores rest on little independent evidence.
- **One EMIT date.** Flooding and leaf condition change through the year. `emit_dates.csv` lists other dates to try.
- **Large patches only.** EMIT cells are 60 m and labels need nearly pure cells, so narrow strips of riverine forest are left out.
- **Many tests.** The sensor comparisons are not corrected for multiple testing.
- **This area only.** The upper basin was not sampled, so do not apply these results there without testing.

The most useful next step is to check a sample of labelled and mapped points against field data or high-resolution imagery.
