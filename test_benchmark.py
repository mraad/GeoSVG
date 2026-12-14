import unittest

from benchmark.report import USDA
from geosvg.engine import FACTS, validate
from geosvg.plans import decode, read_rows, saved_low


class TestBenchmark(unittest.TestCase):
    def test_repeat(self):
        from contextlib import redirect_stdout
        from io import StringIO

        from benchmark.report import score

        for model in ("4b", "30b"):
            baseline = read_rows(model)
            name = "repeat/" + model
            rows = read_rows(name)
            self.assertEqual([r["trial"] for r in rows], [1] * 4 + [2] * 4)
            for r in rows:
                for key in ("revision", "model", "torch", "transformers", "gpu"):
                    self.assertEqual(r[key], baseline[0][key])
                self.assertGreater(r["seconds"], 0)
            with redirect_stdout(StringIO()):
                for trial in (1, 2):
                    self.assertEqual(score(name, trial=trial), score(model))

    def test_markdown_is_opt_in(self):
        row = {"draft": '```json\n[{"fact":"dated"}]\n```'}
        with self.assertRaises(ValueError):
            decode(row)
        self.assertEqual(decode(row, True), [{"fact": "dated"}])
        for extra in ("\nExplanation", "\n```json\n[]\n```"):
            with self.assertRaises(ValueError):
                decode({"draft": row["draft"] + extra}, True)
        with self.assertRaises(ValueError):
            decode({"draft": "[]", "finish": "length"}, True)

    def test_fp8_invalid_id_still_fails(self):
        row = next(r for r in read_rows("q4-fp8") if r["case"] == "northsea")
        with self.assertRaisesRegex(ValueError, "Expected fact dated"):
            validate(decode(row, True), FACTS["northsea"], 40)

    def test_render_all_low_cases(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from unittest.mock import patch

        from benchmark.report import score
        from geosvg.engine import select

        with patch("benchmark.report.generate") as render, redirect_stdout(StringIO()):
            self.assertEqual(score("q4-low", True, "test.ddb", True), [*FACTS, "usda"])
        self.assertEqual(render.call_count, 5)
        for call in render.call_args_list:
            case = call.kwargs["case"]
            self.assertEqual(select(call.args[0], case)[0], case)

    def test_saved_low_plans(self):
        for case, facts in FACTS.items():
            validate(saved_low(case, facts), facts, 40)
        points = {key: value for key, value in USDA.items() if key != "question"}
        validate(saved_low("points", points), points, 40)
        with self.assertRaises(ValueError):
            saved_low("points", {**points, "source": "different"})

    def test_structured_trials(self):
        cases = {**FACTS, "usda": USDA}
        baseline = read_rows("repeat/q4-warmed")
        self.assertEqual(
            [(r["case"], r["trial"]) for r in baseline],
            [(name, t) for t in (1, 2) for name in cases],
        )
        held = read_rows("repeat/q4-tables")
        self.assertEqual([r["case"] for r in held], [f"T{i:02}" for i in range(1, 11)])
        for row in baseline + held:
            case = row["case"]
            if case in cases:
                facts = cases[case]
            elif case in ("T01", "T02", "T03"):
                facts = {
                    "claims": dict.fromkeys(("records", "valid", "occupied", "peak"))
                }
            else:
                facts = USDA
            self.assertIn(row["attempts"], (1, 2))
            if row["planner"] == "offline-fallback":
                self.assertIsNone(row["plan"])
                self.assertTrue(row["errors"])
            else:
                self.assertEqual(row["planner"], "live-qwen4-low")
                self.assertEqual(len(row["errors"]), row["attempts"] - 1)
                validate(row["plan"], facts, 40)
