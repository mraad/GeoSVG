# Make a narrated point map

[Setup](ENGINE.md#prepare-the-environment) · [Point checks](POINTS.md) · [MCP](MCP.md) · [Qwen4 server](../benchmark/QWEN4.md)

## Read the map

The first chapter counts input records. The second chapter counts records with valid positions. For a table with unique valid `objectid` or `id` values and a span on both axes, the third chapter shades occupied cells. The last chapter shades each cell with the highest count. Other tables use the repeated ID and unique ID chapters.

<img src="../images/grid.png" width="640" alt="The example has 80 invented sites. Shading covers 15 cells. The southeast cell has no sites.">

The grid has four rows and four columns. Its edges follow the minimum and maximum valid coordinates. A point on an internal edge goes to the east or north cell. The last cell includes the maximum coordinate. Each ID counts once. Two IDs can share a position.

A different grid can give a different result. A count depends on the area surveyed. An empty cell can mean that no one surveyed that area. Check the survey boundary before you assign a field crew.

## Find a table

1. Complete the [setup](ENGINE.md#prepare-the-environment).
2. Set the path to a trusted local database.

   ```sh
   DB=/path/to/inventory.ddb
   ```

3. List the available tables.

   ```sh
   .venv/bin/python -m geosvg discover --database "$DB"
   ```

4. Select a table name from the result.
5. Check the ID field.
6. Confirm that the coordinates use degrees.

Discovery reads the main schema. It suggests three questions per table from the column names. Generation checks the rows. The checks can select a different chapter sequence if IDs repeat or a coordinate axis has no span. The engine supports the point analyses above. It cannot infer a survey boundary or join arbitrary tables.

For example, discovery suggests a peak for the [sample table](../proof/demo.sql) because it has an `id` column. ID 5 occurs twice. Standard generation shows the repeated ID count. Use [the proof procedure](LEAN.md#check-the-spatial-assignment) for a grid that counts each ID once.

The pitch command reuses occupied cells from point analysis. It sets all other counts to zero. If analysis supplied only positions, the command computes the grid from those positions. Both paths require a span on both axes.

## Use GeoCowork

1. Start the trusted GeoCowork MCP server with the inventory database.
2. Set its local port if it differs from 8787.

   ```sh
   export GEOSVG_COWORK_PORT=18878
   ```

3. List the tables through the server.

   ```sh
   .venv/bin/python -m geosvg discover --geocowork
   ```

GeoSVG calls `run_query` on the loopback address at `/mcp/`. It sends a schema query and a grouped point query. The prompt cannot supply SQL. The client requests up to 10,000 rows per query. It rejects truncated results. Use the local file for larger tables.

## Make the film

1. Start the [BF16 server](../benchmark/QWEN4.md) on gc6.
2. Open the tunnel in a separate terminal.

   ```sh
   ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:18445:127.0.0.1:18445 gc6
   ```

3. Check the model name and revision.

   ```sh
   curl -fsS http://127.0.0.1:18445/v1/models
   ```

4. Run the generator.

   ```sh
   .venv/bin/python -m geosvg generate --geocowork --table MUTCDSigns \
     --prompt "Which grid cells contain the most records?" \
     --duration 45 --live --narrate --video --output output/signs.html
   ```

5. Open `output/signs.html` in a browser.
6. Select **Inspect the counts**.
7. Play `output/signs.mp4` with English subtitles enabled.

Use `--database "$DB"` in place of `--geocowork` for a local file. Omit `--live` for offline planning. Live planning sends the question, layer names and claims to the model alias `geosvg`. Qwen4 selects durations and chords. The validator rejects unknown facts, extra text, incorrect totals and invalid notes. Check the [planner status](ENGINE.md#check-a-live-plan) for a retry or offline fallback.

Narration requires macOS with the Samantha voice. The mixer reads each caption at 165 words per minute. Speech starts half a second after each chapter starts. The mixer lowers the music level and checks the speech length. A silent or long clip stops the build. The player displays the caption. The MP4 also carries a selectable subtitle track.

## Ask for a story suggestion

Use this separate command when a grid comparison can help a reader. The command uses high reasoning. It sends 16 counts to the server. File names, table names, IDs and coordinates stay local. Counts can still reveal information about a small group. Check the data policy before you send them.

1. Start the server and tunnel as described above.
2. Request a suggestion for one discovered table.

   ```sh
   .venv/bin/python -m geosvg pitch --database "$DB" --table MUTCDSigns
   ```

3. Locate the reported cell on the grid.
4. Check the proposed headline against the plot.
5. Inspect the suggested follow-up check.
6. Remove any claim that the source cannot support.

Columns A through D run from west to east. Rows 1 through 4 run from south to north. A1 is the southwest corner. D4 is the northeast corner. The query counts each valid ID once. The command uses this grid even when the standard film shows repeated IDs. Both axes must have a positive span.

The response includes `verified_peak` and a locally calculated `verified_headline`. The headline gives the share as a count out of all mapped IDs. It identifies ties. Use `unreviewed_draft` only as a writing suggestion. The model can select the correct cell and still describe a different corner of the map. The checker accepts any cell tied for the highest count. It also checks the exact count. A mismatch stops the command. A high count alone cannot establish density, risk, causation or a change over time. The command leaves the draft out of the player and narration. A failed suggestion has no offline replacement.

## Check the result

1. Check the four settled frames.

   ```sh
   .venv/bin/python -m geosvg.review output/signs.html
   ```

2. Request a model review if the frames can go to gc6.

   ```sh
   .venv/bin/python -m geosvg.review output/signs.html --live
   ```

3. Compare each proposed correction with the source counts.
4. Close the tunnel.
5. Stop the server you started on gc6.

Use trusted local players only. The checker reports clipped text, intersecting text boxes and low contrast against the full 1280 by 720 background rectangle. It uses the page background if no full rectangle exists. It skips rectangles inside clip paths. It uses a ratio of 3 for text at least 24 pixels high and 4.5 for smaller text. It exits with a failure if a frame has no labels or a check reports a problem. It does not inspect every animation frame or the color under each label. Live review sends four screenshots and their captions. Model advice cannot modify the facts.

## Sixth database trial

GeoCowork returned five tables. The operator selected `MUTCDSigns`. The first live plan passed without edits. The four chapters lasted 11, 11, 11 and 12 seconds. The render produced 900 frames at 20 frames per second.

| Check | Result |
| --- | --- |
| Local and MCP point lists | Identical |
| Input and mapped rows | 104 each |
| Occupied cells | 10 of 16 |
| Northeast cell | 22 records |
| Manual plan or count edits | 0 |
| Visual revision | 1 pass to clarify shading, legend and table label |

The visual reviewer estimated 12 occupied cells. A separate DuckDB grouping confirmed 10. The revised map shades each occupied cell. The operator kept the original plan. This trial measured edits after generation. It excludes development time. The source file, point coordinates and film stay outside Git.
