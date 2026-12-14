# Count unique locations in a point table

[Engine](ENGINE.md) · [Point query](../geosvg/points.py) · [Point player](../geosvg/points.html)

## Test question

How many site IDs remain after a coordinate check and a count of repeated records?

The fifth test used the local USDA recreation database. A site can have several activity rows. A row count can overstate the number of sites. The test used the table `Recreation_Area_Activities` and the key `recareaid`. No source record or coordinate from this test is included in the repository.

## Input contract

Select one base table in the main schema with [discovery](LIVE.md). Supply `--table` if several tables match. The engine reads the database in read-only mode. It disables external file access for the point query. Use a trusted DuckDB file.

| Column | Requirement |
| --- | --- |
| `recareaid`, `site_id`, `site_use_id`, `objectid` or `id` in priority order | One stable ID field. A null or blank ID excludes the row. |
| `longitude` | A number or numeric string from −180 through 180 degrees. |
| `latitude` | A number or numeric string from −90 through 90 degrees. |

The engine also accepts `lon` and `lat`, or `lng` and `lat`. See the [grid rules](LIVE.md#read-the-map) for unique object IDs.

The query groups the rows by ID. It excludes rows with invalid positions from the map. It retains the input count. It stops if a valid ID has two different valid positions. It stops above 100,000 ID groups. Two IDs can have the same position.

The plot uses longitude and latitude on linear axes. Use geographic coordinates in degrees. A range check cannot confirm the coordinate reference system. Do not use the plot for a distance measurement. It does not wrap the map at the antimeridian.

## Assign a point to a cell

The query converts coordinates to DuckDB `DOUBLE` values. Python converts each stored value to its exact integer ratio. All denominators on one axis are powers of two. The largest denominator therefore gives a common scale. Subtract the minimum scaled value to get each offset. The maximum offset is the span.

For each axis, the index is `min(3, (4 * offset) // span)`. The two slashes mean integer division. An internal edge belongs to the next cell. The upper endpoint belongs to the last cell. The grid requires a positive span on both axes. This rule applies to all point grids, including the story suggestion command.

For example, a longitude just below 0.5 on a grid from −1 to 1 belongs in column C. The old subtraction could round the offset up to 1.5 and put the point in D. Integer offsets preserve the distinction between those stored values. They cannot restore precision lost before the conversion to `DOUBLE`. A display label can still round both values to the same text.

See the [spatial check](LEAN.md#check-the-spatial-assignment) for the independent Lean calculation.

## Make a test database

This small example uses invented values. It needs the Python packages from the [setup procedure](ENGINE.md#prepare-the-environment).

1. Create a new example file.

   ```sh
   .venv/bin/python - <<'PY'
   from pathlib import Path
   import duckdb
   path = Path("output/example.ddb")
   path.parent.mkdir(exist_ok=True)
   if path.exists():
       raise FileExistsError(path)
   with duckdb.connect(str(path)) as db:
       db.execute("create table sites(site_id int, longitude double, latitude double)")
       db.execute("insert into sites values (1,-91,38),(1,-91,38),(2,-90,39),(3,-89,95)")
   PY
   ```

2. Generate the map.

   ```sh
   .venv/bin/python -m geosvg generate --case points \
     --prompt "Compare duplicate records and unique IDs" \
     --database output/example.ddb --output output/example.html
   ```

3. Open `output/example.html`.
4. Expand **Inspect the counts**.
5. Check for four input rows.
6. Check for three valid rows.
7. Check for two unique IDs.

## Fifth test results

| Chapter | Local result | Meaning |
| --- | ---: | --- |
| Input rows | 20,001 | Each row describes a recreation activity record. |
| Position check | 20,000 | One row failed the coordinate check. |
| Repeated IDs | 14,399 | These are additional valid rows after the first row for each ID. |
| Unique IDs | 5,601 | Each retained ID contributes one point. |

The original table had 5,602 distinct IDs. One ID had no valid position. The count of additional rows equals 20,000 minus 5,601. Repeated IDs can describe different activities. The result does not establish a duplicate data error.

The first chapter uses larger circles for IDs with more rows. The third chapter highlights IDs with multiple rows. Its number counts additional rows. The last chapter gives each valid ID the same symbol size.

The local test produced an offline player and a 40-second film. The video had 800 frames. The H.264 video and AAC audio each ran for 40 seconds. The test checked all four chapter buttons in Chromium.

## Human work and limits

The developer inspected the schema before building the point reader. The developer selected the ID, the coordinate fields and the four measures. The run required no edits to the source records or generated captions. This was a first test on a fifth dataset. A blind test on another schema remains open.

The output contains positions, row counts and the source table name. Keep it local until the data owner permits distribution.
