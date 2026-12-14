"""Check generated players in Chromium. Run from the repository root."""

import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

from geosvg.engine import FACTS, generate
from geosvg.review import LABELS

with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    browser = pw.chromium.launch()
    fixture = browser.new_page()
    fixture.set_content(
        '<svg width="1280" height="720" fill="white"><defs><clipPath id="frame"><rect width="50" height="50"/></clipPath></defs><rect width="1280" height="720" fill="black"/><text y="30">Light</text><text y="60" fill="#222">Dark</text></svg>'
    )
    assert [issue[:2] for issue in fixture.evaluate(LABELS)["issues"]] == [
        ["contrast", "Dark"]
    ]
    fixture.close()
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
        if page.locator("#evidence:not([hidden])").count():
            claim = page.locator("#claim").text_content()
            assert claim == page.evaluate("shots[3].caption")
            assert claim == page.evaluate("""el('headline').textContent+'. '+
                el('caption').textContent+' '+el('verdict').textContent""")
            assert page.evaluate(
                "el('value').textContent===counts[3].toLocaleString('en-US')"
            )
            page.locator("#evidence summary").click()
            with page.expect_download() as download:
                page.locator("#proof-file").click()
            assert (
                download.value.path().read_text()
                == page.locator("#proof-source").text_content()
            )
        assert not errors, errors
        page.close()
        print("PASS", path.name)
    browser.close()
