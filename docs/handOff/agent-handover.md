# TourGuideAI — standalone continuation prompt

Use this document as the starting prompt for a new Codex session. Continue the
work below, validate actual results, update the checkpoint and push validated
commits. The repository is `PaperStrange/TourGuideAI`.

## Product objective

TourGuideAI is an immersive travel website with solo exploration and collaborative
travel planning. The user values recognizable real places, detailed buildings,
captured texture and lighting, fluent interactions and useful travel experiences.
Guidance and contextual controls must support English and Chinese. The SOW guides
the original design; the user permits better product ideas.

The active realism objective is the approved Kyoto route: **1,353.444 metres,
54 edges, 55 nodes, six sights and 13 cells**. A small inspectable surface is an
experiment; it does not complete this walking milestone. Preserve realism,
immersion, independent sight discovery, performance and the complete user journey.

## Branches and verified baseline

- Default branch: `master`. This handover lives here. Current implementation and
  evidence are on **`chore-sow-delivery-plan`**. Fetch that branch explicitly;
  restored environments have previously opened an older default-branch checkout.
- Published website branch: `gh-pages`.
- Latest tested performance checkpoint: `8eca9be6edcf0dad8ec86b4cb2826b78b9d7c06d`.
- Latest tested research checkpoint: `e5f9755e088ec71a8c86dad9c4633f6fd51797c6`.
- Ground/source checkpoint: `b4119994a6003ad2b85f3cd6221e752abc758db2`.
- Surface-study source checkpoint: `14bc3fbcc74f2760dafdf740763f3198b2aa1488`.
- Exact published package source: `e3a57cb817ea14aa7a891be60de37ef8280cf329`.
- Published Pages commit: `a3fce128e0d70d455c3d6975d5c88026bfc975db`.
- Package manifest SHA-256:
  `5625b6dd2289308c7629d74c3c10d05fea8c0f1e1a275f3126725af52b5f2c8e`.

The [Kyoto surface preview](https://paperstrange.github.io/TourGuideAI/previews/kyoto-source-review/)
offers **Load the 3D surface**, four matched photo/camera positions, drag, zoom,
arrow keys, `+`/`−`, Home, Reset and English/Chinese controls. The
[approved architectural preview](https://paperstrange.github.io/TourGuideAI/previews/realism-01/)
uses a Hall capture in Canada. Preserve its approved texture/lighting; keep its
location distinct from Kyoto.

The Kyoto release passed 57 local and 57 hosted checks. All 198 published files
matched the tested package. Its four original panorama positions produce 39,651
dense points and 66,755 triangles. The 4096 atlas preserves native geometry;
same-sequence reserved-view coverage is only **30.24% / 13.03%**, with sky included
in the denominator. Model download is 6,563,792 bytes. Texture/framebuffer
estimates are 102.96 MiB desktop and 89.01 MiB mobile viewport under SwiftShader;
physical GPU allocation and device fluency remain unverified.

## Active sprint: preserve the captured appearance while reducing loading cost

The sprint is active on `chore-sow-delivery-plan`. Its plan was published first
on `master` at `643ca928f6cd7a5f0b8043e73b80cfdfdb7ccb23`, then kickoff
`6bd73aa24d2b21ca05fa2b5573575070da5e44ef` was validated and pushed. The first
measured candidate and independent QA are now committed and pushed at
`8eca9be6edcf0dad8ec86b4cb2826b78b9d7c06d`. The delivery lead owns integration,
checkpoints and publication. Asset engineering, rendering engineering and
independent QA work in parallel on separate files; browser comparisons run
sequentially on the same environment. Free sources and existing captures only.

The first bounded implementation is the **Kyoto captured-surface viewer**. Its
6,563,792-byte geometry/texture payload and 102.96 MiB desktop allocation estimate
provide a reproducible baseline. The Hall preview remains the approved art
reference; its 37/39 oversized streamed sections remain a separate open budget.
Do not describe this surface study as a complete walking route.

| Phase / owner | Work and dependencies | Required evidence / exit |
| --- | --- | --- |
| 1 · Delivery + QA | Freeze source/package hashes, capture settings and previous failures; create `experience/sprints/realism-01/performance-increment.md`, backlog R26 and checkpoint before implementation | Baseline, roles, exact reproduction commands and acceptance rules committed and pushed |
| 2 · Asset engineering | Measure lossless atlas encoding and mature-library geometry packaging; preserve all source pixels, geometry, UVs, triangles, cameras and attribution | Original and derivative hashes, decoded equality, complete byte accounting and retained unsuccessful variants |
| 2 · Rendering engineering | Inspect real resource lifetimes, texture formats/mipmaps and framebuffer allocations; evaluate supported allocation changes | Measured GL formats, sample counts, dimensions, resource lifecycle and explicit limits; preserve native controls and appearance |
| 3 · Independent QA | Compare baseline/candidate sequentially at all four matched cameras; exercise EN/ZH desktop and mobile viewport controls, reset and recovery | Geometry/color identity, actual browser screenshots and numeric comparison, input results, cold-load requests and allocations; do not claim human or physical-device acceptance |
| 4 · Delivery | Integrate only a qualified improvement, verify a clean checkout, push source and publish validated package when eligible | Exact served-file hashes, historical URL preservation, preview link, checkpoint and this default-branch handover updated with actual results |

**Acceptance:** target at most **4 MiB for the complete first 3D view**, at most
**2 MiB per ordinary streamed section**, and at most **96 MiB for textures plus
render targets**. Complete first-view accounting includes cold navigation,
modules and assets through the fully rendered view, with prefetched, cancelled
and partial requests disclosed. The initial photo or first visible fragment does
not satisfy this gate. Report transfer bodies and transport overhead separately.
Count mipmaps, actual sample counts and render attachments; distinguish a logical
allocation estimate from unknown physical driver/compositor allocation.

Keep the original full-resolution atlas and native geometry. Lossless transfer
changes must reproduce every decoded source color and geometry value. Compare
actual browser output as well, because format and renderer changes can affect
appearance despite source equality. Record edge/color differences and failed
comparisons explicitly. No lower resolution, deleted geometry, changed lighting
or unreviewed quality trade-off merely to meet a budget. An improvement can be
delivered with remaining gates marked open; it cannot close the full milestone.

The first measured baseline, lossless encoding trial and independent allocation
investigation are complete; continue from the results below. Read prior R17/R20/R21 results
before selecting a variant: outer gzip saved only 9,176 bytes; official S8Delta
grew the Hall payload and changed decoded orientation; matched native-input
profiling retained two exact-repeatability failures. Do not rerun those unchanged
experiments. Keep raw runs/caches/profiles in ignored
`artifacts/realism-01/surface-performance/`; retain reviewed evidence and producers
in the established `experience/evidence/realism-01/` and `experience/tools/`
structure. Use actual measurements to choose the next implementation.

The **1,353.444 m / six-sight** route remains open. Qualifying overlapping street
and ground observations, metric scale, independent day/night references, fresh
participant discovery and physical-device fluency remain required. This sprint
addresses loading and allocation without inventing the missing surroundings.

### First measured checkpoint and next execution

| Measurement | Actual outcome |
| --- | --- |
| Geometry + texture body bytes | 6,563,792 → 4,601,842, saving 29.89%; every decoded source pixel, geometry/UV/index value and scene/sampler setting preserved |
| Complete local first-view responses | 10,684,668 → 8,722,943 bytes, saving 18.36%; cold navigation, modules, early lazy images and interrupted streams included; 4 MiB still fails |
| Actual browser checks | 102 pass across four source cameras, desktop/mobile viewports and native EN/ZH controls |
| Relative rendered appearance | All 32 baseline/candidate comparisons exact, including full drawing buffers and compositor screenshots |
| Distinct Reset redraws | All 16 full-buffer comparisons exact; six of 16 compositor comparisons fail identically in both variants, affecting one bottom row; cause not established |
| Allocation variant | `preserveDrawingBuffer=false` produces no measured saving; corrected logical atlas/placeholder/attachment estimate 107,961,720 bytes, above 96 MiB; physical memory unknown |

The source and browser evidence is a **local candidate**, not a public release.
The isolated package explicitly reports `publicationEligible: false`. Public
previews, renderer settings, historical URLs and original capture bytes remain
unchanged. Preserve every failed or superseded attempt. The six compositor
repeatability failures cannot be presented as an all-pass acceptance result.

Read the [active sprint](https://github.com/PaperStrange/TourGuideAI/blob/8eca9be6edcf0dad8ec86b4cb2826b78b9d7c06d/experience/sprints/realism-01/performance-increment.md),
[asset trial](https://github.com/PaperStrange/TourGuideAI/blob/8eca9be6edcf0dad8ec86b4cb2826b78b9d7c06d/experience/evidence/realism-01/connector-surface-performance-assets/README.md),
[allocation trial](https://github.com/PaperStrange/TourGuideAI/blob/8eca9be6edcf0dad8ec86b4cb2826b78b9d7c06d/experience/evidence/realism-01/connector-surface-performance-memory/README.md)
and [independent QA](https://github.com/PaperStrange/TourGuideAI/blob/8eca9be6edcf0dad8ec86b4cb2826b78b9d7c06d/experience/evidence/realism-01/connector-surface-performance-qa/README.md).
Their matching tool READMEs contain exact reproduction commands. Asset evidence
verifies 17 files and five source bindings; allocation evidence verifies 15 files
and ten dependencies; independent QA verifies 146 records, all 197 baseline and
200 candidate content files. Clean-checkout verification passes 102 Markdown
documents, 997 relative targets and 859 JSON records. Original public-package
evidence still verifies all 235 retained files and 114 historical browser checks.

Continue R26 with two bounded actions: resolve or explicitly bound the identical
compositor bottom-row differences, and use the measured cold-request ledger to
select the next loading change. It exposes 1,162,107 bytes of reserved-view
comparison images loaded before the first 3D view and 2,328,457 bytes across six
rendering modules. Investigate deliberate loading of secondary comparisons and
supported module packaging, preserving the same controls and decoded appearance.
Those are measured inputs to a new trial, not promised savings.

Before publishing, prepare versioned assets and a canonical entry that preserve
all old public URLs and bytes, run checks against that exact release package,
then verify hosted bytes and ordinary controls. The current isolated trial tool
does not perform this migration. A separate memory experiment must measure actual
residency and sampling; compression alone leaves texture storage unchanged. Do
not repeat the unchanged drawing-buffer trial or claim physical-device latency
from local uncompressed HTTP and SwiftShader results. Complete first-view,
ordinary-section, memory and full-route gates remain open.

## Completed research increment and evidence

The 2 December ground/source diagnostic is measured and verified. Its 18 queries
cover route-bounded spatial slices of the five broad contributor albums omitted
from the previous whole-collection audit, all current route-bounded collections
and both observed source services. The union contains 167 image IDs at 156
declared positions, with zero new IDs. All 9,018 point-edge distances reproduce.
The 16-view ground trial yields 449 SIFT keypoints, two mutual descriptor matches,
one valid two-position pair and **zero tracks meeting the three-position rule**.
Independent QA reran all 16 model inferences exactly and all 96 geometry pairs.
No ground surface is admitted. These outcomes apply to the tested sources and
method; they do not prove that every source or reconstruction method will fail.

The eastward perspective-photo trial is also measured and independently verified.
All 28 HD/SD primary images decode; all 14 HD primary images match native COLMAP
exactly. Frozen Nikon fitting ranks are 888, 889, 890, 891, 892 and 894. Nikon
885/893 and all six phone images remained excluded from fitting. Roles were
declared before acquisition. Two phone records have conflicting service/EXIF
dates, so capture-family independence remains unverified.

The six fitting images produce 48,551 keypoints. Among 15 eligible pairs, nine
stored tentative-match rows contain 196 matches; there are **zero stored verified
geometry rows and zero sparse models**. Independent native two-view re-estimation
of every pair also returns zero verified inliers. No query localization or
appearance evaluation followed, because no fitted model exists. The EXIF focal
prior is present; native frame-prior records have undefined geographic positions
and default gravity vectors. They supply no measured floor or scale.

Nikon files are MPO-marked JPEG-compatible containers; only their primary images
are decoded for the trial. Embedded frames are not extra cameras. Repeated GPS
coordinates and generated captions provide no optical-center or street-subject
acceptance. Preserve all failed outcomes and reserved roles. These bounded
results do not prove that all images or reconstruction methods are exhausted.

**Next runnable task: execute the active performance sprint above (R26).** Keep
the original comparison and full first-view accounting. Do not repeat unchanged
failed source fits or move reserved images into fitting simply to obtain a model.

Further route construction needs qualifying overlapping street/ground captures,
reviewed exclusions and declared evaluation roles. That input gap remains open;
synthetic floors or invented street detail cannot close it. Keep the current
public previews available throughout engineering work.

Read these files **after switching to the implementation branch**:

1. `experience/docs/agent-checkpoint.md` — current outcome and next action.
2. `experience/sprints/realism-01/east-photo-increment.md` and
   `ground-coverage-increment.md` — measured outcomes and preserved boundaries.
3. `experience/sprints/realism-01/{backlog,acceptance,benchmark,lessons}.md` —
   remaining milestone gates and prior user feedback.
4. `experience/evidence/realism-01/connector-route-sources/README.md` and
   `experience/tools/connector-route-sources/README.md` — exact source coverage,
   visual board, provenance and offline reproduction.
5. `experience/evidence/realism-01/connector-ground/README.md` and its matching
   tool README — actual ground-observation experiment and limitations.
6. `experience/evidence/realism-01/connector-route-qa/README.md` and
   `connector-ground-qa/README.md` — independent verification of the new evidence.
7. `experience/evidence/realism-01/connector-east-images/README.md`,
   `connector-east-geometry/README.md`, `connector-east-source-qa/README.md` and
   `connector-east-geometry-qa/README.md` — the complete eastward trial.
8. `experience/evidence/realism-01/review-loading/README.md`,
   `review-chunks/README.md` and `review-chunks-profiling/README.md` — prior loading
   improvements, unsuccessful encoding and repeatability findings. Keep the
   declared quality gates and retain actual failures.

The [current ground result](https://github.com/PaperStrange/TourGuideAI/blob/b4119994a6003ad2b85f3cd6221e752abc758db2/experience/evidence/realism-01/connector-ground/README.md),
[54-edge source board](https://github.com/PaperStrange/TourGuideAI/blob/b4119994a6003ad2b85f3cd6221e752abc758db2/experience/evidence/realism-01/connector-route-sources/README.md)
and [ground/source protocol](https://github.com/PaperStrange/TourGuideAI/blob/b4119994a6003ad2b85f3cd6221e752abc758db2/experience/sprints/realism-01/ground-coverage-increment.md)
are pinned references. The [fourteen-photo contact board](https://github.com/PaperStrange/TourGuideAI/blob/e5f9755e088ec71a8c86dad9c4633f6fd51797c6/experience/evidence/realism-01/connector-east-gallery/README.md)
and [verified eastward result](https://github.com/PaperStrange/TourGuideAI/blob/e5f9755e088ec71a8c86dad9c4633f6fd51797c6/experience/evidence/realism-01/connector-east-geometry/README.md)
identify the latest increment. Its clean checkout passes all new offline
verifiers, 96 Markdown documents, 964 relative link targets and 842 JSON records.
Later validated commits on the implementation branch may
advance this task; check its latest checkpoint before repeating work.

The established [surface release evidence](https://github.com/PaperStrange/TourGuideAI/blob/14bc3fbcc74f2760dafdf740763f3198b2aa1488/experience/evidence/realism-01/connector-surface-review/README.md)
and [source coverage audit](https://github.com/PaperStrange/TourGuideAI/blob/14bc3fbcc74f2760dafdf740763f3198b2aa1488/experience/evidence/realism-01/connector-source-intake/README.md)
remain immutable references.

## Resume safely and execute

Inspect the current checkout and existing edits. Preserve user changes. In a clean
checkout, fetch the implementation and publication branches explicitly:

```sh
git status --short
git fetch origin refs/heads/chore-sow-delivery-plan:refs/remotes/origin/chore-sow-delivery-plan refs/heads/gh-pages:refs/remotes/origin/gh-pages
```

If the local implementation branch exists, switch to it and fast-forward:

```sh
git switch chore-sow-delivery-plan
git merge --ff-only origin/chore-sow-delivery-plan
```

If it does not exist, create it from the explicit remote ref:

```sh
git switch -c chore-sow-delivery-plan origin/chore-sow-delivery-plan
```

Read the checkpoint before selecting the next task. Verify `HEAD` and local edits
before running tests. Reuse retained evidence and official pinned toolchains.
Dependencies, source HD images and browser profiles are intentionally ignored;
a fresh environment may require restoration through the recorded acquisition
tools. Install dependencies only into project/task locations and keep all caches
and temporary directories under ignored `artifacts/`.

For each completed increment, run its documented offline verification, inspect
actual outputs and verify a clean checkout. Run browser checks when browser code
changes. Publish and verify exact served bytes before claiming a preview release.
Commit and push validated checkpoints during work. After every milestone, update
this standalone prompt on the verified default branch and verify its remote bytes.
Keep default-branch publication limited to the handover document unless the user
authorizes additional changes.

## Scientific and release boundaries

- Free sources only. No supplier outreach, purchase, paid account or hosting charge.
- Four fitting panoramas are ranks 68–71 from collection
  `cf65c61d-2a42-452d-8095-a1daee44e6a9`. Preserve their original poses and baseline
  outputs. Source photos are Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0.
- Ranks 67/72 have already been evaluated. Treat them as regression queries;
  newly claimed evaluation independence requires unused inputs and declared roles.
- Camera proximity, collection counts, terrain heights and declared 4 m GPS
  accuracy do not establish visible surfaces, a measured floor or metric scale.
- The prior terrain covers all 1,434 sampled positions; detailed pedestrian
  geometry covers 0/54 edges and 0/6 anchors. Keep those meanings separate.
- Predicted semantic masks remain unreviewed. Retain model rights and uncertainty;
  research-only models cannot enter production. Reflections, vehicles and moving
  subjects need explicit treatment before ground reconstruction is qualified.
- Keep unsupported geometry visibly missing. Never invent ground, fill gaps with
  synthetic surfaces and report them as measured, or imply that the full route
  is finished. Physical-device, fresh-participant, lighting and recognition gates
  remain open until their actual evidence exists.

## Working instructions preserved from the user

- Use `apply_patch` or the file-editing tool for authored changes. Do not rewrite
  code through scripts, heredocs, `sed` or similar commands.
- Never read or write `/tmp`. Use ignored task directories inside the workspace.
- Do not roll back code with Git or discard user edits. Do not fabricate data,
  tests, source evidence or claims. Preserve actual experiment outcomes.
- Do not use vision features unless explicitly requested. Retained screenshots
  and numerical browser checks do not constitute visual or human acceptance.
- Use mature parsers for established formats. Import required libraries directly;
  do not hide import failures. Read relevant complete upstream documentation
  before claiming library misuse. Fail explicitly when required evidence is absent.
- Keep code identifiers in English and comments in Chinese. Python files have no
  top-level docstring or shebang. Communicate plainly, avoid workload judgments,
  invented terminology and unnecessary contrastive framing.
- Use Mermaid for necessary diagrams; do not draw ASCII diagrams. Put substantial
  shell/Python scripts in task files instead of long inline commands. Read the
  complete relevant linked content before relying on or sharing it.
- Treat questions as questions; continue already-authorized active work after
  answering. Do not infer Plan Mode from the user's wording. Obey the actual
  execution-mode instructions supplied by the environment.
- Test the work yourself. Do not stop after implementation to ask the user to test.
  Ask only for a decision or missing input that materially blocks progress; report
  an actual blocker directly.
- Review repository issues from the current year only. The 2 December 2026 queries
  for issues created or updated during 2026 returned zero results.

The original uploaded guideline was previously stored in ignored
`artifacts/onboarding/AGENTS.md`, which may be absent in restored environments.
This prompt preserves the essential working constraints. Read any available
current `AGENTS.md` and user-provided guideline before further work. Re-read that
guideline whenever the user explicitly mentions it.
