# Generate a GeoSVG map

[Project](../README.md) · [Data checks](CHECKS.md) · [Point data](POINTS.md) · [MCP](MCP.md)

## Purpose

Use the engine to make a new cut of a published map. You can change the time for each chapter. You can change the music. The renderer keeps the map geometry, camera instructions, chart type and chapter order for each case.

<img src="../images/northsea.png" width="620" alt="The final North Sea chapter shows Sleipner Øst. Two gas lines pass near the well.">

The North Sea map uses four views. The first view shows dated wells. The second view adds wells with no date. The third view shows the pipeline inventory. The fourth view shows the local relationship at Sleipner Øst.

## Prepare the environment

The tested computer used Python 3.13.7 on macOS. The examples use a POSIX shell. Run each command from the root of this repository. Python must have permission to create temporary files.

1. Create the environment.

   ```sh
   python3.13 -m venv .venv
   ```

2. Install the packages in [requirements.txt](../requirements.txt).

   ```sh
   .venv/bin/python -m pip install -r requirements.txt
   ```

3. Run the tests.

   ```sh
   .venv/bin/python -m unittest -v
   ```

The tests use a temporary database and a local MCP subprocess. They do not need the source files. NumPy creates the score. The imageio-ffmpeg package supplies the encoder. Only the video procedure and browser tests need Chromium.

## Select a map

Use a dataset name to select a published map. Use a topic to select the chapter that needs more time. The following words appear in chapter order.

| Case | Chapter 1 | Chapter 2 | Chapter 3 | Chapter 4 |
| --- | --- | --- | --- | --- |
| `ohio` | crash | severe | network | route 41 |
| `northsea` | exploration | missing | pipeline | Sleipner |
| `naperville` | pipe risk | logger | radius | break |
| `ergis` | lease | company land | well links | oil |
| `points` | records | coordinate | duplicate | unique |

The planner converts the prompt to lower case. Most topics match parts of words. The oil topic must start a word. “Oilfields” selects ERGIS. “Soil samples” does not. Use an explicit dataset name when the topic is ambiguous. For example, “wells” alone does not select a case. “North Sea wells” selects the North Sea map. A name takes priority over a topic. A request for multiple named maps fails.

This is a limited natural-language interface. The planner cannot run a new spatial query from an arbitrary sentence. It does not interpret negation. Use a positive request. Inspect the selected case and chapter times in the JSON response.

## Generate an offline map

1. Choose an unused HTML file name.
2. Run the generator.

   ```sh
   .venv/bin/python -m geosvg generate \
     --prompt "Show North Sea exploration and highlight missing dates" \
     --duration 45 --output output/history.html
   ```

3. Check the `case` field in the response.
4. Open the HTML file in a browser.
5. Select the chapter for undated wells.
6. Check the count of 1,966 wells.
7. Select **Play**.

The HTML file contains the SVG, the player code, the display data and the MP3 score. The browser uses the audio time to draw each frame. A chapter button shows a settled view when playback is paused. During playback the button moves to the start of the chapter.

## Command options

| Option | Input | Effect |
| --- | --- | --- |
| `--prompt` | Required text, 1 to 500 characters | Selects a map and identifies topics. |
| `--output` | Required path ending in `.html` | Creates the parent directory if necessary. An existing file stops the build. |
| `--case` | A case from the table | Resolves an ambiguous topic. The prompt must agree with the case. |
| `--duration` | Integer from 32 to 48 | Sets the total time in seconds. The default is 40. |
| `--table` | Exact table name | Selects a [discovered point table](LIVE.md). |
| `--geocowork` | No value | Reads the local GeoCowork MCP service. |
| `--prove-spatial` | No value | Checks [ID counting and cell assignment](LEAN.md#check-the-spatial-assignment) plus the peak and share. Use a local DuckDB file with up to 64 valid rows. The proof includes relative positions. The response includes [the file hash](LEAN.md#match-a-proof-to-a-duckdb-file) in `snapshot_sha256`. |
| `--prove` | No value | Requires a [Lean proof of the peak and share](LEAN.md#make-a-map-with-a-required-proof) for a point grid. |
| `--live` | No value | Requests a new low-reasoning Qwen4 plan through the tunnel. |
| `--high-reasoning` | No value | Selects high reasoning with `--live` for a complex relationship. |
| `--narrate` | No value | Adds speech on macOS and subtitles to video. |
| `--database` | Local DuckDB path | Checks a published case against its source or supplies a new point table. |
| `--qwen4-low` | No value | Replays a saved 40-second Qwen4 plan. |
| `--plan` | JSON file | Specifies the exact order, duration and chord for each shot. |
| `--video` | No value | Creates an MP4 beside the HTML file. |

The standard planner starts each shot at eight seconds. It assigns the remaining seconds one at a time. A selected topic has a two-second advantage. Each shot stops at 12 seconds. All shots have the same duration at the two limits.

## Check a live plan

1. Start the [remote server and tunnel](LIVE.md#make-the-film).
2. Request a plan for a complex relationship.

   ```sh
   .venv/bin/python -m geosvg generate --live --high-reasoning \
     --prompt "Naperville pipe risk and survey dates" --output output/survey.html
   ```

3. Read the `planner` value in the response.
4. Check the `attempts` value.
5. Read each entry in `errors`.

| Planner | Meaning |
| --- | --- |
| `live-qwen4-low` | Qwen4 returned a valid plan with the standard live setting. |
| `live-qwen4-high` | Qwen4 returned a valid plan with high reasoning. |
| `offline-fallback` | The local planner assigned the time and music after a live failure. |

The [request schema](../geosvg/plans.py) requires a JSON array of four items. Each item has a known fact ID, an integer duration and four integer notes. The schema lists the available IDs in alphabetical order. It does not supply their correct sequence. The local validator checks the layer order, duration total, note range and strict note order. It rejects extra fields. Live mode rejects Markdown fences. The saved plan reader still accepts one complete JSON fence for the original benchmark.

The second request includes the failed check. The model must generate a complete replacement. A connection error or an HTTP failure selects the offline planner immediately. Two invalid responses also select it. The engine validates the offline plan before rendering. Invalid source data, an explicit invalid plan and a failed render still stop the command. The engine does not silently replace user plans.

See the [measured results](../benchmark/RELIABILITY.md) for the difference between first attempts, retries and fallback.

## Use a saved Qwen4 plan

1. Generate the Naperville map.

   ```sh
   .venv/bin/python -m geosvg generate --prompt Naperville --qwen4-low --output output/naperville-low.html
   ```

2. Check for `"planner": "saved-qwen4-low"` in the response.
3. Open `output/naperville-low.html`.
4. Select **Pipe risk**.
5. Check that the caption gives nine segments within 100 m.

The option replays a [saved BF16 draft](../benchmark/q4-low.jsonl). It needs no model server. The prompt selects the case. The saved plan fixes the timing and chords. Use 40 seconds. Omit `--plan`. The four published maps use the existing display data. The point case requires a database that matches the [USDA source description and counts](../benchmark/usda.json).

The reader accepts plain JSON or one complete JSON code block. The engine checks every fact ID, duration and chord. A failed check stops the build. Review the result against the [data checks](CHECKS.md). The [visual test](../benchmark/QWEN4.md#visual-findings) missed a radius error.

## Supply a plan

A shot is one timed chapter. Each shot refers to a fact in [facts.json](../geosvg/facts.json). The order of the claim keys matches the order of the layers. The renderer supplies the caption from that file. A plan cannot change a number, date, location or unit in a caption.

1. Save this array as `northsea-plan.json`.

   ```json
   [
     {"fact":"dated",   "seconds":10, "chord":[36,43,51,60]},
     {"fact":"unknown", "seconds":12, "chord":[39,46,54,63]},
     {"fact":"gas",     "seconds":10, "chord":[42,49,57,66]},
     {"fact":"near",    "seconds":8,  "chord":[45,52,60,69]}
   ]
   ```

2. Render the plan.

   ```sh
   .venv/bin/python -m geosvg generate --prompt "North Sea" \
     --plan northsea-plan.json --output output/planned.html
   ```

3. Compare the four captions with the claim list.
4. Check the last chapter at 32 seconds.

Omit `--plan` to use the standard planner. A file that contains JSON `null` stops generation. It cannot select the standard planner. The plan must have one item per claim. Rendering requires one layer and one shot per item. A mismatch stops generation before audio or output files are written.

The saved Qwen4 point plan requires the USDA duplicate count and unique ID chapters. A proof requires grid chapters. The engine rejects `--qwen4-low` with either proof option before it reads the point table. Use the standard planner or `--live` for a grid proof.

The validator accepts exactly four items. Each item has exactly three fields. The notes are whole MIDI numbers from 36 to 72. Each note must be higher than the previous note. The sum of the four durations must equal the requested duration. The engine rejects a free-text caption, a repeated ID or a fact in the wrong chapter.

The original `direction.json` files include additional layout fields. Keep those files separate from input plans. The [benchmark runner](../benchmark/README.md) produces candidate plans in the new format.

## Make a film

1. Install Chromium.

   ```sh
   .venv/bin/python -m playwright install chromium
   ```

2. Test the four original map templates.

   ```sh
   .venv/bin/python smoke.py
   ```

3. Create the HTML file and its MP4 copy.

   ```sh
   .venv/bin/python -m geosvg generate --prompt "Compare ERGIS oil reports" \
     --output output/oil.html --video
   ```

4. Open `output/oil.mp4`.
5. Check the final chart against the table in `output/oil.html`.

The renderer tests playback and navigation. It draws 20 frames per second at 1280 × 720 pixels. It encodes H.264 video and AAC audio. A 40-second film contains 800 frames. The MP4 omits the controls and inspection table. The player retains both.

## File flow

| File | Function |
| --- | --- |
| [engine.py](../geosvg/engine.py) | Selects a case, reads the published map, validates the plan and packages the new player. |
| [checks.py](../geosvg/checks.py) | Checks measures in the embedded display data. |
| [points.py](../geosvg/points.py) | Reads a point table and counts unique IDs. |
| [points.html](../geosvg/points.html) | Draws a longitude and latitude plot. |
| [score.py](../ohio/v2/score.py) | Synthesizes stereo audio at 48 kHz. |
| [render.py](../ohio/v2/render.py) | Captures Chromium frames and starts FFmpeg. |

The engine matches each published HTML file to its template before extracting data. It checks the saved shots against the reviewed direction. It puts the new direction and audio in a temporary directory. The original films and scores stay in place.

## Correct a failure

| Message or symptom | Action |
| --- | --- |
| More than one case matches | Add one dataset name to the prompt. |
| Expected fact | Use the fact for that chapter. |
| Duration differs | Set the duration to the sum of the shot times. |
| File exists | Choose a new output path. |
| Template mismatch | Rebuild the original player from its reviewed source. |
| Source differs | Compare the new export with the original snapshot. |
| Chromium executable missing | Install Chromium in the active environment. |
| No point table matches | Check the [point table contract](POINTS.md). |

Stop the release if a source check fails. Review the changed measures before updating a caption or an expected value.
