"""Optional integration tests. Run with python -m unittest proof.test_peak."""

import subprocess
import tempfile
import unittest
from pathlib import Path

import duckdb

from proof.check import certificate


class TestPeak(unittest.TestCase):
    def test_claims(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "demo.ddb"
            with duckdb.connect(str(db)) as con:
                con.execute(Path(__file__).with_name("demo.sql").read_text())

            def check(cell, count, total, tied, expected):
                source = certificate(db, "sites", cell, count, total, tied)
                result = subprocess.run(
                    ["lean", "--stdin"],
                    check=False,
                    input=source,
                    text=True,
                    capture_output=True,
                )
                log = result.stdout + result.stderr
                if expected:
                    self.assertEqual(result.returncode, 0, log)
                    self.assertNotIn("sorryAx", log)
                else:
                    self.assertNotEqual(result.returncode, 0, log)
                    self.assertIn("is false", log)

            check("D4", 2, 5, False, True)
            check("D4", 3, 5, False, False)
            check("A1", 1, 5, False, False)
            check("D4", 2, 6, False, False)
            check("D4", 2, 5, True, False)
            with duckdb.connect(str(db)) as con:
                con.execute("INSERT INTO sites VALUES (6, 0, 0)")
            check("A1", 2, 6, True, True)
            check("D4", 2, 6, False, False)

    def test_rounding_and_majority(self):
        from proof.check import prove

        for count, total, percent, verdict in [
            (1, 2, "50.0%", "Half or less."),
            (1000, 2001, "50.0%", "Half or less."),
            (1001, 2001, "50.0%", "More than half."),
            (9, 16, "56.3%", "More than half."),
            (2, 3, "66.7%", "More than half."),
        ]:
            with self.subTest(count=count, total=total):
                other = total - count
                data = {
                    "points": [[0, 0, 1]] * total,
                    "cells": [
                        [0, 0, count],
                        [1, 0, other // 2],
                        [2, 0, other - other // 2],
                    ],
                    "counts": [total, total, 3, count],
                }
                proof = prove(data, "test")
                self.assertIn(percent, proof["caption"])
                self.assertEqual(proof["verdict"], verdict)
        for bad in ("Share 2 3 666 true", "Share 2 3 667 false", "Share 0 0 0 false"):
            source = proof["lean"].replace("Share 2 3 667 true", bad)
            rejected = subprocess.run(
                ["lean", "--stdin"],
                check=False,
                input=source,
                text=True,
                capture_output=True,
            )
            self.assertNotEqual(rejected.returncode, 0)
            self.assertIn("is false", rejected.stdout + rejected.stderr)

    def test_renderer(self):
        import json

        from geosvg.engine import generate

        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "demo.ddb"
            with duckdb.connect(str(db)) as con:
                con.execute(Path(__file__).with_name("demo.sql").read_text())
            output = Path(folder) / "demo.html"
            result = generate(
                "point records", output, database=db, table="sites", prove=True
            )
            self.assertEqual(result["proof"], "lean-peak-share")
            data = json.loads(
                output.read_text().split("table,proof}=", 1)[1].splitlines()[0]
            )
            self.assertEqual(data["counts"], [6, 5, 4, 2])
            self.assertEqual(result["shots"][-1]["caption"], data["proof"]["claim"])
            self.assertIn("Peak grid 15 2 5 false", data["proof"]["lean"])
            self.assertIn("Share 2 5 400 false", data["proof"]["lean"])
