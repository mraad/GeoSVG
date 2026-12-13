"""Build a standalone SVG. Run from ohio after exporting the display data."""
import json
from html import escape
from pathlib import Path
from xml.etree import ElementTree

roads, events = json.loads(Path("display.json").read_text())
routes = [r for r in roads if r["HIN"]]
assert len(roads) == 3063 and len(routes) == 7 and len(events) == 2483
assert sum(r["KSI"] for r in routes) == 78 and routes[0]["NAME"] == "State Rte 41"
assert routes[0]["KSI"] == 20
# Only the first two model captions passed review. The third mixed up time periods.
captions = [line.strip() for line in Path("captions.txt").read_text().splitlines()][:2]
assert captions == ["Crashes dropped from 561 to 418 between 2020 and 2024.",
                    "Severe crashes reached 36 in 2024."]

def xy(x, y):
    # Local equirectangular projection at 38.83 degrees north.
    return round(87 + (x + 83.706) * 1000, 1), round(83 + (39.055-y)*1284, 1)

def path(road):
    geo = road["geo"]
    lines = geo["coordinates"]
    if geo["type"] == "LineString":
        lines = [lines]
    return " ".join("M" + " ".join("%s,%s" % xy(*p[:2]) for p in line) for line in lines)

svg = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 800" width="100%" height="100%" font-family="Arial, sans-serif" fill="#102e38">
<title>Adams County, Ohio | Crash patterns from 2020 through 2024</title>
<desc>Reported crashes fell from 561 to 418. Severe crashes rose from 28 to 36. Seven flagged road records accounted for 78 of 146 severe crashes. Use the chapter buttons or press space to control playback.</desc>
<style>
[role="button"]{cursor:pointer}
[role="button"]:focus-visible rect,[role="button"]:hover rect{stroke:#ff9857;stroke-width:3}
text{user-select:none}
</style>
<rect width="1280" height="800" fill="#f7f5ed"/>
<rect width="610" height="730" fill="#102e38"/>
<text x="44" y="46" font-size="17" letter-spacing="3" fill="#a9ded7" font-weight="bold">ADAMS COUNTY  /  OHIO</text>
<text id="period" x="565" y="46" font-size="19" fill="white" text-anchor="end">2020–24</text>
<clipPath id="bounds"><rect x="8" y="60" width="594" height="620"/></clipPath>
<g clip-path="url(#bounds)"><g id="map">
<g fill="none" stroke="#68838b" stroke-width="1.1" id="network">''']
add = svg.append
for r in roads:
    add(f'<path d="{path(r)}" pathLength="1"/>')
add('</g><g fill="none" stroke="#49e0cb" stroke-width="3.4" id="highways">')
for r in routes:
    add(f'<path d="{path(r)}"/>')
add('</g>')
years = []
fatal = 0
for year in range(2020, 2025):
    annual = [e for e in events if e["yr"] == year]
    severe = 0
    for level in range(3):
        add(f'<g class="level{level}">')
        for e in annual:
            if {"Fatal":2, "Serious Injury Suspected":1}.get(e["severity"], 0) != level:
                continue
            x,y = xy(e["x"], e["y"])
            assert 80 < x < 530 and 80 < y < 672
            if level == 2:
                fatal += 1
                add(f'<rect x="{x-4.6}" y="{y-4.6}" width="9.2" height="9.2" fill="#ff784e" stroke="#102e38"/>')
            else:
                color, radius = ("#ffe296", 3.8) if level else ("#c8dbe4", 2)
                add(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}"/>')
            severe += int(level > 0)
        add('</g>')
    years.append((year, len(annual), severe))
assert fatal == 26 and sum(y[2] for y in years) == sum(r["KSI"] for r in roads) == 146
assert [y[1:] for y in years] == [(561,28),(539,30),(466,24),(499,28),(418,36)]
add('''</g></g>
<g font-size="16" fill="white">
<rect x="44" y="699" width="11" height="11" fill="#ff784e"/><text x="64" y="710">Fatal</text>
<circle cx="148" cy="705" r="5" fill="#ffe296"/><text x="161" y="710">Suspected serious injury</text>
<g id="other"><circle cx="394" cy="705" r="4" fill="#c8dbe4"/><text x="406" y="710">Other crashes</text></g>
</g>''')

def label(x,y,value,size=20,color="#102e38",weight=400,attrs=""):
    add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" {attrs}>{escape(str(value))}</text>')

teal = "#006f68"
label(662,59,"ROAD SAFETY     /     2020–2024",16,teal,700,'letter-spacing="2"')
add('<g id="annual">')
label(662,133,"Five years of crashes",46,weight=700)
label(662,186,captions[0],21)
label(662,220,captions[1],21)
for x,t in [(662,"YEAR"),(758,"ALL CRASHES"),(1030,"SEVERE")]:
    label(x,298,t,16,teal,700)
for i,(year,total,severe) in enumerate(years):
    y = 353 + i*57
    add('<g class="year">')
    label(662,y,year,22,weight=700)
    add(f'<rect x="758" y="{y-17}" width="{total*.33}" height="17" fill="{teal}"/>')
    label(955,y,total,20)
    add(f'<rect x="1030" y="{y-17}" width="{severe*3.5}" height="17" fill="#ce532c"/>')
    label(1176,y,severe,20)
    add('</g>')
label(662,644,"2,483 crashes in all   /   146 severe",23,weight=700)
label(662,681,"Each year adds its crashes to the map. Bars use separate scales.",17)
add('</g><g id="ranking" display="none">')
label(662,130,"Seven roads, 53% of",45,weight=700,attrs='id="headline"')
label(662,181,"severe crashes",45,weight=700,attrs='id="sub"')
label(662,231,"High Injury Network records account for 78 of 146.",21)
label(662,278,"SEVERE CRASHES   /   FIVE-YEAR TOTAL",16,teal,700)
for i,r in enumerate(routes):
    y = 324 + i*43
    add('<g class="route">')
    label(662,y,r["NAME"],20,weight=700)
    add(f'<rect x="842" y="{y-16}" width="{r["KSI"]*15}" height="16" fill="{teal}"/>')
    label(1170,y,r["KSI"],20,weight=700)
    add('</g>')
label(662,644,"26 fatal crashes and 120 with suspected serious injury",20,weight=700)
label(662,680,"Counts describe crashes, not casualties or risk per mile.",18)
add('</g>')
label(662,716,"Source   /   Ohio.duckdb    ·    Adams_Streets    +    Adams_Crashes",15,"#47626a")
add('<rect y="730" width="1280" height="70" fill="#09232c"/>')
for i,(x,w,name) in enumerate([(30,125,"Pause"),(180,235,"01    Timeline"),(435,240,"02    Severity"),(695,250,"03    Seven roads"),(965,280,"04    State Route 41")]):
    add(f'<g role="button" tabindex="0" class="control"><rect x="{x}" y="744" width="{w}" height="42" rx="7" fill="#21424c"/>')
    label(x+w/2,772,name,18,"white",700,'text-anchor="middle"')
    add('</g>')
add('<script><![CDATA[' + Path("story.js").read_text() + ']]></script></svg>')
output = "\n".join(svg)
ElementTree.fromstring(output)
Path("adams.svg").write_text(output)
