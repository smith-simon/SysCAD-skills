# Separation and Washing Models

## Mass Separation Models

| Model | Description | Link |
|-------|-------------|------|
| Thickener | Separates solids/liquids; user sets underflow solids fraction and overflow solids conc | https://help.syscad.net/Thickener |
| Thickener2 | Two-zone thickener; calculated UF or user/demand-driven UF depending on mode | https://help.syscad.net/Thickener_2 |
| Classifier | Mixes feed and splits to underflow/overflow based on user configuration | https://help.syscad.net/Classifier |
| Washer | Thickener with mixing efficiency setting | https://help.syscad.net/Washer |
| Underflow Washer | Thickener with underflow wash efficiency | https://help.syscad.net/Underflow_Washer |
| CCD Washers | Single model simulating a complete counter-current decantation circuit | https://help.syscad.net/Washers_(CCD) |
| Filter Press | Separates solids and liquids; user sets cake moisture and wash efficiency | https://help.syscad.net/Filter_Press |
| Drum Filter | Filter with wash water; user sets liquid in cake and wash bypass | https://help.syscad.net/Drum_Filter |
| Belt Filter | Belt filter with counter-current wash stages | https://help.syscad.net/Belt_Filter |
| Centrifuge (Disk) | User defines cake moisture and filtrate solids | https://help.syscad.net/Disk_Centrifuge |
| Centrifuge (Batch) | Emulates batch washing in up to 2 stages | https://help.syscad.net/Batch_Centrifuge |
| Hydrocyclone | Classifies feed by cut point, efficiency curve, or empirical models | https://help.syscad.net/Hydrocyclone |
| General Separator | Flexible solid-liquid split using Solid-Liquid Separator sub-model | https://help.syscad.net/General_Separator |
| Flotation Cell | Recovery to concentrate by species, element, or size distribution | https://help.syscad.net/Flotation_Cell |
| Solids Recovery Unit | Float/sink/magnetic separation; recovery by species or size data | https://help.syscad.net/Solids_Recovery_Unit |

Washer configuration includes wash efficiency (0–1) and underflow solids
fraction; its products are washed underflow and PLS overflow. A General
Separator uses solid/liquid split fractions and produces overflow and
underflow. A filter press produces moist cake and filtrate.
CCD Washers can specify stages and stage wash efficiency; outputs include
washed cake and overflow PLS. Verify active fields in the installed model.

---

## Thickeners And Filters

Separate requested underflow solids/cake moisture, achieved composition,
overflow/filtrate solids and actual liquid/solid flows. Check attainability
with available feed, entrainment and washing; examine makeup/discard/reaction
effects before declaring a mass-balance defect. Reagent dose is a separate
control path from native separation performance unless explicitly modelled.

[Thickener 2](https://help.syscad.net/Thickener_2) represents mud-bed and clarified
liquid volumes. It still has required underflow/overflow solids specifications.
In Dynamic, its operating modes distinguish calculated UF to maintain bed
level from user-specified UF or pipe demand. Do not describe density as a free
calculated outcome independent of the chosen specifications and initial state.

Check whether a filter/thickener adapter owns its demand or monitors native
demand. Common supply must account for effective commanded demand, not a
starved delivered flow. Validate concentration and routing before writes.
