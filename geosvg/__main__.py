import argparse
import json
from pathlib import Path

from .engine import TOPICS, generate

parser = argparse.ArgumentParser(description="Build one offline GeoSVG map.")
parser.add_argument("command", choices=["generate", "discover", "pitch"])
parser.add_argument("--prompt")
parser.add_argument("--output", type=Path)
parser.add_argument("--case", choices=TOPICS)
sources = parser.add_mutually_exclusive_group()
sources.add_argument("--database", type=Path)
sources.add_argument(
    "--geocowork", action="store_const", const="geocowork", dest="database"
)
parser.add_argument("--table")
parser.add_argument("--narrate", action="store_true")
parser.add_argument("--duration", type=int, default=40)
plans = parser.add_mutually_exclusive_group()
plans.add_argument("--live", action="store_true")
plans.add_argument("--plan", type=Path)
plans.add_argument(
    "--qwen4-low",
    action="store_true",
    help="Use the saved 40-second Qwen4 BF16 low-reasoning plan.",
)
parser.add_argument(
    "--high-reasoning",
    action="store_true",
    help="Use high reasoning with --live for complex relationships.",
)
parser.add_argument(
    "--prove",
    action="store_true",
    help="Require a Lean proof of the point grid peak and share.",
)
parser.add_argument(
    "--prove-spatial",
    action="store_true",
    help="Check unique IDs and grid assignment. Includes ID ranks and relative coordinates for up to 64 valid local rows.",
)
parser.add_argument("--video", action="store_true")
args = parser.parse_args()
try:
    if (args.prove or args.prove_spatial) and args.command != "generate":
        parser.error("Use --prove with generate.")
    if args.command == "pitch":
        from .pitch import pitch

        print(json.dumps(pitch(args.database, args.table), indent=2))
        parser.exit()
    if args.command == "discover":
        from .discovery import discover

        print(json.dumps(discover(args.database), indent=2))
        parser.exit()
    if not args.prompt or not args.output:
        parser.error("Supply --prompt and --output.")
    plan = json.loads(args.plan.read_text()) if args.plan else None
    if args.plan and plan is None:
        parser.error("Supply four shots in --plan. JSON null is invalid.")
    print(
        json.dumps(
            generate(
                args.prompt,
                args.output,
                args.duration,
                args.case,
                args.database,
                plan,
                args.video,
                qwen4_low=args.qwen4_low,
                live=args.live,
                high_reasoning=args.high_reasoning,
                narrate=args.narrate,
                prove=args.prove,
                prove_spatial=args.prove_spatial,
                table=args.table,
            ),
            indent=2,
        )
    )
except (ValueError, OSError, RuntimeError) as error:
    parser.error(str(error))
