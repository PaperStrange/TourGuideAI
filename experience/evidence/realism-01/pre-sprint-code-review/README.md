# Pre-sprint code review · 2 December 2026

Requested by the user before R27 starts. Scope: the code R27 builds on, not the
whole repository.

| Area | Why it is in scope |
| --- | --- |
| `experience/src/perspective/` | The A/B test vehicle (`perspective.html`) |
| `experience/tools/connector-surface-release/surface-app.js` | The captured-surface viewer that becomes the "look closer" moment (D7) |
| `experience/src/home/service-config.js`, `room-client.js` | Behind the `/api/health` request seen in the hands-on review |
| `experience/src/discovery/provider.js` | Behind the "Nearby places could not load" message |

Method: an automated correctness review at medium effort over these paths, then
manual verification of every finding that affects R27. Out of scope: the 2025 MVP on
`master` and its 263 Dependabot alerts. Its dependencies are not part of the Pages
build; they need a separate dependency audit.

## Findings and handling

| # | Location | Finding | Verification | R27 handling |
| --- | --- | --- | --- | --- |
| 1 | `src/perspective/main.js:248` | On the landing page, choosing a mode overwrote a **returning** participant's stored trial (`assignment`, `source`) and reset `crossover` to false. That corrupts the data `feedbackReport` exports. | **Confirmed** by reading, and by a new browser check that fails on the old build | **Fixed.** The landing choice sets the assignment only when no stored record exists; otherwise the original assignment is kept and a different choice counts as crossover, the same rule `?mode=` links already used |
| 2 | `src/perspective/main.js:124–127` | After the first save, `selectedFrame` kept the saved view, so a later save after reframing silently stored the **old** framing | **Confirmed** by reading, and by a new browser check that fails on the old build | **Fixed.** `selectedFrame` is cleared after saving; the next save records the current view unless the participant presses "Keep this view" again |
| 3 | `src/perspective/main.js:336` | `pagehide` destroys the live view; nothing restarts it when the page is restored from the back/forward cache | **Not reproduced:** headless Chromium reloaded the page instead of restoring it. It may occur in Safari or Firefox | Check on participants' real devices (R27-F); fix if seen |
| 4 | `surface-app.js:291` | If the view changes while the surface is loading, the surface can show without camera pose or controls; Turn left would then throw. A failed photo decode discards a good surface | Plausible from reading; not reproduced | Fix while embedding the surface in R27-B |
| 5 | `surface-app.js:332` | A superseded, failing photo request shows an error banner over a newer, good photo | Plausible from reading | Fix in R27-B |
| 6 | `surface-app.js:7` | If `surface-data.json` fails to load, the viewer stays blank with no message | Plausible from reading | Fix in R27-B: the embedded moment needs a visible failure state |
| 7 | `src/home/service-config.js:23` | A malformed `VITE_TRAVEL_API_URL`, or opening from `file:`, throws at module load; the default URL skips the HTTPS rule user-entered URLs follow | Plausible; Pages build does not set the variable | Backlog (not used by R27) |
| 8 | `src/home/room-client.js:138` | After a service restart that resets revisions, clients ignore every later snapshot | Plausible; shared rooms are not deployed | Backlog: "Together" is out of R27 scope |
| 9 | `src/home/room-client.js:254` | `reconnectDelayMs: 0` makes SSE reconnect in a tight loop | Plausible; default is non-zero | Backlog |
| 10 | `src/discovery/provider.js:58` | The exclusion words (`war`, `former`, `battle`) drop real sights such as "War memorial in Kyoto" | Nit | Backlog |

## Verification of the fixes

Built the app twice with `vite build`, once from the original `main.js` and once
with the fixes, and ran the extended `tests/browser-perspective.mjs` against both.
The suite now includes three new checks.

| Check | Original code | Fixed code |
| --- | --- | --- |
| `returning-landing-choice-keeps-assignment-and-records-crossover` | FAIL | PASS |
| `saving-again-records-the-current-framing` | FAIL | PASS |
| `first-visit-landing-choice-sets-assignment` | PASS | PASS |
| `story-authoring-completed` | FAIL | FAIL |
| All checks | 81 pass, 3 fail | 83 pass, 1 fail |

`story-authoring-completed` fails identically on both builds at the feedback-export
download (`download.saveAs: canceled`, test line 273). It is unrelated to these
changes and is probably caused by the download handling in this cloud container.
It still needs confirming in a normal environment before the R27 release. The
perspective unit tests pass (11/11). The browser suite ran on software-rendered
Chromium in the container. Output stayed in the ignored `artifacts/realism-01/value-test/`.

## Process note for R27 sessions

The page keeps one record per browser. On a shared device, the moderator must use
**Begin again** (重新开始) between participants, or each participant must use a fresh private
window. Otherwise participant 2 inherits participant 1's notes and trial record.
