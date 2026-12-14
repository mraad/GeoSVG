"""Score first drafts without repairing them. Optionally render accepted plans."""

import json
import sys
from pathlib import Path

from geosvg.engine import FACTS, generate, validate

for model in ("4b", "30b"):
    rows = [
        json.loads(line)
        for line in Path("benchmark", model + ".jsonl").read_text().splitlines()
    ]
    assert [r["case"] for r in rows] == list(FACTS)
    for row in rows:
        case = row["case"]
        facts = FACTS[case]
        try:
            plan = json.loads(row["draft"])
            validate(plan, facts, 40)
        except ValueError as error:
            result = str(error)
        else:
            result = "PASS"
            if "--render" in sys.argv:
                generate(
                    facts["question"],
                    f"output/{model}-{case}.html",
                    case=case,
                    plan=plan,
                )
        print(model, case, row["seconds"], row["peak_mib"], result)
