# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

GeoSVG is a fork of QwenLM/Qwen-SVG. See README.md for the four maps and BUILD.md for the rendering workflow. The source databases and intermediate exports are excluded.

UPSTREAM.md and README.zh-CN.md contain the original project overview in English and Chinese. Keep the two versions aligned when editing upstream content. Read Qwen-SVG-tech-report.pdf in page ranges.

The GeoSVG films use Qwen3 models, SVG, JavaScript and synthesized music. The upstream Qwen-SVG weights, training code and audio decoder are not included.

## Change a GeoSVG map

- Read docs/ENGINE.md before changing the generator. Read docs/CHECKS.md before changing a claim.
- Keep the template, published HTML, reviewed direction and fact order consistent. The engine checks the template against the published HTML.
- Keep source databases and generated local files out of Git. Use output/ for local results.
- Run .venv/bin/python -m unittest -v after a code change.
- Run .venv/bin/python smoke.py after a player change.
- Run .venv/bin/python -m benchmark.report after a plan change.
- Keep the original model drafts. Record new model results separately.
- Follow the remote host and storage instructions from the workspace owner. A local test must use saved model output.

## Concepts in the upstream guide

Qwen-SVG writes every modality as SVG code:

- **CodeImage**: `<path>` and basic shapes for form, `<linearGradient>` for light and material, `<g>` to group parts.
- **CodeVideo**: `<animateTransform>` or CSS `@keyframes` to animate a static scene.
- **CodeLanguage**: `<text>` for editable typesetting, or `<path>` glyphs (`ink` outlines plus `median` stroke paths, one `<g>` per character) for calligraphy.
- **CodeAudio**: custom `<cosine>` elements hold quantized C-DCT (MDCT-based) coefficients for one window, for example `<cosine at="9.536s" gainOffsetDb="-20" bins="50:-9"/>` (`bins` = `index:coefficient` pairs). `<band>` elements hold a low-level noise envelope. A JavaScript decoder synthesizes each window and overlap-adds them. The speech example uses 16 kHz audio, 64 ms windows, and a 32 ms hop.

One SVG file can combine all four, as in the README's tea-scene example.

## Remote execution

Run model jobs on a remote GPU host. Keep working files and caches on a volume with enough capacity. Log long jobs in tmux. Copy results to persistent storage before stopping the host. Close the job session when finished.

## Editing notes

- The upstream overview's image and download links are signed Alibaba OSS URLs (`OSSAccessKeyId`, `Expires`, `Signature`). Any change to a URL's path or query breaks its signature, so copy them exactly as they are.
- The PDF is large. Do not rewrite or regenerate it.
