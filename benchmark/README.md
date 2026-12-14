# Compare two Qwen3 models

[Engine](../docs/ENGINE.md) · [Input facts](../geosvg/facts.json) · [4B drafts](4b.jsonl) · [30B drafts](30b.jsonl)

See the [Qwen4 comparison](QWEN4.md) for the same four cases, the USDA test and the visual review.

## Result

Qwen3-4B-Instruct-2507 passed two of four cases. Qwen3-Coder-30B-A3B-Instruct passed three. Both models failed the Naperville case. The larger model used more GPU memory and took more time for each prompt.

<img src="../images/naperville.png" width="600" alt="The third Naperville chapter shows the 100 metre search radius. A fact about the survey date belongs in a different chapter.">

The Naperville map starts with the pipe network. Both models placed the survey fact first. A true caption can mislead the viewer when it appears on the wrong layer.

## Method

The run used two NVIDIA RTX PRO 6000 Blackwell Server Edition GPUs on one host. Each process used one GPU. The processes ran concurrently. Both processes used PyTorch 2.9.1+cu128 and Transformers 4.57.3. The result files record the model revisions.

The [runner](run.py) used the same question, layer order, alphabetically sorted claim list and output schema for each model. Each tokenizer applied its own chat template. The model used greedy decoding with a limit of 512 new tokens. Each model received four prompts in the same order. Each case had one measured attempt per model.

Each plan had to match four fact IDs to four layers. It also had to assign 40 seconds and four chords. The [validator](../geosvg/engine.py) checked the plan before rendering. The test retained the first response for each case. It made no corrections to the responses.

The timed interval starts after tokenization. It includes generation and GPU synchronization. It excludes model loading, audio synthesis and rendering. Peak memory measures allocated PyTorch tensors. It includes model weights. The first prompt had no warm-up run.

## Measurements

| Case | 4B time (s) | 4B peak (MiB) | 4B result | 30B time (s) | 30B peak (MiB) | 30B result |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| Ohio | 14.444 | 7,794 | Reject | 30.417 | 58,285 | Pass |
| North Sea | 3.508 | 7,788 | Pass | 16.535 | 58,281 | Pass |
| Naperville | 3.521 | 7,788 | Reject | 16.570 | 58,281 | Reject |
| ERGIS | 3.520 | 7,788 | Pass | 16.465 | 58,281 | Pass |

## Review

| Measure | 4B | 30B |
| --- | ---: | ---: |
| Valid JSON arrays | 4 of 4 | 4 of 4 |
| Correct fact positions | 10 of 16 | 13 of 16 |
| Plans with all positions correct | 2 of 4 | 3 of 4 |
| Incorrect positions that need an edit | 6 | 3 |
| Accepted players that passed browser checks | 2 of 2 | 3 of 3 |

All eight drafts assigned ten seconds to each scene. All chords met the numeric limits. The 4B Ohio draft exchanged the route and network facts. The 4B Naperville draft placed all four facts in incorrect positions. The 30B Naperville draft placed the first three facts in incorrect positions.

The five accepted plans produced offline maps. Chromium checked the audio duration, four chapter buttons, right edge of each caption and JavaScript errors. All five passed. Both models used the same map geometry, layout and approved text. The experiment cannot measure independent cartographic design skill. It did not measure human editing time or viewer preference.

The comparison covers four prompts. Model size, architecture and instruction training differ. The results cannot isolate the effect of parameter count. Use the reviewed plan when a model fails. Keep the rejected draft for analysis.

## Repeat the checks without a GPU

1. Install the [local packages](../docs/ENGINE.md#prepare-the-environment).
2. Run the report from the repository root.

   ```sh
   .venv/bin/python -m benchmark.report
   ```

3. Check for five passes and three rejections.
4. Render the accepted plans into unused output paths.

   ```sh
   .venv/bin/python -m benchmark.report --render
   ```

5. Run the offline browser test after the [Chromium installation](../docs/ENGINE.md#make-a-film).

   ```sh
   .venv/bin/python smoke.py output/4b-*.html output/30b-*.html
   ```

## Repeat the model run on a remote GPU host

Use a remote GPU work volume. Keep the environment, caches and temporary files on that volume. The runner reads the exact snapshot directories under `HF_HOME/hub`. It cannot download missing weights. The [source](run.py) lists both revision IDs.

1. Create a new run directory on the GPU volume.
2. Copy `benchmark/run.py` and `benchmark/prompt.py` to that directory.
3. Copy `geosvg/facts.json` to that directory.
4. Open the run directory.
5. Activate a Python 3.12 environment with the tested GPU packages.
6. Set `HF_HOME` to the shared model cache.
7. Set `XDG_CACHE_HOME` to the shared cache directory.
8. Set `TMPDIR` to a writable directory on the GPU volume.
9. Check that two GPUs have sufficient free memory.
10. Start the first job.

    ```sh
    tmux new-session -d -s geosvg_4b 'CUDA_VISIBLE_DEVICES=0 python run.py 4b >4b.jsonl 2>4b.log'
    ```

11. Start the second job.

    ```sh
    tmux new-session -d -s geosvg_30b 'CUDA_VISIBLE_DEVICES=1 python run.py 30b >30b.jsonl 2>30b.log'
    ```

12. Check each log for errors.
13. Check for four lines in each JSONL file.
14. Copy the result files to persistent storage.
15. Check that both job sessions closed.

Keep the original result files with this report. Use a separate working copy for a new comparison. A change to a question or a claim requires a new run for both models.

## Repeat with a warm-up

The December 14 repeat used the original model revisions and software. The table excludes one Ohio warm-up per model. Each measured pass had four questions.

| Model | Pass 1 accepted | Pass 2 accepted | Median seconds per prompt | Peak MiB |
| --- | ---: | ---: | ---: | ---: |
| [4B](repeat/4b.jsonl) | 2 of 4 | 2 of 4 | 3.511 | 7,794 |
| [30B](repeat/30b.jsonl) | 3 of 4 | 3 of 4 | 16.418 | 58,285 |

All 16 measured drafts matched the original response text for their model and case. Both models still misplaced the Naperville survey fact. The 4B model also misplaced the Ohio network fact. Keep the layer order check active.

The original first Ohio request took 14.444 seconds for 4B and 30.417 seconds for 30B. After warm-up, the first measured Ohio request took 3.539 and 16.533 seconds respectively. Peak allocation stayed the same for both models. These times describe generation on this host. They exclude model loading and rendering.

### Reproduce the repeat

1. Use a new directory for the [remote procedure](#repeat-the-model-run-on-a-remote-gpu-host).
2. Start the 4B job with two measured trials.

   ```sh
   tmux new-session -d -s geosvg_4b 'GEOSVG_TRIALS=2 CUDA_VISIBLE_DEVICES=0 python run.py 4b >4b.jsonl 2>4b.log'
   ```

3. Start the 30B job with two measured trials.

   ```sh
   tmux new-session -d -s geosvg_30b 'GEOSVG_TRIALS=2 CUDA_VISIBLE_DEVICES=1 python run.py 30b >30b.jsonl 2>30b.log'
   ```

4. Check each log for one completed Ohio warm-up.
5. Check each result file for eight measured rows.
6. Preserve the result files on persistent storage.
7. Run the report on the saved pair in `benchmark/repeat/`.

   ```sh
   .venv/bin/python -m benchmark.report --repeat
   ```

8. Compare the accepted cases with the original results.

The runner loads each model once. It runs Ohio once before the timed trials. It writes the warm-up duration to the log. The result files contain the two measured passes in the original case order. Each trial starts with Ohio. The runner resets the peak memory counter before each generation. The default single pass still uses the original procedure without a warm-up.

The report checks each trial separately. It rejects missing or reordered cases. The [regression test](../test_benchmark.py) checks the model revision, GPU type, software versions and accepted cases against the original files. This experiment checks repeatability on fixed questions with greedy decoding. It cannot estimate accuracy on new questions.
