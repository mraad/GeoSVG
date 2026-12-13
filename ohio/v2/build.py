"""Reuse the original SVG geometry without executing its player."""
import base64
import json
import re
from pathlib import Path

data = json.loads(Path("direction.json").read_text())
colors = data["palette"]
assert all(re.fullmatch("#[a-fA-F0-9]{6}",color) for color in colors.values())
source = Path("../adams.svg").read_text()
geometry = source[source.index('<g id="map">'):source.index('</g></g>\n<g font-size="16"')+4]
for old, key in [("#68838b","road"),("#49e0cb","route"),("#ff784e","fatal"),("#ffe296","serious"),("#102e38","background")]:
    geometry = geometry.replace(old,colors[key])
roads,events = json.loads(Path("../display.json").read_text())
routes = [[r["NAME"],r["KSI"]] for r in roads if r["HIN"]]
annual = [[str(y),sum(e["yr"]==y for e in events),
           sum(e["yr"]==y and e["severity"] in ("Fatal","Serious Injury Suspected") for e in events)]
          for y in range(2020,2025)]
assert [a[1:] for a in annual]==[[561,28],[539,30],[466,24],[499,28],[418,36]]
assert sum(v for _,v in routes)==78 and routes[0]==["State Rte 41",20]
assert geometry.count("<path ")==3070 and geometry.count("<circle ")==2457 and geometry.count("<rect ")==26
data.update(annual=annual,routes=routes)
audio = base64.b64encode(Path("score.mp3").read_bytes()).decode()
page = Path("player.html").read_text().replace("{{geometry}}",geometry).replace("{{audio}}",audio)
Path("adams.html").write_text(page.replace("{{data}}",json.dumps(data).replace("<",r"\u003c")))
