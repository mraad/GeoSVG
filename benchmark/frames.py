"""Capture published chapters and four negative controls without changing the players."""

import sys

from playwright.sync_api import sync_playwright

from benchmark.report import CONTROLS
from geosvg.engine import FACTS, ROOT

review = sys.argv[1:] == ["--self-review"]
out = ROOT / "output/q4" / ("review" if review else "frames")
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 820}, offline=True)
    for case in FACTS:
        source = ROOT / (
            "ohio/v2/adams.html" if case == "ohio" else f"{case}/{case}.html"
        )
        if review:
            source = ROOT / f"output/q4-low-{case}.html"
        page.goto(source.as_uri())
        for i in range(4):
            page.evaluate("i=>draw(starts[i]+shots[i].seconds*.95)", i)
            assert page.evaluate("current") == i
            clip = {"x": 0, "y": 0, "width": 1280, "height": 720}
            page.screenshot(path=out / f"{case}-{i}.png", clip=clip)
            index, caption = CONTROLS[case]
            if not review and i == index:
                page.evaluate(
                    "text=>document.querySelector('#caption').textContent=text", caption
                )
                page.screenshot(path=out / f"{case}-{i}-control.png", clip=clip)
    browser.close()
