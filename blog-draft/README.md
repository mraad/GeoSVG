# What an Oil Production Map Hid About Missing Data

<img src="images/projects.png" width="640" alt="Four GeoSVG maps show crash locations in Ohio, wells in the North Sea region, pipe risk in Naperville and overlapping leases in ERGIS.">

<p><a href="https://mraad.github.io/GeoSVG/">Watch all five films and explore the four interactive maps</a></p>

I had a chart that seemed to tell a great story. Reported oil volume went from 46,672 in 2023 to 608,847 in 2025. I could have drawn three bars, added music and called it a day.

Then I counted the wells.

Three wells had a reported oil value in 2023. Eight had one in 2025. When I kept the same three wells in the chart, the bars went down.

<img src="images/ergis.png" width="640" alt="The left chart shows totals for all reporting wells. The right chart shows lower totals each year for the same three wells.">

That frame comes from the last of four short films I made about geographic data. It also explains why I made them. I wanted a map that could show the viewer how to check a conclusion.

## How I selected the four questions

I started with four datasets and a copy of [Qwen-SVG](https://github.com/QwenLM/Qwen-SVG). I spent about half an hour planning the scenes with GPT Astra 6.3. Each scene had one task. The first scene showed a pattern. A later scene tested the first impression.

I built [GeoSVG](https://github.com/mraad/GeoSVG) to test this approach. The gallery has four interactive maps and five films. I kept the first Ohio film for comparison.

## Ohio | What does a crash count measure?

<img src="images/ohio.png" width="640" alt="Adams County road map and a chart of the seven flagged roads. State Route 41 has 20 severe crashes over five years.">

I started with 2,483 crash records from Adams County, Ohio. I drew the road network first. Then I added the crashes one year at a time, from 2020 through 2024.

The total fell from 561 in 2020 to 418 in 2024. Over the same period, the annual count of fatal or suspected serious-injury crashes rose from 28 to 36.

The next scene hides the other crashes. Seven highlighted road records account for 78 of the 146 severe crashes. State Route 41 has the highest count in that group.

The first caption draft put all 20 severe crashes on State Route 41 in 2024. The road table gave a five-year total. I corrected the caption before I rendered the film.

That error changed my review process. I now check the time period attached to each number. I also check what the number counts. One crash can injure several people.

## North Sea | Where did the Dutch wells go?

<img src="images/northsea.png" width="640" alt="Map of the North Sea region with discovery boundaries, gas pipelines and the location of Sleipner Øst.">

The North Sea database contains 9,299 well records. A timeline needs an entry date, and only 7,333 records have one.

The missing dates had a geographic pattern. All 1,910 Dutch records lacked an entry date. If I had stopped the film at the last year, the viewer could have mistaken a gap in the records for a gap in drilling.

I gave the 1,966 undated wells a separate scene. They appear in a second color. I also kept the 73 pipelines out of the historical sequence because the records did not tell me when construction took place.

## Naperville | What did the team know on the survey date?

<img src="images/naperville.png" width="640" alt="Nine pipe segments reach a 100 metre circle around the flagged leak logger. The nearest Extreme segment is outside the circle.">

On 17 June 2025, one of seven leak loggers in a Naperville demonstration dataset recorded “Leak Present.” The survey had no matching area polygon. I used the logger points to show where the readings came from.

I chose a 100 metre search radius around the flagged logger. Nine pipe segments entered that circle. None had a High or Extreme risk rating.

I then checked break reports within 250 metres. Five reports looked relevant on the map. All five were from July 2026.

The team could not have seen those reports in June 2025. The last scene shows the report dates next to the points. The map leaves the source of the leak open.

## ERGIS | How often did I count the same well?

The lease data gave me two ways to get a convincing answer wrong.

First, I used a 90-day window in a workshop scenario with simulated expiration dates. I selected competitor leases in eastern Montana and western North Dakota. Seventeen lease IDs fell within 5 kilometres of company land.

Those 17 IDs linked to eight wells. One well appeared on 11 lease records. If I had joined production directly to those records and summed the rows, I would have counted that well’s production 11 times.

I selected each unique well identifier once. Then I grouped production by well and year.

The second problem was the changing set of wells. This is the comparison from the opening frame.

| Year | Wells reporting oil | Total for all reporting wells | Total for the same three wells |
| --- | ---: | ---: | ---: |
| 2023 | 3 | 46,672 | 46,672 |
| 2024 | 5 | 307,994 | 38,376 |
| 2025 | 8 | 608,847 | 32,781 |

The source does not specify the volume units. The 2025 values may cover only part of the year. I can show how the calculation changes. I cannot use these figures to establish a full-year production trend.

## How I built the films

Qwen-SVG gave me the idea of using code to describe a scene. I did not have its model weights. I used two Qwen3 models on a remote GPU machine.

| Task | Tool | Output |
| --- | --- | --- |
| Query the geographic records | DuckDB Spatial | Counts, distances and links between records |
| Prepare the map | Python | Points, lines and polygons in display coordinates |
| Draft the first Ohio captions | Qwen3-4B-Instruct-2507 | Text for review |
| Plan the scored films | Qwen3-Coder-30B-A3B-Instruct | Scene durations, colors, captions and chords |
| Draw each scene | SVG and JavaScript | An interactive map with charts and labels |
| Generate the music | NumPy | A stereo score |
| Record the film | Playwright and FFmpeg | An MP4 file at 20 frames per second |

SVG stands for Scalable Vector Graphics. In my maps, a road is a path. A logger is a circle. A chart label is text. JavaScript changes these elements as the film plays.

The audio player supplies the clock. When I move to a different point in the music, the player redraws the map for that time. Each HTML file contains the map, the code and the audio. It works offline.

I gave the larger model more control over the presentation. I also changed the script, the timing and the sound. The two Ohio films show what I changed. They cannot tell me how much of the difference came from model size alone.

## What happened when I tested both models

I asked each model to place four facts in the correct chapters for each map. The smaller model passed two cases. The larger model passed three. Both put the Naperville survey fact on the pipe network map.

The renderer now checks the fact ID for each chapter. It rejects a plan when the fact and the layer disagree. The [test report](https://github.com/mraad/GeoSVG/tree/main/benchmark) includes the eight drafts.

## Try the experiment

1. Open the [ERGIS map](https://mraad.github.io/GeoSVG/ergis/ergis.html).
2. Select **Oil volumes**.
3. Expand the table below the player.
4. Count the filled cells for 2023.
5. Repeat the count for 2025.

The chart shows the change in the total. The table shows which wells contributed to that change.
