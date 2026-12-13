# GeoSVG | Four maps that tell a story

**[Watch all five films and explore the interactive maps](https://mraad.github.io/GeoSVG/)**

[Ohio](https://mraad.github.io/GeoSVG/#ohio) · [North Sea](https://mraad.github.io/GeoSVG/#northsea) · [Naperville](https://mraad.github.io/GeoSVG/#naperville) · [ERGIS](https://mraad.github.io/GeoSVG/#ergis) · [Ohio original](https://mraad.github.io/GeoSVG/#original)

I spent half an hour brainstorming with GPT Astra 6.3. I started with four geographic datasets and one question. Could a map explain a finding in less than a minute?

I found GPT Astra 6.3 impressive. The most useful result was the polished story-map narrative. Each film starts with a question, shows the evidence on a map and ends with a limit on what the data can tell us.

I built this fork of [Qwen-SVG](https://github.com/QwenLM/Qwen-SVG) to test that idea. It contains four interactive maps, five short films, four original scores and the code that produced them. Each map uses Scalable Vector Graphics (SVG). The browser draws the map, labels and charts from code.

## Articles and documentation

- [What a map can hide in 42 seconds](https://thunderheadxpler.blogspot.com/2026/12/what-map-can-hide-in-42-seconds.html) · [Article source](blog-draft/README.md) · [Offline HTML](blog-draft/index.html)
- [LinkedIn post](blog-draft/LinkedIn.md) · [Project research log](BLOG-QUESTIONS.md) · [Project checklist](TODO.md)
- [Qwen-SVG technical guide](docs/index.html) · [GeoSVG build notes](BUILD.md)

## View a map offline

1. Select an HTML file from the table.
2. Select **Download raw file** on GitHub.
3. Open the saved file in a browser.
4. Select **Play**.

The player works offline. A chapter button moves the map and the music to the same point in the story. The MP4 files contain the same scenes without the controls.

| Dataset | Question | Offline player | Film |
| --- | --- | --- | --- |
| Ohio | Where did severe crashes occur? | [HTML](ohio/v2/adams.html) | [34 s](ohio/v2/adams.mp4) |
| North Sea | Which wells disappear from a timeline? | [HTML](northsea/northsea.html) | [38 s](northsea/northsea.mp4) |
| Naperville | What did the survey team know that day? | [HTML](naperville/naperville.html) | [38 s](naperville/naperville.mp4) |
| ERGIS | Did the same wells report oil each year? | [HTML](ergis/ergis.html) | [42 s](ergis/ergis.mp4) |

## Ohio | Count crashes on each road

<img src="images/ohio.png" width="640" alt="Seven highlighted roads in Adams County with bars for severe crashes. State Route 41 has the highest count at 20.">

Adams County recorded 2,483 crashes from 2020 through 2024. Of these, 146 were fatal or involved a suspected serious injury. Seven road records on the High Injury Network accounted for 78 of the 146 severe crashes.

The bars count crashes. A crash can affect several people. The data also lacks a measure of traffic exposure for this comparison. A high count alone cannot establish the risk per trip.

[Map notes](ohio/README.md) · [First SVG preview](previews/adams.svg) · [Silent film](ohio/adams.mp4) · [Scored version](ohio/v2/README.md)

## North Sea | Give missing dates their own scene

<img src="images/northsea.png" width="640" alt="Regional map with discovery polygons in yellow and gas pipelines in orange. A label locates Sleipner Øst.">

The database contains 9,299 wells. The timeline places 7,333 wells on the map by entry year. The next scene adds the 1,966 wells with no entry date. This group includes all 1,910 Dutch records.

The map then shows 1,684 discoveries and 73 pipelines. The final scene locates a well inside the Sleipner Øst discovery. Two gas pipelines pass nearby. The records do not prove that the well connects to either line.

[Map notes and score](northsea/README.md)

## Naperville | Check the date of each report

<img src="images/naperville.png" width="640" alt="A 100 metre circle surrounds a flagged logger. Nine pipe segments enter the circle. None has a High or Extreme rating.">

On 17 June 2025, one of seven leak loggers recorded “Leak Present”. Nine pipe segments came within 100 metres of that logger. None had a High or Extreme risk rating.

Five break reports fell within 250 metres. All five were from July 2026. An analyst working on the survey date could not have used those reports. The source of the signal remains unknown.

[Survey notes and score](naperville/README.md)

## ERGIS | Count each well once

<img src="images/ergis.png" width="640" alt="Reported oil totals rise as more wells report. The totals for the same three wells fall over the same period.">

This workshop scenario uses simulated lease dates in Montana and North Dakota. Seventeen competitor lease IDs fall within 5 kilometres of company land. They link to eight wells. Eleven lease IDs refer to the same well.

A direct join would count that well’s oil eleven times. I selected the unique well IDs before I summed annual production. The table shows a second problem. The set of wells changes each year.

| Year | Wells with an oil value | Total for all reporting wells | Total for the same three wells |
| --- | ---: | ---: | ---: |
| 2023 | 3 | 46,672 | 46,672 |
| 2024 | 5 | 307,994 | 38,376 |
| 2025 | 8 | 608,847 | 32,781 |

The source does not specify volume units. The 2025 records may cover only part of the year. The offline player includes a table of lease IDs and well links.

[Analysis notes and score](ergis/README.md)

## How the software works

| Component | Function |
| --- | --- |
| DuckDB Spatial | Reads the geographic records, tests spatial relationships and calculates distances. |
| Python | Checks counts and converts geographic coordinates to display coordinates. |
| Qwen3-4B-Instruct-2507 | Drafted the captions for the first Ohio film. |
| Qwen3-Coder-30B-A3B-Instruct | Proposed scene timing, colors, captions and musical chords for the four scored films. |
| SVG and JavaScript | Draw the map and charts at the time specified by the audio player. |
| NumPy | Generates stereo music from the approved chords. |
| Playwright and FFmpeg | Capture browser frames and encode the MP4 file. |

I reviewed the model output before rendering. For example, the first Ohio draft assigned 20 severe crashes on State Route 41 to 2024. The source count covers five years. The final film uses the full period.

The Qwen-SVG research inspired the design. This fork uses Qwen3 models and its own rendering code. It does not use Qwen-SVG weights or its audio decoder. The finished players contain display geometry and selected values. The source databases are excluded.

[Build notes](BUILD.md) · [Original English overview](UPSTREAM.md) · [中文介绍](README.zh-CN.md) · [Technical report](Qwen-SVG-tech-report.pdf)
