# TourGuideAI — standalone continuation prompt

Use this document as the starting prompt for a new Codex session. Continue the
work below, validate actual results, update the checkpoint and push validated
commits. Repository: `PaperStrange/TourGuideAI`. This prompt lives on the default
branch; implementation and evidence use the branch specified below.

## Product objective and user priorities

TourGuideAI is an immersive travel website with solo exploration and collaborative
planning. Preserve recognizable real places, detailed captured buildings and
lighting, fluent controls, useful travel decisions and English/Chinese guidance.
The SOW is initial guidance; the user welcomes better product ideas. Free sources
only during this period: no supplier outreach, purchases or paid hosting.

The approved full Kyoto milestone remains **1,353.444 metres, 54 edges, 55 nodes,
six sights and 13 cells**. The current surface demo is a bounded experiment west
of its starting point. It does not establish continuous walking, full-route
coverage, measured ground, real-world scale or multiplayer traversal. Preserve
realism, immersion, independent discovery and complete-journey acceptance gates.

## Branches and current verified release

- Default branch: **`master`**. Publish only this handover here unless the user
  authorizes additional default-branch changes.
- Implementation/evidence branch: **`chore-sow-delivery-plan`**. Fetch it explicitly;
  restored workspaces have previously opened an older default-branch checkout.
- Website publication branch: **`gh-pages`**.
- Exact tested/released source: **`c1040299f8d30ff8f1c3f7ca98e2d76928b830bf`**.
- Hosted proof/checkpoint: **`bc7704fd6d04f5baec406d59723e36169b767c73`**.
- Implementation checkpoint verified during the **2 December 2026 handover
  refresh**: **`e50c0a4b5d188ce1a9e348f9972cbb601f713aab`**. Local HEAD and
  the explicitly fetched remote branch agree; the working tree is clean.
- Built Pages commit: **`bbd87fbdb6fa764d4f8fbdef3a5a696a1b5b873a`**.
- Published tree: `ea28d4502b28d13482bd8d787e20989cbb405288`.
- Package manifest SHA-256:
  **`3aef866457a6e1a42f507b570c019a75f1e9f4ef1ba3abcf0332d0c9e068a977`**.
- Later proof/checkpoint commits may advance the implementation branch without
  changing the released runtime. Read its latest checkpoint before repeating work.

This refresh completes the delivery handover. The implementation checkpoint
records the resulting default-branch handover commit and exact content hash.
Fetch the three branches below to retrieve their latest synchronization records;
their distinct commit IDs identify implementation, handover and website delivery.
The next engineering task is the lossless first-view payload trial specified in
the sprint table. Physical-device and human acceptance remain pending.

Open the [Kyoto surface demo](https://paperstrange.github.io/TourGuideAI/previews/kyoto-source-review/).
It starts with the original photograph. **Load the 3D surface** opens the captured
scene; select four camera positions, drag, zoom, use arrow keys and `+`/`−`, or
press Home/Reset. **Photograph** returns to the source. The language button switches
EN/ZH; `?lang=zh` opens Chinese directly. Evaluation photographs load only when
their disclosure is opened. Failed model/photo requests have explicit retry.
Graphics-context restoration re-uploads exact texture levels and redraws.

The [approved architectural preview](https://paperstrange.github.io/TourGuideAI/previews/realism-01/)
remains unchanged. Its Hall capture is in **Canada**, not Kyoto. Preserve its
approved texture and lighting and keep the two locations distinct.

## Completed performance/recovery increment

The user asked to fix the earlier failures and verify the actual demo before a
human playthrough. The bounded release is deployed and independently verified:

| Check | Actual result |
| --- | --- |
| Local and actual HTTPS walkthrough | **169 local + 169 hosted checks pass**, with strict TLS |
| Hosted bytes | **All 209 files** match the tested package, including its manifest |
| Local/hosted rendered images | **64 comparisons exact**: full drawing buffers and compositor screenshots |
| Reset repeatability | All 32 comparisons per final run exact across EN/ZH and desktop/mobile viewports |
| Original captured appearance | All 32 full-buffer comparisons per run exact against the original baseline |
| Recovery | Seven buffers per run after retries, context restoration and fallback match the original exactly |
| Model body | Native gzip GLB **4,036,563 bytes**, preserving every decoded geometry/UV/index value and texture payload |
| Full local first-view response | **5,100,425 bytes**, with initial photograph and all modules/assets included |
| Full hosted first-view response | **4,493,752 bytes desktop / 4,493,728 mobile**; 4 MiB target remains open |
| Logical allocation | Peak **89,478,552 bytes / 85.33 MiB**; final desktop **85,592,099 bytes / 81.63 MiB** |

Allocation/image results cover the recorded viewport conditions at DPR 1 using
Chromium/ANGLE SwiftShader. Physical driver padding, compositor/backing storage,
high-DPR device behavior and real-device latency remain unverified. This is a
working functional preview for human review, not human realism acceptance or
completion of the full Kyoto route.

The six old screenshot failures came from Playwright auto-scrolling: a fractional
canvas bottom extended 0.15625 px below the viewport. Centering the entire canvas
and asserting its rounded bounds fit resolves the capture defect. No pixels are
cropped and no tolerance is relaxed. Independent diagnosis passes all sixteen
EN/ZH desktop/mobile Reset pairs and preserves the old failed captures.

The runtime fixes actual model/photo retry dead ends, remembers the failed photo
requested for retry, clears recovered error messages and restores a lost graphics
context. Secondary comparison images and diagnostic projection references load on
demand. Renderer modules are bundled. All 196 old content files keep their bytes;
the old canonical index and manifest are archived. Other published pages remain
unchanged. Future releases must keep this historical URL/byte policy.

The new residency helper uses **public APIs**. In a one-pixel preparation buffer,
it generates the original native `SRGB8_ALPHA8` mip chain, reads exact RGB values,
releases that work texture, then uploads full `SRGB8` mip levels through Three's
`ExternalTexture`. All **67,108,863 native RGB bytes** were checked exactly. Source
resolution, UVs, camera matrices, shaders, filters and four-sample antialiasing are
preserved. The original image supplies the base level and lower levels remain
available for context recovery. A hash of the actual decoded GLB binds the opaque
source certificate before skipping redundant base-alpha readback. Uncompressed
fallbacks keep the full alpha check. GPU fences and scheduling yields preserve
responsiveness during preparation; timing records establish no physical speedup.

## Sprint plan and next execution

R26's detailed plan was published on `master` before execution at
`643ca928f6cd7a5f0b8043e73b80cfdfdb7ccb23`; kickoff was
`6bd73aa24d2b21ca05fa2b5573575070da5e44ef`. The delivery lead owns integration,
checkpoints, publication and this prompt. Asset engineering, rendering engineering
and independent QA use separate files; browser benchmarks run sequentially.

| Phase / owner | State and required work |
| --- | --- |
| P1 · Delivery / QA | Complete: frozen sources, plan, owners, evidence criteria and pushed kickoff |
| P2 · Asset / rendering | Delivered exact native gzip transport and RGB mip residency; retain less effective and failed alternatives |
| P3 · Independent QA | Complete for this release: original/source equality, native EN/ZH controls, corrected capture framing, recovery and exact local/hosted images |
| P4 · Delivery | Complete: versioned package published, history preserved, all hosted files and the actual HTTPS journey verified, release proof/checkpoint pushed, default-branch handover synchronized |
| Next · Asset / QA | Investigate one concrete **lossless payload reduction** against the complete first-view ledger; preserve the now-qualified recovery and rendering behavior |

The complete-first-view target remains **4 MiB**, ordinary streamed sections
**2 MiB**, and textures/render targets **96 MiB** under declared conditions.
Model plus the initial photograph alone total **4,299,634 bytes**, already above
4 MiB. More module minification alone cannot close that gate. Do not exclude the
photograph, hide interrupted requests, use photo-only readiness, lower resolution,
delete geometry or change lighting merely to obtain a passing number. Report
transport overhead, partial/cancelled requests and incomplete accounting honestly.

Read the complete current ledger before selecting the next trial. A new lossless
atlas/geometry encoding must preserve every source pixel/accessor and pass actual
browser comparisons, recovery and full-view accounting. If a trade-off changes
the experience or quality, make it explicit instead of silently weakening a gate.
The model is not a spatially streamed route section; section acceptance remains
separate. Human/device feedback can guide subsequent priorities, but do not ask
the user to perform checks that the agent can run independently.

Do not repeat unchanged failed trials: ordinary `preserveDrawingBuffer=false`
showed no allocation benefit; direct native `generateMipmap` on `SRGB8` fails;
default meshopt TRIANGLES changed **42,579 indices**. Exact INDICES encoding is
retained but saves only 138,180 bytes over native gzip after its raw decoder, with
extra loader integration. Separate attributes save only another 623 bytes.
Earlier Hall S8Delta grew the payload and changed decoded orientations. The Hall
has 37/39 oversized sections and retains its earlier repeatability findings.

## Evidence and reproduction

The [published release proof](https://github.com/PaperStrange/TourGuideAI/blob/bc7704fd6d04f5baec406d59723e36169b767c73/experience/evidence/realism-01/connector-surface-release/README.md)
and [independent hosted QA](https://github.com/PaperStrange/TourGuideAI/blob/bc7704fd6d04f5baec406d59723e36169b767c73/experience/evidence/realism-01/connector-surface-release-qa/README.md)
pin the completed delivery. Its clean checkout passes 114 Markdown documents,
1,072 relative targets, 1,007 JSON records and all new offline bundle verifiers.

Read these paths on the implementation branch:

1. `experience/docs/agent-checkpoint.md` and
   `experience/sprints/realism-01/performance-increment.md` — latest delivery and
   remaining gates; `backlog.md`, `acceptance.md`, `benchmark.md`, `lessons.md`
   preserve the full-route criteria and user feedback.
2. `experience/evidence/realism-01/connector-surface-release/README.md` — exact
   package, source binding, publication audit, built commit and HTTPS receipts.
3. `experience/evidence/realism-01/connector-surface-release-qa/README.md` —
   316 retained files across four actual attempts, including the failed photo
   reselection attempt, final local/public results and 64 cross-environment image
   comparisons. Its verifier recomputes images and raw request accounting.
4. `experience/evidence/realism-01/connector-surface-recovery/README.md`,
   `connector-surface-transport/README.md`, `connector-surface-residency/README.md`
   — exact diagnosis, codec and native-mip trials, including failures.
5. The matching directories under `experience/tools/` — complete reproduction
   commands, native dependencies and portable verification. The release producer
   is `experience/tools/connector-surface-release/package.mjs`.

The [exact release source](https://github.com/PaperStrange/TourGuideAI/blob/c1040299f8d30ff8f1c3f7ca98e2d76928b830bf/experience/tools/connector-surface-release/README.md)
and [source-bound residency evidence](https://github.com/PaperStrange/TourGuideAI/blob/c1040299f8d30ff8f1c3f7ca98e2d76928b830bf/experience/evidence/realism-01/connector-surface-residency/README.md)
are immutable references. Later proof commits contain hosted records; use the
latest checkpoint for their exact identities. The release evidence verifies the
original package remains intact; original source revision is
`e3a57cb817ea14aa7a891be60de37ef8280cf329` and its manifest is
`5625b6dd2289308c7629d74c3c10d05fea8c0f1e1a275f3126725af52b5f2c8e`.

Raw runs, caches, dependencies, profiles and NSS trust stay ignored under
`artifacts/realism-01/surface-release/`. Browser temporary directories use short
ignored paths. Restore dependencies from the recorded locks; a clean checkout
must verify committed evidence without those ignored runs. Preserve inherited
proxy/CA settings and strict TLS. The task-local NSS wrapper provides browser
trust without changing shared trust or `HOME`.

## Full-route source gap and preserved scientific boundaries

The native Kyoto surface has **66,755 triangles**, fitted from four panorama
positions, with arbitrary scale and no admitted pedestrian floor. Source photos
and derivatives are **Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0**. Retain original
attribution, source dates, location, method, limitations and hashes.

- Fitting panoramas are ranks 68–71 from collection
  `cf65c61d-2a42-452d-8095-a1daee44e6a9`. Preserve their recovered native poses.
  Ranks 67/72 have already been evaluated and are now regression queries. Their
  coverage is only **30.24% / 13.03%**, with sky in the denominator; this is
  same-capture-family evaluation, not independent recognition.
- R24's source refresh used eighteen bounded queries and found 167 existing
  image IDs, zero new IDs. Nearby positions are candidates, not surface overlap.
  The sixteen downward-view trial found zero tracks supported by three physical
  positions. No ground surface was admitted. Predicted masks remain unreviewed
  and the segmentation model is research/evaluation-only.
- R25's eastward trial near chainage 863–869 m used six fitting Nikon photos
  (888/889/890/891/892/894), keeping Nikon 885/893 and six phone images excluded.
  It produced 196 tentative matches, zero verified pairs and zero models.
  Date conflicts and undefined geographic priors remain recorded. Do not promote
  reserved images or rerun unchanged inputs merely to obtain a model.
- Terrain coverage, camera proximity, repeated GPS coordinates and declared GPS
  accuracy do not establish a floor, scale or actual street subjects. Keep missing
  surfaces visibly missing; synthetic floors cannot close measured-route gates.

The retained `connector-route-sources`, `connector-ground`, `connector-east-images`
and `connector-east-geometry` evidence plus their independent QA provide complete
details. Prior research checkpoint is `e5f9755e088ec71a8c86dad9c4633f6fd51797c6`.
Broader route construction still needs qualified overlapping street/ground
observations, reviewed exclusions, declared evaluation roles and day/night inputs.
Bounded failures do not prove every free source or reconstruction method fails.

## Resume safely and execute

Inspect the checkout and preserve existing edits. Fetch explicit branches:

```sh
git status --short
git fetch origin refs/heads/chore-sow-delivery-plan:refs/remotes/origin/chore-sow-delivery-plan refs/heads/gh-pages:refs/remotes/origin/gh-pages refs/heads/master:refs/remotes/origin/master
```

If the implementation branch exists, switch and fast-forward:

```sh
git switch chore-sow-delivery-plan
git merge --ff-only origin/chore-sow-delivery-plan
```

Otherwise create it from the explicit remote ref:

```sh
git switch -c chore-sow-delivery-plan origin/chore-sow-delivery-plan
```

Read its latest checkpoint and inspect `HEAD` before selecting work. Validate
actual outputs and a clean checkout, commit/push useful checkpoints, and verify
served bytes and the ordinary HTTPS journey before announcing a release. After
each milestone, update this standalone prompt on verified default branch `master`
and read back its exact bytes. Keep the implementation branch selected while
publishing the default-branch handover separately.

## User working instructions to preserve

- Use `apply_patch` or a file-editing tool for authored changes. Do not rewrite
  code using scripts, heredocs, `sed` or similar commands.
- **Never read or write `/tmp`**. Use ignored workspace artifacts for temporary
  files, dependencies, caches and browser profiles. Do not repurpose `HOME`.
- Do not reset/roll back Git, discard user edits, fabricate tests or evidence, or
  remove actual failed experiments. Keep source inputs and historical URLs intact.
- Do not use vision features unless explicitly requested. Retained screenshots
  and numeric comparisons do not constitute visual or human acceptance.
- Use mature parsers for established formats. Import required libraries directly;
  do not hide missing dependencies or substitute fake fallbacks to pass checks.
  Read complete relevant upstream documentation before claiming library misuse.
- Code identifiers are English; authored comments are Chinese. Python files have
  no top-level docstring or shebang. Put substantial scripts in task files.
- Communicate plainly, with concrete outcomes and evidence. Avoid workload
  judgments, invented terminology and unnecessary contrasts. Use Mermaid for
  necessary diagrams, not ASCII art.
- Treat questions as questions while continuing already-authorized active work.
  Do not infer Plan Mode from the user's wording or ask them to toggle it; obey
  the environment's actual execution-mode instructions.
- Test independently. Ask only for a decision or missing input that materially
  blocks progress. No supplier contact, paid inputs or purchases in this period.
- Review repository issues from the current year only. The 2 December 2026
  created/updated issue queries previously returned zero results.

The original uploaded guideline may be absent from restored environments; it was
previously retained at `artifacts/onboarding/AGENTS.md`. This prompt preserves its
essential constraints. Read available current `AGENTS.md` and user-provided
guidelines, and re-read the guideline whenever the user explicitly mentions it.
