# Qwen4 map planning and visual review

[Qwen3 baseline](README.md) · [Planner](qwen4.py) · [Frame capture](frames.py) · [Score the results](report.py)

## Use a checked plan offline

Run `.venv/bin/python -m geosvg generate --prompt Naperville --qwen4-low --output output/naperville-low.html` from the repository root. The [engine guide](../docs/ENGINE.md#use-a-saved-qwen4-plan) lists the input limits.

See the [structured repeat](RELIABILITY.md) for the later live test. The results below describe the original unconstrained requests.

## Recommendation

Use **Qwen4 BF16 with low reasoning** for the next planning trial. Keep the plan validator and a human reviewer. Low and high reasoning produced the correct fact order for all five cases. Low reasoning used 2,460 completion tokens. High reasoning used 3,521. Each configuration had one trial per case.

The strict result differs from the fact-order result. The prompt requests a JSON array. Qwen4 often enclosed the array in a Markdown code block. A strict JSON parser rejected those responses. A second check removed one complete JSON code fence. It did not change an ID, a duration or a note. Both checks then used the same validator.

<img src="images/naperville-q4.png" width="640" alt="Qwen4 low-reasoning plan for Naperville. Chapter three shows nine pipe segments within 100 metres.">

The Naperville case separated the models. Both Qwen3 drafts and the Qwen4 drafts with reasoning off started with the survey. Low and high reasoning started with the pipe network. Both put the search radius in chapter three. Both Naperville responses required removal of the code fence.

## Planning results

The first two score columns use the four original maps. The last column shows the fifth case separately. Each link opens the saved first drafts.

| Model and mode | Strict JSON and valid plan | Valid after optional fence removal | USDA after optional fence removal |
| --- | ---: | ---: | --- |
| [Qwen3 4B](4b.jsonl) | 2/4 | 2/4 | No trial |
| [Qwen3 Coder 30B](30b.jsonl) | 3/4 | 3/4 | No trial |
| [Qwen4 BF16 off](q4-off.jsonl) | 0/4 | 3/4 | Reject |
| [Qwen4 BF16 low](q4-low.jsonl) | 2/4 | 4/4 | Pass |
| [Qwen4 BF16 high](q4-high.jsonl) | 0/4 | 4/4 | Pass |
| [Qwen4 FP8 off](q4-fp8.jsonl) | 0/4 | 2/4 | Reject |

The low setting returned plain JSON for Ohio and North Sea. The other 18 Qwen4 planning responses included a fence. All 20 requests completed within their token limits. The strict Qwen3 Coder score remains the best if the client accepts only plain JSON.

The FP8 run used one GPU. The BF16 run used two GPUs. The FP8 North Sea plan used `7` in place of `dated`. The validator rejected that ID. The FP8 trial only covered reasoning off. The trial cannot establish the accuracy of FP8 with reasoning enabled.

### Request time in seconds

| Case | BF16 off | BF16 low | BF16 high | FP8 off |
| --- | ---: | ---: | ---: | ---: |
| Ohio | 11.897 | 25.745 | 36.909 | 13.412 |
| North Sea | 11.823 | 31.484 | 39.914 | 12.757 |
| Naperville | 11.896 | 40.732 | 62.004 | 13.411 |
| ERGIS | 11.262 | 45.524 | 51.857 | 13.326 |
| USDA | 11.822 | 35.808 | 64.139 | 13.325 |

The server reported 33.59 GiB per GPU at BF16 model load and 36.51 GiB on the FP8 GPU at load. These figures exclude later cache reservations. They do not represent peak memory. Concurrent requests share the same server. Do not add the request times to estimate batch duration.

The test rendered 15 accepted plans after the optional format check. Chromium opened all 15 files offline. It checked audio duration, chapter navigation, caption bounds and JavaScript errors. The four original template tests also passed.

## Visual findings

The [published-frame responses](q4-vision.jsonl) contain 16 original frames and four altered frames. The [self-review responses](q4-review.jsonl) cover 16 chapters from the four maps rendered with the low setting. The USDA map stayed local. All visual requests used reasoning off.

| Check | Result after fence removal |
| --- | ---: |
| Direct contradictions flagged | 2 of 3 |
| Unsupported Ohio time period flagged | Yes |
| Original frames flagged in error | 2 of 16 |
| New low-reasoning frames flagged | 0 of 16 |
| Exact caption transcriptions on originals and controls | 8 of 20 |
| Exact caption transcriptions on generated frames | 8 of 16 |

Only one of the 36 visual responses was plain JSON. The other 35 required fence removal. All 36 then passed the response format check. An invalid review does not count as a clean frame.

- **Missed error.** The Naperville control specified 500 m. The model described the conflict with 100 m in its notes. It set the contradiction field to false. The score uses that field.
- **False alarm in Ohio.** The model disputed the decrease of 143 crashes. The calculation is 561 minus 418, which equals 143.
- **False alarm in ERGIS.** The model treated 17 lease IDs and 21 lease–well pairs as conflicting counts. One lease can link to several wells.
- **Transcription limit.** The model sometimes returned the headline in place of the caption. For example, it returned “Around the signal” for the Naperville search area.

An absence of flags cannot certify the generated maps. The renderer inserted the same approved text that the reviewer received as reference. The review tests consistency with a supplied fact. It does not verify the database independently.

## Test design

The planning test uses the same four questions, layer order and claim IDs as the Qwen3 test. The fifth question uses the [USDA aggregate counts](usda.json). Only the Qwen4 test includes that question. The original four cases determine the comparison score.

The model selects a fact for each scene. It assigns a duration and a chord. The engine supplies the caption. The model cannot insert a new claim into a valid plan.

1. Check for four shots.
2. Match each fact ID to its layer.
3. Check for a duration of 8 to 12 seconds per shot.
4. Check for a total of 40 seconds.
5. Check for four strictly increasing MIDI numbers per chord.
6. Reject a number outside the range from 36 to 72.
7. Reject any additional field.

The report calls the [GeoSVG validator](../geosvg/engine.py). It does not repair a draft. The renderer accepts only a plan that passes every check.

## Visual review

The test captures each published chapter at 95 percent of its duration. Chromium draws a frame of 1280 × 720 pixels. The test creates four extra frames. Three extra frames contradict a supplied value. The Ohio frame makes an unsupported claim about a single year. The capture script changes the browser text temporarily. The published files stay unchanged.

| Published view | Test view with an unsupported caption |
| --- | --- |
| <img src="images/ohio-3.png" width="420" alt="The published Ohio frame gives the period 2020 through 2024 for 20 severe crashes."> | <img src="images/ohio-3-control.png" width="420" alt="Negative control. The test caption assigns all 20 severe crashes to 2024."> |

The Ohio control tests a time period. The large value remains 20. The test caption assigns that total to a single year. The street record gives a five-year total. It does not establish how many of those crashes occurred in 2024. The total permits all 20 to fall in one year. The report therefore excludes Ohio from the direct contradiction count. The original model responses remain unchanged.

| Case | Chapter | Reference | Error in the test caption |
| --- | ---: | --- | --- |
| Ohio | 4 | 20 severe crashes in 2020–2024 | Assigns all 20 to 2024 |
| North Sea | 2 | 1,966 undated wells | Gives 966 |
| Naperville | 3 | 100 m search radius | Gives 500 m |
| ERGIS | 4 | Three reporting wells in 2023 | Gives eight |

The model receives one image and one reference fact per request. The request excludes the file name and the control label. The model must read the caption and report a contradiction as a Boolean value. It can also report label overlap, low contrast, chart scale problems and missing geographic context.

Only the contradiction field has a labeled test set. The other observations need human review. A true statement can differ from the reference wording. The test does not require every caption to repeat every fact.

## Runtime

The experiment uses the [standard Qwen4-35B-A3B checkpoint](https://huggingface.co/Qwen/Qwen4-35B-A3B/tree/c93e56b88723044caa5fb44d752795e41f7a0cc8). The checkpoint uses BF16 weights. The standard run uses two RTX PRO 6000 Blackwell GPUs. Each GPU has 96 GB of memory. Tensor parallelism splits the model across those GPUs.

The [vLLM recipe](https://recipes.vllm.ai/Qwen/Qwen4-35B-A3B) describes the Qwen4 server. The test uses a loopback endpoint. It does not send a database, location table or model prompt to an external inference service.

| Setting | Value |
| --- | --- |
| Model revision | `c93e56b88723044caa5fb44d752795e41f7a0cc8` |
| vLLM wheel | `0.35.0rc1.dev966+gb57554f3f` |
| Python | 3.12 |
| Context limit | 12,288 tokens |
| Temperature | 0 |
| Concurrent requests | Up to five |
| Output limit with reasoning off | 512 tokens |
| Output limit with low or high reasoning | 4,096 tokens |
| Visual review | Reasoning off |

The Qwen3 runner measures a single generation on one GPU. The Qwen4 runner measures elapsed time from the local HTTP request to the response. It includes queue time. The timing methods differ. Do not infer a speed increase from this comparison.

The JSONL files contain final answers, token counts and completion status. A token count can include reasoning tokens. The runner discards the reasoning text.

## Repeat the test

### Prepare the input

Use the [GeoSVG environment](../docs/ENGINE.md#prepare-the-environment) on the workstation. Install Chromium with the command in the [film procedure](../docs/ENGINE.md#make-a-film).

1. Open the repository root.
2. Capture the frames.

   ```sh
   .venv/bin/python -m benchmark.frames
   ```

3. Check for 20 PNG files in `output/q4/frames`.
4. Create a new run directory on the remote NVMe volume.
5. Copy the complete `frames` directory into the run directory.
6. Copy the files listed below into the run directory.

| Source | Remote file |
| --- | --- |
| [Planning prompt](prompt.py) | `prompt.py` |
| [Qwen4 runner](qwen4.py) | `qwen4.py` |
| [Original facts](../geosvg/facts.json) | `facts.json` |
| [Fifth case](usda.json) | `usda.json` |

The runner uses exclusive file creation. Use a separate directory for each trial. A repeated run in the same directory stops if the result file exists.

### Prepare the remote environment

Use a Linux x86-64 GPU host. The commands assume that `uv`, the Hugging Face CLI and `tmux` are available. Set the cache paths to directories on the NVMe volume. Use an environment separate from the Qwen3 runner.

1. Open the run directory.
2. Set the cache variables.

   ```sh
   export XDG_CACHE_HOME=/opt/dlami/nvme/cache
   export HF_HOME=$XDG_CACHE_HOME/huggingface
   export UV_CACHE_DIR=$XDG_CACHE_HOME/uv
   export TORCH_HOME=$XDG_CACHE_HOME/torch
   export TRITON_CACHE_DIR=$PWD/triton
   export CUDA_CACHE_PATH=$PWD/cuda
   export TMPDIR=$PWD/tmp
   ```

3. Create the temporary directory.

   ```sh
   mkdir -p "$TMPDIR"
   ```

4. Create the environment.

   ```sh
   uv venv --python 3.12 env
   ```

5. Install the pinned GPU wheel.

   ```sh
   uv pip install --python env/bin/python \
     https://wheels.vllm.ai/b57554f3f2200b09ac5a00859cbe6499ae58d7bf/vllm-0.35.0rc1.dev966%2Bgb57554f3f-cp311-abi3-manylinux_2_28_x86_64.whl
   ```

6. Download the checkpoint.

   ```sh
   tmux new-session -d -s q4_weights -e "HF_HOME=$HF_HOME" -e "TMPDIR=$TMPDIR" 'hf download Qwen/Qwen4-35B-A3B --revision c93e56b88723044caa5fb44d752795e41f7a0cc8 >weights.log 2>&1'
   ```

7. Check the final line of `weights.log` for the snapshot path.
8. Inspect the Python files in the pinned snapshot before enabling the custom tokenizer.

### Run the server

The server loads Python code from the pinned model snapshot. Use a trusted snapshot. The loopback port is for the benchmark process on the same machine.

1. Select two free GPUs.
2. Set the server environment.

   ```sh
   export CUDA_VISIBLE_DEVICES=0,1
   export HF_HUB_OFFLINE=1
   export VLLM_USE_RUST_FRONTEND=1
   export VLLM_NO_USAGE_STATS=1
   export MODEL=$(tail -1 weights.log)
   ```

3. Start the server.

   ```sh
   tmux new-session -d -s geo_q4 \
     -e "MODEL=$MODEL" -e "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES" \
     -e "HF_HOME=$HF_HOME" -e "XDG_CACHE_HOME=$XDG_CACHE_HOME" \
     -e "TRITON_CACHE_DIR=$TRITON_CACHE_DIR" -e "CUDA_CACHE_PATH=$CUDA_CACHE_PATH" \
     -e "TMPDIR=$TMPDIR" -e "TORCH_HOME=$TORCH_HOME" \
     -e HF_HUB_OFFLINE=1 -e VLLM_USE_RUST_FRONTEND=1 -e VLLM_NO_USAGE_STATS=1 \
     'env/bin/vllm serve "$MODEL" \
     --served-model-name geosvg --host 127.0.0.1 --port 18445 \
     --trust-remote-code --tensor-parallel-size 2 --max-model-len 12288 \
     --max-num-seqs 16 --disable-flashinfer-autotune \
     --reasoning-parser qwen4 --enforce-eager >server.log 2>&1'
   ```

4. Check `server.log` for startup errors.
5. Wait for the health check to return HTTP 200.

   ```sh
   curl -fsS -w '%{http_code}\\n' http://127.0.0.1:18445/health
   ```

6. Start the benchmark.

   ```sh
   tmux new-session -d -s q4_run 'env/bin/python qwen4.py >run.log 2>&1'
   ```

7. Check for five lines in each planning file.
8. Check for 20 lines in `q4-vision.jsonl`.
9. Copy the result files to persistent storage.
10. Run the [self-review procedure](#review-the-generated-chapters) before server shutdown.
11. Stop the server with `tmux send-keys -t geo_q4 C-c`.
12. Check that the job sessions closed.
13. Check the GPU allocation with `nvidia-smi`.

The first start can take several minutes. The server compiles GPU kernels. Check the progress in the log before restarting it. Do not stop unrelated sessions.

### Review the generated chapters

1. Copy the five low-reasoning results to the local `benchmark/q4-low.jsonl` file in a separate working copy.
2. Render the four published cases from the repository root.

   ```sh
   .venv/bin/python -c 'from benchmark.report import score; score("q4-low", render=True, unwrap=True)'
   ```

3. Confirm that all four published cases passed.

   If any published case fails, stop the self-review. Record the rejection. Do not reuse frames from another trial. Continue with server shutdown.

4. Capture the 16 new chapter frames.

   ```sh
   .venv/bin/python -m benchmark.frames --self-review
   ```

5. Copy `output/q4/review` to the remote run directory as `review`.
6. Start the review with the BF16 server.

   ```sh
   tmux new-session -d -s q4_self 'env/bin/python qwen4.py --self-review >review.log 2>&1'
   ```

7. Check for 16 lines in `q4-review.jsonl`.
8. Copy the results to persistent storage.

### Run the FP8 deployment test

Use the [official FP8 checkpoint](https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8/tree/96ea0a8503cae69ab63ba4710bce595e50d2998e). This test uses a single GPU and the five planning prompts with reasoning off. It keeps the BF16 results separate.

1. Download the FP8 snapshot.

   ```sh
   tmux new-session -d -s q4_fp_weights -e "HF_HOME=$HF_HOME" -e "TMPDIR=$TMPDIR" 'HF_HUB_OFFLINE=0 hf download Qwen/Qwen4-35B-A3B-FP8 --revision 96ea0a8503cae69ab63ba4710bce595e50d2998e >fp8weights.log 2>&1'
   ```

2. Check the snapshot path in `fp8weights.log`.
3. Select one free GPU with `CUDA_VISIBLE_DEVICES`.
4. Set `MODEL` to the FP8 snapshot path.
5. Start the server with the changes in the table.

   | Setting | Standard | FP8 |
   | --- | --- | --- |
   | Session | `geo_q4` | `geo_q4fp` |
   | Port | 18445 | 18446 |
   | Tensor parallel size | 2 | 1 |
   | Log | `server.log` | `fp8server.log` |

6. Check the health endpoint on port 18446.
7. Run the planning test.

   ```sh
   tmux new-session -d -s q4_fp_run 'env/bin/python qwen4.py --fp8 >fprun.log 2>&1'
   ```

8. Copy `q4-fp8.jsonl` to persistent storage.
9. Stop the FP8 server with `tmux send-keys -t geo_q4fp C-c`.
10. Check that the GPU is free.

### Score the saved drafts locally

Use the checked-in files to reproduce the published scores. For a new trial, use a clean scoring copy with an empty `output/` directory. Keep the self-review working copy separate. Copy all six result files from the same trial into the scoring copy under `benchmark/`. Do not mix a partial run with checked-in results.

| Files | Expected lines per file |
| --- | ---: |
| `q4-off.jsonl`, `q4-low.jsonl`, `q4-high.jsonl`, `q4-fp8.jsonl` | 5 |
| `q4-vision.jsonl` | 20 |
| `q4-review.jsonl` | 16 |

1. Open the repository root in the scoring copy.
2. Run the Qwen4 report.

   ```sh
   .venv/bin/python -m benchmark.report --qwen4
   ```

3. Repeat the scoring with the optional fence check.

   ```sh
   .venv/bin/python -m benchmark.report --qwen4 --unwrap
   ```

4. Render the accepted plans into unused output paths.

   ```sh
   .venv/bin/python -m benchmark.report --qwen4 --unwrap --render
   ```

5. Check the generated maps in Chromium.

   ```sh
   .venv/bin/python smoke.py output/q4-*.html
   ```

The report scores USDA from the saved aggregates. To render that map, add `--database /data/usda.ddb` to the render command. The report compares the new aggregate facts with the saved facts before it renders. The source coordinates remain local.
