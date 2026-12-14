"""Compile constrained shot plans into the existing offline players."""

import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .checks import check
from .plans import request_plan, saved_low

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "ohio/v2"
FACTS = json.loads(Path(__file__).with_name("facts.json").read_text())
TOPICS = {
    "ohio": ("crash", "severe", "network", "route 41"),
    "northsea": ("exploration", "missing", "pipeline", "sleipner"),
    "naperville": ("pipe risk", "logger", "radius", "break"),
    "ergis": ("lease", "company land", "well links", "oil"),
    "points": ("records", "coordinate", "duplicate", "unique"),
}


def select(prompt, case=None):
    words = re.sub(r"[^a-z0-9]+", " ", prompt.lower()).strip()
    if not words or len(prompt) > 500:
        raise ValueError("Supply a question of 1 to 500 characters.")
    named = [k for k in FACTS if k in words.replace(" ", "")]
    if named and case and named != [case]:
        raise ValueError("The question and the selected dataset disagree.")

    def matches(term):
        # Keep oilfield and oil-based, but exclude soil.
        return re.search(r"\boil", words) if term == "oil" else term in words

    choices = (
        [case]
        if case
        else named or [k for k, terms in TOPICS.items() if any(map(matches, terms))]
    )
    if len(choices) != 1 or choices[0] not in TOPICS:
        raise ValueError("Name one dataset or select a supported topic.")
    case = choices[0]
    focus = [i for i, term in enumerate(TOPICS[case]) if matches(term)]
    if not focus and not named and case != "points":
        raise ValueError("Ask about " + ", ".join(TOPICS[case]))
    return case, focus


def validate(plan, facts, duration):
    if not isinstance(plan, list) or len(plan) != 4:
        raise ValueError("Supply four shots.")
    for item, key in zip(plan, facts["claims"], strict=True):
        if (
            not isinstance(item, dict)
            or set(item) != {"fact", "seconds", "chord"}
            or item["fact"] != key
        ):
            raise ValueError(
                f"Expected fact {key} in layer order. Free text is prohibited."
            )
        if type(item["seconds"]) is not int or not 8 <= item["seconds"] <= 12:
            raise ValueError("Each shot needs 8 to 12 whole seconds.")
        notes = item["chord"]
        if (
            not isinstance(notes, list)
            or len(notes) != 4
            or any(type(n) is not int or not 36 <= n <= 72 for n in notes)
            or sorted(set(notes)) != notes
        ):
            raise ValueError("Use four ascending MIDI notes from 36 to 72.")
    if sum(s["seconds"] for s in plan) != duration:
        raise ValueError("The plan duration differs from the requested duration.")


def direct(facts, shots, focus, duration):
    order = focus + [i for i in range(4) if i not in focus]
    seconds = [8] * 4
    for _ in range(duration - 32):
        i = min(
            (i for i in order if seconds[i] < 12),
            key=lambda i: seconds[i] - (2 if i in focus else 0),
        )
        seconds[i] += 1
    return [
        {"fact": k, "seconds": t, "chord": s["chord"]}
        for k, t, s in zip(facts["claims"], seconds, shots, strict=True)
    ]


def snapshot(case):
    folder = MEDIA if case == "ohio" else ROOT / case
    page = (folder / ("adams.html" if case == "ohio" else case + ".html")).read_text()
    template = (folder / "player.html").read_text()
    # Match the whole trusted template before extracting the published display data.
    pattern = re.sub(r"\\{\\{(\w+)\\}\\}", r"(?P<\1>.*?)", re.escape(template))
    match = re.fullmatch(pattern, page, re.DOTALL)
    if not match:
        raise ValueError("Rebuild the player after editing its template.")
    data = json.loads(match["data"])
    if data["shots"] != json.loads((folder / "direction.json").read_text())["shots"]:
        raise ValueError("Rebuild the player after editing its direction.")
    return template.replace("{{geometry}}", match.groupdict().get("geometry", "")), data


def verify_database(case, database, data):
    """Re-export the source in isolation. Keep the published coastline for North Sea."""
    path = Path(database).resolve(strict=True)
    if not path.is_file() or path.suffix.lower() not in {".ddb", ".duckdb"}:
        raise ValueError("Supply a DuckDB file.")
    folder = ROOT / case
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        env = dict(os.environ, GEOSVG_DATABASE=str(path), PYTHONOPTIMIZE="0")

        def run(script, *args):
            subprocess.run(
                [sys.executable, folder / script, *args],
                cwd=work,
                env=env,
                check=True,
                stdout=sys.stderr,
            )

        run("export.py", *(["--check-only"] if case == "northsea" else []))
        if case == "ohio":
            for name in ["captions.txt", "story.js"]:
                shutil.copyfile(folder / name, work / name)
            run("build.py")
            if (work / "adams.svg").read_bytes() != (folder / "adams.svg").read_bytes():
                raise ValueError("The Ohio source differs from the reviewed map.")
        else:
            exported = json.loads((work / "display.json").read_text())
            if any(data[k] != v for k, v in exported.items()):
                raise ValueError("The source differs from the reviewed map.")


def package(template, data, audio):
    payload = json.dumps(data, allow_nan=False).replace("<", r"\u003c")
    return template.replace("{{audio}}", base64.b64encode(audio).decode()).replace(
        "{{data}}", payload
    )


def live_plan(facts, question, duration, effort):
    errors = []
    for attempt in (1, 2):
        try:
            plan = request_plan(
                facts, question, duration, effort, errors[-1] if errors else ""
            )
            validate(plan, facts, duration)
        except ValueError as error:
            errors.append(str(error))
        except (OSError, RuntimeError) as error:
            errors.append(f"Model request failed ({type(error).__name__}).")
            break
        else:
            return plan, {
                "planner": f"live-qwen4-{effort}",
                "attempts": attempt,
                "errors": errors,
            }
    return None, {"planner": "offline-fallback", "attempts": attempt, "errors": errors}


def generate(
    prompt,
    output,
    duration=40,
    case=None,
    database=None,
    plan=None,
    video=False,
    *,
    qwen4_low=False,
    table=None,
    live=False,
    high_reasoning=False,
    narrate=False,
    prove=False,
    prove_spatial=False,
):
    if type(duration) is not int or not 32 <= duration <= 48:
        raise ValueError("Use 32 to 48 seconds.")
    if high_reasoning and not live:
        raise ValueError("High reasoning requires live planning.")
    if table and case not in (None, "points"):
        raise ValueError("Select a table only for points.")
    case, focus = select(prompt, "points" if table else case)
    prove = prove or prove_spatial
    if prove and case != "points":
        raise ValueError("Lean proofs are available for point tables only.")
    if prove and qwen4_low:
        raise ValueError("The saved Qwen4 point plan cannot use grid proofs.")
    output = Path(output)
    if output.suffix != ".html":
        raise ValueError("Use an HTML output path.")
    movie = output.with_suffix(".mp4")
    for path in [output, movie] if video else [output]:
        if path.exists():
            raise FileExistsError(path)
    if case == "points":
        from .points import analyze

        facts, data = analyze(database, table, prove=prove, spatial=prove_spatial)
        template = Path(__file__).with_name("points.html").read_text()
    else:
        facts = FACTS[case]
        template, data = snapshot(case)
        check(case, data, facts)
        if database:
            verify_database(case, database, data)
    metadata = {}
    if live:
        if qwen4_low or plan is not None:
            raise ValueError("Select one planner.")
        effort = "high" if high_reasoning else "low"
        plan, metadata = live_plan(facts, prompt, duration, effort)
        if plan is None:
            plan = direct(facts, data["shots"], focus, duration)
    elif qwen4_low:
        if plan is not None or duration != 40:
            raise ValueError(
                "Use the saved Qwen4 plan alone with a duration of 40 seconds."
            )
        plan = saved_low(case, facts)
    elif plan is None:
        plan = direct(facts, data["shots"], focus, duration)
    validate(plan, facts, duration)
    for shot, item, layer in zip(data["shots"], plan, facts["layers"], strict=True):
        shot.update(item, layer=layer, caption=facts["claims"][item["fact"]])
    data["source"] = facts["source"]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "direction.json").write_text(
            json.dumps({"shots": data["shots"], "narrate": narrate})
        )
        subprocess.run([sys.executable, MEDIA / "score.py"], cwd=work, check=True)
        page = package(template, data, (work / "score.mp3").read_bytes())
        output.parent.mkdir(parents=True, exist_ok=True)
        if video:
            (work / "story.html").write_text(page)
            subprocess.run(
                [sys.executable, MEDIA / "render.py", "story"],
                cwd=work,
                check=True,
                stdout=sys.stderr,
            )
            with movie.open("xb") as file:
                file.write((work / "story.mp4").read_bytes())
    with output.open("x", encoding="utf8") as file:
        file.write(page)
    return {
        "case": case,
        "file": str(output.resolve()),
        **({"planner": "saved-qwen4-low"} if qwen4_low else {}),
        **metadata,
        **({"snapshot_sha256": data["proof"]["snapshot"]} if prove_spatial else {}),
        **(
            {"proof": "lean-spatial-peak-share" if prove_spatial else "lean-peak-share"}
            if prove
            else {}
        ),
        "source": facts["source"],
        "shots": data["shots"],
    }
