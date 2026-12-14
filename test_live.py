import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import duckdb

from geosvg.discovery import discover
from geosvg.engine import generate
from geosvg.points import analyze


class TestDiscovery(unittest.TestCase):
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
            with self.assertRaisesRegex(ValueError, "four shots"):
                generate("Ohio", path, 45, live=True)
            self.assertFalse(path.exists())
            self.assertIn("exactly 45 seconds", complete.call_args.args[0])
