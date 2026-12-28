# Eye-level references (step 1 of the path)

28 December 2026. Step 1 of the path in [the start-here brief](../../../../CLAUDE.md): street
captures made by other people that open in Chrome on the owner's phone, so the owner can pick
the one that sets the bar for texture and light at walking height, or say that none does.

Made by the technical artist role, an agent. Part of it was checked again by the director's
scripts the same day. **Nobody has looked at any of these pages or at any picture from them.**
The owner is the first to look.

## The six references

| | Place | Method | Size | Rights shown on the page | In a test browser set up as a Pixel 9 |
| --- | --- | --- | --- | --- | --- |
| R1 | Demachi Masugata covered shopping street, Kyoto (not on the route) | Splat, from a walk-through on foot | 9.9 million splats, 300.5 MB | CC BY 4.0, download offered | Drew a picture that moves under a drag; 160.8 MB fetched in 56.5 s and still loading |
| R2 | Pontochō lane, Kyoto (its mouth is a sight on the route) | Splat | 25.2 million splats, 558.0 MB | None shown: view only | Drew and moved; 87.7 MB in 50 s and still loading |
| R3 | Temple Street night market, Hong Kong | Splat | 1.0 million splats, 14.4 MB | CC BY 4.0, download offered | Drew and moved; 20.2 MB in all |
| R4 | Omoide Yokochō, Tokyo | Photogrammetry mesh | 999,624 triangles, one 8192 px texture | Sketchfab "Standard": reuse is paid | The page opened; the viewer showed a still picture only |
| R5 | A machiya street, Kyoto | Photogrammetry mesh | About 300,000 triangles | None shown, no download | The page opened; the viewer showed a still picture only |
| R6 | Paris, 2nd arrondissement | 360 sequence, frames 2.5 m apart | Frames of 12288 × 6144 px | Open Licence 2.0 (Etalab) | Drew and moved; 4.9 MB |

- R1: <https://superspl.at/scene/b43b8007>
- R2: <https://superspl.at/scene/a8bcaa0d>
- R3: <https://superspl.at/scene/c0c28787>
- R4: <https://sketchfab.com/3d-models/omoide-yokocho-cross-alley-scan-e965869535ee460abcdab7c9555cfe02>
- R5: <https://sketchfab.com/3d-models/real-machiya-street-in-kyoto-fc31b09d834f4f4cb71c301dee568649>
- R6: <https://api.panoramax.xyz/#focus=pic&pic=bb7c05af-1ac9-4066-b48f-b0490d82a201&map=19/48.86531/2.34693>

What to look for in each, the fifteen candidates left out and why, and the reasoning steps are
in [`result.json`](result.json) (`open_first`, `rejected`, `reasoning_steps`).

## What was checked, and how

By the agent, on 28 December 2026:

- Each page was loaded in headless Chromium with the built-in Pixel 9 profile (360 × 732 at
  scale 3). The script recorded megabytes transferred, graphics contexts created, pixel
  statistics of the canvas and how much the picture changed under a drag. One file per load is
  in [`probe/`](probe/).
- That browser renders in software. Its timings say nothing about the phone, and the Sketchfab
  viewer refused it: R4 and R5 showed their still fallback in four tries.

By the director's script, the same day:

- The megabytes and drag figures quoted in `result.json` for R1, R2, R3 and R6 match the probe
  files.
- A second, plain request to each link: the three splat pages answered 200 with the titles
  above. A CC BY 4.0 licence link is on the pages of R1 and R3 and not on the page of R2. The
  two Sketchfab pages answered 202 with a browser check and no content, so their text was read
  only through the test browser. The Panoramax record of R6 gives the date (8 May 2025), the
  licence (etalab-2.0), the camera and the producer stated above.
- The sizes and publication dates of R1, R2 and R3 match the gallery records the agent saved.

## Not checked

- No picture was looked at. Whether any scene is sharp, well lit, at eye level, by day or by
  night is known only from page text, metadata and pixel statistics.
- No page states the camera height or the distance to the fronts. Walking height is inferred.
- The capture dates of R1, R2 and R3: only publication dates are given.
- Whether the Pontochō splat reaches the lane's mouth on Shijō.
- The terms of service of the two platforms, and whether a scene may be embedded: this waits
  for the licensing reviewer.
- Everything about the phone itself: frame rate, memory, texture limits, heat, load times, and
  whether the Sketchfab viewer runs there.

## Findings beside the references

- **The open city model.** Along both candidate stretches PLATEAU is LOD2 with textures from
  aerial photographs, a median of 12 to 13 texels per metre near the ground, one texel per
  8 cm. The only finer model near the route is four LOD3 buildings at the Pontochō mouth and the
  bridge end, beside about 90 m of the east stretch. The city's own document names Gion
  Shinbashi and Pontochō as its LOD3 areas. The dataset portal and the city's boundary map
  did not answer that day, so the exact boundary was not read.
- **Walking video.** No openly licensed walking video of either stretch was found in a bounded
  search. The Commons API refused five of six requests, so that part of the search is thin.
- **A report of 26 December** named a Commons category with 282 stills of Shijō Street in
  2026. No category of that exact title was found; the count is not confirmed.
  **Corrected on 28 December by the licensing reviewer:** the category exists as
  "Category:Shijō Street in 2026", written with a long ō, with 282 files and 2 subcategories.
  Step 1 had asked for the title without the long ō.
- **Without a capture on foot,** neither stretch reaches the level of R1, R2 or R3. The east
  stretch comes nearest, at its last 90 m only. Night has no source on either stretch.
- **Other people have published Kyoto splats.** The Pontochō lane (R2) and a festival float on
  Shijō are view only. The covered shopping street (R1) is CC BY 4.0 and can be downloaded: it
  could stand in for the rehearsal street, for the splat method only, without anyone filming.
  Neither the licence terms nor the credit have been reviewed.
- **A first budget for the phone** is in `result.json` (`phone_budget`): a start of 1 million
  splats on screen and about 23 MB per 100 m. Every figure in it waits for a measurement on the
  phone.

## Corrections after the rights check (28 December 2026)

The licensing reviewer checked this record the same day. Its full record is in
[stretch-choice/rights-check](../stretch-choice/rights-check/check.json).

- **The method broke a platform's terms.** The probes of the three SuperSplat pages (R1, R2, R3)
  were made by script, and the terms of that platform forbid automated access. The probe files
  stay here as the record of what was done. No script opens SuperSplat or PlayCanvas pages
  again: a person opens them.
- **R4 carries a "no AI" condition** on its page, which the result above left out: no capture of
  it is given to a generative AI tool. R4 and R5 are on a site whose terms bar anyone under 18.
- **R1's licence and download are confirmed** (CC BY 4.0). It may stand in for the rehearsal
  street with credit once the owner agrees, downloaded by a person with the page's own button.
- **The Nishiki Market clip is CC BY 4.0**, read at its Commons record. It lies inside the
  market, between the two stretches of step 2.
- **The Commons category of the 26 December report exists**, as corrected in the finding above.

## Files

| File | What it is |
| --- | --- |
| [`result.json`](result.json) | The agent's structured result, as returned |
| [`references.json`](references.json) | The agent's fuller record of the same work |
| [`probe/`](probe/) | One JSON file per page load in the test browser |

Paths in these files that begin `/home/user/` point to the session's working folder, which is
not part of the repository: the phone page of links, the probe script and the raw downloads
stayed there.
