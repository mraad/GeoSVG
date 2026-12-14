"""Run one model on a GPU. Send only the reviewed fact catalog to the model."""

import json
import os
import sys
import time
from pathlib import Path

import torch
import transformers
from prompt import planning_prompt
from transformers import AutoModelForCausalLM, AutoTokenizer

models = {
    "4b": "Qwen/Qwen3-4B-Instruct-2507",
    "30b": "Qwen/Qwen3-Coder-30B-A3B-Instruct",
}
name = models[sys.argv[1]]
revision = {
    "4b": "cdbee75f17c01a7cc42f958dc650907174af0554",
    "30b": "b2cff646eb4bb1d68355c01b18ae02e7cf42d120",
}[sys.argv[1]]
snapshot = (
    Path(os.environ["HF_HOME"])
    / "hub"
    / ("models--" + name.replace("/", "--"))
    / "snapshots"
    / revision
)
tok = AutoTokenizer.from_pretrained(snapshot, local_files_only=True)
model = (
    AutoModelForCausalLM.from_pretrained(snapshot, dtype="auto", local_files_only=True)
    .to("cuda")
    .eval()
)
catalog = json.loads(Path("facts.json").read_text())
trials = int(os.environ.get("GEOSVG_TRIALS", "1"))
if trials < 1:
    raise ValueError("Use a positive number of trials.")
cases = list(catalog) * trials
if trials > 1:
    cases.insert(0, cases[0])
for index, case in enumerate(cases):
    facts = catalog[case]
    prompt = planning_prompt(facts)
    chat = tok.apply_chat_template(
        [{"role": "user", "content": prompt}],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )
    inputs = tok(chat, return_tensors="pt").to(model.device)
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    start = time.perf_counter()
    with torch.inference_mode():
        tokens = model.generate(**inputs, max_new_tokens=512, do_sample=False)
    torch.cuda.synchronize()
    elapsed = time.perf_counter() - start
    if trials > 1 and index == 0:
        print(
            f"Warm-up complete for {case} in {elapsed:.3f}s",
            file=sys.stderr,
            flush=True,
        )
        continue
    output = tokens[0, inputs.input_ids.shape[1] :]
    print(
        json.dumps(
            {
                "case": case,
                **({"trial": (index - 1) // len(catalog) + 1} if trials > 1 else {}),
                "model": name,
                "revision": revision,
                "torch": torch.__version__,
                "transformers": transformers.__version__,
                "gpu": torch.cuda.get_device_name(),
                "seconds": round(elapsed, 3),
                "peak_mib": round(torch.cuda.max_memory_allocated() / 2**20),
                "tokens": len(output),
                "draft": tok.decode(output, skip_special_tokens=True),
            }
        ),
        flush=True,
    )
