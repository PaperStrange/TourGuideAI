# Test-page pilot release (14 December 2026)

The user approved publishing the fixed test page for a pilot with Discord community
members on 15 December (D25). This release is that publication.

| Item | Value |
| --- | --- |
| Source commit | `267d423` on `chore-sow-delivery-plan` (clean tree, Vite build with manifest) |
| Published commit | `e185fa5` on `gh-pages`, parent `bbd87fb` |
| Tool | [perspective-release](../../../tools/perspective-release/README.md): `prepare-publication.mjs`, `verify-hosted.mjs` |
| Scope | `perspective.html` replaced; 16 files added under `assets/` (9 new hashed files the page needs and 7 source maps); 7 files the page needs were already live with identical bytes and were left alone |
| Everything else | All other 812 published paths are byte-identical to `bbd87fb`. The home page, `walk.html`, `travel.html`, `credits.html` and the preview folders are unchanged. |

The first dry run stopped, as designed, because a source map for an already-published
script would have changed (`assets/kyoto-B8LsYbyV.js.map`). The script itself was
identical; the map's source paths depend on the build folder. The tool now keeps the
published maps of unchanged scripts. That attempt left no commit and pushed nothing.

## Verification after GitHub Pages deployed

| Check | Result |
| --- | --- |
| Pages workflow for `e185fa5` | Completed, success |
| Every published file fetched over HTTPS against the receipt (bytes and SHA-256) | 24/24 |
| Participant links, EN/ZH × walk/story × with and without `continue=0`, serve the new page | 8/8 |
| [Session walkthrough](../../../tools/session-walkthrough/README.md) on `https://paperstrange.github.io/TourGuideAI` | 78/78 |

The walkthrough on the live site repeated the local one (see the
[session walkthrough](../session-walkthrough/README.md) record) for all three setups:
- the AI-guide label;
- the locked-note hint and arrival notice (MF3);
- no photograph claim (MF1);
- the offer;
- separate reflections and the feedback file (MF2, G9);
- "Begin again".

One setup logged a 404 console error from the site (most likely the missing favicon,
W-A D17). There were no failed requests from the page's own files.

## What this release is not

- **Not the 3D-versus-photograph comparison.** K4 (the photo version) and K5 (3D cameras
  matched to the photographs) are not built. The story version shows an illustration
  labelled "not a photograph". G2 and G3 are not met.
- **Not the other code-review fixes.** The home page, room client, nearby-places and
  surface-viewer fixes from the [pre-sprint code review](../pre-sprint-code-review/README.md)
  stay in source only. Only the test page was published.
- **Not a real-device check.** Touch, export and session length on real phones (G6, G7)
  are still unverified.

## Update, 14 December: scrolling and the counter

At the user's request, two round-1 should-fix findings were fixed before the pilot, and the
user approved publishing them.
- **Scrolling over the 3D view (W-A D4, W-B D5).** A plain scroll over the 3D view now moves
  the page. Ctrl+scroll or a trackpad pinch zooms, and a short notice says so. The help text
  and the canvas label say the same.
  - The change is on the test page only: `zoomGesture: 'ctrl'`, an opt-in option of the
    shared runtime. Other pages keep their behaviour.
- **Counter (W-A D5, W-B D3, W-C D8).** It shows "01" until the offer is accepted, then
  "02 / 03". The other moments stay hidden before the offer (D14).

| Item | Value |
| --- | --- |
| Source commit | `c7c34d6` |
| Published commit | `68cc9e7` on `gh-pages`, parent `e185fa5` |
| Scope | `perspective.html` replaced; 6 files added (new `perspective`, `live-view` and `create-game` scripts with their source maps); 13 files the page needs already live and unchanged |
| Local checks | Unit tests 245/245; browser suite 106/106 (2 new scroll checks); session walkthrough 79/79; gates 17/17; verifier passed |
| Pages workflow for `68cc9e7` | Completed, success |
| Published files fetched over HTTPS against the receipt | 20/20 |
| Participant links | 8/8 |
| Session walkthrough on the live site | 79/79, including plain scrolling over the 3D view moving the page |

## Files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `publication-receipt.json` | 5,178 | `7357623c0615781d4451d334004fb5ac26429389bc4dcfe56ee24b212c0c8295` |
| `hosted-check.json` | 3,773 | `2240c13f73bc59b99c6e759ac4c73568872a45cef10c218f46d6c62086330911` |
| `hosted-walkthrough.json` | 23,956 | `a63fb25ca1968d4ff38ccade7b1a8f854b79d153f0f959fa9d6d5f2c8a9df110` |
| `publication-receipt-2.json` | 4,409 | `f2e5b5a4b8cd5afd9817c05a07e380489ef6b08d74e8bfc6ca0b975cff357868` |
| `hosted-check-2.json` | 3,336 | `9f32bdb22b54c176e830cc1d0bb3321980c5c7b874a0bdcf8b47bdf2f546d0e1` |
| `hosted-walkthrough-2.json` | 24,435 | `d6a8051d78b28687fa5cad4eedaa5f0b6b363050dd04f4079a5eb741bc2b3bd6` |
