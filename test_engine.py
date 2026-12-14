import asyncio
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import duckdb
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from geosvg.engine import (
    FACTS,
    check,
    direct,
    generate,
    package,
    select,
    snapshot,
    validate,
)
from geosvg.points import analyze


class TestMaps(unittest.TestCase):
    def test_explicit_null_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = Path(tmp) / "plan.json"
            plan.write_text("null")
            out = plan.with_suffix(".html")
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "geosvg",
                    "generate",
                    "--prompt",
                    "Ohio",
                    "--plan",
                    str(plan),
                    "--output",
                    str(out),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("JSON null", result.stderr)
            self.assertFalse(out.exists())

    def test_incomplete_chapters(self):
        facts = FACTS["ohio"]
        shots = snapshot("ohio")[1]["shots"]
        plan = direct(facts, shots, [], 40)
        with self.assertRaises(ValueError):
            validate(plan, {"claims": list(facts["claims"])[:-1]}, 40)
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.dict(facts, layers=facts["layers"][:-1]),
        ):
            out = Path(tmp) / "short.html"
            with self.assertRaises(ValueError):
                generate("Ohio", out, plan=plan)
            self.assertFalse(out.exists())
        with self.assertRaises(ValueError):
            direct(facts, shots[:-1], [], 40)

    def test_ohio_captions(self):
        data = snapshot("ohio")[1]
        years, roads = data["annual"], data["routes"]
        start, first, first_severe = years[0]
        end, last, last_severe = years[-1]
        period = f"{start}–{end}"
        network = sum(row[1] for row in roads)
        severe = sum(row[2] for row in years)
        self.assertEqual(
            FACTS["ohio"]["claims"],
            {
                "all": f"{first} crashes in {start}. {last} in {end}.",
                "severe": f"{last_severe} severe crashes in {end}. {first_severe} in {start}.",
                "network": f"Seven roads had {network} of {severe} severe crashes in {period}.",
                "route": f"State Route 41 had {roads[0][1]} severe crashes in {period}.",
            },
        )

    def test_snapshots(self):
        for case, facts in FACTS.items():
            _, data = snapshot(case)
            check(case, data, facts)
            for duration in range(32, 49):
                plan = direct(facts, data["shots"], [1], duration)
                validate(plan, facts, duration)
                self.assertGreaterEqual(plan[1]["seconds"], plan[0]["seconds"])
            plan[0]["caption"] = "The well caused a leak in 2024."
            with self.assertRaises(ValueError):
                validate(plan, facts, duration)

    def test_reject_unverified_plan(self):
        facts = FACTS["ohio"]
        _, data = snapshot("ohio")
        for change in [
            {"seconds": True},
            {"fact": "route"},
            {"chord": [40, 40, 53, 60]},
            {"seconds": 11},
        ]:
            plan = direct(facts, data["shots"], [], 40)
            plan[0].update(change)
            with self.assertRaises(ValueError):
                validate(plan, facts, 40)
        self.assertNotIn("</script>", package("{{data}}", {"x": "</script>"}, b""))

    def test_coverage(self):
        _, data = snapshot("ergis")
        data["oil"][0][0] = 0
        with self.assertRaises(ValueError):
            check("ergis", data, FACTS["ergis"])
        _, data = snapshot("naperville")
        data["reports"][0][2] = "2025-01-01"
        with self.assertRaises(ValueError):
            check("naperville", data, FACTS["naperville"])

    def test_prompt(self):
        self.assertEqual(select("Highlight missing North Sea dates"), ("northsea", [1]))
        for text in ("oil", "oilfields", "oil-based"):
            self.assertEqual(select(text), ("ergis", [3]))
        self.assertEqual(select("ERGIS soil samples"), ("ergis", []))
        for text in (
            "",
            "soil samples",
            "Ohio and ERGIS",
            "Predict next year",
            "crashes and pipelines",
        ):
            with self.assertRaises(ValueError):
                select(text)

    def test_points(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sites.ddb"
            with duckdb.connect(str(path)) as db:
                db.execute(
                    "create table locations(site_id int, longitude varchar, latitude double)"
                )
                db.execute(
                    "insert into locations values (1,'2',4),(1,'2',4),(2,'bad',4),(3,'3',91),(NULL,'2',4)"
                )
            _, data = analyze(path)
            self.assertEqual(data["counts"], [5, 2, 1, 1])
            with duckdb.connect(str(path)) as db:
                db.execute("insert into locations values (1,'3',4)")
            with self.assertRaises(ValueError):
                analyze(path)
            out = Path(tmp) / "known.html"
            out.write_text("keep")
            with self.assertRaises(FileExistsError):
                generate("Ohio", out)
            self.assertEqual(out.read_text(), "keep")

    def test_stdio(self):
        async def client(tmp):
            params = StdioServerParameters(
                command=sys.executable,
                args=["-m", "geosvg.server"],
                env=dict(os.environ, GEOSVG_OUTPUT=tmp),
            )
            async with (
                stdio_client(params) as streams,
                ClientSession(*streams) as session,
            ):
                await session.initialize()
                result = await session.call_tool(
                    "create_story", {"prompt": "ERGIS oil coverage"}
                )
                self.assertFalse(result.isError)
                story = json.loads(result.content[0].text)
                self.assertEqual(story["case"], "ergis")
                self.assertTrue(Path(story["file"]).is_file())
                saved = await session.call_tool(
                    "create_story", {"prompt": "Naperville", "qwen4_low": True}
                )
                self.assertFalse(saved.isError)
                self.assertEqual(
                    json.loads(saved.content[0].text)["planner"], "saved-qwen4-low"
                )
                bad = await session.call_tool(
                    "create_story", {"prompt": "ERGIS", "duration": 500}
                )
                self.assertTrue(bad.isError)
                self.assertEqual(len(list(Path(tmp).iterdir())), 2)

        with tempfile.TemporaryDirectory() as tmp:
            asyncio.run(client(tmp))


if __name__ == "__main__":
    unittest.main()
