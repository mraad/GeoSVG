"""Package a single offline SVG atlas with an embedded score."""
import base64
import json
import sys
from pathlib import Path

data = json.loads(Path("display.json").read_text())
data.update(json.loads(Path("direction.json").read_text()))
story = sys.argv[1] if len(sys.argv)>1 else "northsea"
assert len(data["shots"])==4
if story=="northsea":
    assert len(data["nearby"])==2
template = Path("player.html").read_text()
audio = base64.b64encode(Path("score.mp3").read_bytes()).decode()
Path(f"{story}.html").write_text(template.replace("{{audio}}",audio).replace("{{data}}",json.dumps(data).replace("<",r"\u003c")))
