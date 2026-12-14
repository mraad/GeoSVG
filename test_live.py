import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import duckdb

from geosvg.discovery import discover
from geosvg.engine import FACTS, direct, generate, live_plan, snapshot
from geosvg.pitch import counts_by_cell, pitch
from geosvg.points import analyze


class TestDiscovery(unittest.TestCase):
    def test_grid_reuse(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "grid.ddb"
            with duckdb.connect(str(db)) as con:
                con.execute(
                    "create table sites as select i as id, i as lon, i as lat from range(5) t(i)"
                )
            with patch("geosvg.pitch.grid_counts") as recalculate:
                counts = counts_by_cell(db)
                recalculate.assert_not_called()
            self.assertEqual(
                list(counts.values()), [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 2]
            )
            with duckdb.connect(str(db)) as con:
                con.execute("insert into sites values (4,4,4)")
            self.assertEqual(counts_by_cell(db), counts)
            with duckdb.connect(str(db)) as con:
                con.execute("update sites set lat=0")
            with self.assertRaisesRegex(ValueError, "span"):
                counts_by_cell(db)

    def test_saved_plan_rejects_grid_before_reading_database(self):
        for mode in ("prove", "prove_spatial"):
            with self.assertRaisesRegex(ValueError, "saved Qwen4"):
                generate("records", "unused.html", qwen4_low=True, **{mode: True})

    def test_grid_and_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "data.ddb"
            with duckdb.connect(str(db)) as con:
                con.execute("create table signs(id int, lon double, lat double)")
                con.execute(
                    "insert into signs values (1,0,0),(2,4,4),(3,3,3),(4,91,91)"
                )
                con.execute(
                    "create table other(site_id int, longitude double, latitude double)"
                )
            self.assertEqual(len(discover(db)), 2)
            for table in [None, 'signs"; DROP TABLE signs;--']:
                with self.assertRaises(ValueError):
                    analyze(db, table)
            _, data = analyze(db, "signs")
            self.assertEqual(data["counts"], [4, 3, 2, 2])
            self.assertIn([3, 3, 2], data["cells"])

    @patch("benchmark.prompt.complete")
    def test_bad_live_plan(self, complete):
        complete.return_value = {
            "choices": [{"message": {"content": "[]"}, "finish_reason": "stop"}]
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "map.html"
            result = generate("Ohio", path, 45, live=True)
            self.assertEqual(result["planner"], "offline-fallback")
            self.assertEqual(result["attempts"], 2)
            self.assertEqual(complete.call_count, 2)
            self.assertEqual(sum(s["seconds"] for s in result["shots"]), 45)
            self.assertTrue(path.exists())
            self.assertIn("exactly 45 seconds", complete.call_args.args[0])
            self.assertIn("four shots", complete.call_args.args[0])
            self.assertEqual(complete.call_args.kwargs["schema"]["minItems"], 4)

    @patch("geosvg.engine.request_plan")
    def test_corrected_high(self, request):
        facts = FACTS["naperville"]
        good = direct(facts, snapshot("naperville")[1]["shots"], [], 40)
        request.side_effect = [good[::-1], good]
        plan, meta = live_plan(facts, "Survey timing", 40, "high")
        self.assertEqual(plan, good)
        self.assertEqual(meta["planner"], "live-qwen4-high")
        self.assertEqual(meta["attempts"], 2)
        self.assertIn("Expected fact risk", request.call_args.args[-1])

    @patch("benchmark.prompt.complete", side_effect=ConnectionRefusedError)
    def test_unavailable(self, complete):
        plan, meta = live_plan(FACTS["ohio"], "Ohio", 40, "low")
        self.assertIsNone(plan)
        self.assertEqual(meta["attempts"], 1)
        self.assertEqual(meta["planner"], "offline-fallback")

    def test_modes(self):
        for mode in (
            {"high_reasoning": True},
            {"live": True, "plan": []},
            {"live": True, "qwen4_low": True},
        ):
            with self.assertRaises(ValueError):
                generate("Ohio", "unused.html", **mode)

    @patch("geosvg.pitch.analyze")
    @patch("geosvg.pitch.complete")
    def test_pitch(self, complete, analyze_mock):
        analyze_mock.return_value = ({}, {"points": [[0, 0, 1], [1, 1, 8], [1, 1, 1]]})
        result = {
            "cell": "D4",
            "count": 2,
            "headline": "Check the northeast",
            "next_check": "Check coverage.",
        }

        def answer():
            return {
                "choices": [
                    {
                        "message": {"content": json.dumps(result)},
                        "finish_reason": "stop",
                    }
                ]
            }

        complete.return_value = answer()
        suggestion = pitch("private")
        self.assertEqual(suggestion["verified_peak"]["count"], 2)
        self.assertIn("2 of 3 mapped IDs", suggestion["verified_headline"])
        analyze_mock.return_value = (
            {},
            {"points": [[0, 0, 1], [0, 0, 3], [1, 1, 8], [1, 1, 1]]},
        )
        self.assertIn("ties", pitch("private")["verified_headline"])
        self.assertNotIn("private", complete.call_args.args[0])
        result.update(cell="A1", count=1)
        complete.return_value = answer()
        with self.assertRaises(ValueError):
            pitch("private")

    @patch("benchmark.prompt.complete")
    def test_strict_live_json(self, complete):
        plan = direct(FACTS["ohio"], snapshot("ohio")[1]["shots"], [], 40)
        raw = json.dumps(plan)
        complete.side_effect = [
            {"choices": [{"message": {"content": text}, "finish_reason": "stop"}]}
            for text in ("```json\n" + raw + "\n```", raw)
        ]
        result, meta = live_plan(FACTS["ohio"], "Ohio", 40, "low")
        self.assertEqual(result, plan)
        self.assertEqual(meta["attempts"], 2)
