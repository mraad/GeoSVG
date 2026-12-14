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
