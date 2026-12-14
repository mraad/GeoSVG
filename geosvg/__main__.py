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
parser.add_argument("--plan", type=Path)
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
            ),
            indent=2,
        )
    )
except (ValueError, OSError) as error:
    parser.error(str(error))
