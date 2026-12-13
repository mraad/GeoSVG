"""Record deterministic frames in Chromium. Run with playwright and imageio-ffmpeg."""
from pathlib import Path
from subprocess import Popen, PIPE
from playwright.sync_api import sync_playwright
from imageio_ffmpeg import get_ffmpeg_exe

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width":1280,"height":800}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(Path("adams.svg").resolve().as_uri())
    assert page.evaluate("time") == 21
    for index, expected in enumerate([11,14,21,28],1):
        page.locator(".control").nth(index).click()
        assert page.evaluate("time") == expected
    page.locator(".control").first.click()
    page.wait_for_timeout(150)
    page.locator(".control").first.click()
    assert page.evaluate("!frame && time>0 && time<3")
    page.evaluate("document.querySelectorAll('.control').forEach(b=>b.style.display='none')")
    clip = dict(x=0,y=0,width=1280,height=730)
    fps = 20
    with Popen([get_ffmpeg_exe(),"-loglevel","error","-y","-f","image2pipe","-framerate",str(fps),
                "-i","-","-c:v","libx264","-preset","fast","-crf","16","-pix_fmt","yuv420p",
                "-movflags","+faststart","adams.mp4"],stdin=PIPE) as proc:
        for i in range(28*fps):
            page.evaluate("draw(%s)" % (i/fps))
            data = page.screenshot(clip=clip)
            if i in (11*fps,21*fps,26*fps):
                Path(f"frame{i//fps}.png").write_bytes(data)
            proc.stdin.write(data)
    assert proc.returncode == 0 and not errors, errors
    print("Verified controls, rendered 560 frames")
    browser.close()
