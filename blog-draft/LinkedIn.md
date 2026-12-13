# Storymap Telling with GPT Astra 6.3 and GeoSVG

[![Four GeoSVG maps show Ohio road safety, North Sea wells, Naperville pipe risk and ERGIS lease overlap.](images/projects.png)][cover]

The map at the bottom right led me to a chart that showed a 13-fold jump in reported oil volume. Then I counted the wells.

Three wells reported in 2023. Eight reported in 2025. When I compared the same three wells, the total fell by 30%.

The 2025 data may be incomplete. So which chart would you put in a 42-second film?

I put them side by side.

I spent half an hour brainstorming with GPT Astra 6.3. I had four geographic datasets and a question. Could I make a short film that lets viewers check the story for themselves?

I was impressed by how quickly GPT Astra 6.3 helped me shape a polished narrative. I built GeoSVG, a derivative of the Qwen-SVG project, to turn that narrative into four interactive maps.

Storymap storytelling in GeoSVG is built on four capabilities.

• DuckDB Spatial measures distances and connects records. Python checks the counts.

• Qwen3 models draft captions and suggest scene timing, colors and musical chords. I review the results against the data.

• SVG and JavaScript animate the maps and charts. Viewers can pause or jump to a chapter.

• Python generates the score. The audio clock keeps the music and the map in sync.

My favorite moment comes in the North Sea film. An entire group of wells appears in a second color. All 1,910 Dutch records lacked an entry date. A timeline alone would have hidden every one of them.

What would disappear from your map if you showed only records with a date?

Read the article → https://thunderheadxpler.blogspot.com/2026/12/what-map-can-hide-in-42-seconds.html

Explore the maps and code → https://github.com/mraad/GeoSVG

#GIS #DataVisualization #GeospatialAI

[cover]: https://raw.githubusercontent.com/mraad/GeoSVG/cbe5a2034143e2a0f355ba356bd27caa7be10864/images/projects.png
