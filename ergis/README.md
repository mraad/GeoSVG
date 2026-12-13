# ERGIS · A 90-day lease window

[Watch the 42-second film](ergis.mp4) · [Open the offline atlas](ergis.html) · [Listen to the score](score.m4a)

Press Play or select a chapter. Expand **Inspect the 17 lease IDs and eight linked wells** beneath the controls for the dates, lessees, distances, recorded acres, well links and annual oil values. L and W labels are display IDs. Lease numbers follow the full regional list in expiration order.

## What the maps show

The source is a workshop copy of ERGIS.ddb. The project’s demo_fixups.sql shifts dates. This scenario uses the stored expiration_date_current field for the 90 days after December 13, 2026. It does not use the stored countdown or predict real expirations.

1. **Regional window.** Of 1,275 distinct competitor land IDs expiring across the database during this window, 61 have polygon centroids inside 104.5°W–102°W and 47°N–49°N. I chose this area for its mix of overlapping and nearby leases. Dots mark centroids. Some records share a footprint, leaving 25 distinct regional shapes.
2. **Proximity.** The 5 km search distance is an illustrative choice. The exporter measures minimum polygon distance in WGS 84 / UTM zone 13N. It searches a wider company inventory including acreage held by production without an expiry, excluding known future effective dates and past expirations. Seventeen competitor IDs qualify across eight shapes. Eleven touch or overlap company land. The close-up shows those eleven outlines and their shared well. Acreage can overlap or be missing.
3. **Well links.** The 17 IDs yield 21 distinct lease–well pairs but only eight unique well identifiers (UWIs). A lease may reference multiple wells. The exporter filters production to unique UWIs before aggregating by UWI and year. Production describes the linked wells. The analysis does not allocate it to individual leases.
4. **Coverage.** The bars use separate scales to make each series legible. The source does not state volume units. No selected well has a reported gas volume. Missing values are excluded. Even a reported 2025 figure may cover only part of the year.

| Year | Wells reporting oil | Sum of available values | Same three wells |
|---|---:|---:|---:|
| 2023 | 3 | 46,672 | 46,672 |
| 2024 | 5 | 307,994 | 38,376 |
| 2025 | 8 | 608,847 | 32,781 |

See the [model draft](draft.json) and the [reviewed plan](direction.json) for the changes to the text, timing and music.

See the [build notes](../BUILD.md) for prerequisites and commands.
