# GeoSVG blog research log

Questions and requests in conversation order. This public copy omits local account paths and machine names.

## 1. What could we visualize?

> Geospatial data resides in:
> NorthSea
> Naperville
> Ohio
> ERGIS
> How can we use this project with this data? Propose an implementation that visualizes the information. Examine each dataset and suggest an approach based on it. I’m not sure exactly what to do, let’s brainstorm some ideas together.

## 2. Which story should we build first?

> Create a to‑do list and tackle the Ohio item first.Remember you have access to the remote machine for running the models and producing the final output. Please bring the result back here.

## 3. Does model size matter?

> Can a bigger model be used, or is this sufficient?

## 4. What changes when we add sound?

> Keep the original copy and create a new version. Add audio to give it a dramatic aspect. Also, keep a list of all the questions I’ve asked so we can create a synopsis for a blog post.

## 5. Are the Qwen-SVG weights public?

> By the way, why aren't the weights accessible?

## 6. Preserve the findings

> Note all these findings.

## 7. Move to the second dataset

> Commit these changes and proceed with the second visualization of this project.

## 8. Move to Naperville

> commit and proceed with the next project.

## 9. Complete the fourth project

> commit and proceed with ERGIS

## 10. Prepare the public fork and article

> Create a fork of this project and make it public. Before publishing, review the entire project for any PII that should be removed.
>
> Provide a detailed description of what I have done in the new fork, noting that the story‑map narrative is polished and GPT Astra 6.3 is impressive. This is what I could achieve after half an hour of brainstorming with it.
>
> This will eventually become a blog post written in an author‑blogger tone. Proceed with drafting the blog post, and later adapt it into a LinkedIn post.

## 11. Explain the technical design

> Describe this project to someone skilled in technology but unfamiliar with it, using a straightforward markdown structure that includes medium-sized images and technical text. Explain using the spirit of ASD STE100. Keep sentence structures direct, limit procedural steps to single actions, and avoid unnecessary synonyms.

## 12. Include the finished work

> Make sure to copy the generated output into the new fork.

The [public fork](https://github.com/mraad/GeoSVG) uses a reviewed branch based directly on the public upstream history. The [article draft](blog-draft/README.md) and [LinkedIn adaptation](blog-draft/LinkedIn.md) are included here.

## 13. Add a cover image

> Make sure the post has an image collage of prjects at the top of it.

## 14. Publish the article

> publish blogger post

Published [What a map can hide in 42 seconds](https://thunderheadxpler.blogspot.com/2026/12/what-map-can-hide-in-42-seconds.html) on Thunderhead Explorer on December 13, 2026. The cover collage and four map images use the public GeoSVG fork.

## 15. Add the Blogger search description

> Create a blogger post description to be added to the post. Make sure to reference Storymap telling, GPT Astra 6.3 and Qwen-SVG derivative.

Blogger saved the following 149-character description.

Storymap telling with GPT Astra 6.3 and GeoSVG, a Qwen-SVG derivative. Four animated maps show how missing data and double counting change the story.

## 16. Draft the LinkedIn post

> Let's start the LinkedIn post and make the title more clickbait: “Storymap Telling with GPT Astra 6.3 and GeoSVG" In the article, say that Storymap storytelling is built with these capabilities.

[LinkedIn draft](blog-draft/LinkedIn.md)

## 17. Add a referenceable LinkedIn cover

> Yes, make sure the top of the LinkedIn post includes an image that can be referenced.

## 18. Publish the LinkedIn post

> Right, publish it.Make sure the blogger URL is included in the LinkedIn post, of course.

Published [Storymap Telling with GPT Astra 6.3 and GeoSVG](https://www.linkedin.com/posts/mansour-raad-b552212_gis-datavisualization-geospatialai-share-7537859210806722560-N8IB/) with the collage. Verified that the article link opens [What a map can hide in 42 seconds](https://thunderheadxpler.blogspot.com/2026/12/what-map-can-hide-in-42-seconds.html).

## Qwen-SVG availability on December 13, 2026

- The [official project](https://github.com/QwenLM/Qwen-SVG) publishes a [technical report](Qwen-SVG-tech-report.pdf) and links to example SVG files and rendered media. The [upstream overview](UPSTREAM.md) contains signed links that may expire.
- I found no public Qwen-SVG checkpoint, training or inference code, standalone JavaScript audio decoder, or public inference API. [Independent coverage](https://trustthebench.com/news/qwen-svg-alibaba-code-multimodal-generation) also reported no public weights, API or inference code.
- From the GPU host, an unauthenticated request to the guessed Hugging Face model ID `Qwen/Qwen-SVG` returned HTTP 401. That result alone cannot distinguish a private repository from a nonexistent one. I found no verified explanation from Alibaba or announced release date.
- Both open-weight Qwen3 models downloaded and ran on the GPU host. This confirms that the host could reach Hugging Face and run those models. Qwen-SVG's hardware requirements remain untested.

## Evidence for a future synopsis

Working title — *From GIS to Generative Cartography: Recreating Qwen-SVG's Ideas with Open-Weight Models*

The Adams County records show 2,483 crashes in 2020–2024. Annual totals fell from 561 to 418 between the endpoints, while severe crashes rose from 28 to 36. Seven High Injury Network road records accounted for 78 of 146 severe crashes (53%). State Route 41 accounted for 20 across all five years. These counts measure crashes, not individual casualties or exposure-adjusted risk.

Both films used the same GIS geometry and statistics. Python and browser code rendered the SVG. The 28-second baseline was silent. The 34-second second cut used model-selected chords and a synthesized stereo score. Neither experiment ran Qwen-SVG or used its CodeAudio decoder.

- [Original Ohio film](ohio/adams.mp4) — Qwen3-4B-Instruct-2507 drafted captions. Review caught a five-year count mistakenly attributed to one year.
- [Second Ohio film](ohio/v2/adams.mp4) — Qwen3-Coder-30B-A3B-Instruct proposed a visual and musical plan. Compare the [raw draft](ohio/v2/draft.json) with the [reviewed direction](ohio/v2/direction.json). The revised copy avoids inferring risk from counts.
- The map geometry and underlying records stayed fixed. The model's assignment, editing, duration and audio changed together. This comparison cannot isolate the effect of parameter count.
- A possible next experiment would give both models the same planning prompt, renderer and fact checks, then compare their first drafts.

## North Sea case study

The [second dataset](northsea/README.md) raised a question about missing data. What would viewers infer from an empty patch of sea? All 1,910 Dutch wells lack entry dates, so a timeline alone hides them. The [film](northsea/northsea.mp4) gives undated wells a separate scene. It also separates the pipeline inventory from the historical sequence and uses Sleipner Øst to show why a nearby line does not establish a connection.

## Naperville case study

The [third visualization](naperville/README.md) asks what an analyst could have known on the survey date. Seven loggers share survey ID 0012, but no survey polygon matches it. The map uses the actual points. The strongest reading came from a logger with nine pipe segments within 100 m, none rated High or Extreme. Five break reports within 250 m looked relevant until we checked the dates. All five came in July 2026, more than a year after the June 2025 survey. Counting them as prior evidence would have distorted the story.

## ERGIS case study

The [fourth film](ergis/ergis.mp4) shows how a join can change the story. Eleven lease IDs link to one well. Summing after a direct lease join would count its oil eleven times. Even after counting each well once per year, the sample changes. Three wells reported oil in 2023 and eight in 2025. The sum of available values rises, while the total for the same three wells falls. The [atlas](ergis/ergis.html) lets readers inspect the underlying links and missing values. The dates are simulated, oil units are unspecified and 2025 may be incomplete.
