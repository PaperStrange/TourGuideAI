# Pre-sprint code review · 2 December 2026

Requested by the user before R27 starts. Scope: the code R27 builds on, not the
whole repository. At the user's direction, **every finding was fixed and verified
before the sprint**, to close the review loop.

| Area | Why it is in scope |
| --- | --- |
| `experience/src/perspective/` | The A/B test vehicle (`perspective.html`) |
| `experience/tools/connector-surface-release/surface-app.js` | The captured-surface viewer that becomes the "look closer" moment (D7) |
| `experience/src/home/service-config.js`, `room-client.js`, `main.js` | Behind the `/api/health` request seen in the hands-on review |
| `experience/src/discovery/provider.js` | Behind the "Nearby places could not load" message |

Method: an automated correctness review at medium effort over these paths, then
manual verification of every finding. Out of scope: the 2025 MVP on `master` and
its 263 Dependabot alerts. Its dependencies are not part of the Pages build; they
need a separate dependency audit.

## Findings, fixes and proof

"Old" means a check run against a build from the unmodified source; "new" means
the same check against the fixed source.

| # | Location | Finding | Fix | Check | Old → new |
| --- | --- | --- | --- | --- | --- |
| 1 | `src/perspective/main.js` | Choosing a mode on the landing page overwrote a **returning** participant's stored trial assignment and reset `crossover` | The landing choice sets the assignment only when no stored record exists; otherwise a different choice counts as crossover, as `?mode=` links already did | `returning-landing-choice-keeps-assignment-and-records-crossover` (browser) | FAIL → PASS |
| 2 | `src/perspective/main.js` | After the first save, a later save after reframing stored the **old** framing | `selectedFrame` is cleared after saving | `saving-again-records-the-current-framing` (browser) | FAIL → PASS |
| 3 | `src/perspective/main.js` | `pagehide` destroyed the 3D view and nothing rebuilt it after a back/forward-cache restore | `pagehide` keeps the current pose; `pageshow` with `persisted` rebuilds the live view (or the recipient view) at that pose | `cache-restore-rebuilds-live-view-at-previous-pose` (browser; standard events in order, because Playwright launches Chromium with `--disable-back-forward-cache`) | Timeout at test line 363 → PASS |
| 4 | `surface-app.js` | Changing the view while the surface loaded could leave it without camera pose or controls; a failed photo decode discarded a good surface | Camera pose is applied by a separate `applyPose()` from the already-shown view; loading no longer re-decodes the photo; `move()` checks for controls | `view-change-during-load-keeps-surface-and-controls` (race check) | Surface never ready (timeout) → PASS |
| 5 | `surface-app.js` | A superseded, failing photo request showed an error banner and Retry over a newer, good photo | A failure from a superseded request returns quietly | `superseded-failed-photo-does-not-flag-the-newer-photo` (race check) | Banner and Retry visible → PASS |
| 6 | `surface-app.js` | If `surface-data.json` failed, the viewer stayed blank | Startup failure shows a bilingual message in `#loading`, then stops | `missing-surface-data-shows-a-visible-message` (race check) | Blank → PASS |
| 7 | `src/home/service-config.js`, `main.js` | A malformed `VITE_TRAVEL_API_URL`, or opening from `file:`, threw at module load; a configured cross-origin URL skipped the HTTPS rule typed URLs follow | `defaultServiceURL` returns `null` when unusable; same-origin keeps the page's scheme (LAN HTTP development unchanged); cross-origin must be HTTPS or loopback HTTP; the page treats `null` as "shared planning unavailable" without a request | `unusable build-time defaults return null…` (unit) | Throws → PASS |
| 8 | `src/home/room-client.js` | After a service restart that reset revisions, clients ignored every later snapshot | The first snapshot after each (re)connection is accepted; within one connection, older revisions are still ignored | Two new unit tests, poll and SSE (`tests/room-client.test.mjs`) | New tests; pass |
| 9 | `src/home/room-client.js` | `reconnectDelayMs: 0` made SSE reconnect in a tight loop | SSE retry delay has a floor, `MIN_RECONNECT_DELAY_MS` = 250 ms | `a zero reconnect delay cannot make the event stream retry in a tight loop` (unit) | New test; pass |
| 10 | `src/discovery/provider.js` | Exclusion words (`war`, `former`, `battle`) dropped real sights such as "War memorial in Kyoto" | Classify by what the place is now ("…, now a museum"); "former / demolished / proposed" excludes only when it heads the description; events are excluded unless the place is a memorial, monument, museum or cenotaph | `article kinds follow what a place is now…` (unit), plus the existing test on recorded Wikipedia results, unchanged | New test; pass |

## Regression results

| Suite | Result |
| --- | --- |
| Unit tests (`node --test tests/*.test.mjs`) | **238 / 238 pass** (233 before this work, plus 5 new: 1 service-config, 3 room-client, 1 discovery) |
| Perspective browser suite, fixed build | **88 / 88 pass** |
| Perspective browser suite, original build | 85 pass, 3 fail: findings 1, 2 and 3 |
| Surface race checks ([fixed](race-checks-fixed.json) / [original](race-checks-original.json)) | 3 / 3 pass vs 0 / 3 |
| Independent surface release QA (`connector-surface-release-qa/browser.mjs`) on a package built from the fixed viewer | **169 / 169 checks pass**, 208 files verified |
| Pixel analysis of that run | All 32 original-appearance buffers and all 7 recovery buffers **exact**. All 33 drawing buffers are byte-identical to the published release's retained run (`connector-surface-release-qa/runs/local-02`) |

One analysis flag, `allResetPixelsExact`, is false in this container: four
375 px **compositor screenshots** differ from their repeat capture by 1/255 in 3–7
channels. A package built from the **unmodified** viewer shows exactly the same four
differences (same viewports, languages, positions and channel counts). It is a
property of this container's Chromium 158 compositor (the release used Chromium 151),
not of these fixes. Drawing buffers are exact in both runs.

The local first-view transfer grows by **417 bytes** (5,100,425 → 5,100,842) for
the added viewer code. The 4 MiB gate was already open and remains so (R27-D).

### Correction to an earlier note

An earlier version of this record called the perspective suite's download-step
failure (`download.saveAs: canceled`) "probably environmental". The cause was
found: the browser temporary directory path was too long (Chromium reports
"Socket path too long"). With a short ignored `TMPDIR`, the full suite passes,
including that step. Use short temporary paths, as the handover advises.

## Release status

These fixes are in source on `chore-sow-delivery-plan`. They are **not yet published**
to Pages: the perspective fixes ship with the R27-B/C package, and the viewer fixes
with the next surface release. All outputs stayed in ignored `artifacts/` paths.

**Update 14 December:** the perspective fixes (findings 1–3) went live with the pilot
release `e185fa5` ([release record](../perspective-release/README.md)). The viewer,
home-page, room-client and nearby-places fixes are still in source only; the live home page
is the 19 October build and the live surface viewer is the 2 December build.

## Process note for R27 sessions

The page keeps one record per browser. On a shared device, the moderator must use
**Begin again** (重新开始) between participants, or each participant must use a fresh
private window. Otherwise participant 2 inherits participant 1's notes and trial record.

## Retained files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `race-checks-fixed.json` | 956 | `96266391bed60eaa9e78575946f2a5e63dca111a9bfe881874ecd1b0621daba3` |
| `race-checks-original.json` | 836 | `6b57f7057434c947fd6455396d0faa33ea2d9176709ead7349195de0b802d50b` |
