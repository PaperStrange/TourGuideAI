# Captured-surface performance sprint · 2 December 2026

R26 starts from implementation checkpoint
`6510b2c278ef855a238bb83287d5fc355ba5b860`. The detailed plan was published first
in the [standalone default-branch handover](https://github.com/PaperStrange/TourGuideAI/blob/643ca928f6cd7a5f0b8043e73b80cfdfdb7ccb23/docs/handOff/agent-handover.md).
Its exact bytes were fetched and compared locally. This sprint preserves the
approved captured textures, lighting and controls while reducing loading cost.

## Scope and baseline

The first bounded target is the existing [Kyoto surface viewer](../../evidence/realism-01/connector-surface-review/README.md),
with package manifest SHA-256
`5625b6dd2289308c7629d74c3c10d05fea8c0f1e1a275f3126725af52b5f2c8e`.
Its geometry and texture bodies total 6,563,792 bytes. The 4096 atlas has 66,755
native triangles and an estimated 85.33 MiB RGBA8 texture allocation with mipmaps.
Reported texture plus framebuffer estimates are 102.96 MiB desktop and 89.01 MiB
mobile viewport under SwiftShader. Physical GPU allocation is unknown.

Keep the Hall architectural preview and its approved art intact. Its 37/39
oversized sections remain open; Kyoto asset-only results cannot close them. The
full 1,353.444 m, 54-edge, six-sight walking milestone still needs qualified
continuous street/ground observations, metric scale and all acceptance gates.

## Work packages

| Phase / accountable discipline | Work | Depends on | Exit evidence |
| --- | --- | --- | --- |
| P1 · Delivery / QA | Freeze identities, prior failures, roles and limits; push kickoff checkpoint | Existing tested baseline | This plan, backlog R26, checkpoint and verified default-branch prompt |
| P2A · Asset engineering | Measure lossless full-resolution atlas encoding and mature-library geometry packaging | P1 | Decoded pixel and geometry equality, original/derivative hashes, complete size table and retained unsuccessful trials |
| P2B · Rendering engineering | Inspect actual texture formats, mipmaps, resource lifetimes and render attachments; identify a supported allocation change | P1 | Pinned upstream/code evidence and reproducible measured experiment; no assumed leak or physical-memory claim |
| P3 · Independent QA | Compare original/candidate sequentially on the same environment at four matched cameras; test native EN/ZH controls and desktop/mobile viewport recovery | Eligible P2 variant | Actual browser output, numeric differences, request/transfer accounting, resource observations and explicit failures |
| P4 · Delivery | Integrate a qualified improvement, verify clean checkout, commit/push, publish eligible package and exact served bytes | P3 | Historical URLs preserved; checkpoint, evidence and standalone prompt updated with actual results |

Asset and rendering investigations may run in parallel in separate tool/evidence
directories. Browser comparisons run sequentially. Delivery owns shared runtime
edits, integration, Git and publication; independent QA does not alter the
candidate to make a comparison pass.

## Acceptance and measurement

| Gate | Target / preserved requirement | Measurement boundary |
| --- | --- | --- |
| Complete first 3D view | At most 4 MiB | Cold navigation, modules and all assets through fully rendered view; report bodies and overhead, prefetch, cancelled and partial requests |
| Ordinary streamed section | At most 2 MiB each | Every actual section; asset splitting alone does not prove route streaming or complete-first-view acceptance |
| Textures and targets | At most 96 MiB | Actual formats, dimensions, mipmaps, sample counts and attachments; disclose unknown driver/compositor/backing allocations |
| Source fidelity | Exact decoded colors and geometry | Full source resolution, UVs, indices, triangle count and cameras preserved; use mature format libraries |
| Browser fidelity | Matched captured appearance | Same cameras/settings and real rendered output; report differences and repeatability failures, with no invented human acceptance |
| Interaction | Existing EN/ZH controls retained | Four views, explicit load, drag/zoom, keyboard, Home/Reset, language changes, recovery and desktop/mobile layout |
| Delivery | Reproducible and reviewable | Source provenance, rights, date, location, methods, limitations, hashes, clean-checkout verification and exact published bytes |

Do not reduce texture resolution, delete geometry or change lighting to pass a
budget. Any quality trade-off needs explicit evaluation. The photo-only initial
screen and partial first visibility do not count as the complete first 3D view.
Screenshots and SwiftShader measurements do not establish visual approval,
physical-device fluency, independent discovery or full-route completion.

Read the prior [transport](../../evidence/realism-01/review-transport/README.md),
[encoding](../../evidence/realism-01/review-chunks/README.md),
[loading](../../evidence/realism-01/review-loading/README.md) and
[repeatability](../../evidence/realism-01/review-chunks-profiling/README.md)
evidence before selecting experiments. Preserve the 9,176-byte gzip result,
S8Delta size/orientation failure and two exact-repeatability failures. Do not
repeat unchanged source fitting or promote reserved images to obtain a model.

## Storage and delivery

Producers and reviewed evidence use dedicated `connector-surface-performance-*`
directories under the existing tool/evidence roots. Generated runs, dependencies,
caches and profiles use ignored `artifacts/realism-01/surface-performance/`.
Every retained bundle binds its source and producer bytes and retains actual
failed trials. No paid inputs, supplier outreach or raw profile commits.

Push validated checkpoints during work. A measured partial improvement may be
delivered with remaining targets explicitly open. Before announcing a public
release, verify actual hosted bytes and ordinary controls. After a milestone,
update and byte-verify `docs/handOff/agent-handover.md` on `master`; keep that
default-branch publication limited to the handover document.

## Kickoff status

The handover plan is published at default-branch commit
`643ca928f6cd7a5f0b8043e73b80cfdfdb7ccb23`, SHA-256
`339a4825c55a738540882ed033f6689b413e797ca242b16ec052f5cb12a61253`.
Kickoff checkpoint `6bd73aa24d2b21ca05fa2b5573575070da5e44ef` was validated from
an isolated checkout and pushed before the measured investigations. The existing
previews remain live.

## First measured checkpoint

| Investigation | Actual result | Decision |
| --- | --- | --- |
| Full-resolution lossless atlas + external geometry | 6,563,792 → 4,601,842 asset bytes; 29.89% smaller; all decoded colors/accessors and scene semantics exact | Retain as the local integration candidate |
| Complete local first 3D view | 10,684,668 → 8,722,943 response bytes; 18.36% smaller, including navigation and modules | Improvement measured; 4 MiB gate still fails; no hosted latency claim |
| Four-view browser comparison, desktop/mobile viewports | All 32 baseline/candidate image comparisons exact; 102 native/runtime checks pass | Source and relative browser fidelity established in this environment |
| Distinct Reset redraws | All 16 full drawing-buffer comparisons exact; six of 16 compositor comparisons differ identically in baseline and candidate | Retain the strict compositor repeatability failures; no physical presentation or human approval claim |
| Drawing-buffer allocation variant | Same 107,961,720-byte logical estimate after including 36 placeholder bytes; no observed growth over twelve cycles | No demonstrated saving; keep the current renderer |

Read the [asset measurements](../../evidence/realism-01/connector-surface-performance-assets/README.md),
[allocation trial](../../evidence/realism-01/connector-surface-performance-memory/README.md)
and [independent browser/source comparison](../../evidence/realism-01/connector-surface-performance-qa/README.md)
for the actual outputs, comparison boards and reproduction commands. Asset and
allocation checkpoint `dd58325` is committed and pushed; original runtime and
public package bytes remain preserved.

This is a measured sprint checkpoint, not a public release or completion of R26.
The isolated package deliberately reports `publicationEligible: false`. Next,
resolve or bound compositor-repeatability behavior before a release decision,
prepare versioned public assets that preserve all historical URLs, repeat checks
on the actual release package and verify hosted bytes. The allocation target
needs a separate evidence-backed experiment; changing file encoding does not
reduce texture residency. Ordinary-section and full-route gates remain open.

## Recovery and release qualification

The [capture-framing diagnostic](../../evidence/realism-01/connector-surface-recovery/README.md)
resolves the six compositor failures: the original screenshot auto-scroll clipped
its fractional bottom row. Full-visibility framing passes all 16 EN/ZH
desktop/mobile Reset pairs without cropping or changing rendering thresholds.

The [release candidate](../../evidence/realism-01/connector-surface-release/README.md)
adds model/photo retry and context restoration, bundles renderer modules, loads
secondary comparison images on request and uses exact native gzip transport.
The [native RGB residency](../../evidence/realism-01/connector-surface-residency/README.md)
preserves all 67,108,863 native RGB mip bytes. Measured logical peak is
89,478,552 bytes and final desktop storage is 85,592,099 bytes, both below 96 MiB;
physical driver allocation remains unknown.

Final local package `3aef866457a6e1a42f507b570c019a75f1e9f4ef1ba3abcf0332d0c9e068a977`
passes 169 browser checks, all 32 Reset comparisons, 32 original-buffer comparisons
and seven recovered-buffer comparisons. Complete local first-view response size
is 5,100,425 bytes; the 4 MiB target remains open. Source photographs are included
in that count. Exact hosted bytes and the HTTPS walkthrough are the next release
steps; local checks alone do not establish public delivery or human acceptance.

The exact package is now published as Pages commit
`bbd87fbdb6fa764d4f8fbdef3a5a696a1b5b873a`. All 209 hosted files match; 169 hosted
checks and all 64 local/hosted image comparisons pass with strict TLS. Actual
hosted first-view responses are 4,493,752 / 4,493,728 bytes at desktop/mobile
viewports. This closes the bounded functional release and screenshot-repeatability
work. The 4 MiB, ordinary-section, physical-device and full-route gates remain open.
