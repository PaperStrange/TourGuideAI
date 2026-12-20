# Decision materials (17 December 2026)

The user cancelled the R27 release and demo and asked for every decision material before
anything is planned or built. The user also asked for two follow-ups to the
[pilot review](../pilot-review/README.md): restart the verification passes that did not run,
and reach blocked sources by other means. No plan is proposed here.

## How it was gathered

Nine independent agents ran on 17 December. The rules for blocked sites:
- no proxies, reader services, alternative front-ends or other ways round a site's block;
- a site that showed a bot check was recorded as blocked and left alone.

Allowed channels:
- official pages and documentation;
- App Store listings and the publishers' own screenshots;
- publicly viewable pages in an ordinary browser;
- the user's own Google Drive (read only).

| File | What it holds |
| --- | --- |
| `verify-audit-critic.json` | Adversarial check of the pilot review: 16 confirmed, 10 overstated, 1 refuted, 2 unverified |
| `verify-research.json` | Fact-check of the competitor research: 25 confirmed, 5 overstated, 1 refuted, 1 unverified |
| `gap-content-platforms.json` | Klook (App Store screenshots, newsroom, Kyoto listings via search), KKday, Xiaohongshu, Mafengwo, Dianping, walking-video formats |
| `gap-ai-guides.json` | What AI guides look like in use (store screenshots, official pages); Klook Bee, Agoda, Trip.com, Ask Maps, audio guides |
| `gap-map-apps.json` | The Shijō–Karasuma crossing as Google Maps and Earth, Apple Maps, Mapillary and Panoramax show it, with each provider's screenshot terms |
| `inventory-our-assets.json` | Every asset the project has that could show the corner, with the user's recorded verdict on each |
| `options-tech-stack.json` | Free ways to show real eye-level imagery, map context, a guide voice and a route handoff, with cost, terms and fit for a public GitHub Pages site |

**Kept private, not in this repository:**
- Third-party screenshots stay in ignored `artifacts/realism-01/decision-materials/`.
- Street View and Apple Look Around images captured for these materials were deleted, because
  Google forbids Street View screenshots for any purpose and Apple's terms forbid copying. The
  two Street View screenshots from the 28 October competitor snapshots, and the board that
  embedded them, were removed on 20 December at the user's go-ahead; git history still
  holds them.
- The summary of the user's Drive research and the completeness check stay private: both
  refer to private files.

## Corrections to the 15 December review

The verification confirmed the direction of the review and corrected these points:
1. **The "before" page was the 19 October build, not 2 December.** It already had the locked
   note, the 1–5 form and the block model.
2. **Several things the review blamed on the sprint were the delivery lead's recommendations
   that the user approved:** Mitsui first (D11), one moment plus an offer (D14), all-AI notes
   (D15–D17), trying a lossy trade-off (D3). The one sprint change to the opening view was
   K1's reorder.
3. **The approved look (D21) is Knock Community Hall in Canada.** No Kyoto capture of that
   quality exists. The Kyoto surface is fragmentary, and no verdict by the user on any Kyoto
   imagery is recorded. On 10 December the user chose to keep the Kyoto surface lossless: a
   choice about fidelity, not a verdict on how it looks.
4. **The 93.5-hour gap without commits includes a weekend with nothing scheduled.** What
   failed was six scheduled sessions on 10–11 December.
5. **The pilot does have a Maps handoff and a share preview.** Both are easy to miss: a footer
   link to `travel.html` and a greyed "Preview & share".
6. **Counts:** 43 hash rows, not 46; 9,378 committed JSON lines, not 9,052.
7. **Two findings the review missed:** the credited photo link opens raw JSON, not a picture;
   and on a phone the 3D scrolled away when reading in October too.

## Findings that bear on any decision

Reworded on 19 December to what the proofs support. The first wording of each finding, its
rating (22 kept, 38 reworded, none dropped) and its proofs are in the
[appendix](#appendix-of-proofs-19-december).

- **Open eye-level imagery of the corner exists:**
  - Panoramax: one contributor's car, 17–21 February 2026, CC BY-SA 4.0. The 360s are taken
    from the roof and the flat frames through the windscreen; none from a pavement. Counts
    differ with the search box.
  - Mapillary: dense crowd photos at the corner, day and night (night frames from
    20 September 2020 and 13 July 2025), CC BY-SA under Mapillary's terms. Reuse goes through a
    registered developer app with a token, the Mapillary logo and a link back, and the terms
    forbid use "in connection with real-time navigation or route guidance".
  - Wikimedia Commons: 111 files geotagged within 150 m, including 2021 night photos of the
    Daiya and Mitsui buildings and a June 2026 Shijō-dōri walk series. The licence is per file.
  - Google Street View can be embedded through the Maps Embed API at no charge, with a
    billing-enabled Cloud project and key. It may never be screenshotted.
- **Along the rest of the 1,353 m route:**
  - Panoramax 360s exist only on edge 1, about 95 m.
  - Mapillary has pedestrian 360s on parts of the route: 2018 on the Shijō north pavement,
    2025–26 at Takase, Pontochō and Shijō Bridge.
  - 53 of 54 edges have some open eye-level photo, mostly Commons stills.
  - No night 360 exists anywhere on the route.
- **Options with cost or restrictions:**
  - Google Photorealistic 3D Tiles need a Cloud project with billing: 1,000 free tile requests
    a month, then $6 per 1,000.
  - Apple MapKit JS needs a $99-a-year Apple Developer Program membership.
  - Google Earth imagery may not be used commercially, embedded, or used to reconstruct 3D
    models.
- **Market:**
  - AI narration is abundant: at least eight AI narrator apps launched or updated in 2025–26.
  - Where an AI-assisted guide has enough reviews, thin or robotic narration is the most common
    complaint. SmartGuide (4.7 from 1,009) is the example: 12 of its 21 low-rated reviews since
    2024. The newer AI guides have too few ratings to judge.
  - What people save and book from:
    - a named host with one credential and 6–8 titled stops (Airbnb Gion walks);
    - an ordered route with transport minutes and prices (RED notes);
    - dated practical tips;
    - a next step.

    Assistants attach a map, ratings, hours and a booking or directions step.
  - Not every AI assistant opens on a photograph. Agoda's assistant opens on "What are you
    looking for today?" and the Mindtrip app on an "Ask anything..." bar. Google's Immersive
    Navigation shows a rendered 3D view, not a photograph.
- **Blocked through legitimate channels, 17–19 December:**
  - Klook activity and blog pages (HTTP 403, device check);
  - KKday, Mafengwo, TripAdvisor, Atlas Obscura and LIVE JAPAN (bot checks);
  - Dianping shop pages;
  - YouTube watch pages (robot check);
  - Google Immersive View (phone app only);
  - the Internet Archive;
  - Xiaohongshu search and full comments, which need a login (note pages open logged out).

  These need the user's own phone or browser.

## Open questions for the user

1. Scope: this corner, a short walk, or the full route?
2. Main view: a real photo or 360, or explorable 3D? Day and night?
3. Does any Kyoto imagery we hold meet the bar?
4. What did the 14 November approval cover?
5. Does "free only" allow a zero-cost billing account or a paid membership? Is the site
   commercial?
6. Who is the guide's voice?
7. Who is the audience?
8. What should happen to the live pilot?
9. Can the reserved photos be used?
10. Can the user open the blocked sources?

## Appendix of proofs (19 December)

The user will give no opinion until these materials and an appendix of every cited competitor
and resource are confirmed with proofs (18 December). Before that check, four more gaps were
gathered: goal and milestone lineage, practical facts, route imagery and corner provenance.
Three more were closed after a second completeness check: imagery along all 54 route edges,
openly licensed photos on Flickr and Openverse, and the remaining practical facts.

**Method:**
- Every claim the materials make about a competitor, product or source was re-opened at its
  source on 19 December. Each carries the exact quote (or API value, or file and line), the
  link, the date the source shows and the date it was opened.
- Statuses:
  - proven: the source says it, numbers and dates included;
  - partly: some of it fails, and the entry says which part;
  - wrong: the source says otherwise;
  - unprovable: no allowed channel shows it.
- Allowed channels were the same as on 17 December.
- Claims confirmed on 17 December with a quote and a link were carried over.
- The first pass checked up to eight claims per entry. A second pass checked the other 241.
- A counter-check tried to overturn each of the 15 first-pass verdicts of wrong: 8 held and
  7 became partly. The 5 verdicts of wrong from the second pass were not counter-checked.
- Wrong and unprovable claims are kept out of conclusions.

| Group | Entries | Claims | Proven | Partly | Wrong | Unprovable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AI guides and trip assistants | 22 | 176 | 112 | 47 | 3 | 14 |
| Map apps and street imagery | 19 | 154 | 100 | 33 | 4 | 17 |
| Content and booking platforms | 19 | 142 | 74 | 43 | 2 | 23 |
| Desk research of 2 December | 25 | 84 | 53 | 24 | 1 | 6 |
| Technical options, costs and terms | 35 | 168 | 129 | 25 | 0 | 14 |
| Open imagery and the corner | 14 | 96 | 80 | 13 | 1 | 2 |
| Official sources for route facts | 15 | 66 | 48 | 17 | 1 | 0 |
| Project records and who said what | 16 | 122 | 72 | 48 | 1 | 1 |
| **Total** | **165** | **1,008** | **668** | **250** | **13** | **77** |

**Coverage.** The materials cite 488 links in all. 479 are accounted for by an appendix entry.
The other 9 were proof links of the 17 December check.

**Who said what.** The user's verbatim words exist only from 2 December, in this session's
transcript. Earlier lines that the records file as the user's are the agent's reports of the
user's decisions:
- the 15 October "approved journey";
- the 27 October feedback, which the same day's decision record gives to the user's
  colleagues;
- the 6 November free-sources instruction;
- the 14 November "looks perfect" approval.

The 14 December quote had gained a comma the user did not type; it is corrected in
`lessons.md`, the checkpoint and the pilot review.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `appendix-proofs.json` | 1,076,711 | `f6141328b1becbc047992e22988369d0fb224b3e7654d8ab5d9be513d477381c` |
| `round2/facts-route-sights.json` | 35,317 | `2548ceed804176232476b4c80d28bd4c991e39174111f1fe95d2a47a7cec8b68` |
| `round2/imagery-route-sights.json` | 36,104 | `00241cf4888da3b67ae8cd3dea6a14d5a0f0c19ab6f68ce5fd4307184a964ce6` |
| `round2/lineage-goal-milestone.json` | 47,395 | `b71b65d7bd1548c377ef26d71c9f1f0a433f17fa54071fe4e5faf69a3c2ffcd9` |
| `round2/provenance-corner-images.json` | 60,379 | `3d96287919d3f38d0cefaafda3e73e7b85aa1ac7b8ac9615e9efbaeca3adf355` |
| `round3/cc-photos.json` | 95,438 | `070de671252f592fad510902323e357ebde9b3bd268eec4c8ff84dc0142a2cc1` |
| `round3/fact-gaps.json` | 45,133 | `0c653785c063ff97e9b99e3527dfb83d68c1303ba920c0b20083b6bb4c13bff6` |
| `round3/route-edges.json` | 69,746 | `e1f63360a590106473d29704d442a13e32b63c3f31c0f68457fb157d94a6ebfa` |

**Kept private, in ignored `artifacts/realism-01/decision-materials/`:**
- the user's verbatim words;
- the second completeness check, which refers to private files;
- the link index;
- the proof screenshots.

The user reviews the pack on a private page with the overview picture, the goal and milestone
record marked line by line, and this appendix.

## Files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `gap-ai-guides.json` | 44,548 | `83b324adc55fe6db55b435b37b94be3672cab7937366849125ef50a1ad005527` |
| `gap-content-platforms.json` | 43,541 | `2afe7a8a5ee036030354bd9844b294b29a9a2618d9d3bee1d6b44cb00c651952` |
| `gap-map-apps.json` | 43,300 | `3b7c7631647657ae3bb20b586963f5ff4cb5f2cc3e2336c07a9187f0ba2544aa` |
| `inventory-our-assets.json` | 38,253 | `c269a4093e7faeda05e119ba8c7dde57e9bb97917205424fb2493b4770b0c030` |
| `options-tech-stack.json` | 49,540 | `dcae4c3f0075ab8796f167ec3ccc25a51f4f54b123effc715ca8f2b18d63a190` |
| `verify-audit-critic.json` | 25,235 | `43eb287848910d385b614920542443ba432086e164147622a9b29bdb770e8f50` |
| `verify-research.json` | 30,789 | `105a09e4ab7de97c09ca19f09084c24a944ae7f7b30524f5241fe7d6767ec6df` |
