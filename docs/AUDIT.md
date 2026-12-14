# What this repo does

GeoSVG turns four reviewed map stories and new point tables into offline HTML or video. A planner can choose shot timing and music. The renderer supplies the facts. A small local point table can also produce a Lean proof.

This review uses commit `a61f2a4` for line numbers. It assumes one trusted local operator or a client that uses the stdio server. I traced the CLI, server, data checks, planner, point queries, proof, rendering and benchmark paths. I sampled the original exporters and players. The tests below used synthetic data or published maps. The proposed fixes are separate from the [snapshot work](LEAN.md#match-a-proof-to-a-duckdb-file).

## Follow-up results

The numbered findings below describe the baseline. This table records the changes after review.

| Finding | Decision | Evidence |
| --- | --- | --- |
| 1 | Reject an explicit null plan at the CLI. | [CLI test](../test_engine.py) checks exit code 2 and absence of an HTML file. |
| 2 | Require equal lengths during planning, validation and rendering. | Short claims, layers and shot lists fail. Archived trials with only claim IDs still validate. |
| 3 | Reconstruct the four Ohio captions in a regression test. | [Caption test](../test_engine.py) compares the exact sentences with annual and road data. Other stories still need human caption review. |
| 4 | Reuse the sparse grid. | [Grid test](../test_live.py) prohibits a second calculation when cells exist. Adding a repeated ID preserves all 16 results. A zero span still fails. |
| 5 | Require a word start for the oil topic in both case selection and chapter focus. | “Soil samples” fails. “Oil”, “oilfields” and “oil-based” select ERGIS. |
| 6 | Keep discovery limited to column names. | [Worked example](LIVE.md#find-a-table) explains why repeated IDs change the suggested story. |
| 7 | Reject the saved Qwen4 plan before opening the point table for either proof mode. | [Mode tests](../test_live.py) exercise both options without a database. |
| 8 | Retain standalone model scripts. | Their separate working directories still matter. |

### Verification on 14 December 2026

The standard suite passed 28 tests. The two optional Lean modules passed six tests. The spatial example matched the database. Ruff checks passed. The saved benchmark report was byte-identical before and after these changes. An unchanged benchmark report includes the same rejected drafts.

I ran one concurrent batch with the [pinned BF16 model](../benchmark/QWEN4.md) on two gc6 GPUs. Each request used the public question, four facts, a 40-second duration and low reasoning. Ohio, North Sea, Naperville, ERGIS and USDA each passed on the first attempt. No request used the offline fallback. This tests compatibility. A single batch cannot establish an accuracy gain.

I rendered the four published cases with the new plans. The 16 captions matched the reviewed text. The [browser check](../smoke.py) passed for those four files, the four default maps and the spatial example. The USDA trial used the published aggregates only. I stopped the temporary server and confirmed that both GPUs released their memory.

### Repeat the local checks

1. Run `.venv/bin/python -m unittest -v`.
2. Run `.venv/bin/python -m unittest proof.test_peak proof.test_spatial -v` with Lean available.
3. Run `.venv/bin/python -m benchmark.report`.
4. Run `.venv/bin/python smoke.py` with Chromium installed.

## Must fix

### 1. A supplied plan can disappear

- **Purpose** — [The CLI](../geosvg/__main__.py#L60) reads the exact shot plan requested by the user.
- **Evidence** — A file containing only `null` generated an Ohio HTML file successfully. JSON null becomes Python `None`, which [the engine](../geosvg/engine.py#L225) treats as a request for automatic planning.
- **Smallest change** — Reject null immediately after reading an explicit plan file. Keep `None` for callers that omit the plan.
- **If skipped** — A user can publish different timing and music without a warning.

### 2. The number of claims controls how many shots get checked

- **Purpose** — [Validation](../geosvg/engine.py#L50) requires four shots in fact order. [Rendering](../geosvg/engine.py#L229) combines those shots with layers.
- **Evidence** — I supplied three claim keys and three valid ten-second shots. A fourth item with only `seconds=10` and an extra free-text field passed validation because `zip` stopped after three pairs. The current published fixtures have four claims.
- **Smallest change** — Require four claims before the loop. Use `zip(..., strict=True)` when attaching layers and shots. Test a short claim list and a short layer list separately.
- **If skipped** — A fixture edit can bypass part of validation or leave a shot incomplete.

## Should fix

### 3. Layer checks cannot catch a changed caption

- **Purpose** — [Ohio checks](../geosvg/checks.py#L6) verify annual counts and routes. The renderer reads captions from [facts.json](../geosvg/facts.json).
- **Evidence** — I changed only `claims["all"]` in an in-memory copy of the Ohio facts to “999,999 crashes”. The check passed against the published layers. This demonstrates a coverage gap. It does not show an error in the published caption.
- **Smallest change** — Add a fixture test for the Ohio caption. Build the expected numbers from the annual rows. Retain [human review](CHECKS.md) for interpretation.
- **If skipped** — A stale number can survive a successful data check.

### 4. The pitch path can count the same grid twice

- **Purpose** — [Point analysis](../geosvg/points.py) computes cell counts for the player. [Pitch](../geosvg/pitch.py#L10) needs the same values with names such as A1.
- **Evidence** — I wrapped both references to `grid_counts` with call counters. Five distinct IDs on the diagonal from (0,0) to (4,4) caused one call in each module for one `counts_by_cell` request. The result was A1 = B2 = C3 = 1 and D4 = 2.
- **Smallest change** — Use the existing sparse `data["cells"]` when present. Fall back to `grid_counts(data["points"])` for duplicate IDs and other key types. Keep zero counts for empty cells and the error for a zero span.
- **If skipped** — A second pass repeats the exact coordinate conversion for up to 100,000 groups. No end-to-end speedup was measured.

### 5. A partial word can select the wrong dataset

- **Purpose** — [Topic matching](../geosvg/engine.py#L28) selects a story without a case name.
- **Evidence** — `select("soil samples")` returned `('ergis', [3])` because “soil” contains “oil”. [The guide](ENGINE.md) documents partial matching.
- **Smallest change** — For now, document this example and use an explicit dataset name. If the matching policy changes, test “oil”, “soil”, plurals and compound words before requiring a separate token for “oil”.
- **If skipped** — An unrelated prompt can produce a convincing map for the wrong topic.

### 6. A column name cannot guarantee a grid story

- **Purpose** — [Discovery](../geosvg/discovery.py#L56) suggests questions without scanning the table.
- **Evidence** — On [demo.sql](../proof/demo.sql), discovery offered a peak count. Ordinary analysis returned chapters on repeated and unique IDs because ID 5 occurs twice. The grid branch at baseline `geosvg/points.py:81` requires a suitable key, unique valid IDs and a span on both axes unless a proof forces the grid.
- **Smallest change** — Qualify the suggestion in the guide. Keep discovery limited to metadata. Avoid another table scan during discovery.
- **If skipped** — A user can ask the suggested question and receive a different story.

### 7. A saved point plan cannot use proof facts

- **Purpose** — [The saved Qwen4 plan](../geosvg/plans.py#L25) requires the exact [USDA facts](../benchmark/usda.json).
- **Evidence** — The saved layers include repeated and unique IDs. A point proof replaces those layers with occupied cells and a peak before [the engine](../geosvg/engine.py#L200) checks the saved plan. The two fact sets cannot match.
- **Smallest change** — Document the incompatible options. If changing error order is acceptable, reject this combination before point analysis. Keep the exact fact comparison.
- **If skipped** — A user can wait for a valid Lean run only to receive a plan error.

## Nice to have

### 8. Three original model scripts share the same last six lines

- **Purpose** — [ERGIS](../ergis/direct.py#L16), [Naperville](../naperville/direct.py#L17) and [North Sea](../northsea/direct.py#L15) each run a model from a case directory.
- **Evidence** — The last six lines of all three files produced the same SHA-1 value `ed8f320bbd1041639992ed9ca223af45923e1288`. They load the model, apply the chat template and generate up to 1,100 tokens.
- **Smallest change** — Keep the standalone scripts for now. Share the six lines only if all three scripts gain a common import path. Do not change the Ohio token budget.
- **If skipped** — A model API change needs three edits. A new shared import today could break the documented working directories.

## Original behavior-preserving proposal

1. Add a regression test for finding 3.
2. Capture all 16 counts for unique IDs and for repeated IDs.
3. Reuse the grid in finding 4.
4. Compare the two results with the captured counts.
5. Document the limits in findings 5 through 7.

Treat findings 1 and 2 as separate corrections. They reject inputs that pass today. Keep the current planner defaults and saved plans. Keep the independent DuckDB scan and Lean calculation. Agreement between different calculations is the evidence those checks provide.

## Verdict

The explicit plan error is fixed. Grid reuse removes the redundant calculation for populated grids. No dependency removal is justified. Finding 8 has 12 repeated lines beyond the first copy. A shared six-line body and three calls could save at most nine lines before imports and function setup.

**Not checked** — GeoCowork, private source data, GPU performance and every frame of the archived films. The audit did not measure production latency or test concurrent writers.
