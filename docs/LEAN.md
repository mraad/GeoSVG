# Check a DuckDB map claim with Lean 4

[Roadmap](../TODO.md) · [DuckDB query](../geosvg/points.py) · [Python bridge](../proof/check.py) · [Lean rule](../proof/Peak.lean)

## Decision

Use `--prove` to require a checked peak and percentage in a point map. Without this flag, GeoSVG keeps its existing Python checks. The proof uses no model and needs no database extension. The [standalone exercise](#run-the-pilot) still checks a peak without building a map.

A proof here answers one narrow question. **Given these 16 counts, are the peak, tie status, total, rounded percentage and majority claim correct?**

| Approach | What you learn | Cost or limit |
| --- | --- | --- |
| DuckDB query | Which IDs have valid positions and how many rows each ID has | A wrong filter can change the population. |
| Python check | Whether a proposed cell and count match the computed grid | You trust the running code. There is no separate proof file. |
| Second SQL query | Whether another calculation agrees with the first | Two queries can share the same wrong assumption. |
| Lean proof for one export | Whether a precise claim follows from the supplied numbers | You need Lean and a new check for each changed input. |
| Lean proof for an algorithm | Whether a specified rule works for every input that meets its assumptions | You must also show how the running code implements the rule. This is future work. |

For a simple maximum, the Python check is usually sufficient. Lean adds value when a second person needs to inspect the exact rule and replay the proof without the database. If the concern is missing records, start with the source audit and a second query.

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

## What still needs evidence

Lean sees a list of natural numbers. It cannot tell which database produced the list. It does not check the SQL, the ID rule, floating-point boundaries, the cell names or the rendered text. A consistently wrong export can pass every check above.

The downloadable Lean file includes SHA-256 hashes of the SQL text and ordered point export. The latter uses compact Python JSON for the list of longitude, latitude and valid row count triples. These comments identify the inputs used by the bridge. Lean does not authenticate them. The file contains all 16 counts. The HTML also contains positions. Keep both private when the data require it.

For a release, record the source database version and grid extent. Archive the query and map with the proof. A proof file cannot detect a later edit to a subtitle or a map. Repeat the browser check after any change to the displayed claim.

For a later algorithm proof, start with integer coordinates and an explicit edge rule. Assign an internal boundary to its east or north cell. Include the outer maximum in the last cell. Prove that each accepted ID contributes once. Then test the running floating-point implementation against that specification near every boundary.
