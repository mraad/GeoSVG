import unittest

from benchmark.report import USDA
from geosvg.engine import FACTS, validate
from geosvg.plans import decode, read_rows, saved_low


class TestBenchmark(unittest.TestCase):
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
