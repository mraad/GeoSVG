import unittest

from benchmark.report import FACTS, decode, read_rows, validate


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
