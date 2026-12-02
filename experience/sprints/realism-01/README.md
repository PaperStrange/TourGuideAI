# Realism 01 · Kyoto route

15 November 2026 · Sprint owner: delivery lead · Status: Benchmark V1, source
audits, architectural comparisons, guided exploration and demand rendering implemented.
The denser Kyoto sequence recovers four physical cameras and 1,377 sparse points.
The public review preserves the approved texture and captured lighting; its
matched hosted first-view transfer is within 4 MiB.
Free sources only; matched Kyoto capture and full-route acceptance remain open.

Deliver the complete **1,353.444 m, six-sight Shijō East walk**, with recognizable
architecture, continuous navigation and a coherent English/Chinese journey in
daylight and night. The route includes 54 edges, 55 nodes and 13 streaming cells.
Production renderer selection and milestone acceptance remain open.

## Work and evidence

The [R27 value-test increment](value-test-increment.md), planned for 7–18 December,
runs the first human comparison of live 3D and a matched photo/story version on
`perspective.html`. Its [December competitive landscape](research/competitive-landscape-20261202.md)
and [hands-on review of the published site](../../evidence/realism-01/hands-on-review/README.md)
explain the change of priority.

The [25 November surface increment](surface-increment.md) owns dense reconstruction,
held-out view evaluation and delivery from the recovered four-camera input.

The [15 November shared-camera increment](shared-rig-increment.md) records actual
reconstruction, independent geometry review and denser free-source qualification.

The [connected Kyoto preparation increment](next-increment.md) records completed
loading, matched-view QA and free-source trials with their construction dependencies.

Its [public research board](https://paperstrange.github.io/TourGuideAI/previews/kyoto-source-review/)
now presents the licensed Kyoto source photographs, coverage map and four actual
reconstruction trials, including the recovered four-camera geometry. The existing architectural preview
retains its approved assets and runtime.

| Read | Purpose |
| --- | --- |
| [Backlog](backlog.md) | Owners, dependencies, deliverables and completion evidence |
| [Acceptance matrix](acceptance.md) | Independent discovery, visual fidelity, journey and performance gates |
| [Decisions](decisions.md) | Approved scope and pending representation decision |
| [Benchmark V1](benchmark.md) | Frozen conditions, measurements, human protocol and selection rules |
| [User lessons](lessons.md) | Requirement → test → evidence → decision traceability |
| [Historical calibration scorecard](../../evidence/realism-01/benchmark/scorecard.md) | Recomputed retained observations and explicit current acceptance gaps |
| [Competitor board](research/competitors.md) | Actual screenshots, publisher frames and bounded observations |
| [Source coverage](research/source-coverage.md) | All sights and connecting streets, with missing appearance data |
| [Original-source visual board](../../evidence/realism-01/qualification/README.md) | 73 decoded tiles, 18 actual browser captures, six-sight identity and ground review |
| [Licensing receipts](research/licensing-receipts.json) | Source dates, rights, hashes and limitations |
| [Capture requirements](research/capture-requirements.md) | Itemized acquisition proposal and public price references; complete-route quote remains unavailable |
| [Prepared acquisition package](research/acquisition-package/README.md) | Exact route map and source handover checks; supplier inquiry parked during the free-source period |
| [Architectural splat comparison](../../evidence/realism-01/qualification/splat-fidelity/README.md) | Same-source publisher/Spark frames, native interactions, tested portable preview and startup-budget limit |
| [Paged streaming comparison](../../evidence/realism-01/qualification/splat-streaming/README.md) | Actual first-visible and bounded views, transfer failures, eviction, unloading and cancellation |
| [Explicit encoding trade-off](../../evidence/realism-01/qualification/splat-encoding/README.md) | Smaller partial first view with reduced directional colour detail; section and full-quality gates remain open |
| [Continuous architectural exploration](../../evidence/realism-01/review-transport/README.md) | Guided camera controls, separate initial interface loading, lossless transport measurement and retained visual/interaction evidence |
| [Loading and demand rendering](../../evidence/realism-01/review-loading/README.md) | Preserved appearance, first-view scheduling, actual idle/wake behavior and matched local/public results |
| [Exact-value encoding trial](../../evidence/realism-01/review-chunks/README.md) | Official codec comparison, all-page sizes and strict decoded-identity qualification |
| [Native camera profile](../../evidence/realism-01/review-chunks-profiling/README.md) | Source/left/right/reset snapshots, event-to-submission observations, later stalls and exact-repeatability results |
| [Free Kyoto source feasibility](research/free-source-feasibility.md) | Inspected photographs, source-family separation, actual geographic coverage and remaining registration gaps |
| [Free route sequence follow-up](research/free-route-20261114.md) | Complete sequence metadata and the remaining calibration/route qualification requirements |
| [Kyoto crossing capture intake](research/free-connector-next.md) | Licensed Panoramax snapshots, all-edge camera distances and bounded reconstruction inputs |
| [Kyoto panorama geometry trials](../../evidence/realism-01/connector-reconstruction/README.md) | Actual perspective/spherical feature matches, initialization results and next reconstruction requirements |
| [Complete local collection audit](../../evidence/realism-01/connector-source-intake/README.md) | Nine collections, 3,076 records, four newly acquired panoramas and exact geographic scope |
| [Shared-camera reconstruction](../../evidence/realism-01/connector-rig/README.md) | Original and denser trials; actual four-position recovery and retained failure |
| [Independent native-model review](../../evidence/realism-01/connector-rig-geometry/README.md) | Every point and observation recomputed from binary models; relative versus metric qualification |
| [Initial-geometry replay](../../evidence/realism-01/connector-seed-geometry/README.md) | Reproduced original three-source initialization, actual triangulation limits and explicit database provenance |
| [Published camera comparison](../../evidence/realism-01/connector-rig-review/README.md) | Four trial outcomes; 52 local/hosted browser checks and 157 published-file identities |
| [Published research review](../../evidence/realism-01/free-connector-board/README.md) | Live desktop/mobile checks, exact source and Pages identities, and all public-file hashes |
| [Controlled trials](experiments/README.md) | Matched inputs, routes, viewpoints and comparison protocol |
| [Parallel candidate status](experiments/candidate-status.md) | Mesh, splat and shared-ground evidence; explicit qualification dependencies |
| [Evidence store](../../evidence/realism-01/README.md) | Reviewed artifacts and validation records |

## Storage and handoff

| Location | Rule |
| --- | --- |
| This sprint directory | Versioned briefs, backlog, decisions, source receipts and trial definitions |
| `experience/evidence/realism-01/` | Versioned reviewed snapshots, manifests and measurement reports |
| `artifacts/realism-01/` | Ignored downloads, intermediates, browser profiles, generated runs and clean-checkout validation |
| Existing application and city-pack directories | Production code and approved runtime assets after the representation decision |

Each evidence record includes source, date, rights, location, method, limitations,
byte count and SHA-256. Preserve capture dates separately from retrieval/publication
dates. Publisher imagery is research reference; product reuse rights require review.
Keep raw media out of production asset bundles.

Use `downloads/`, `intermediates/`, `browser-profiles/`, `runs/` and `validation/`
inside the ignored workspace. These directories are created locally and can be
recreated on any checkout. Refer to optional local artifacts using code paths;
required review evidence must resolve within the tracked repository.

The [agent checkpoint](../../docs/agent-checkpoint.md) is the integration entry.
Update the backlog and checkpoint with each validated delivery, then commit and
push to `chore-sow-delivery-plan`. Publish a runtime preview only with its own
validation record. Benchmark instrumentation remains read-only; public service
APIs are unchanged.

## Delivery sequence

| Phase | Required output | Decision boundary |
| --- | --- | --- |
| 1 · Benchmark | Lesson register, measurement boundaries, result validation and historical calibration; arrange device/participant access | Diagnostic results retain their original scope; acceptance remains evidence-required |
| 2 · Sources | All 54 edges mapped to reviewed objects, appearance, rights, dates and ground; itemized acquisition proposal for gaps | Actual source qualification and approved capture where needed |
| 3 · Controlled trials | Matched frontage, market/shrine and river/bridge trials | Technical eligibility and one frozen final A/B pair |
| 4 · Full-route candidates | Comparable complete builds with the same journey, saves, EN/ZH and daylight/night | Every route edge and both candidate identities ready for acceptance |
| 5 · Selection/release | Physical-device and fresh-participant results, visual scorecard, cost uncertainty and public-byte verification | Apply Benchmark V1 selection rules and release gates |

Identify physical devices, participant recruitment and capture needs during phases
1–2. Their absence blocks dependent gates. A technical shortlist does not establish
the eventual A/B winner. With one qualified candidate, report absolute acceptance.

## Validation

Install the pinned review and pixel-verification dependencies into the ignored workspace:

```sh
mkdir -p artifacts/realism-01/tooling-tmp
TMPDIR=artifacts/realism-01/tooling-tmp python -m pip install --target artifacts/realism-01/tooling -r experience/sprints/realism-01/requirements.txt
PYTHONPATH=artifacts/realism-01/tooling python experience/sprints/realism-01/verify.py --root .
```

Run the same validator against an archive of the staged Git tree before committing.
It checks Markdown link targets, JSON decoding and evidence hashes. Check Git ignore
rules for raw downloads and browser profiles, and review the staged file list before
pushing. Record actual results in the evidence store; no browser performance or human
acceptance is inferred from documentation validation.
