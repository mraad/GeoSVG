import argparse
import json
from pathlib import Path

from .engine import TOPICS, generate

parser = argparse.ArgumentParser(description="Build one offline GeoSVG map.")
parser.add_argument("command", choices=["generate"])
parser.add_argument("--prompt", required=True)
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--case", choices=TOPICS)
parser.add_argument("--database", type=Path)
parser.add_argument("--duration", type=int, default=40)
plans = parser.add_mutually_exclusive_group()
plans.add_argument("--plan", type=Path)
plans.add_argument(
    "--qwen4-low",
    action="store_true",
    help="Use the saved 40-second Qwen4 BF16 low-reasoning plan.",
)
parser.add_argument("--video", action="store_true")
args = parser.parse_args()
try:
    plan = json.loads(args.plan.read_text()) if args.plan else None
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
            ),
            indent=2,
        )
    )
except (ValueError, OSError) as error:
    parser.error(str(error))
