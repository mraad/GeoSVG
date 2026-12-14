"""Run one model on a GPU. Send only the reviewed fact catalog to the model."""

import json
import os
import sys
import time
from pathlib import Path

import torch
import transformers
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
for case, facts in json.loads(Path("facts.json").read_text()).items():
    prompt = f"""Plan four shots for this map. {facts["question"]}
Follow this layer order: {", ".join(facts["layers"])}.
Choose the matching fact ID for each layer. Use every ID once.
{json.dumps(facts["claims"], sort_keys=True)}
Give each shot 8 to 12 whole seconds. Total exactly 40 seconds.
Choose four strictly ascending MIDI integers from 36 to 72 for each chord.
Return a JSON array only. Each item must have exactly these keys:
{{"fact":"id","seconds":10,"chord":[38,45,53,64]}}"""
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
    output = tokens[0, inputs.input_ids.shape[1] :]
    print(
        json.dumps(
            {
                "case": case,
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
