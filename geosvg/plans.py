"""Read saved model drafts. The engine validates the decoded plan before rendering."""

import json
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "benchmark"


def read_rows(name):
    return [
        json.loads(line)
        for line in (RESULTS / f"{name}.jsonl").read_text().splitlines()
    ]


def decode(row, unwrap=False):
    if row.get("finish", "stop") != "stop":
        raise ValueError("Incomplete response")
    text = row["draft"].strip()
    if unwrap and text.startswith("```json\n") and text.endswith("\n```"):
        text = text[8:-4]
    return json.loads(text)


def saved_low(case, facts):
    if case == "points":
        expected = json.loads((RESULTS / "usda.json").read_text())
        expected.pop("question")
        if facts != expected:
            raise ValueError(
                "The saved point plan requires the USDA benchmark aggregates."
            )
        case = "usda"
    rows = [row for row in read_rows("q4-low") if row["case"] == case]
    if len(rows) != 1:
        raise ValueError(f"Expected one saved Qwen4 plan for {case}.")
    row = rows[0]
    if (
        row.get("model") != "Qwen/Qwen4-35B-A3B"
        or row.get("effort") != "low"
        or row.get("finish") != "stop"
        or row.get("frame") is not None
    ):
        raise ValueError("Expected a complete Qwen4 BF16 low-reasoning plan.")
    return decode(row, unwrap=True)


def request_plan(facts, question, duration, effort, correction=""):
    from benchmark.prompt import complete, planning_prompt

    schema = {
        "type": "array",
        "minItems": 4,
        "maxItems": 4,
        "items": {
            "type": "object",
            "additionalProperties": False,
            "required": ["fact", "seconds", "chord"],
            "properties": {
                "fact": {"type": "string", "enum": sorted(facts["claims"])},
                "seconds": {"type": "integer", "minimum": 8, "maximum": 12},
                "chord": {
                    "type": "array",
                    "minItems": 4,
                    "maxItems": 4,
                    "items": {"type": "integer", "minimum": 36, "maximum": 72},
                },
            },
        },
    }
    content = planning_prompt(dict(facts, question=question), duration)
    if correction:
        content += (
            "\nThe previous plan failed this check. "
            + correction
            + " Return a new plan."
        )
    choice = complete(content, effort, schema=schema)["choices"][0]
    return decode(
        {"draft": choice["message"]["content"] or "", "finish": choice["finish_reason"]}
    )
