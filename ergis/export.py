"""Check the workshop snapshot and extract only the regional display data."""
import json
import os
import subprocess
from collections import Counter
from pathlib import Path

db = Path.home() / "Documents/ArcGIS/Projects/ERGIS/ERGIS.ddb"
db = Path(os.environ.get("GEOSVG_DATABASE", db))
setup = """
load spatial;
create temp macro utm(shape) as st_transform(shape,'EPSG:4326','EPSG:32613',always_xy:=true);
create temp table regional as
select land_id, uwi, lessee, area_acres, expiration_date_current as expiry, utm(geometry) as g
from competitor_leases
where expiration_date_current between date '2026-12-14' and date '2027-03-13'
  and effective_date <= date '2026-12-13'
  and st_within(st_centroid(geometry),st_makeenvelope(-104.5,47,-102,49));
create temp table company as
select distinct utm(geometry) as g from company_leases
where st_intersects(geometry,st_makeenvelope(-105,46,-101,50))
  and (expiration_date_current is null or expiration_date_current >= date '2026-12-13')
  and (effective_date is null or effective_date <= date '2026-12-13');
create temp table leases as
select land_id, lessee, expiry, area_acres, g, list(distinct uwi order by uwi) as ids
from regional group by all;
create temp table matches as
select l.land_id, min(st_distance(l.g,c.g)) as gap
from leases l join company c on st_dwithin(l.g,c.g,5000) group by 1;
create temp table selected as
select distinct uwi from regional semi join matches using(land_id);
"""

def query(sql):
    return json.loads(subprocess.check_output(["duckdb","-readonly",str(db),"-json",setup+sql]))

def point(pt):
    return [round(pt[0]/1000-610,3),round(5305-pt[1]/1000,3)]

def path(shape):
    assert shape["type"]=="MultiPolygon"
    return "".join("M"+" ".join("%s,%s"%tuple(point(pt)) for pt in ring)+"Z"
                   for poly in shape["coordinates"] for ring in poly)

company = [path(r["shape"]) for r in query("select st_asgeojson(g) as shape from company order by st_astext(g)")]
leases = query("""select land_id,lessee,expiry,area_acres,ids,gap,st_asgeojson(g) as shape,
                  st_asgeojson(st_centroid(g)) as center
                  from leases left join matches using(land_id) order by expiry,land_id""")
assert len(leases)==len({l["land_id"] for l in leases})==61
chosen = [l for l in leases if l["gap"] is not None]
assert len(chosen)==17 and sum(l["gap"]==0 for l in chosen)==11
assert sum(len(l["ids"]) for l in chosen)==21
wells = query("""select well_api as id, st_asgeojson(utm(geometry)) as pt
                 from wells semi join selected on well_api=uwi order by well_api""")
assert len(wells)==len({w["id"] for w in wells})==8
production = query("""select uwi as id, production_vol_year as yr, count(*) as n,
                      sum(oil_vol) as oil, sum(gas_vol) as gas
                      from production_annual_23_25_uwi semi join selected using(uwi)
                      group by 1,2 order by 1,2""")
assert all(r["n"]==1 and r["gas"] is None for r in production)
links = Counter(uid for l in chosen for uid in l["ids"])
assert set(links)=={w["id"] for w in wells}
wells.sort(key=lambda w:-links[w["id"]])
assert links[wells[0]["id"]]==11
uids = [w["id"] for w in wells]
oil = {(r["id"],r["yr"]):r["oil"] for r in production}
series = [[oil.get((uid,y)) for y in range(2023,2026)] for uid in uids]
complete = [row for row in series if None not in row]
assert len(complete)==3 and list(map(sum,zip(*complete)))==[46672,38376,32781]
assert [sum(x is not None for x in col) for col in zip(*series)]==[3,5,8]
assert [sum(x for x in col if x is not None) for col in zip(*series)]==[46672,307994,608847]

for i,l in enumerate(leases):
    l["shape"]=path(l["shape"])
    l["center"]=point(l["center"]["coordinates"])
    l["label"]=f"L{i+1:02}"
    del l["land_id"]
    if l["gap"] is None:
        for key in ("ids","area_acres","lessee"):
            del l[key]
    else:
        l["ids"]=[uids.index(uid) for uid in l["ids"]]
        l["gap"]=round(l["gap"])
assert len({l["shape"] for l in chosen})==8
data=dict(company=company,leases=leases,oil=series,points=[point(w["pt"]["coordinates"]) for w in wells])
assert len({l["shape"] for l in leases})==25
assert len(company)==96
grid = query("""select lon,lat,st_asgeojson(utm(st_point(lon,lat))) as pt
                from range(-106,-100) x(lon),range(46,51) y(lat) order by lon,lat""")
data["grid"]=[[r["lon"],r["lat"],*point(r["pt"]["coordinates"])] for r in grid]
Path("display.json").write_text(json.dumps(data,separators=(",",":")))
