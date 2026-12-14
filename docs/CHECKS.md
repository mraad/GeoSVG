# Check the data for each chapter

[Engine](ENGINE.md) · [Source build](../BUILD.md) · [Model comparison](../benchmark/README.md)

Use the [publication rules](LEAN.md#publication-rules) before you release a point map. Local previews can run without Lean.

The [spatial proof](LEAN.md#check-the-spatial-assignment) checks all 16 cell counts from exported rows. Keep the source checks below. Lean cannot identify a record that was missing from the export.

## Check sequence

1. Identify the unit of observation.
2. Check the time period.
3. Count the source records.
4. Count the unique IDs.
5. Check for missing dates and values.
6. Compare each caption with its map layer.
7. Check the limits of the conclusion.

Each case has a [claim list](../geosvg/facts.json). The plan references a claim by ID. The renderer inserts the reviewed text. A model cannot add a causal statement through a plan field. A person must still check the claim list and the labels in each template. The validator does not interpret arbitrary prose.

## Ohio

The [caption test](../test_engine.py) reconstructs all four approved sentences from annual counts, the road totals and the first route count. It checks both years and the full reporting period. The layer checks establish the route identity and road count. Run `.venv/bin/python -m unittest test_engine.TestMaps.test_ohio_captions` after a wording or data change. A wording change needs review even if the numbers stay the same. This test runs in the test suite. The renderer still uses the reviewed claim file.

<img src="../images/ohio.png" width="600" alt="A chart compares seven roads. State Route 41 has 20 severe crashes across five years.">

A record in `Adams_Crashes` represents one crash. A severe crash has a fatality or a suspected serious injury. Several people can have injuries in one crash. The database does not supply a traffic exposure measure for this comparison.

| Year | All crashes | Severe crashes |
| --- | ---: | ---: |
| 2020 | 561 | 28 |
| 2021 | 539 | 30 |
| 2022 | 466 | 24 |
| 2023 | 499 | 28 |
| 2024 | 418 | 36 |
| Total | 2,483 | 146 |

The first chapter compares the endpoints. The second chapter shows the severe counts. The third chapter uses the seven High Injury Network records in `Adams_Streets`. Their KSI values sum to 78. The fourth chapter shows 20 severe crashes for State Route 41 across **all five years**. A nearby crash marker alone cannot establish a road assignment.

The [exporter](../ohio/export.py) reads the crash year and severity. The [SVG builder](../ohio/build.py) uses a local equirectangular projection at 38.83° north. The engine checks the annual series and route totals. A source check rebuilds the silent SVG for comparison.

## North Sea

<img src="../images/northsea.png" width="600" alt="The Sleipner detail shows a discovery boundary and a well near two pipelines.">

The [exporter](../northsea/export.py) reads entry years in UTC. It uses a polar stereographic projection with true scale at 60° north. The display includes land areas and locations outside the North Sea.

| Measure | Expected value | Interpretation |
| --- | ---: | --- |
| Dated wells | 7,333 | The timeline can place these wells by entry year. |
| Undated wells | 1,966 | These wells appear in a separate chapter. |
| Dutch wells without entry dates | 1,910 | All Dutch records lack an entry date. |
| Discoveries | 1,684 | The display shows the source inventory. |
| Gas pipelines | 52 of 73 | The display does not establish construction dates. |

The source check verifies the selected well, the discovery and two pipeline relationships. Well 15/9-20 S lies within Sleipner Øst. A proximity link does not establish a physical connection. The offline check counts dated and undated points. It checks for two nearby paths. It cannot recover country codes from projected points.

## Naperville

<img src="../images/naperville.png" width="600" alt="A circle marks 100 metres around the flagged logger. The nearest Extreme segment lies outside the circle.">

Survey 0012 has seven logger readings on 17 June 2025. One logger reported a leak signal. The [exporter](../naperville/export.py) uses the logger locations because the survey has no matching area polygon. It projects the features to UTM zone 16N before it measures distance.

| Check | Result |
| --- | --- |
| High and Extreme segments | 397 + 438 = 835 |
| Segments within 100 m | Five Low, three Negligible and one Medium |
| Nearest Extreme segment | Approximately 131 m |
| Reports within 250 m | Five reports from July 2026 |
| Nearest dated report before the survey | Approximately 309 m |

The radii are analysis choices. The dates exclude all five nearby reports from evidence available on the survey date. The data do not identify the leak source.

The offline check counts SVG subpaths for the selected categories. These counts match segment counts in this snapshot. A multipart segment can produce several subpaths in a new export. Use source feature counts for a new snapshot.

## ERGIS

<img src="../images/ergis.png" width="600" alt="Two oil charts use different scales. Total reported oil rises and the fixed group total falls.">

The workshop dates are simulated. The [exporter](../ergis/export.py) checks 14 December 2026 through 13 March 2027. The regional filter uses polygon centroids. The distance test uses polygon boundaries and interiors in UTM zone 13N.

| Step | Count |
| --- | ---: |
| Regional lease IDs | 61 |
| Lease IDs within 5 km of company land | 17 |
| Distinct shapes for those IDs | 8 |
| Lease and well pairs | 21 |
| Unique well IDs | 8 |
| Wells with an oil value in all three years | 3 |

Eleven lease IDs refer to one well. The exporter selects unique well IDs before it sums production. It checks for one annual record per selected well and year when a record exists. A missing value remains missing. A reported zero counts as a value.

| Year | Reporting wells | All reporting wells | Same three wells |
| --- | ---: | ---: | ---: |
| 2023 | 3 | 46,672 | 46,672 |
| 2024 | 5 | 307,994 | 38,376 |
| 2025 | 8 | 608,847 | 32,781 |

The charts have separate scales. Use the table for numerical comparison. The volume unit is unknown. The 2025 record may cover only part of the year. The totals apply to wells. The procedure does not allocate production to leases.

## Check an original database

The check requires the DuckDB command line and the spatial extension. Use only trusted source files. The original exporters contain fixed SQL for specific schemas. The engine runs the exporter in a temporary directory. It compares the result with the reviewed map. For North Sea, it keeps the published coastline.

1. Select the database for one case.
2. Run the check with its absolute path.

   ```sh
   .venv/bin/python -m geosvg generate --prompt "North Sea missing dates" \
     --database /data/NorthSea.ddb --output output/checked.html
   ```

3. Check the exit status.
4. Inspect the captions in the new map.

All four local exports matched the reviewed maps during the December 2026 test. A match checks the exported display fields. It cannot establish that every source column is unchanged.

## Release checks

- Keep source databases, intermediate exports and generated point maps outside the release.
- Check the rights for each data source before distributing new records or geometry. The project files do not establish redistribution rights for the local snapshots.
- Inspect the HTML payload. An offline player contains its display coordinates and values.
- Keep the original film when a new model changes the plan.
- Record each change to the source period, unit or population.
