"""Extract projected paths and counts. Supply the Natural Earth 50m land shapefile."""
import json
import os
import math
import subprocess
import sys
from pathlib import Path

db = Path.home() / "Documents/ArcGIS/Projects/NorthSea/NorthSea.ddb"
db = Path(os.environ.get("GEOSVG_DATABASE", db))

def query(sql):
    return json.loads(subprocess.check_output(["duckdb","-readonly",str(db),"-json",
        "load spatial; set timezone='UTC'; " + sql]))

def project(lon, lat, *_):
    # Spherical north polar stereographic, true scale at 60° N.
    r = 6371 * (1 + math.sin(math.radians(60))) * math.tan(math.radians((90-lat)/2))
    angle = math.radians(lon-9)
    return [round(r*math.sin(angle),2),round(r*math.cos(angle),2)]

def path(g):
    kind, coords = g["type"], g["coordinates"]
    if kind == "MultiPolygon":
        coords = [ring for poly in coords for ring in poly]
    elif kind == "LineString":
        coords = [coords]
    else:
        assert kind in ("Polygon","MultiLineString"),kind
    return "".join("M"+" ".join("%s,%s"%tuple(project(*pt)) for pt in line)
                   + ("Z" if "Polygon" in kind else "") for line in coords)

land = []
if sys.argv[1:] != ["--check-only"]:
    if len(sys.argv)!=2:
        raise ValueError("Supply the Natural Earth land shapefile.")
    landfile = str(Path(sys.argv[1]).resolve(strict=True)).replace("'","''")
    land = query(f"""select st_asgeojson(st_simplify(st_intersection(geom,box),0.018)) as g
from st_read('{landfile}'), (select st_makeenvelope(-45,35,70,84) as box)
where st_intersects(geom,box)""")
wells = query("""select objectid,year(entry_date) as yr,country,st_x(geometry) as x,st_y(geometry) as y
from wells order by yr,objectid""")
fields = query("select objectid,st_asgeojson(case when objectid=1146 then geometry else st_simplifypreservetopology(geometry,0.003) end) as g from discoveries")
pipes = query("select objectid,medium,st_asgeojson(geometry) as g from pipelines")
links = query("""select d.objectid as field_id,p.objectid as line_id,p.to_facility as dest
from wells w join GasWellInGasDiscovery__Discoveries a on a.primary_id=w.objectid
join discoveries d on d.objectid=a.target_id
join WellNearGasLine__Pipelines b on b.primary_id=w.objectid
join pipelines p on p.objectid=b.target_id
where w.objectid=1661 and w.wellbore_name='15/9-20 S' and d.discovery_name='15/9-9 Sleipner Øst'
and st_within(w.geometry,d.geometry) and p.medium='Gas' and p.from_facility='SLEIPNER R'
order by line_id""")
assert [(l["line_id"],l["dest"]) for l in links]==[(21,"ZEEPIPE-SCP"),(44,"DRAUPNER S")]
years = {}
for w in wells:
    pt = project(w["x"],w["y"])
    years.setdefault(str(w["yr"] or "unknown"),[]).append(pt)
    if w["OBJECTID"]==1661:
        focus = pt
assert len(wells)==9299 and len(years["unknown"])==1966
assert sum(w["yr"] is None and w["country"]=="NL" for w in wells)==1910
assert sum(len(years[str(y)]) for y in range(1980,1990))==1999
assert len(fields)==1684 and len(pipes)==73 and sum(p["medium"]=="Gas" for p in pipes)==52
layers = dict(years=years,focus=focus,
              fields="".join(path(r["g"]) for r in fields),
              sleipner=next(path(r["g"]) for r in fields if r["OBJECTID"]==links[0]["field_id"]),
              nearby=[path(r["g"]) for l in links for r in pipes if r["OBJECTID"]==l["line_id"]])
if land:
    layers["land"]="".join(path(r["g"]) for r in land)
elif sys.argv[1:] != ["--check-only"]:
    raise ValueError("No land polygons intersect the map.")
for gas,key in [(True,"gas"),(False,"other")]:
    layers[key]="".join(path(r["g"]) for r in pipes if (r["medium"]=="Gas")==gas)
Path("display.json").write_text(json.dumps(layers,separators=(",",":")))
for axis in range(2):
    values=[pt[axis] for pts in years.values() for pt in pts]
    print(min(values),max(values))
print(focus, [s[:150] for s in layers["nearby"]])
