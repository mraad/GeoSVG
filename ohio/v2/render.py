import json
import sys
from pathlib import Path
from subprocess import Popen, PIPE
from playwright.sync_api import sync_playwright
from imageio_ffmpeg import get_ffmpeg_exe

story = sys.argv[1] if len(sys.argv) > 1 else "adams"
direction = json.loads(Path("direction.json").read_text())
shots = direction["shots"]
subs = ["-i","story.srt","-c:s","mov_text","-metadata:s:s:0","language=eng"] if direction.get("narrate") else []
duration = sum(s["seconds"] for s in shots)
fps = 20
with sync_playwright() as pw:
    browser = pw.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
    page = browser.new_page(viewport={"width":1280,"height":810})
    errors = []
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto(Path(f"{story}.html").resolve().as_uri())
    page.wait_for_function("player.readyState >= 2",timeout=5000)
    page.evaluate("player.play()")
    page.wait_for_timeout(300)
    assert page.evaluate("player.currentTime>0")
    page.evaluate("player.pause()")
    start = 0
    for i, shot in enumerate(shots):
        page.locator("button").nth(i).click()
        settled = start + shot["seconds"] * .7
        page.wait_for_function(f"current==={i} && !player.seeking && player.currentTime>={settled}")
        start += shot["seconds"]
        page.screenshot(path=f"shot{i}.png")
    clip = dict(x=0,y=0,width=1280,height=720)
    with Popen([get_ffmpeg_exe(),"-loglevel","error","-y","-f","image2pipe","-framerate",str(fps),
                "-i","-","-i","score.m4a",*subs,"-c:a","copy","-c:v","libx264","-preset","fast","-crf","16",
                "-pix_fmt","yuv420p","-movflags","+faststart",f"{story}.mp4"],stdin=PIPE) as proc:
        for i in range(duration*fps):
            page.evaluate("draw(%s)" % (i/fps))
            proc.stdin.write(page.screenshot(clip=clip))
    assert proc.returncode == 0 and not errors,errors
    print("Verified audio playback and navigation, rendered",duration*fps,"frames")
    browser.close()
