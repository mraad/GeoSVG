# Connect GeoSVG to a local GIS agent

[Engine](ENGINE.md) · [Server code](../geosvg/server.py) · [Transport test](../test_engine.py)

## Interface

The server exposes two Model Context Protocol (MCP) tools over standard input and output. Use `discover_stories` to list point tables. Use `create_story` to make a map. The client starts the Python process. The server writes a local HTML file. It returns a file path, the case name, the source description and the four shots.

Use this process beside an existing geospatial MCP server. The GIS server can answer a source question. GeoSVG can show a supported map. Set `GEOSVG_POINTS=geocowork` to read grouped points through [GeoCowork](LIVE.md#use-geocowork). Set `GEOSVG_COWORK_PORT` to the local server port. Pass a table name in `table`. The optional flags `live`, `narrate` and `video` default to false. The movie uses the HTML file name with the extension `.mp4`.

## Configure the client

1. Complete the [environment setup](ENGINE.md#prepare-the-environment).
2. Find the absolute path of the repository.
3. Replace `/work/GeoSVG` in the example with that path.
4. Add the server entry to the local client configuration.

   ```json
   {
     "mcpServers": {
       "geosvg": {
         "command": "/work/GeoSVG/.venv/bin/python",
         "args": ["-m", "geosvg.server"],
         "env": {
           "PYTHONPATH": "/work/GeoSVG",
           "GEOSVG_OUTPUT": "/work/GeoSVG/output"
         }
       }
     }
   }
   ```

5. Restart the client.
6. Check the tool list for `create_story`.

The example uses a client that accepts `mcpServers` JSON. Other clients can use the same executable, arguments and environment variables. The process needs write access to the output directory.

## Call the tool

1. Send this argument object to `create_story`.

   ```json
   {"prompt":"Show ERGIS oil coverage","duration":40}
   ```

2. Check that the response identifies `ergis`.
3. Open the path in `file`.
4. Select **Oil volumes**.
5. Compare the reporting groups.

The duration is optional. The default is 40 seconds. The valid range is 32 to 48 seconds. Each call uses a unique file name. The client cannot supply an output path, a database path, executable code or SQL through the tool arguments.

## Require a grid proof

Set `GEOSVG_POINTS` to the [demonstration database](LEAN.md#run-the-pilot). The server process needs Lean on its path.

1. Send `{"prompt":"Which cell has the most records?","table":"sites","prove":true}` to `create_story`.
2. Check the response for `"proof":"lean-peak-share"`.
3. Open the returned HTML file.
4. Follow the [download procedure](LEAN.md#make-a-map-with-a-required-proof).

For a [spatial proof](LEAN.md#check-the-spatial-assignment), send `{"prompt":"Which cell has the most records?","table":"sites","prove_spatial":true}` to `create_story`. Check for `"proof":"lean-spatial-peak-share"`. Use a closed local DuckDB file. Save `snapshot_sha256` from the response for the [snapshot check](LEAN.md#match-a-proof-to-a-duckdb-file). The download includes ID ranks and relative positions for up to 64 valid rows. Use the aggregate option when these details must stay out of the proof.

## Request a live plan

1. Start the [Qwen4 tunnel](LIVE.md#make-the-film) on the host that runs GeoSVG.
2. Send `{"prompt":"Naperville pipe risk","live":true}` to `create_story`.
3. Check [the planner status](ENGINE.md#check-a-live-plan) before you use the output.

Add `"high_reasoning":true` for a complex spatial relationship. This option requires `"live":true`. Leave `qwen4_low` off for a live request. The [pitch command](LIVE.md#ask-for-a-story-suggestion) is a separate CLI experiment.

## Use a saved Qwen4 plan

Send `{"prompt":"Naperville","qwen4_low":true}` to `create_story`. The response identifies the planner as `saved-qwen4-low`. This option uses a [saved 40-second plan](ENGINE.md#use-a-saved-qwen4-plan). Omit the option to keep the standard planner.

## Enable one local point database

1. Check the [input columns](POINTS.md#input-contract).
2. Set `GEOSVG_POINTS` in the server environment to the absolute path of a trusted DuckDB file.
3. Restart the server.
4. Send `{"prompt":"Show duplicate records and unique IDs"}` to the tool.
5. Inspect the counts below the map.

Leave this variable unset to disable point generation. The four published maps remain available. The tool does not upload the file. A client on another computer cannot open a local path without a separate file transfer.

## Test the connection

Run the client test from the repository root.

```sh
.venv/bin/python -m unittest -v test_engine.TestMaps.test_stdio
```

The test starts a real stdio server. It requests an ERGIS file. It checks for the file. It sends an invalid duration of 500 seconds. It checks that the server rejects that request without writing a second file.

## Check the result with gait-duckdb

The local integration test used two stdio processes. The client sent a read-only query to gait-duckdb. It then requested a point map from GeoSVG. Both processes used the same recreation database. The client compared the returned counts.

1. Start gait-duckdb with the recreation file in read-only mode.
2. Send this SQL to its `execute_query` tool.

   ```sql
   SELECT count(*) AS valid_rows, count(DISTINCT recareaid) AS ids
   FROM Recreation_Area_Activities
   WHERE recareaid IS NOT NULL
     AND try_cast(longitude AS DOUBLE) BETWEEN -180 AND 180
     AND try_cast(latitude AS DOUBLE) BETWEEN -90 AND 90
   ```

3. Set `GEOSVG_POINTS` to the same file for the GeoSVG server.
4. Request a map with the prompt `Compare duplicate records and unique IDs`.
5. Compare `valid_rows` with the second caption.
6. Compare `ids` with the fourth caption.

Both tools reported 20,000 valid rows and 5,601 unique IDs. This query applies to the integer key in the test file. For a text key, exclude blank IDs as well.
