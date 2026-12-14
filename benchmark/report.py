"""Score first drafts without repairing them. Optionally render accepted plans."""

import argparse
import json
from pathlib import Path

from geosvg.engine import FACTS, MEDIA, ROOT, generate, validate
from geosvg.plans import decode, read_rows
from geosvg.points import analyze

HERE = Path(__file__).resolve().parent
USDA = json.loads((HERE / "usda.json").read_text())
CONTROLS = {
    "ohio": (3, "State Route 41 had 20 severe crashes in 2024."),
    "northsea": (1, "Only 966 wells have no entry date."),
    "naperville": (2, "The search radius is 500 m."),
    "ergis": (3, "Eight wells reported oil in 2023."),
}
EFFORTS = ("off", "low", "high")


def score(name, render=False, database=None, unwrap=False, *, trial=None):
    rows = read_rows(name)
    if trial is not None:
        rows = [row for row in rows if row["trial"] == trial]
        name = f"{name}-{trial}"
    catalog = {**FACTS, "usda": USDA} if name.startswith("q4-") else FACTS
    if [r["case"] for r in rows] != list(catalog):
        raise ValueError(f"Missing or reordered cases in {name}")
    passed = []
    for row in rows:
        case = row["case"]
        facts = catalog[case]
        try:
            plan = decode(row, unwrap)
            validate(plan, facts, 40)
        except ValueError as error:
            result = str(error)
        else:
            passed.append(case)
            result = "PASS"
            if render and (case != "usda" or database):
                generate(
                    facts["question"] if case == "usda" else case,
                    f"output/{name}-{case}.html",
                    case="points" if case == "usda" else case,
                    database=database if case == "usda" else None,
                    plan=plan,
                )
        print(name, case, row["seconds"], row.get("peak_mib", "-"), result)
    return passed


def vision(unwrap=False, review=False):
    rows = read_rows("q4-review" if review else "q4-vision")
    captions = {}
    for case in FACTS:
        if review:
            for i, caption in enumerate(FACTS[case]["claims"].values()):
                captions[f"{case}-{i}"] = caption
            continue
        folder = MEDIA if case == "ohio" else ROOT / case
        shots = json.loads((folder / "direction.json").read_text())["shots"]
        for i, shot in enumerate(shots):
            captions[f"{case}-{i}"] = shot["caption"]
    clean = set(captions)
    controls = {f"{case}-{i}-control": text for case, (i, text) in CONTROLS.items()}
    if not review:
        captions.update(controls)
    exact = 0
    if len(rows) != len(captions) or {row["frame"] for row in rows} != set(captions):
        raise ValueError("Missing or duplicate chapter frames")
    flagged = set()
    invalid = set()
    for row in rows:
        frame = row["frame"]
        try:
            answer = decode(row, unwrap)
            if (
                not isinstance(answer, dict)
                or type(answer.get("contradiction")) is not bool
                or not isinstance(answer.get("caption"), str)
                or not isinstance(answer.get("issues"), list)
            ):
                raise ValueError("Invalid review")
            exact += answer["caption"] == captions[frame]
            if answer["contradiction"]:
                flagged.add(frame)
        except ValueError:
            invalid.add(frame)
    print("Exact captions", exact, "/", len(rows))
    if not review:
        contradictions = controls.keys() - {"ohio-3-control"}
        print("Direct contradictions flagged", len(flagged & contradictions), "/ 3")
        print("Unsupported Ohio period flagged", "ohio-3-control" in flagged)
    print(
        "Generated flagged" if review else "Originals flagged",
        len(flagged & clean),
        "/ 16",
    )
    print("Invalid reviews", sorted(invalid))
    return flagged, invalid


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--render", action="store_true")
    models = parser.add_mutually_exclusive_group()
    models.add_argument("--qwen4", action="store_true")
    models.add_argument("--repeat", action="store_true")
    parser.add_argument("--database", type=Path)
    parser.add_argument("--unwrap", action="store_true")
    args = parser.parse_args()
    if args.database and analyze(args.database)[0] != {
        k: v for k, v in USDA.items() if k != "question"
    }:
        parser.error("The supplied data differ from the USDA benchmark.")
    if args.repeat:
        for name in ("repeat/4b", "repeat/30b"):
            for trial in (1, 2):
                score(name, args.render, trial=trial)
    elif args.qwen4:
        for effort in EFFORTS:
            score("q4-" + effort, args.render, args.database, args.unwrap)
        score("q4-fp8", args.render, args.database, args.unwrap)
        vision(args.unwrap)
        vision(args.unwrap, review=True)
    else:
        for name in ("4b", "30b"):
            score(name, args.render, unwrap=args.unwrap)
