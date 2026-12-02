# Recoverable Kyoto surface demo · 2 December 2026

The release preserves native geometry, captured colors, full 4096² resolution,
all thirteen native mip levels and four-sample antialiasing. It adds explicit
model/photo retry and graphics-context recovery, defers secondary comparison
images until opened, and reduces initial metadata and model transfer.

| Local qualification | Actual result |
| --- | --- |
| Ordinary controls and recovery | 169 passing checks across English/Chinese and desktop/mobile viewports |
| Reset screenshots | All 32 full-buffer/compositor comparisons exact after verified full-visibility framing |
| Original captured appearance | All 32 native-buffer comparisons exact against the original baseline |
| Model/photo retry, context restoration and fallback | Seven recovered buffers match the original exactly |
| Complete first-view response bytes | 5,100,425, including the initial photograph, modules and complete model; 4 MiB remains open |
| Logical texture/target allocation | 85,592,099 bytes desktop; 70,961,987 mobile viewport; physical allocation unknown |
| Historical package | All existing content URLs preserved; previous index and manifest archived |

The [independent QA](../connector-surface-release-qa/README.md) retains actual
attempts, complete request ledgers, full images and numerical recomputation.
[Screenshot diagnosis](../connector-surface-recovery/README.md) explains and
reproduces the old bottom-row clipping failures. No crop or relaxed tolerance
was used. The [transport](../connector-surface-transport/README.md) and
[native-mip residency](../connector-surface-residency/README.md) studies retain
source equality, measured allocations and rejected alternatives.

The exact tested package manifest is
`3aef866457a6e1a42f507b570c019a75f1e9f4ef1ba3abcf0332d0c9e068a977`.
Its 208 content files plus manifest are retained under [package/](package/package-manifest.json).
Publication and exact HTTPS verification follow this source checkpoint; local
qualification alone does not establish a hosted release. This record will retain
the actual publication receipts after the hosted walkthrough.

The fixed source is Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0, west of the
approved Kyoto route start. Three.js 0.186.1 is MIT licensed. The package and
evidence manifests bind source, dates, rights, location, method, limitations and
hashes; [the tool instructions](../../../tools/connector-surface-release/README.md)
describe reproduction. Browser profiles and raw caches remain ignored.

Software rendering is not physical-device latency or human realism acceptance.
The complete first-view and ordinary-section targets, measured route ground,
real-world scale and full 1.35 km / six-sight route remain separate requirements.
