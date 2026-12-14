# Test structured Qwen4 plans and story suggestions

[Engine](../docs/ENGINE.md#check-a-live-plan) · [CLI procedure](../docs/LIVE.md) · [Original experiment](QWEN4.md) · [Trial runner](reliability.py)

## What changed

The live planner uses Qwen4-35B-A3B BF16 with low reasoning. The client requests a strict JSON schema. The validator still checks each fact against its layer. The model can choose the timing and music. It cannot write a new caption into the plan.

<img src="images/naperville-q4.png" width="620" alt="Naperville shows the search radius in the third chapter. The pipe network appears first.">

This frame comes from the original Naperville example. Both Qwen3 models placed the survey before the pipe network. The new Qwen4 trials put the network first. The renderer reads the approved captions after validation.

## Two warmed passes

The December 14, 2026 run used the [pinned BF16 server](QWEN4.md#run-the-server) on gc6. The model revision was `c93e56b88723044caa5fb44d752795e41f7a0cc8`. The client used temperature zero and a limit of 4,096 completion tokens. One successful Ohio request warmed the planner. The client excluded it from the measurements.

Each pass sent five requests concurrently. The next pass started after all five responses arrived. Each plan needed four shots and a total of 40 seconds. The times below include the tunnel and server response. Other experiments shared the server during part of the test. Avoid direct speed comparisons with the single-request Qwen3 timings.

| Case | First pass (s) | Second pass (s) | Accepted on first request |
| --- | ---: | ---: | ---: |
| Ohio | 34.137 | 29.371 | 2/2 |
| North Sea | 18.233 | 37.122 | 2/2 |
| Naperville | 33.274 | 45.252 | 2/2 |
| ERGIS | 57.021 | 33.445 | 2/2 |
| USDA | 60.157 | 32.189 | 2/2 |

All [ten measured plans](repeat/q4-warmed.jsonl) passed strict parsing and validation. The fact order and durations matched across passes. Chords differed on all five cases. Save a plan if you need the same music again.

The original low-reasoning run returned two valid plain JSON plans on the four original maps. It passed all four after fence removal. Both new passes accepted all four without fence removal. This is evidence of better format compliance. These five questions do not establish general accuracy. The schema and the serving conditions changed between experiments.

## New point tables

The client used ten point tables outside the original six GeoSVG examples. Two tables contain fire observations. Eight contain service locations or related inventories. They come from two databases. Some populations may overlap. This test cannot measure performance on ten independent geographic regions or ten different data models.

The client checked positions and grouped rows by ID locally. It sent the same question for all ten cases. “Which records can we map and what do the counts tell us?” The model received the layer names and count claims. It received no table name, source path, ID or coordinate. T01 through T03 use the grid template. T04 through T10 use the repeated ID template. Each case had one measured trial.

All [ten table plans](repeat/q4-tables.jsonl) passed on the first request. The two warmed passes and the table test therefore gave 20 first-attempt passes, zero corrections and zero fallbacks. The test suite injects errors to exercise the recovery paths. The live trial did not measure a recovery rate.

A separate high-reasoning request produced a Naperville player on the first attempt. It passed Chromium playback and navigation checks. The first contrast check selected an invisible clipping rectangle. The corrected checker uses the full background rectangle or the page background. The four chapters passed a repeat check with 24, 33, 22 and 23 visible labels.

## Story experiments

The local query counted unique IDs in a four by four grid for each table. The model received an anonymous grid with columns A through D from west to east and rows 1 through 4 from south to north. Each grid covers its own data extent. Do not compare a cell label across maps.

The guided test asked for a maximum cell, its count, a headline and one check. The checker required the cell and count to agree with the local maximum. It accepted ties. It kept the text separate from the approved captions.

The open test did not tell the model which pattern to choose. It requested a headline, a sentence with numeric evidence and one practical check. Both story experiments used high reasoning. An accurate number does not guarantee an accurate interpretation. A cell count alone cannot show risk or population density.

### Findings

All ten guided answers named a correct maximum cell and supplied the correct count. This check verified only those two fields. The prose contained clear errors. T03 described a nonempty cell as empty. T07 reversed north and south. T04 understated other large cells. The CLI now builds a separate headline directly from the verified count and total. It identifies a tie explicitly.

All ten open answers finished. I checked the quoted cells and arithmetic against local totals. The main numeric evidence matched the grids in all ten drafts. A headline still overstated the evidence in T01. The leading cell had less than half of the IDs. Its share was the largest of the individual cells. T04 had more IDs in the second row than in the first, so a steady decline from south to north would also mislead. The defensible comparison is between the northern and southern halves.

| Table | Pattern selected without a target | Editorial check |
| --- | --- | --- |
| T01 | Single cell peak | Describe the largest share without implying a majority. |
| T02 | Column concentration | Check the column total against the whole grid. |
| T03 | Column concentration | Verify the outer cells before calling them empty. |
| T04 | North and south contrast | Compare halves. Avoid a claim about each successive row. |
| T05 | Single cell majority | Compare the cell with all other cells combined. |
| T06 | Pair of interior cells | Verify the combined share. |
| T07 | Interior block | Check the largest border cell separately. |
| T08 | Western edge | Check coverage before interpreting empty cells. |
| T09 | Interior block | Compare the block with the outer ring. |
| T10 | Column concentration | Check neighboring cells before describing a band. |

The open test produced several types of spatial comparison. It did not measure reader interest. The next step is an independent viewer assessment of the headlines and suggested checks. Keep model prose out of automatic publication.

## Local verification

The final run passed 19 unit tests and the lint check. The original benchmark reports still identified the known Qwen3 rejections. After the server stopped, a live Ohio request returned `offline-fallback` after one failed connection. Chromium verified playback and navigation for the fallback player, the high-reasoning Naperville player and the four original cases. The server session closed. Both GPUs released their memory.

The [tests](../test_live.py) also exercise an incorrect layer order, two invalid drafts, a Markdown fence, a tied peak and an incorrect peak. The local tests do not run model inference.

## Repeat the experiment

1. Complete the [local setup](../docs/ENGINE.md#prepare-the-environment).
2. Start the [BF16 server and tunnel](../docs/LIVE.md#make-the-film).
3. Create a new private output directory.

   ```sh
   mkdir -p output/experiment
   ```

4. Run the warm-up and two measured passes.

   ```sh
   .venv/bin/python -m benchmark.reliability > output/experiment/warmed.jsonl
   ```

5. List candidate tables with [discovery](../docs/LIVE.md#find-a-table).
6. Save an ordered list of ten pairs in `output/experiment/tables.json`. Each pair contains a local file path and an exact table name. The example shows one entry.

   ```json
   [["/path/to/inventory.ddb", "MUTCDSigns"]]
   ```

7. Run the point planner.

   ```sh
   .venv/bin/python -m benchmark.reliability --tables output/experiment/tables.json > output/experiment/plans.jsonl
   ```

8. Run the guided story test.

   ```sh
   .venv/bin/python -m benchmark.reliability --tables output/experiment/tables.json --pitch > output/experiment/pitches.jsonl
   ```

9. Run the open story test.

   ```sh
   .venv/bin/python -m benchmark.reliability --tables output/experiment/tables.json --explore > output/experiment/open.jsonl
   ```

10. Count first attempts, corrected responses and offline fallbacks separately.
11. Compare each suggested finding with the local grid.
12. Stop the tunnel.
13. Stop the server on gc6.

Keep the table list and draft stories private. The open drafts can contain source counts. The runner records a null plan when the model fails. It never scores a locally generated fallback as model output. Run `.venv/bin/python -m unittest test_benchmark -v` to validate the archived plans without a GPU.
