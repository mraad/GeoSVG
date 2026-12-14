# Check a DuckDB map claim with Lean 4

[Roadmap](../TODO.md) · [DuckDB query](../geosvg/points.py) · [Python bridge](../proof/check.py) · [Lean rule](../proof/Peak.lean)

## Decision

Use `--prove` to require a checked peak and percentage in a point map. Use `--prove-spatial` to check the exported rows as well. Without either flag, GeoSVG uses Python checks. The proof uses no model and needs no database extension. The [standalone exercise](#run-the-pilot) still checks a peak without building a map.

A proof here answers one narrow question. **Given these 16 counts, are the peak, tie status, total, rounded percentage and majority claim correct?**

| Approach | What you learn | Cost or limit |
| --- | --- | --- |
| DuckDB query | Which IDs have valid positions and how many rows each ID has | A wrong filter can change the population. |
| Python check | Whether a proposed cell and count match the computed grid | You trust the running code. There is no separate proof file. |
| Second SQL query | Whether another calculation agrees with the first | Two queries can share the same wrong assumption. |
| Lean proof for one export | Whether a precise claim follows from the supplied numbers | You need Lean and a new check for each changed input. |
| Lean proof for an algorithm | Whether a specified rule works for every input that meets its assumptions | You must also show how the running code implements the rule. The [spatial model](../proof/Spatial.lean) covers the counting and boundary rules. |

For a simple maximum, the Python check is usually sufficient. Lean adds value when a second person needs to inspect the exact rule and replay the proof without the database. If the concern is missing records, start with the source audit and a second query.

## Publication rules

Apply these rules to new releases and revised stories. The author selects the proof option for the claim. The generator cannot tell whether a file is a preview or a release.

| Claim in the release | Required evidence |
| --- | --- |
| Peak cell, tie, share or majority of mapped IDs | Generate with `--prove` or `--prove-spatial`. Replay the arithmetic proof. Check the displayed claim against the result. |
| Each eligible ID counted once or each ID assigned to the correct grid cell | Generate with `--prove-spatial`. Match the proof to the original file. Review the source filter. |
| Historical totals, risk ratings, dates, proximity or production in the four published stories | Use [source and caption checks](CHECKS.md). The current Lean definitions do not cover these claims. |
| Drafts, timing and music | Use the plan validator. No proof is required. |

If the spatial check cannot run on a large or remote table, restrict the proof claim to arithmetic on the exported counts. Never describe a sample as proof for the full table. Keep a source version or export identifier with aggregate evidence. Do not require a whole-file hash for an aggregate proof. A remote query may have no accessible database file.

### Release checklist

1. Identify the claim in the final caption.
2. Select the required evidence from the table.
3. Run the [source checks](CHECKS.md#check-sequence).
4. Generate the map with the selected option.
5. Replay the proof when the claim requires one.
6. [Match the file](#match-a-proof-to-a-duckdb-file) for a spatial claim.
7. Compare the final player with the reviewed caption.
8. Archive the evidence under the source data access rules.

Stop release if a required check fails. Keep restricted evidence private. A reviewer can inspect it without publishing the underlying locations.

## Follow one example

The [sample table](../proof/demo.sql) contains six rows. ID 5 occurs twice at the same position. The DuckDB query groups the rows by ID. Python retains five valid positions. The grid divides the observed longitude and latitude ranges into four parts each.

| Row | A | B | C | D |
| --- | ---: | ---: | ---: | ---: |
| 4 (north) | 0 | 0 | 0 | **2** |
| 3 | 0 | 0 | 1 | 0 |
| 2 | 0 | 1 | 0 | 0 |
| 1 (south) | 1 | 0 | 0 | 0 |

D4 has the largest count, with two of five mapped IDs. Two of five is 40%. Calling it a majority would be wrong. The map uses separate rules for the rounded percentage and the majority claim.

The bridge writes the cells in the order A1, B1, C1, D1, A2 through D4. Lean starts its index at zero. D4 has index 15. The last value in the claim indicates a tie. The caller supplies the claim independently of the count list.

```lean
theorem headline : Peak grid 15 2 5 false := by
  unfold Peak
  decide +kernel
```

Read this as “Cell 15 contains 2 of 5 IDs and has no equal at the maximum.” The word `theorem` names the claim. The command `unfold Peak` shows the five checks in the rule. The [Lean decision procedure](https://lean-lang.org/doc/reference/latest/Tactic-Proofs/Tactic-Reference/) evaluates the concrete statement with the kernel.

1. The list has exactly 16 entries.
2. The selected entry exists and equals the stated count.
3. Every entry is at most that count.
4. The sum equals the stated total.
5. The tie flag agrees with the number of occurrences of the maximum.

The third check establishes the maximum. An earlier sketch assumed the maximum as a premise. That sketch could not detect a false maximum.

## Run the pilot

Use the [GeoSVG environment](ENGINE.md#prepare-the-environment) and Lean 4.36.0. These commands assume the tested toolchain is already installed through Elan. Run them from the repository root. Choose a new directory for each run.

1. Select the Lean toolchain.

   ```sh
   export ELAN_TOOLCHAIN=leanprover/lean4:v4.36.0
   ```

2. Check the version.

   ```sh
   lean --version
   ```

3. Create a work directory.

   ```sh
   mkdir -p output/peak-demo
   ```

4. Create the sample database.

   ```sh
   .venv/bin/python - <<'PY'
   from pathlib import Path
   import duckdb
   with duckdb.connect("output/peak-demo/demo.ddb") as db:
       db.execute(Path("proof/demo.sql").read_text())
   PY
   ```

5. Export the claim to a Lean source file.

   ```sh
   .venv/bin/python -m proof.check output/peak-demo/demo.ddb sites D4 2 5 > output/peak-demo/D4.lean
   ```

6. Inspect the generated file.

   ```sh
   cat output/peak-demo/D4.lean
   ```

7. Check the proof.

   ```sh
   lean output/peak-demo/D4.lean
   ```

8. Run the optional integration test.

   ```sh
   .venv/bin/python -m unittest proof.test_peak -v
   ```

Stop if the export fails. An empty file can pass through Lean without checking any claim. The example must contain the `headline` theorem. Require a successful Lean exit and inspect the axiom report. The tested proof reported `propext`, Lean's propositional extensionality axiom. Reject a proof that uses `sorry` or reports `sorryAx`.

The [test](../proof/test_peak.py) checks seven cases. It accepts the original claim. It rejects a wrong count, a smaller cell with its correct count, a wrong total and a false tie. The test then adds one ID in A1. It accepts the new tie and rejects a claim that D4 wins alone. Use `--tied` after the total to claim a tie.

## Make a map with a required proof

<img src="../images/lean-peak.png" width="640" alt="Cell D4 leads with two of five IDs. Its share is 40.0 percent. It holds less than half of the IDs.">

1. Complete steps 1 through 4 of [the exercise](#run-the-pilot).
2. Run the generator.

   ```sh
   .venv/bin/python -m geosvg generate --database output/peak-demo/demo.ddb \
     --table sites --prompt "Which cell has the most records?" \
     --prove --duration 45 --output output/peak-demo/peak.html
   ```

3. Check the JSON response for `"proof": "lean-peak-share"`.
4. Open the HTML file in a browser.
5. Select **D4 leads**.
6. Expand **Check the peak and percentage**.
7. Select **Download the Lean proof**.
8. Inspect the downloaded source before you run it.
9. Check the file with Lean from its download directory.

   ```sh
   lean GeoSVG.lean
   ```

10. Check the reports for both `headline` and `share`.

Add `--video --narrate` at step 2 for a [narrated film](LIVE.md#make-the-film). The HTML contains the downloadable proof. The MP4 carries the final claim on screen and in its English subtitle track when narration is on. Keep the HTML with the film for review.

The generator requires a point table with a positive span on both axes. In proof mode it uses a grid even when IDs repeat. Chapter two counts distinct mapped IDs. A repeated ID at the same position contributes once. Conflicting positions for one ID stop the build. For a tie, the headline names the first winning cell in the exported order. The plot shades every winning cell.

Lean runs before the player or film is written. A missing executable, a timeout after 60 seconds, a rejected theorem or a missing axiom report stops generation. Offline planning can replace an unavailable model. It cannot replace a required proof.

## Check a majority near 50 percent

The second theorem uses natural numbers. Let `n` be the selected count, `N` the positive total and `p` the displayed percentage in tenths. For example, 40.0% uses `p = 400`. Python calculates the rounded value with integer division. Lean checks the interval below. An exact half rounds up.

```text
2 × p × N ≤ 2000 × n + N < 2 × (p + 1) × N
```

A majority requires `2 × n > N`. The calculation never uses the rounded percentage to make that decision.

| Count | Display | More than half |
| --- | ---: | --- |
| 1 of 2 | 50.0% | No |
| 1,000 of 2,001 | 50.0% | No |
| 1,001 of 2,001 | 50.0% | Yes |
| 9 of 16 | 56.3% | Yes |

## Verification record

The sample run produced a 45-second film with 900 frames. Lean 4.36.0 accepted both theorems in the downloaded file. The peak theorem reported `propext`. The share theorem reported no axioms. The tests rejected a wrong rounded share, a false majority and a zero denominator.

The [browser test](../smoke.py) checked the SVG text against the last chapter caption and the download against the displayed source. A separate check extracted the four MP4 subtitles and matched the last one to the claim. The static label check reported no overlap, clipping or low contrast in the four sample frames.

## Check the spatial assignment

Use this option for a small local DuckDB table. It includes the aggregate checks. The first release accepts up to 64 valid rows before it removes repeated IDs. This is a limit of the integration. The general Lean theorems have no row limit. The concrete check compares pairs of rows, so the work grows quickly with the input size.

**Check the data policy before sharing the download.** The spatial file contains a numerical rank for each ID and two relative coordinates per valid row. A rank replaces the original ID value. Repeated ranks and spatial patterns remain visible. Use `--prove` if the proof must contain only aggregate evidence. Both HTML players contain map coordinates.

1. Create the sample database from [steps 1 through 4](#run-the-pilot).
2. Generate a map with a required spatial check.

   ```sh
   .venv/bin/python -m geosvg generate --database output/peak-demo/demo.ddb \
     --table sites --prompt "Which cell has the most records?" \
     --prove-spatial --output output/peak-demo/spatial.html
   ```

3. Check the response for `"proof": "lean-spatial-peak-share"`.
4. Open `output/peak-demo/spatial.html`.
5. Expand **Check ID counting, grid assignment and share**.
6. Download the Lean file.
7. Inspect the exported rows.
8. Run Lean on the downloaded file.

   ```sh
   lean GeoSVG.lean
   ```

9. Check the report for `assignment` as well as `headline` and `share`.
10. Run the optional tests.

    ```sh
    .venv/bin/python -m unittest proof.test_spatial proof.test_peak -v
    ```

An unsupported source, too many rows or a failed proof stops generation. The command never downgrades a requested spatial check to an aggregate check.

### Read the sample proof

The first query groups rows by ID. The second query returns one position for each eligible row in ID order. It marks each change of ID. Python starts a new rank at each mark. It checks the full sequence against the ordered groups before it calls Lean. Python converts each coordinate to an [exact integer offset](POINTS.md#assign-a-point-to-a-cell). The Lean file lists triples in the order ID rank, horizontal offset, vertical offset.

```lean
def exported : List Site := [(1, 0, 0), (2, 1, 1), (3, 2, 2),
                             (4, 3, 3), (5, 4, 4), (5, 4, 4)]
```

Rank 5 occurs twice at the same location. Both rank 4 and rank 5 belong to D4. Lean keeps one record per rank. It finds five distinct ranks and two IDs in D4. Two different IDs at one location also count separately.

| Lean theorem | What it establishes |
| --- | --- |
| `band_unique` | On a positive span, an offset in range belongs to exactly one interval. The rightmost interval includes the upper endpoint. |
| `slot_bound` | Each pair of axis indices produces a cell index from 0 through 15. |
| `one_per_id` | A rank in the input appears once in the retained list. An absent rank appears zero times. |
| `conserved` | The sum of all 16 counts equals the length of the retained list. |
| `assignment` | The supplied extents fit the exported rows. Equal ranks have equal positions. The independently computed total and every cell match the map data. |

The first four theorems apply to the [Lean model](../proof/Spatial.lean). The last theorem checks the particular export. Python uses integer division. Lean compares four times the offset with the three internal edges. The same grid feeds the peak and share checks.

### Results and cost

The [boundary test](../proof/test_spatial.py) used both endpoints and the values immediately below, on and above each of three internal edges. A separate DuckDB query used explicit comparisons. All eleven cases agreed with Python and Lean. Lean rejected four altered inputs. The changes split one ID, moved a repeated ID, removed an extent endpoint or moved a point across an internal edge. A repeat comparison on the ten earlier tables found no changes in their 160 counts.

These historical timings exclude the new second scan and database hash. The local timing test used 64 distinct IDs. It measured the point analysis with a new Lean process for each proof. It excluded rendering and audio. The table gives the median of three runs after one warm-up per mode.

| Mode | Seconds | Maintenance considerations |
| --- | ---: | --- |
| Python | 0.018 | Keep the grid and query tests. |
| Aggregate proof | 0.252 | Maintain the Lean arithmetic definitions and claim exporter. |
| Spatial proof | 0.649 | Also maintain the rank export, exact coordinate conversion and Lean grid model. |

Use Python for exploration. Use the aggregate proof for a share claim on a large table. Select the spatial proof for a small example when a reviewer needs to check how the count was obtained.

## Match a proof to a DuckDB file

Use this check for a local map made with `--prove-spatial`. A reviewer needs the original database bytes, the table name, the downloaded proof and the same GeoSVG revision. Use the tested Python, DuckDB and Lean versions. An exact copy can have a different file name.

1. Close all writers before you generate the map.
2. Keep a copy of the closed database with the release records.
3. Save the downloaded proof as `output/peak-demo/GeoSVG.lean`.
4. Run the [verifier](../proof/verify.py) from the repository root.

   ```sh
   .venv/bin/python -m proof.verify output/peak-demo/demo.ddb sites output/peak-demo/GeoSVG.lean
   ```

5. Compare the printed SHA-256 value with `snapshot_sha256` in the original generation response.

The verifier generates a fresh proof from the trusted database. It runs Lean on that generated text. It compares the downloaded file byte for byte with the generated text. It never runs the supplied file. Use this procedure before direct Lean replay if you received a file from someone else.

| Check | Evidence | Limit |
| --- | --- | --- |
| File identity | Python reads the whole database for SHA-256. It checks file identity, size and modification metadata before discovery and after hashing. | Even a change to another table can change the hash. The hash does not identify the publisher. |
| Row selection | Both queries read the same local file through one read-only connection. Each uses the same column selection and numeric casts. One uses range tests. The other uses absolute values. | Both trust DuckDB and the selected columns. An ID must be non-null and nonblank. Longitude must be within ±180°. Latitude must be within ±90°. |
| ID equality | The grouped query counts valid rows per ID. The second query uses `lag` to compare adjacent IDs. Python compares ranks, positions and repetitions in order. | The comparison uses DuckDB equality and ordering. The original ID strings stay in DuckDB. |
| Completeness | The grouped result supplies the expected number of copies for every position. The second query can return a 65th row to expose overflow. | At most 64 eligible rows and 100,000 ID groups are supported. Reading a large file still takes time. |
| Claim | Lean checks the exported ranks, exact relative coordinates, grid, peak and share. | Lean does not open DuckDB or authenticate comments. |

The query hash covers both SQL strings in execution order. A semicolon and a newline separate them. The point hash covers compact JSON triples of longitude, latitude and valid row count in ID order. The database hash covers the physical file. The proof includes the grid rules and all 16 counts.

### Resolve a mismatch

- If a write-ahead log (`.wal`) exists, let DuckDB finish a checkpoint. Never delete the log to bypass the check.
- If the file changes during the check, repeat the procedure with a closed copy.
- If the proof differs, check the table name and the original revision. A new export or a line ending change can cause a mismatch.
- If the proof predates this feature, use the original trusted file for standalone Lean replay. Generate a new spatial proof for file verification. Aggregate proofs and the standalone peak exercise have no database fingerprint.

The [replay test](../proof/test_spatial.py) accepts an exact copy. It rejects an edited proof and a database with an added empty table. The [source tests](../test_proof.py) reject an ID split with unchanged row count, a changed file state and a pending log. The offline browser test downloaded the sample proof. It matched the source file and passed Lean 4.36.0.

## What still needs evidence

A matching proof shows that this software reproduced the evidence from these bytes. It cannot show that the source contains every real site. A shared error in the column selection or casts can survive both queries. Lean trusts Python to convert the coordinates to integer offsets. The checks assume a trusted, stable local database. They do not protect against a malicious writer.

Keep both files private when the data require it. The spatial proof exposes ranks and relative positions. The player contains coordinates. Keep the generation response and source revision with the release. A later edit to a subtitle or map can leave the proof intact. Repeat the browser check after changes to a displayed claim.
