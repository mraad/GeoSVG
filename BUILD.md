# How the films were built

Each film uses a fixed data snapshot. The fork includes the finished players, films, scores, model drafts and rendering code. The source databases and intermediate data files are excluded. The players work without these files.

Use the [engine procedure](docs/ENGINE.md) to generate a new cut from the published maps. Use the procedures below to rebuild the original maps. A source build writes files in the case directory. Use a clean working copy to protect local changes.

## Input files

Each exporter reads a local DuckDB database. The database must contain the tables and columns in the exporter queries. The checks in each exporter apply to the original snapshot. A change to the input data can require changes to the checks, captions, chart scales and map extent.

| Directory | Database | Main inputs |
| --- | --- | --- |
| ohio | Ohio.duckdb | Adams_Streets, Adams_Crashes |
| northsea | NorthSea.ddb | Wells, Discoveries, Pipelines and two relationship tables |
| naperville | Naperville.duckdb | WaterRiskLine, Leak_Loggers, Logger_Areas, MainBreaks |
| ergis | ERGIS.ddb | Competitor_Leases, Company_Leases, Wells, Production_Annual_23_25_UWI |

The North Sea exporter also requires the [Natural Earth 1:50m land polygons](https://www.naturalearthdata.com/downloads/50m-physical-vectors/50m-land/). It uses a polar stereographic projection. Naperville uses UTM zone 16N. ERGIS uses UTM zone 13N.

## Software

The exporters use Python and the DuckDB command line with the spatial extension. The scored films use NumPy, imageio-ffmpeg, Playwright and Chromium. The optional model runs use Transformers, PyTorch and a CUDA GPU. The saved plans let the renderer run without a language model.

## Export a snapshot

1. Open the directory for the selected dataset.
2. Set `GEOSVG_DATABASE` to the absolute path of the source database.
3. Run the export command for the selected map.
4. Check the figures in the player template against the exported data.

| Map | Export command |
| --- | --- |
| North Sea | `python3 export.py /path/to/ne_50m_land.shp` |
| Ohio, Naperville or ERGIS | `python3 export.py` |

The North Sea source build needs the land file. The engine uses the published coastline during a database check. The [data checks](docs/CHECKS.md) list the comparisons.

## Build the silent Ohio film

1. Open `ohio`.
2. Run `python3 build.py`.
3. Run `python3 render.py`.

## Build a scored film

The Ohio version requires the original `ohio/adams.svg` and `ohio/display.json`. Each other film requires its own `display.json`. All four use the reviewed `direction.json`.

1. Open the directory in the first column.
2. Run the score command.
3. Run the player command.
4. Run the video command.

| Directory | Score | Player | Video |
| --- | --- | --- | --- |
| ohio/v2 | `python3 score.py` | `python3 build.py` | `python3 render.py` |
| northsea | `python3 ../ohio/v2/score.py` | `python3 build.py` | `python3 ../ohio/v2/render.py northsea` |
| naperville | `python3 ../ohio/v2/score.py` | `python3 ../northsea/build.py naperville` | `python3 ../ohio/v2/render.py naperville` |
| ergis | `python3 ../ohio/v2/score.py` | `python3 ../northsea/build.py ergis` | `python3 ../ohio/v2/render.py ergis` |

The score script creates stereo audio. The HTML player embeds an MP3 copy. The video renderer uses AAC audio. Chromium draws each frame at a specified time. FFmpeg encodes the frames at 20 frames per second.

## Review a new model draft

1. Run `python3 direct.py > candidate.txt` in a scored film directory.
2. Compare each claim with the source data.
3. Check the time period for each number.
4. Copy approved changes into `direction.json`.
5. Check the template for fixed labels and timing.

The player templates define the map layout and the order of the scenes. A new model draft cannot change those parts by itself.
