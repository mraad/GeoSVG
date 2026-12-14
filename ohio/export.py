"""Extract only display geometry and crash categories from the local database."""
import json
import os
import subprocess
from pathlib import Path

db = Path.home() / "Documents/ArcGIS/Projects/Ohio/Ohio.duckdb"
db = Path(os.environ.get("GEOSVG_DATABASE", db))

def query(sql):
    return json.loads(subprocess.check_output(["duckdb", "-readonly", str(db), "-json", "load spatial; " + sql]))

roads = query("""select name, hin, ksi, st_asgeojson(st_simplify(geometry,0.00006)) as geo
                 from adams_streets order by hin, ksi desc, name""")
events = query("""select crash_yr::int as yr, crash_severity_txt as severity,
                  st_x(geometry) as x, st_y(geometry) as y from adams_crashes""")
Path("display.json").write_text(json.dumps([roads, events]))
