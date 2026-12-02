# Recoverable Kyoto surface demo · 2 December 2026

The release preserves native geometry, captured colors, full 4096² resolution,
all thirteen native mip levels and four-sample antialiasing. It adds explicit
model/photo retry and graphics-context recovery, defers secondary comparison
images until opened, and reduces initial metadata and model transfer.

| Release qualification | Actual result |
| --- | --- |
| Ordinary controls and recovery | 169 local and 169 hosted checks pass across English/Chinese and desktop/mobile viewports |
| Reset screenshots | All 32 full-buffer/compositor comparisons exact after verified full-visibility framing |
| Original captured appearance | All 32 native-buffer comparisons exact against the original baseline |
| Model/photo retry, context restoration and fallback | Seven recovered buffers match the original exactly |
| Complete first-view response bytes | 5,100,425, including the initial photograph, modules and complete model; 4 MiB remains open |
| Logical texture/target allocation | 85,592,099 bytes desktop; 70,961,987 mobile viewport; physical allocation unknown |
| Historical package | All existing content URLs preserved; previous index and manifest archived |
| Exact public bytes | All 209 files match the tested package, including the manifest |
| Local/hosted rendering | All 64 full-buffer/compositor comparisons exact |
| Complete hosted first view | 4,493,752 bytes desktop / 4,493,728 mobile; 4 MiB remains open |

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
The [live demo](https://paperstrange.github.io/TourGuideAI/previews/kyoto-source-review/)
is published from exact source `c1040299f8d30ff8f1c3f7ca98e2d76928b830bf`,
Pages commit `bbd87fbdb6fa764d4f8fbdef3a5a696a1b5b873a` and tree
`ea28d4502b28d13482bd8d787e20989cbb405288`. The
[source binding](receipts/publication/source-commit.json),
[publication audit](receipts/publication/prepared-01/audit.json),
[successful build](receipts/publication/build-02.json) and
[209-file HTTPS verification](receipts/publication/https-bytes.json) retain exact
identities. Strict-TLS browser checks use the actual canonical HTTPS entry and
verify the same controls, links, recovery paths and complete view. The 196 older
content files keep their bytes; the previous index/manifest are also archived.

The fixed source is Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0, west of the
approved Kyoto route start. Three.js 0.186.1 is MIT licensed. The package and
evidence manifests bind source, dates, rights, location, method, limitations and
hashes; [the tool instructions](../../../tools/connector-surface-release/README.md)
describe reproduction. Browser profiles and raw caches remain ignored.

Allocation and image results use the tested desktop/mobile viewports at DPR 1.
Software rendering is not physical-device latency or human realism acceptance.
The complete first-view and ordinary-section targets, measured route ground,
real-world scale and full 1.35 km / six-sight route remain separate requirements.
