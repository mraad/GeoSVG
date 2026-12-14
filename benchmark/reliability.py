"""Run from the project root with a tunnel to gc6. Save only aggregate results."""

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from geosvg.engine import FACTS, live_plan
from geosvg.pitch import counts_by_cell, pitch
from geosvg.points import analyze

from .prompt import complete
from .report import USDA


def measure(job):
    case, facts, trial = job
    start = time.monotonic()
    plan, meta = live_plan(facts, facts["question"], 40, "low")
    return {
        "case": case,
        "trial": trial,
        **meta,
        "seconds": round(time.monotonic() - start, 3),
        "plan": plan,
    }


def explore(job):
    i, (path, table) = job
    counts = counts_by_cell(Path(path), table)
    prompt = f"""An anonymous grid counts distinct IDs. Columns A to D run west to east, rows 1 to 4 south to north. {json.dumps(counts)}
Choose one interesting spatial pattern independently. Write a plain headline and one sentence of numeric evidence using cell labels. End with one practical check for the reader. Use at most 65 words. Do not infer causes or data collection methods."""
    choice = complete(prompt, "high")["choices"][0]
    return {
        "case": f"T{i:02}",
        "finish": choice["finish_reason"],
        "draft": choice["message"]["content"],
    }


def propose(job):
    i, (path, table) = job
    result = {"case": f"T{i:02}"}
    try:
        suggestion = pitch(Path(path), table)
        result.update(verified=True, **suggestion["unreviewed_draft"])
    except (ValueError, RuntimeError, OSError) as error:
        result.update(verified=False, error=type(error).__name__)
    return result


def run(jobs):
    with ThreadPoolExecutor(max_workers=10) as pool:
        for result in pool.map(measure, jobs):
            print(json.dumps(result), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--tables", type=Path, help="Private JSON list of [file,table] pairs"
    )
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--pitch", action="store_true")
    modes.add_argument("--explore", action="store_true")
    args = parser.parse_args()
    if (args.pitch or args.explore) and not args.tables:
        parser.error("Supply --tables for story experiments.")
    if args.tables:
        tables = json.loads(args.tables.read_text())
        if args.pitch or args.explore:
            with ThreadPoolExecutor(max_workers=10) as pool:
                for result in pool.map(
                    explore if args.explore else propose, enumerate(tables, 1)
                ):
                    print(json.dumps(result), flush=True)
            parser.exit()
        jobs = []
        for i, (path, table) in enumerate(tables, 1):
            facts, _ = analyze(Path(path), table)
            jobs.append(
                (
                    f"T{i:02}",
                    dict(
                        facts,
                        question="Which records can we map and what do the counts tell us?",
                    ),
                    1,
                )
            )
        run(jobs)
    else:
        cases = {**FACTS, "usda": USDA}
        warm = measure(("ohio", cases["ohio"], 0))
        if warm["plan"] is None:
            raise SystemExit(warm["errors"])
        for trial in (1, 2):
            run([(case, facts, trial) for case, facts in cases.items()])
