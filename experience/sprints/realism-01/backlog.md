# Realism 01 backlog

2 December 2026. Each owner is the accountable discipline. The delivery lead owns
integration, checkpoint and remote synchronization. `Documented` describes a
prepared protocol; `implemented` requires code and validation evidence. Neither
status establishes the route's production acceptance.

| ID | Phase / owner | Deliverable | Depends on | Completion / current boundary |
| --- | --- | --- | --- | --- |
| R01 | 1 · Delivery | Sprint workspace and checkpoint | Approved full-route scope | Organizational records committed; validated deliveries update checkpoint and remote |
| R02 | 1 · Research / QA | Competitor board and provenance | Retained publisher/browser records | Documented; [evidence](research/competitors.md) preserves categories and hashes |
| R12 | 1 · Product / QA | Benchmark V1 and user lesson register | Retained feedback and approved protocol | [Protocol](benchmark.md), [lessons](lessons.md) and [acceptance](acceptance.md) documented |
| R13 | 1 · Engineering / QA | Submitted-frame measurement boundaries, versioned manifest/result validation, historical calibration | R12 | Implemented; [actual diagnostic](../../evidence/realism-01/measurement/README.md) and [calibration](../../evidence/realism-01/benchmark/scorecard.md) retain failures; technical evaluator keeps absent acceptance inputs unverified |
| R14 | 1–2 · Delivery / QA | Physical-device access and independent participant recruitment | R12 | Unarranged; identify exact two device profiles and 32 fresh participants per compared product before dependent tests |
| R03 | 2 · Scene / art | Six-sight and connecting-street coverage audit | Current route and retained sources | [Audit](research/source-coverage.md) documented; source suitability remains open |
| R04 | 2 · Scene / research | Original model/texture qualification and all-edge object mapping | R03 | Source inspection complete: [369-building texture audit](../../evidence/realism-01/qualification/texture/README.md) and [actual pedestrian coverage](../../evidence/realism-01/qualification/pedestrian/README.md) quantify the source limits. Municipal inputs alone are insufficient for the approved close walk; additional street-level detail and measured floors/control are required |
| R05 | 2 · Research / delivery | Exact acquisition scope and qualifying free capture inputs | R04 gaps | **Free sources only**. [Bounded source investigation](research/free-source-feasibility.md) complete: inspected licensed photographs, supplementary official collection and public KartaView lookup. Capture-family separation and geographic limits retained; no additional exact-route dimensional reconstruction package qualified. Supplier inquiry parked |
| R06 | 3 · Rendering / art / QA | Matched T01–T03 technical trials | Qualified R04/R05 inputs, R13, R14 devices | [Architectural fidelity](../../evidence/realism-01/qualification/splat-fidelity/README.md), [bounded paging](../../evidence/realism-01/qualification/splat-streaming/README.md) and [one explicit SH2 trade-off](../../evidence/realism-01/qualification/splat-encoding/README.md) delivered. SH2 partial first view is 3.72 MiB; 37/39 sections remain above 2 MiB. Full-quality, complete allocation and matched Kyoto admission remain open |
| R07 | 3 · Product / rendering / QA | Frozen comparison pair and cost references | R06 technical eligibility | Predeclare one final A/B pair, complete first-year estimates and frozen settings before quality testing; final winner remains open |
| R08 | 4 · Scene / rendering / navigation | Comparable complete-route candidate builds | R07 | Both candidates cover all 54 edges and six sights with common ground, collision, EN/ZH and both lighting modes |
| R09 | 4 · Product / engineering | Common start/resume, panels, keep/return/share journey | R12 design; integrate R08 | Preserve saved-record compatibility and consistent bilingual behavior across candidate builds |
| R10 | 5 · QA / product | Physical and fresh-participant acceptance | R08, R09, arranged R14 | Every [acceptance row](acceptance.md) has actual evidence; results include missing/assisted attempts and all cohorts |
| R15 | 5 · Product / art / QA | Visual scorecard and final representation decision | R10, complete R07 cost evidence | Weighted score, participant-level uncertainty and cost sensitivity satisfy selection rules; otherwise record inconclusive or single-candidate absolute acceptance |
| R11 | 5 · Delivery | Public preview and release checkpoint | R15, all mandatory gates | Verify published bytes and ordinary-entry walkthrough, link release evidence and synchronize source commit |
| R16 | Delivered · Interface / rendering / QA / delivery | Public controllable architectural review | Existing licensed Hall capture and paged derivative | Published EN/ZH controls, same-camera original/streamed view and recovery. Packaged and actual HTTPS walkthroughs each pass 39 checks; all 51 published files match. [Release evidence](../../evidence/realism-01/review-page/README.md), [reproduction](../../tools/review-page/README.md). Kyoto acceptance remains under R08–R11 |
| R17 | Measured · Rendering / QA | Encoding and transport trials preserving the approved appearance | R16 | [Outer-gzip measurements](../../evidence/realism-01/review-transport/README.md) save 9,176 bytes. The [official S8Delta trial](../../evidence/realism-01/review-chunks/README.md) grows by 633,624 bytes and fails exact decoded orientation identity. 37/39 pages remain over 2 MiB; current approved source delivery retained. R20 records the published scheduling result |
| R18 | Delivered · Interaction / art / QA | Continuous camera exploration inside qualified capture bounds | R16; R17 measurements | Published start/pause/resume/reverse, manual and native-tab interruption, separate initial controls and EN/ZH. Local endpoint: 12 checks; local/public native controls: 16/15; seven ordinary sections complete on each. All 57 public files match. [Release evidence](../../evidence/realism-01/review-transport/README.md). Hall remains architectural exploration until floor/scale qualification |
| R19 | Open · Source / scene | Qualify a free ground-level connector for the walking route | R04/R05 coverage gaps | [Complete local collection audit](../../evidence/realism-01/connector-source-intake/README.md): 3,076 records in nine collections; four newly acquired native panoramas; zero additional camera positions within 50 m of the route. R22 records relative recovery. All selected panoramas remain west of edge 1; eastward surfaces, metric scale, measured floor and night coverage remain unqualified |
| R20 | Delivered · Rendering / QA / delivery | Demand rendering and first-view loading priority | R18; user-reported loading pauses | [Verified release](../../evidence/realism-01/review-loading/README.md): 48 ordinary, 17 native, 12 full-path checks; 15 final local and 15 hosted loading checks. All 58 public files match; pixels match exactly. Public first-view transfer is 3,405,633 bytes, 19.7% lower; timing remains about four seconds. Physical fluency and full-detail budgets remain open |
| R21 | Measured · QA / rendering | Native input timestamps and matched inspection views | R20; R17 candidate evaluation | [Four-view profile](../../evidence/realism-01/review-chunks-profiling/README.md): 17 checks, 15 pass, two exact-repeatability failures; independent Pillow comparison confirms 15 RGB channels differ by 1/255. Seven trusted inputs retain event, submission and later observation clocks; actual stalls remain. Integrity verifies 29 files and all three attempts. Physical fluency remains unverified |
| R22 | Measured · Reconstruction / independent QA | Official shared-camera panorama recovery | R19 acquired images | [Independent model audit](../../evidence/realism-01/connector-rig-geometry/README.md): denser sequence recovers all four physical positions and 1,377 points, with 4,386 positive-depth observations. Relative geometry passes; physical scale and captured surface quality remain open. Original three-source rig retains its zero-model result |
| R23 | Delivered research · Scene / evaluation / QA / delivery | Source-derived surfaces and reserved-view evaluation | R22 recovered cameras | [Surface reconstruction](../../evidence/realism-01/connector-surface/README.md) produces 39,651 dense points and 66,755 textured triangles; separate 4096 atlas preserves geometry. [Reserved-view evaluation](../../evidence/realism-01/connector-surface-evaluation/README.md) and independent QA complete: 30.24% / 13.03% eligible-pixel coverage. [Published comparison](../../evidence/realism-01/connector-surface-review/README.md): 57 local and 57 hosted checks; all 198 HTTPS files match. Ground, metric scale, delivery budgets and complete-route quality remain open |
| R24 | Delivered research · Source / geometry / QA / delivery | Ground observations and eastward source coverage | R19 coverage gaps; R23 baseline | [Source audit](../../evidence/realism-01/connector-route-sources/README.md): 18 bounded queries, 167 existing IDs, no new IDs. [Ground trial](../../evidence/realism-01/connector-ground/README.md): 16 downward views, one valid two-position pair, zero three-position tracks; no ground surface admitted. Independent replay and clean-checkout checks pass; standalone handover published on `master` |
| R25 | Delivered research · Source / reconstruction / QA / delivery | Actual perspective-photo geometry near route chainage 863–869 m | R24 identified existing metadata-only records | [Intake/contact board](../../evidence/realism-01/connector-east-images/README.md): 28 HD/SD images, fixed 6/2/6 roles. [Native trial](../../evidence/realism-01/connector-east-geometry/README.md): 196 tentative matches, zero verified pairs/models; independent and clean-checkout checks pass. No surface or route admission. Updated standalone default-branch handover is byte-verified |
| R26 | Active · Asset / rendering / independent QA / delivery | Reduce captured-surface loading and allocation while preserving source and browser fidelity | R23 published baseline; R17/R20/R21 lessons | [Performance sprint](performance-increment.md) published in the default-branch handover before execution. Parallel lossless delivery and allocation investigations started; complete first-view, section and memory targets remain open pending actual measurements |

The user's 14 November approval of the texture and lighting remains the visual
reference. R17 is measured, and R18 is published with actual public-file and
control verification. R20 is published with matched local and public observations;
the first-view transfer target passes in the hosted run. R19 source qualification
retains its source requirements. The full Kyoto route,
physical-device performance and human acceptance remain open.

R06 has reproducible fidelity, paging, lifecycle and encoding evidence. Further
source-processing work must address ordinary-section sizes and preserve qualified
directional appearance; first visibility cannot close full-quality acceptance.
Keep the two approved representation families. The inspected
municipal mesh input needs additional measured street-level material; the road
audit found zero detailed-surface overlap along the current player corridor.
The completed free-source lookup establishes specific usable inspection material
and its coverage limits. Required calibrated views, verified scale/registration,
continuous measured floors and independent day/night inputs remain missing. The
acquisition checklist applies to future free inputs; supplier contact and purchases
are outside the current period. Execute both matched trials after their common
inputs are qualified, with benchmark runs sequential on each physical device.
The current diagnostic measures the starting segment; the full-route Benchmark V1
runner and human/cost score calculation remain pending with their required inputs.
R14 and capture requirements must be arranged before dependent
acceptance is scheduled. Missing physical devices, participants or licensed capture
leave their gates unverified; they do not prevent independent source/document work.
The complete-route milestone remains open through technical shortlisting and
comparable full-route construction.
