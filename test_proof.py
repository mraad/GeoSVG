import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import duckdb

from geosvg.engine import generate


class TestRequiredProof(unittest.TestCase):
    def test_proof_failure_stops_output(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "demo.ddb"
            with duckdb.connect(str(db)) as con:
                con.execute(Path("proof/demo.sql").read_text())
            out = Path(folder) / "stop.html"
            with self.assertRaisesRegex(ValueError, "point tables"):
                generate("Ohio", out, prove=True)
            for failure in (
                FileNotFoundError(),
                subprocess.CompletedProcess([], 1, "", "error"),
                subprocess.CompletedProcess([], 0, "", ""),
            ):
                with (
                    patch("proof.check.subprocess.run", side_effect=[failure]),
                    self.assertRaises((RuntimeError, ValueError)),
                ):
                    generate("records", out, table="sites", database=db, prove=True)
                self.assertFalse(out.exists())
