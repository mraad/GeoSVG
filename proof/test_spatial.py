"""Run with Lean installed via python -m unittest proof.test_spatial."""

import hashlib
import subprocess
import tempfile
import unittest
from pathlib import Path

import duckdb

from geosvg.points import analyze
from proof.verify import verify


class TestSpatial(unittest.TestCase):
    def test_snapshot_replay(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "demo.ddb"
            with duckdb.connect(str(db)) as con:
                con.execute(Path("proof/demo.sql").read_text())
            source = analyze(db, "sites", spatial=True)[1]["proof"]["lean"]
            proof = db.with_suffix(".lean")
            proof.write_text(source)
            copy = db.with_name("copy.ddb")
            copy.write_bytes(db.read_bytes())
            digest = hashlib.sha256(db.read_bytes()).hexdigest()
            self.assertEqual(verify(copy, "sites", proof), digest)
            proof.write_text(source + "-- changed")
            with self.assertRaisesRegex(ValueError, "Proof mismatch"):
                verify(db, "sites", proof)
            proof.write_text(source)
            with duckdb.connect(str(copy)) as con:
                con.execute("create table unrelated(i int)")
            with self.assertRaisesRegex(ValueError, "Proof mismatch"):
                verify(copy, "sites", proof)

    def test_spatial_certificate(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "sample.ddb"
            with duckdb.connect(str(db)) as con:
                con.execute("create table sites(id varchar, lon double, lat double)")
                con.execute("""insert into sites values ('a',-1,-1),('b',1,1),
                    ('c',0,0),('c',0,0),('d',0,0),('e',0.49999999999999994,0),
                    ('',1,0),(null,0,1),('g',null,0),('h',0,91)""")
            _, data = analyze(db, "sites", spatial=True)
            self.assertEqual(data["counts"], [10, 5, 3, 3])
            source = data["proof"]["lean"]
            self.assertIn("theorem assignment", source)
            self.assertNotIn("'c'", source)
            duplicate = "(3, 18014398509481984, 1)"
            self.assertEqual(source.count(duplicate), 2)
            for old, new in [
                (duplicate, "(6, 18014398509481984, 1)"),  # split a repeated ID
                (duplicate, "(3, 0, 0)"),  # conflicting position
                ("(1, 0, 0)", "(1, 1, 1)"),  # remove the lower extent
                (
                    "(5, 27021597764222975, 1)",
                    "(5, 27021597764222976, 1)",
                ),  # cross a cell edge
            ]:
                tampered = source.replace(old, new, 1)
                self.assertNotEqual(tampered, source)
                result = subprocess.run(
                    ["lean", "--stdin"],
                    input=tampered,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("is false", result.stdout + result.stderr)

    def test_duckdb_boundaries(self):
        from collections import Counter
        from math import nextafter

        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "edges.ddb"
            with duckdb.connect(str(db)) as con:
                con.execute("create table sites(id integer,lon double,lat double)")
                values = [-1, 1]
                for edge in [-0.5, 0.0, 0.5]:
                    values.extend([nextafter(edge, -1), edge, nextafter(edge, 1)])
                con.executemany(
                    "insert into sites values (?,?,?)",
                    [(i, v, -v) for i, v in enumerate(values)],
                )
                expected = Counter(
                    con.execute("""select
                    case when lon < -0.5 then 0 when lon < 0 then 1 when lon < 0.5 then 2 else 3 end,
                    case when lat < -0.5 then 0 when lat < 0 then 1 when lat < 0.5 then 2 else 3 end
                    from sites""").fetchall()
                )
            _, data = analyze(db, spatial=True)
            self.assertEqual({(x, y): n for x, y, n in data["cells"]}, expected)
