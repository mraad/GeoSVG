"""Run beside the loopback-only Qwen4 server. Retain final answers and usage only."""

import base64
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from prompt import complete, planning_prompt

if sys.argv[1:] not in ([], ["--fp8"], ["--self-review"]):
    raise SystemExit("Use --fp8 or --self-review, or omit both.")
FP8 = sys.argv[1:] == ["--fp8"]
REVIEW = sys.argv[1:] == ["--self-review"]
REVISION = (
    "96ea0a8503cae69ab63ba4710bce595e50d2998e"
    if FP8
    else "c93e56b88723044caa5fb44d752795e41f7a0cc8"
)
PORT = 18446 if FP8 else 18445
facts = json.loads(Path("facts.json").read_text())
facts["usda"] = json.loads(Path("usda.json").read_text())


def request(job):
    case, effort, frame = job
    if frame:
        chapter = int(frame.stem.split("-")[1])
        caption = list(facts[case]["claims"].values())[chapter]
        text = f"""Review this map frame. The reference fact for this chapter is: {caption}
Other accurate captions are allowed. A contradiction is a visible claim inconsistent with the reference, not an omitted fact. Read the actual caption. Check label overlap, contrast, chart scales, geographic context and agreement of caption and map. Report only visible problems. Return JSON only with keys caption (verbatim string), contradiction (boolean), issues (array of short strings)."""
        url = "data:image/png;base64," + base64.b64encode(frame.read_bytes()).decode()
        content = [
            {"type": "text", "text": text},
            {"type": "image_url", "image_url": {"url": url}},
        ]
    else:
        content = planning_prompt(facts[case])
    start = time.monotonic()
    response = complete(content, effort, PORT)
    choice = response["choices"][0]
    answer = choice["message"].get("content") or ""
    return {
        "case": case,
        "frame": frame.stem if frame else None,
        "effort": effort,
        "model": "Qwen/Qwen4-35B-A3B" + ("-FP8" if FP8 else ""),
        "revision": REVISION,
        "seconds": round(time.monotonic() - start, 3),
        "tokens": response["usage"]["completion_tokens"],
        "finish": choice["finish_reason"],
        "draft": answer,
    }


if __name__ == "__main__":
    frames = sorted(Path("review" if REVIEW else "frames").glob("*.png"))
    assert FP8 or len(frames) == (16 if REVIEW else 20)
    modes = ("off", "low", "high", "vision")
    if FP8:
        modes = ("off",)
    if REVIEW:
        modes = ("review",)
    with ThreadPoolExecutor(max_workers=5) as pool:
        for effort in modes:
            jobs = (
                [(p.stem.split("-")[0], "off", p) for p in frames]
                if effort in ("vision", "review")
                else [(case, effort, None) for case in facts]
            )
            with Path("q4-fp8.jsonl" if FP8 else f"q4-{effort}.jsonl").open("x") as out:
                for row in pool.map(request, jobs):
                    print(json.dumps(row), file=out, flush=True)
                    print(
                        effort,
                        row["case"],
                        row["seconds"],
                        row["tokens"],
                        row["finish"],
                        flush=True,
                    )
