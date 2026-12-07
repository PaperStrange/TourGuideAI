# R27-D first-view trial · day 1 · 7 December 2026

Task K2 of the [R27 value-test increment](../../../sprints/realism-01/value-test-increment.md):
one lossless reduction of the Kyoto surface's first view, time-boxed to two days,
then (decision D3) one explicit lossy candidate for the user's review if the gap
remains. Tools: [connector-surface-lossless](../../../tools/connector-surface-lossless/README.md).

## Where the bytes are

From the retained hosted QA run (`connector-surface-release-qa/runs/public-01`,
1280 px): the first view is **4,493,752 bytes**, 299,448 over 4 MiB.

| Request | Bytes |
| --- | ---: |
| `model/surface.glb.gz` (already gzip, served as is) | 4,036,563 |
| `surface/source/rank-68.jpg` (initial photograph) | 263,071 |
| `surface-app.js` (gzip on the wire) | 180,850 |
| Data, page and styles | about 9,300 |

Inside the model: one lossless WebP atlas of **3,052,288** bytes and **1,547,040**
bytes of geometry (37,299 vertices of float positions and UVs; 200,265 indices
stored as 32-bit integers).

## Lossless result: the gate cannot close losslessly

Every variant was checked before measuring: every accessor decodes to identical
values, every texture pixel is identical, and every compressed file round-trips.
The projection replaces only the model response in the measured hosted ledger.

| Variant | Compressed model | Saved | Projected first view | 4 MiB |
| --- | ---: | ---: | ---: | --- |
| Released (reference) | 4,036,563 | — | 4,493,752 | fail |
| Same GLB, gzip −9 | 4,022,804 | 13,759 | 4,479,993 | fail |
| Same GLB, zopfli | 3,987,760 | 48,803 | 4,444,949 | fail |
| 16-bit indices, zopfli | **3,985,102** | **51,461** | 4,442,291 | fail |
| WebP re-encoded at maximum effort (Pillow) | — | 0 | — | Pillow's output was not smaller; the atlas is kept |

Not repeated (failed or rejected earlier, per the handover): meshopt TRIANGLES,
S8Delta, separate-attribute meshopt. Not available losslessly: a smaller lossless
atlas codec with browser support. Lossless JPEG recompression of the initial
photograph would save roughly 15–25 KB at most, also far from the gap.

**Best lossless saving: 51,461 bytes, 17% of the 299,448-byte gap.**

## Lossy measurements (day 2 selects one candidate for the user)

Texture re-encoded as lossy WebP (Pillow, method 6), on top of the lossless
16-bit indices and zopfli. These are **measurements only**; nothing lossy is
written as release output or shipped without the user's acceptance (D3).

| WebP quality | Texture | Projected first view | Margin below 4 MiB | PSNR | Mean error | p99 / max channel error | Pixels changed |
| ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| 98 | 1,132,296 | 2,537,980 | 1,656,324 | 41.65 dB | 0.83 | 3 / 132 | 98.6% |
| 95 | 909,782 | 2,319,424 | 1,874,880 | 41.40 dB | 0.89 | 4 / 135 | 99.0% |
| 92 | 685,566 | 2,093,912 | 2,100,392 | 41.12 dB | 0.94 | 5 / 131 | 99.2% |
| 90 | 608,580 | 2,016,557 | 2,177,747 | 40.95 dB | 0.97 | 6 / 136 | 99.3% |
| 85 | 450,814 | 1,856,991 | 2,337,313 | 40.31 dB | 1.07 | 7 / 133 | 99.4% |

Errors are on a 0–255 scale over the decoded RGB atlas. Lossy WebP always halves
colour resolution, which explains peak errors near 130 at sharp colour edges even
at quality 98. Every level saves far more than the gap needs.

**Not measured: near-lossless WebP.** That mode keeps full colour resolution and
bounds each pixel's change; it would likely close the gap with a much smaller
visual change. Pillow does not expose it. Installing `sharp`, which does, was
blocked by the session's permission checks on 7 Dec, so it awaits the user's
decision.

## Day 2 plan (Tue 8 Dec)

Prepare one candidate for the user, with before/after views at the four capture
positions, the full byte ledger and the error statistics above. Every lossy level
also needs the renderer's opaque-source certificate regenerated for the new model
hash. Until the user accepts, the lossless release stays published.

## Retained files

Source: the released `surface.glb.gz`, 4,036,563 bytes, SHA-256
`181d06fd9259a2769b6b732b1d1b7da6ac61e8ee63c4d10dd0a5b234a0e3dd67`
(`connector-surface-release/package/release-20261202/model/`). Photograph and
derived surface: Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `trial.json` | 3,194 | `23a4a1d0e8f02c98fb0227f22f4d78d66aa8dad7a06f3c39b15f3b591b774b4e` |
| `lossy-sweep.json` | 2,072 | `248c8413eefc47017fc1f22af7548bee9971ed0962b2d6b68eb8a609200d0622` |
