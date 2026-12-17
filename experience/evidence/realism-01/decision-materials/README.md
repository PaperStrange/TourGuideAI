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
- Street View and Apple Look Around images were deleted, because Google forbids Street View
  screenshots for any purpose and Apple's terms forbid copying.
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
3. **The approved look (D21) is a hall in Canada.** No Kyoto capture of that quality exists.
   The Kyoto surface is fragmentary, and the user has given no verdict on any Kyoto imagery.
4. **The 93.5-hour gap without commits includes a weekend with nothing scheduled.** What
   failed was six scheduled sessions on 10–11 December.
5. **The pilot does have a Maps handoff and a share preview.** Both are easy to miss: a footer
   link to `travel.html` and a greyed "Preview & share".
6. **Counts:** 43 hash rows, not 46; 9,378 committed JSON lines, not 9,052.
7. **Two findings the review missed:** the credited photo link opens raw JSON, not a picture;
   and on a phone the 3D scrolled away when reading in October too.

## Findings that bear on any decision

- **Real imagery of the corner exists and is free to show:**
  - Panoramax 360s (CC BY-SA, February 2026);
  - dense Mapillary crowd photos, day and night (CC BY-SA, free token);
  - 100+ Wikimedia Commons photos within 150 m;
  - Google Street View through the free Maps Embed iframe.

  All Panoramax frames are taken from a car roof, not a pavement. No night image of the corner
  is held, and open 360 coverage exists only at the corner, not along the rest of the
  1.35 km route.
- **Some options cost money or carry restrictions:**
  - Google Photorealistic 3D Tiles need a billing account (1,000 free requests a month).
  - Apple MapKit JS Look Around needs a $99-a-year membership.
  - Google Earth imagery may not be reused commercially.
- **Market:**
  - AI narration is cheap and is the top complaint against AI guides.
  - People value a specific story tied to the actual facade, names on things, a visible map,
    dated practical facts and a next step.
  - Not every AI assistant opens on a photograph: Agoda and Mindtrip open on a question, and
    Google navigation uses grey 3D.
- **Blocked even through legitimate channels:**
  - YouTube watch pages (robot check);
  - Klook web pages, Xiaohongshu, Dianping and Mafengwo (bot checks or login walls);
  - Google Immersive View (mobile app only);
  - the Internet Archive.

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
