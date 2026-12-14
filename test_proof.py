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

    def test_grid_boundaries(self):
        from math import nextafter

        from geosvg.points import grid_counts

        for band, edge in enumerate((-0.5, 0.0, 0.5), 1):
            for coord, expected in [
                (nextafter(edge, -1), band - 1),
                (edge, band),
                (nextafter(edge, 1), band),
            ]:
                pts = [(-1, -1, 1), (1, 1, 1), (coord, coord, 1)]
                counts = grid_counts(pts)
                counts[0, 0] -= 1
                counts[3, 3] -= 1
                self.assertEqual(counts[expected, expected], 1)
                self.assertEqual(sum(counts.values()), 1)

    def test_spatial_limits(self):
        from geosvg.points import analyze

        with self.assertRaisesRegex(ValueError, "local DuckDB"):
            analyze("geocowork", spatial=True)
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "test.ddb"
            with duckdb.connect(str(db)) as con:
                con.execute(
                    "create table sites as select i id, i lon, i lat from range(65) t(i)"
                )
            with self.assertRaisesRegex(ValueError, "64 valid"):
                analyze(db, spatial=True)
            self.assertEqual(analyze(db)[1]["counts"][1], 65)

    def test_spatial_source_checks(self):
        from geosvg.points import analyze, checked_snapshot, file_state

        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "test.ddb"
            with duckdb.connect(str(db)) as con:
                con.execute("create table sites as select 1 as id, 0 as x, 0 as y")
            # The same two coordinates belong to one ID, not two.
            grouped = "values (1,1,0,0,1),(1,1,0,0,1)"
            raw = "select * from sites union all select * from sites"
            with self.assertRaisesRegex(ValueError, "differs"):
                checked_snapshot(db, grouped, raw, file_state(db))
            with self.assertRaisesRegex(ValueError, "changed"):
                checked_snapshot(db, "values (2,2,0,0,1)", raw, ())
            Path(str(db) + ".wal").touch()
            with self.assertRaisesRegex(ValueError, "Checkpoint"):
                analyze(db, spatial=True)
