"""Check generated players in Chromium. Run from the repository root."""

import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

from geosvg.engine import FACTS, generate

with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    browser = pw.chromium.launch()
    files = [Path(arg) for arg in sys.argv[1:]]
    for case in FACTS:
        path = Path(tmp) / f"{case}.html"
        generate(case, path)
        files.append(path)
    for path in files:
        errors = []
        page = browser.new_page(viewport={"width": 1280, "height": 825}, offline=True)
        page.on("pageerror", errors.append)
        page.goto(path.resolve().as_uri())
        page.wait_for_function("player.readyState >= 2", timeout=5000)
        assert page.evaluate("Math.abs(player.duration-starts[4]) < .1")
        for i in range(4):
            page.locator("button").nth(i).click()
            page.wait_for_function(f"current==={i} && !player.seeking", timeout=5000)
            assert page.evaluate(
                "document.querySelector('#caption').getBoundingClientRect().right <= 1270"
            ), (path, i)
        assert not errors, errors
        page.close()
        print("PASS", path.name)
    browser.close()
