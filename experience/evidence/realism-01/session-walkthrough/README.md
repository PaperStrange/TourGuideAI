# Must-fix re-check and full session walkthrough (14 December 2026)

This is the trimmed round 2 (W2, D23): the three must-fix findings from the simulated
walkthroughs ([round 1](../agent-walkthrough/README.md)) were fixed and re-checked. Then the
revised moderator script (D24) was walked end to end on a local build for three simulated
participant setups. It is a scripted walkthrough, not participant data, and **nothing was
published** at that point: the live site was still `bbd87fb` (2 December). Later the same
day the user approved a pilot, and this build was published as `e185fa5`; the same
walkthrough then passed 78/78 on the live site ([release record](../perspective-release/README.md)).

## Fixes

| # | Round-1 finding | Change | Check |
| --- | --- | --- | --- |
| MF1 | "About this place" said "The photograph shows…" next to a 3D model or illustration (W-A D1, W-B D1) | The text now says the guide wrote the note from the licensed street photograph credited below, and that the view on the page is not that photograph (EN and ZH) | Content test fails on the old text and passes on the new; walkthrough check `mf1-…` in all six versions |
| MF2 | The second version's reflection opened pre-filled with the first version's answers (W-B D2, G9) | Each version stores its own reflection; the form says which version it is about; old single-reflection records move to their version; the feedback file (version 2) keeps both separately | 2 new unit tests; 2 new browser checks; walkthrough checks `mf2-…` |
| MF3 | "Read the guide's note" stayed grey with no reason (W-A D2, D3) | A hint under the button says why it is locked (loading, on the way, or not at the viewpoint) and is linked to the button; arrival shows "You're at the viewpoint. The guide's note is ready." in the page's status notice | 2 new browser checks; walkthrough checks `mf3-…` |

The browser checks were not run against the old build; the round-1 reports and their
screenshots are the before evidence.

## Results

| Check | Result |
| --- | --- |
| Unit tests | 245/245 (2 new) |
| Perspective browser suite on the built page | 104/104 (4 new); `browser-perspective-result.json` |
| Session walkthrough, three setups | 78/78; `walkthrough.json` |
| Repository gates | 17/17 |
| Realism verifier | Passed |

The walkthrough setups (tool: [session-walkthrough](../../../tools/session-walkthrough/README.md)):

| Setup | Language · device | First → second version | Offer |
| --- | --- | --- | --- |
| `p-sim1` | EN · desktop 1440×900 | Walk & look → Map & story (`continue=0`) | Continue |
| `p-sim2` | EN · laptop 1280×800 | Map & story → Walk & look (`continue=0`) | Finish here |
| `p-sim3` | ZH · phone (Pixel 7, touch) | Walk & look → Map & story (`continue=0`) | Continue |

Each setup covered:
- the landing page;
- the first moment, locked hint and arrival;
- the note and "About this place";
- the offer;
- the three moments after Continue;
- the reflection;
- the second version;
- the feedback file;
- "Begin again".

The glossary button names that were checked matched the page in both languages:
- Begin this little journey;
- the 3D controls;
- Keep this view and Save this moment;
- Keep exploring and Finish this little walk;
- the offer;
- Finish for now;
- Begin again.

The mode names and Download my feedback were used by their element, not checked by text.

## Observations (not failures)

1. In all three setups, the guide's note was already open in the second version, because
   both versions share the browser's record. The revised script (step 5) tells the
   moderator to record this, not explain it.
2. On the phone the note button and its hint sit below the 3D view. The status notice at the
   bottom of the screen is what tells a phone user that the note is ready.
3. One console error in `p-sim1`: a 404 from the local test server, most likely the missing
   favicon that W-A reported (W-A D17).
4. Walks to a viewpoint took 9–14 s here with software rendering. These are not session
   timings; G7 (about 35 minutes) is still unverified.

## Still open

- **K4 and K5 are not built.** The story version shows an illustration labelled "not a
  photograph", and the 3D cameras are not matched to the photographs. G2 and G3 are not met,
  so the 3D-versus-photograph comparison cannot run yet.
- **Release-gate checks.** These need the published site or real devices:
  - G1 and G5: hosted links and "Begin again";
  - G6: export on a real phone;
  - G7: session length;
  - G8: a person checking the English prompts against the Chinese page.
- **Round-1 should-fix findings are not fixed.** Participants are likely to meet these:
  - the scroll wheel zooms the 3D view instead of scrolling the page;
  - "01 / 01" hides the two other moments until the offer;
  - the map has no Karasuma label or north arrow, and "Daiya" is not explained;
  - several Chinese strings read as translated;
  - phone touch targets are small;
  - touch control of the 3D view is unconfirmed on a real phone.

## Files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `walkthrough.json` | 23,950 | `f26fc658aeff3bfccf14362aab435855235ba79874ed7c38fa021ea74cb66cb4` |
| `browser-perspective-result.json` | 200,016 | `261a87605dd80872f86494365eeadd8147953ef01f56a91f59adbe840b5da80a` |
| `p-sim1-feedback-fixture.json` | 867 | `8c13e9b7e223409001faa6fcc885f5415017ddb8c86ae06101891ff2d19483d9` |
| `p-sim1-first-locked-note.png` | 70,846 | `1fe870b18aa47c110fa117b4b018937cc85567080796ddd7ea99d76bf0673607` |
| `p-sim1-first-note-and-sources.png` | 809,932 | `d8b5bf3dfb3da760aa3fe7bc618173de18bee6b6a56e88bacc8213ff37314f11` |
| `p-sim1-second-reflection.png` | 85,039 | `eb57e7a9c978eac15df2398f689352f429e8795a0aa6eca34b1a999a3a4d970b` |
| `p-sim3-first-reflection.png` | 199,052 | `6e22b1a4ddd431d67d846e67369254243958c1198570ecbcc85e85eaf444f01f` |

The feedback fixture is automated test data, marked as such in its text, not a human answer.
The other 13 screenshots and the downloaded fixtures stay in the ignored folder
`artifacts/realism-01/session-walkthrough/`.
