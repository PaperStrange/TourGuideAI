# Hands-on review of the published site · 2 December 2026

First-hand use of the public GitHub Pages site
(`https://paperstrange.github.io/TourGuideAI/`, Pages commit `bbd87fb`). Supports
the [competitive landscape](competitive-landscape.md) and the
[R27 plan](README.md).

**Method and limits.** Headless Chromium 1366×768 at DPR 1, plus iPhone 13
emulation, in a cloud container with software WebGL (SwiftShader). Each flow ran
once, driven by the scripts in [`experience/tools/hands-on-review/`](../../tools/hands-on-review/survey.js). Raw output
went to the ignored `artifacts/hands-on/`. Timings and frame behaviour are **not**
representative of physical devices. No audio was checked. This is one reviewer's
first-time experience, not a participant study. The screenshots below were viewed
at the user's request on 2 Dec 2026.

## What a first-time visitor meets

| Entry | First load (bytes received, requests) | What it is |
| --- | --- | --- |
| `/` homepage | **21.40 MB**, 43 requests, ~5.2 s | "Somewhere worth going." Search any place, two walkable places (Shijō, Ginza), live street preview, Look closer, Keep this place, Plan together |
| `/previews/shijo-east-c13/` | intro page, then the walk inside the homepage shell (13.8 MB session) | 1.35 km six-sight Kyoto walk, route panel, day/night |
| `/perspective.html` | 0.61 MB | "Borrow someone's eyes": three observations, **Walk & look** vs **Map & story**, note, save, share |
| `/previews/kyoto-source-review/` | 1.06 MB, then 3.85 MiB 3D asset on request (8.4 MB session) | Kyoto surface reconstructed from four Panoramax photos |
| `/previews/realism-01/` | 14.67 MB | Knock Community Hall, Canada: captured building, guided look-around |
| `/travel.html` | 0.87 MB | On-site companion: location, ordered places, Google Maps links |
| `/walk.html`, `/comparison.html` | ~21.4 MB each | Earlier walk chapter; live render vs Blender image comparison |

## What works well

- **Polished, calm interface.** Typography, spacing and wording read as a real
  product. EN/中文 switches instantly and keeps the page state (`走近京都的建筑` on the surface demo).
- **Honest labels.** "Studio sample · not a traveler account", "Illustrated view ·
  not a photograph", "Heights may be estimated; coverage and detail vary by place."
  Few competitors are this clear about what is real.
- **Complete small loops.** The homepage walk supports click-to-walk, Look closer and
  Keep this place (a name and "What would you come back for?"), privately in the
  browser. The perspective page offers a full notice → note → save → share loop.
- **Reach.** Searching "Osaka Castle" returned six candidates. Choosing one opened an
  OpenFreeMap 3D area preview with mapped buildings and labels.
- **Phone layout** of the Kyoto surface demo is clear: large Turn left / Turn right /
  Closer / Farther / Reset buttons, with source and licence beneath.
- The Kyoto surface demo and the perspective page produced **zero console errors**.

![Homepage](../../evidence/r27/hands-on/01-home.png)

## Problems a first-time visitor would notice

| # | Observation | Evidence | Why it matters |
| --- | --- | --- | --- |
| H1 | **The Kyoto 3D surface looks broken to a newcomer.** Fragments of facades float on a blank background, and most of the frame is empty. The page explains "relative scale" and "surface study", but the picture reads as failure, not as a place. | [03](../../evidence/r27/hands-on/03-kyoto-surface-desktop.png), [04](../../evidence/r27/hands-on/04-kyoto-surface-phone.png) | This is the latest release. Shown in a test as "the 3D version", it would lose to almost any photo/story page for reasons unrelated to the idea. |
| H2 | **The walkable Kyoto still looks generic.** Grey boxes with repeated windows and a small avatar. It is coherent and walkable, but it matches the colleagues' October feedback ("rigid, unconvincing"). | [02](../../evidence/r27/hands-on/02-six-sight-walk.png) | The 3D arm of any test would be a walkable but unrecognisable street, or a recognisable but broken surface. |
| H3 | **Homepage weight: 21.4 MB on first load**, the same for `walk.html` and `comparison.html`. Look closer took ~15 s here (software rendering). | survey log | Far above the 4 MiB target the team holds the surface demo to. It is the main entry point. |
| H4 | ~~Dead backend calls; visitors see an error the first time they search.~~ **Corrected 2 Dec after investigation.** (a) The `/api/health` 404 is the designed fallback: with no service configured, the room client probes the page origin, and Plan together then says "Shared planning is unavailable". Visitors see it only in developer tools. (b) "Nearby places could not load" came from Wikipedia answering this container's Chromium with **429 Too Many Requests** and no CORS header, for any user agent, while `curl` from the same IP mostly got 200. That is throttling of the cloud egress, not a demonstrated product bug. | play log, `cors.js` / `cors-ua.js` reruns | Not a blocker for R27: `perspective.html` calls neither service. Remaining real risk: Wikipedia and Google Maps are unreachable from mainland China, so mainland ZH users would always hit this message (noted for R28). |
| H5 | **Map & story is not a photo/story variant.** It shows the same 3D render as a fixed "illustrated view" with sliders and a schematic map. | [05](../../evidence/r27/hands-on/05-perspective-map-story.png) | The approved A/B needs a credible flat alternative: real photographs and a map. Today both arms use the same synthetic imagery. |
| H6 | **Five different worlds.** Homepage street, six-sight walk, perspective loop, captured Kyoto surface and a building in **Canada**, each with its own visual level and controls. | all | Lesson L06 ("old links and fragmented paths disrupted immersion") is still visible from the public site. |
| H7 | The best-looking capture is the **Canada Hall**, which is unrelated to the Kyoto story. | [06](../../evidence/r27/hands-on/06-canada-hall.png) | It demonstrates the approved texture and lighting quality, but a visitor cannot connect it to a journey. |

## Implications for R27

1. **The test vehicle already exists:** `perspective.html` has both arms, the note,
   save and share, EN/ZH and honest labels. R27 should **extend** it rather than build
   new pages from the surface demo.
2. **The 3D arm needs a decision (D7 in the sprint draft).** Options: the coherent but
   generic walk (H2), a better-framed captured surface (H1), or both shown in turn.
3. **The story arm needs the real Panoramax photographs** (CC BY-SA 4.0, already
   licensed and recorded) in place of the synthetic illustration (H5).
4. ~~Fix H4 before any participant sees the site.~~ H4 was corrected (see the table).
   The pre-sprint [code review](code-review-2026-12-02.md) found two real defects in
   the test page itself instead. Both are fixed.
5. H3 (21.4 MB homepage) does not block a moderated test on good connections. It
   matters for any public or community link (the DC community stage).

![Kyoto surface, desktop](../../evidence/r27/hands-on/03-kyoto-surface-desktop.png)
![Perspective, Map & story](../../evidence/r27/hands-on/05-perspective-map-story.png)

## Retained files

| File | SHA-256 |
| --- | --- |
| `01-home.png` | `b0511369902b66139894af4c524062cf2b72a4a7e7fd50d9f911c418b2580d39` |
| `02-six-sight-walk.png` | `b329e006a142e687b88d4c35fdb6dea196dbe431db162874f93e8e071bc47153` |
| `03-kyoto-surface-desktop.png` | `ce39e5d89909f4bd1e279417fa35f3d9005f7c05408d35f6ce12e7852ef7d31e` |
| `04-kyoto-surface-phone.png` | `8dda9ec35ca64d0a9ab6b4e7fb4e8c4c617029706d7d1989abf2f688722ed668` |
| `05-perspective-map-story.png` | `4c75d81752e9718e2df8eb06efacd20f339101e1863b2ee1e02ab8397932d292` |
| `06-canada-hall.png` | `9ff6486389244813a361c405144fde87cef0fc8dc5e7c77c449282eebd829d55` |
| `07-search-osaka.png` | `41589c5eeb80e65aa0dc7c794e555b3c4ca62569a8fadd2bec5dadb7cf5c1a5a` |

The scripts (`survey.js`, `play.js`, `play2.js`) write screenshots to an `out/`
folder next to themselves. Copy them into `artifacts/hands-on/` before running,
so output stays in the ignored workspace. `play-log.txt` is the step log of the
interaction run. Screenshots of third-party capture content keep their original
licences: Panoramax CC BY-SA 4.0 (Irvin Chen), Knock Community Hall CC BY 4.0
(scbenoit), OpenStreetMap/OpenFreeMap.
