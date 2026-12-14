# GeoSVG

- [x] Ohio — Animate Adams County crashes by year, isolate severe crashes, compare seven High Injury Network routes and focus on State Route 41. Verify the counts and save a local copy of the render.
- [x] Ohio v2 — Preserve the baseline and render a second cut with Qwen3-Coder direction and original music. Keep [blog questions](BLOG-QUESTIONS.md) with the comparison.
- [x] North Sea — [Animate dated and undated wells](northsea/README.md), map discoveries and pipelines, and inspect Sleipner Øst.
- [x] Naperville — [Map survey 0012](naperville/README.md), document the missing area match and compare nearby pipe risk with dated breaks.
- [x] ERGIS — [Map expiring leases](ergis/README.md), count each well once per year and compare reporting coverage with a fixed set of wells.

## Reusable workflow

- [x] Link the [public gallery](https://mraad.github.io/GeoSVG/) to the build guide.
- [x] Add a [shared generator](docs/ENGINE.md) for scored maps and films.
- [x] Check fact IDs, shot durations, note order and [source counts](docs/CHECKS.md).
- [x] Run the [two-model comparison](benchmark/README.md) on four maps.
- [x] Test the [stdio MCP tool](docs/MCP.md) with a client.
- [x] Test a [fifth database](docs/POINTS.md) with repeated site IDs.
- [x] Test a [sixth database](docs/LIVE.md) through GeoCowork with expanded column rules.
- [x] Validate a live Qwen4 plan against the four chapter facts.
- [x] Verify the 45-second narrated film and its English subtitle track.
- [x] Check all four sign map frames for label overlap, clipping and contrast.
- [x] Resolve the visual review discrepancy with an independent SQL count.

## 1. Repeat the planning benchmark

- [x] Preserve the [original single-pass results](benchmark/README.md).
- [x] Add an optional warm-up to the [Qwen3 runner](benchmark/run.py).
- [x] Complete two measured passes per model after warm-up.
- [x] Validate all 16 measured plans against the same four cases.
- [x] Compare timing, memory and failure patterns with the [original run](benchmark/README.md#repeat-with-a-warm-up).

- [x] Request structured JSON for live Qwen4 plans.
- [x] Retry one rejected plan with validator feedback.
- [x] Report offline fallback separately from model success.
- [x] Run [two warmed Qwen4 passes](benchmark/RELIABILITY.md) across five reference cases.
- [x] Validate a plan on each of ten additional tables.
- [x] Compare guided and open story suggestions against local counts.
- [x] Separate verified peak headlines from unreviewed prose.
- [x] Test the contrast checker against a clip path and two known text colors.
- [ ] Repeat the study with different geographic regions and new layer types.
- [ ] Ask viewers to rate the usefulness of the story suggestions.

## 2. Review the films with people

- [x] Prepare an [independent scoring form](docs/REVIEW.md) for caption clarity and scene order.
- [x] Decode the four gallery films and verify the audio tracks and durations against the form.
- [ ] Identify two independent reviewers.
- [ ] Invite the reviewers after approval.
- [ ] Collect separate scores for each of the four films.
- [ ] Compare the viewers’ conclusions with the [source checks](docs/CHECKS.md).
- [ ] Retest scenes that caused a misunderstanding.

## 3. Check permissions before releasing new location data

- [x] Inventory the six original sources and two additional trial sources in the [snapshot register](docs/SOURCES.md).
- [ ] Match the source versions to their original deliveries.
- [ ] Obtain redistribution terms for each snapshot.
- [ ] Record attribution and permitted output types for each source.
- [ ] Inspect the embedded data in each proposed release.

## 4. Evaluate Lean proofs for DuckDB map claims

- [x] Compare [runtime checks, snapshot proofs and algorithm proofs](docs/LEAN.md).
- [x] Check a peak, total and tie against a DuckDB example with Lean 4.
- [x] Confirm that Lean rejects five incorrect claims.
- [x] Link each [local spatial proof](docs/LEAN.md#match-a-proof-to-a-duckdb-file) to the source snapshot, SQL, grid rules and exported counts.
- [x] Record the source version for aggregate releases in the [publication rules](docs/LEAN.md#publication-rules). Keep whole-file hashes specific to spatial proofs.
- [x] Include a downloadable proof with query and point export hashes.
- [x] Check that the rendered headline uses the same cell, count, total and tie status.
- [x] Compare [proof time and maintenance requirements](docs/LEAN.md#results-and-cost) with the Python checks.
- [x] Prove the counting rule for unique IDs and grid boundaries on a small exact coordinate model.
- [x] Compare that model with DuckDB and Python on boundary cases.
- [x] Add exact integer checks for percentages and majority claims.
- [x] Check all 16 cells against the exported ranks and integer offsets.
- [x] Compare source ID groups with every eligible row in a second DuckDB scan before spatial proof generation.
- [x] Specify which published claims require arithmetic proofs, spatial proofs or source review.

## 5. Review the code

- [x] Document the [audit findings](docs/AUDIT.md) and the local test results.
- [x] Reuse computed grid counts where available.
- [x] Reject explicit null plans and mismatched chapter counts.
- [x] Check all four Ohio captions against the published layers.
- [x] Exclude “soil” from oil topic matches.
- [x] Document the limits of discovery suggestions.
- [x] Reject saved Qwen4 point plans with proof options before reading the source.
- [x] Validate five public cases with live Qwen4 and replay the four published maps in Chromium.
