# User lessons and acceptance traceability

14 November 2026 · Product and QA maintain this register. Its requirements come
from the user's retained feedback and approvals. Each row identifies the test,
evidence and decision needed to close the concern. Absence of evidence leaves
the requirement open. The [benchmark protocol](benchmark.md) fixes the comparison
conditions and selection rules.

| ID | Requirement and retained lesson | Test / required evidence | Decision |
| --- | --- | --- | --- |
| L01 | Recognizable real architecture: repeated façades, rigid buildings and simplified roads weakened realism | Held-out independently sourced photographs excluded from authoring; matched eye-height frontage, corner, entrance and reverse views; location-indexed mismatch records | Art accepts each sight and every connecting section only with source-backed identity; [coverage audit](research/source-coverage.md) remains open |
| L02 | The milestone is the complete 1.35 km walk: two separate sites did not communicate a continuous six-sight journey | Record all 54 edges both directions, covered passages, connections and bridge; associate gaps and interruption defects with route edge IDs | Complete-route continuity is mandatory; [T04](experiments/trial-definitions.json) is the release extent |
| L03 | Each of the six sights must be discoverable while walking without product indications | Fresh participants, hidden sight labels/pins/arrival prompts, retained controls/real signage; spontaneous notice locked before held-out photo matching | Each cohort ≥7/8 jointly notice and match every sight; [participant protocol](benchmark.md) |
| L04 | Live interaction carries the experience: reading and recorded visuals alone did not establish immersive play | Native movement, turns, close approach, pause and return; retain inputs, actual submitted camera/state and draws; distinguish publisher frames and tested actions | Require playable evidence; [competitor records](research/competitors.md) retain their bounded evidence categories |
| L05 | Building detail and plausible illumination must work together in daylight and night | Site-specific architecture under consistent materials/rendering; review shadows, physical fixtures, exposure transitions, contact and baked highlights against held-out references | Both lighting modes pass independently; darkening a daylight image does not establish night acceptance |
| L06 | Old links and fragmented paths disrupted immersion | Ordinary homepage/shared entry → Start/Resume → Route/Place/Saved panels; keyboard/pointer, focus, Escape, explicit movement resume and return | One coherent journey, ≥7/8 unaided completions per cohort; shared planning and reviewed walks have clear entry states |
| L07 | English UI contained Chinese descriptions; guidance must serve both target languages | EN/ZH controls, objectives, loading, empty/error states, unavailable services and share flows; preserve authentic Japanese source signage | UI language is consistent in each complete journey; signage remains attributable scene content |
| L08 | Sharing should convey finding a meaningful place; checkpoint text and instructed completion are insufficient signals | Keep location, actual view, lighting and route; restore them on return; optional words and explicit sharing consent; measure spontaneous saving separately from instructed saving | Preserve existing saved-record compatibility and personal expression; no inference of emotional value from task completion alone |
| L09 | A standalone HTML file was unusual as the main sharing action; the whole trip should open in Google Maps | Explicit Maps / personal view / optional card actions; verify all stops in order, continuous segment boundaries, ≤3 intermediate waypoints per Maps URL and reopen behavior | Offer scenario-appropriate sharing choices; route information survives export |
| L10 | Real-world location sharing can support travel, with user control | Foreground consent, Stop/Resume, denied or stale fixes, manual exploration and return; separate real-phone field accuracy observations | Preserve the usable manual journey; simulated location tests cannot close field accuracy |
| L11 | City/country scope needs reliable coverage and truthful availability | Distinguish searchable places, reviewed walkable packs, local backend and public service availability; test missing coverage and connection errors | A search result never promises detailed 3D coverage; synchronized multiplayer walking remains a separate milestone |
| L12 | Repeated stops and inflated claims made progress difficult to verify | Provenance and hashes, portable evidence, source/saved-record compatibility, validated checkpoint and synchronized commits; ordinary public entry and published-byte check | Report actual gate state and preview identity; [backlog](backlog.md) distinguishes delivery from external dependencies |
| L13 | Approved textures and lighting must remain intact while loading pauses are addressed | Same source files, submitted camera, settled count and D25 pixel comparison; matched cold loading, real input-to-draw delays during streaming, settled interaction and cancellation | Separate network loading, scene preparation and render responsiveness. Preserve the prior measurements and actual failures; cloud software rendering leaves physical-device performance open |
| L14 | **14 Dec, after the R27 pilot:** the user called the delivery "way too much lackluster, even worse than the point when this chat session is started", and said review of the agent's work is "badly needed". The pilot put the October block model, seen from above, beside a paragraph of AI text. That repeats L01, L04, L06 and L12 | Before planning, read this register and [the pilot review](../../evidence/realism-01/pilot-review/README.md). Show the user the actual screen (link or screenshot) before building tests, protocols or records around it | Nothing that shows the block model as the place goes to the user's community. The approved captured look (D21) and real photographs of the place come first |
| L15 | The real place must be on screen within seconds, at eye level, as real imagery. Users compare with Street View, Look Around, Klook listings and walking videos, which all show the actual street | First screen on a phone: real photograph or captured surface of the place fills most of the view; the guide's words refer to what is in frame; the image says what it is and when it was taken | A model is context (overview, mini-map), never the main view of a sight |
| L16 | A guide earns attention with one specific hook per stop, a voice (ideally a named person), and something useful to do next (route, hours, open in Maps, save, share). Generic AI text that restates the picture is a commodity | Each stop: one fact the visitor would not know, short; a clear next action; no reading wall on a phone | Lead with the best content (in R27 the 1925 bank story was hidden behind an offer after the weakest note) |
| L17 | Do not turn the product into a test instrument. Gates, locked notes, offers, forms and counters added for a study made the page worse than before | Study mechanics live outside the product (moderator notes, observation), or behind a link the public never sees | No change that hides content, adds reading or adds a step ships without the user seeing it first |
| L18 | Pass counts, hashes and protocols are not progress. In R27 86% of inserted lines were records and 0 changed how the place looks; scheduled work silently did not run for four days | Each working day ends with one visible change the user can open, or a plain statement that there is none. Confirm a scheduled run has actually run before relying on it | Report what a visitor now sees that they did not see before. Keep decisions put to the user few and material |

## Current evidence boundaries

The [retained performance observations](../../evidence/neighborhood-20261024/performance/candidate-13/README.md)
include 892.0 ms event-to-draw p95, 972.3 ms observed frame-interval p95 and
missing frame intervals. The [retained Q03 observations](../../evidence/neighborhood-20261024/performance/candidate-13-q03/README.md)
are each above 500 ms. These results remain calibration cases for the new
measurement implementation, with their original device and protocol scope.

Current-year issue review covers 2026 issue creation and updates. The GitHub queries
`created:2026-01-01..2026-12-31` and `updated:2026-01-01..2026-12-31` for this repository
on 5 November 2026 each returned zero matching issues. Earlier issue records are outside
the user's requested iteration scope. New current-year issues may enter this
register when their behavior is reproduced against the current application.

On 25 November, the connected GitHub issue search returned zero results for both
`repo:PaperStrange/TourGuideAI is:issue created:>=2026-01-01` and
`repo:PaperStrange/TourGuideAI is:issue updated:>=2026-01-01`. No current-year issue
adds work to the surface increment.

Physical-device access, fresh participants, source acquisition quotes and any
needed capture permission/funding remain explicit dependencies. The scene audit
and benchmark implementation can proceed while their status is recorded; dependent
acceptance and final representation selection remain open.
