"""Export anonymous local metre coordinates relative to the survey's flagged logger."""
import json
import os
import subprocess
from collections import Counter
from pathlib import Path

db = Path.home() / "Documents/ArcGIS/Projects/Naperville/Naperville/Naperville.duckdb"
db = Path(os.environ.get("GEOSVG_DATABASE", db))

def query(sql):
    projection = "st_transform(geometry,'EPSG:4326','EPSG:32616',always_xy:=true)"
    return json.loads(subprocess.check_output(["duckdb","-readonly",str(db),"-json",
        "load spatial; " + sql.replace("@project",projection)]))

loggers = query("""select intensity, status, survdate::date as day, st_asgeojson(@project) as g
                   from leak_loggers where survid='0012' order by intensity desc,objectid""")
assert len(loggers)==7 and all(r["day"]=="2025-06-17" for r in loggers)
assert [r["INTENSITY"] for r in loggers if r["STATUS"]=="Leak Present"] == [60]
assert loggers[0]["STATUS"]=="Leak Present"
assert query("select count(*) as n from logger_areas where survid='0012'")[0]["n"]==0
x,y = loggers[0]["g"]["coordinates"][:2]

def local(point):
    return [round(point[0]-x,1),round(y-point[1],1)]

def features(table,fields):
    return query(f"""select {fields},st_asgeojson(g) as shape,
                     st_distance(g,st_point({x},{y})) as dist
                     from (select *,@project as g from {table}) order by dist,objectid""")

pipes = features("WaterRiskLine","riskcategory")
assert Counter(p["RiskCategory"] for p in pipes)==dict(Negligible=1693,Low=1281,Medium=507,High=397,Extreme=438)
near = [p for p in pipes if p["dist"]<=100]
assert Counter(p["RiskCategory"] for p in near)==dict(Low=5,Negligible=3,Medium=1)
assert round(next(p["dist"] for p in pipes if p["RiskCategory"]=="Extreme"))==131
paths = {}
for p in pipes:
    shape = p["shape"]
    lines = shape["coordinates"]
    if shape["type"]=="LineString":
        lines = [lines]
    else:
        assert shape["type"]=="MultiLineString"
    key = p["RiskCategory"]
    if p["dist"]<=100:
        key="near"
    paths.setdefault(key,[]).extend("M"+" ".join("%s,%s"%tuple(local(pt)) for pt in line) for line in lines)

reports = features("MainBreaks","reportdate::date as day")
assert len(reports)==52 and sum(r["shape"] is None for r in reports)==1
assert sum(r["day"] is None for r in reports)==2
dated = [r for r in reports if r["day"] and r["shape"]]
prior = [r for r in dated if r["day"]<loggers[0]["day"]]
assert len(prior)==8 and round(prior[0]["dist"])==309
close = sorted((r for r in reports if r["dist"] is not None and r["dist"]<=250),key=lambda r:r["day"])
assert len(close)==5 and all(r["day"].startswith("2026-07") for r in close)
data = dict(paths={k:"".join(v) for k,v in paths.items()},
            loggers=[[*local(r["g"]["coordinates"]),r["INTENSITY"]] for r in loggers],
            reports=[[*local(r["shape"]["coordinates"]),r["day"],round(r["dist"])] for r in close],
            prior=local(prior[0]["shape"]["coordinates"]))
print(data["loggers"],data["reports"],data["prior"])
for axis in range(2):
    vals=[local(pt)[axis] for p in pipes if p["shape"]["type"]=="LineString" for pt in p["shape"]["coordinates"]]
    print(min(vals),max(vals))
Path("display.json").write_text(json.dumps(data))
