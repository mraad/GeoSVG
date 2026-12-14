# Check a DuckDB map claim with Lean 4

[Roadmap](../TODO.md) · [DuckDB query](../geosvg/points.py) · [Python bridge](../proof/check.py) · [Lean rule](../proof/Peak.lean)

## Decision

Keep the current Python checks for each map request. Start with an optional Lean proof for the numbers in a published headline. This pilot runs separately from the renderer. It uses no model and needs no database extension.

A proof here answers one narrow question. **Given these 16 counts, does the selected cell have the highest count, with the stated total and tie status?**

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

D4 has the largest count, with two of five mapped IDs. Two of five is 40%. Calling it a majority would be wrong. The current proof checks the counts. A percentage or majority claim needs its own rule.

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

## What still needs evidence

Lean sees a list of natural numbers. It cannot tell which database produced the list. It does not check the SQL, the ID rule, floating-point boundaries, the cell names or the rendered text. A consistently wrong export can pass every check above.

For a release, record the source version, query, grid extent, cell order and file hashes with the claim. Keep private counts in restricted storage. Hashes help detect a changed file. They cannot establish that the query was correct. Check the final displayed numbers against the same claim. Use the label “Peak checked against exported counts” only after that link exists.

For a later algorithm proof, start with integer coordinates and an explicit edge rule. Assign an internal boundary to its east or north cell. Include the outer maximum in the last cell. Prove that each accepted ID contributes once. Then test the running floating-point implementation against that specification near every boundary.
