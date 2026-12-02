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

## Current increment and evidence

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

**Next runnable task: loading and graphics-allocation budgets on the existing
published baseline (R17/R20).** Read the retained loading, chunking and fidelity
results before choosing a new experiment. Evaluate a concrete transport or
allocation change against unchanged source geometry, decoded colors and actual
browser output; retain the original comparison. Measure complete first-view and
ordinary-section transfer, mipmaps and render targets. A smaller download alone
does not qualify appearance or physical-device fluency. Do not repeat unchanged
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
