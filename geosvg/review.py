"""Inspect settled chapters of a trusted local GeoSVG player."""

import argparse
import base64
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from benchmark.prompt import complete

LABELS = """() => {
  const svg = document.querySelector('svg'), box = svg.getBoundingClientRect()
  const labels = [], issues = []
  function luminance(rgb) {
    const c = rgb.match(/[0-9.]+/g).slice(0,3).map(n => n/255)
      .map(v => v<=.04045?v/12.92:((v+.055)/1.055)**2.4)
    return .2126*c[0]+.7152*c[1]+.0722*c[2]
  }
  const background = svg.querySelector(':scope > rect[width="1280"][height="720"]')
  const bg = luminance(background ? getComputedStyle(background).fill : getComputedStyle(document.body).backgroundColor)
  for(const node of svg.querySelectorAll('text')){
    const r=node.getBoundingClientRect(), name=node.textContent.trim(), style=getComputedStyle(node)
    if(!name || !r.width || !r.height || !node.checkVisibility({opacityProperty:true,visibilityProperty:true})) continue
    if(r.left<box.left || r.top<box.top || r.right>box.right || r.bottom>box.bottom) issues.push(['clipped',name])
    for(const [other,b] of labels){
      if(r.left<b.right && b.left<r.right && r.top<b.bottom && b.top<r.bottom) issues.push(['overlap',name,other])
    }
    labels.push([name,r])
    if(style.fill.startsWith('rgb')){
      const fg=luminance(style.fill), ratio=(Math.max(fg,bg)+.05)/(Math.min(fg,bg)+.05)
      if(ratio<(parseFloat(style.fontSize)>=24?3:4.5)) issues.push(['contrast',name,ratio])
    }
  }
  return {labels:labels.length,issues}
}"""


def review(path, live=False):
    results = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 825}, offline=True)
        page.goto(path.resolve().as_uri())
        page.wait_for_function("player.readyState>=2")
        captions = page.evaluate("shots.map(s=>s.caption)")
        for i in range(4):
            page.locator("button").nth(i).click()
            page.wait_for_function(f"current==={i} && !player.seeking")
            result = page.evaluate(LABELS)
            if live:
                png = page.screenshot(
                    clip={"x": 0, "y": 0, "width": 1280, "height": 720}
                )
                prompt = f"Review frame {i + 1} of this four-part map. Reference captions in order: {json.dumps(captions)}. Check the visual and narrative. Flag misleading claims, missing context and readability problems. Give one practical edit or say no edit. Use under 80 words."
                content = [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": "data:image/png;base64,"
                            + base64.b64encode(png).decode()
                        },
                    },
                ]
                answer = complete(content, "off")["choices"][0]
                if (
                    answer["finish_reason"] != "stop"
                    or not answer["message"]["content"]
                ):
                    raise ValueError("Incomplete review.")
                result["advice"] = answer["message"]["content"]
            results.append(result)
        browser.close()
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    results = review(args.path, args.live)
    print(json.dumps(results, indent=2))
    raise SystemExit(int(any(r["issues"] or not r["labels"] for r in results)))
