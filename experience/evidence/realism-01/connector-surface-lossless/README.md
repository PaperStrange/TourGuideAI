# R27-D first-view trial · 7–8 December 2026

**Decision 10 December 2026 (D3): the user rejected the q98 lossy candidate.** The
release stays lossless, and the 4 MiB first-view gate stays open as a known
exception (4,493,752 bytes hosted). The candidate and its measurements below are kept
as the record of what was offered; nothing lossy was published. The lossless 16-bit
index and zopfli savings (51,461 bytes) are also not shipped in R27, because they
don't close the gate and would need a new release QA baseline.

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

## Day 2 · the candidate for the user's decision (8 Dec)

The user did not allow the `sharp` install, so the candidate is the gentlest
measured lossy setting: **WebP quality 98** for the atlas, with the lossless 16-bit
indices and zopfli. It was built as a **review package in ignored artifacts only**
(`candidate.py`), from the K-fixed release package.

| Byte ledger | Released (lossless) | Candidate q98 |
| --- | ---: | ---: |
| Model `surface.glb.gz` | 4,036,563 | **2,080,791** |
| Atlas inside the model | 3,052,288 | 1,132,296 |
| Projected hosted first view | 4,493,752 (fail) | **2,537,980 (pass, 1,656,324 below 4 MiB)** |

Certificate regenerated for the candidate: container
`5173a3cbc9cf4d7511a05757690f3d5309a1935f16f25fdef60a02c59b460109`, decoded RGBA
`e47b01b811981eec9a6562a32732c863b8fa65d756f86175cd25b1fa2056e552`. The packaged
runtime binds the original atlas hash as a constant, so in the candidate copy only
that constant was replaced; the source is unchanged. Both packages loaded without
page errors.

**Rendered before/after** (`capture-views.mjs` and `compare-views.py`): same browser,
1280×900, DPR 1, software WebGL, same camera per view.

| View | PSNR | Mean error | p99 / max channel error | Pixels changed | Changed by more than 8 |
| --- | ---: | ---: | --- | ---: | ---: |
| Position 68 | 55.43 dB | 0.107 | 2 / 17 | 14.6% | 0.03% |
| Position 69 | 55.68 dB | 0.101 | 2 / 17 | 13.9% | 0.02% |
| Position 70 | 58.90 dB | 0.056 | 1 / 17 | 8.8% | 0.01% |
| Position 71 | 59.44 dB | 0.058 | 1 / 10 | 9.4% | 0.00% |
| Close-up at position 70 (zoomed in 10 steps) | 53.45 dB | 0.199 | 2 / 17 | 25.9% | 0.01% |

Each `compare-view-*.png` shows lossless | candidate | absolute difference ×8.
Texture-level peak errors near 130/255 largely disappear on screen, because texture
filtering averages them; the largest visible difference is a faint shift on a small
orange sign at a sharp colour edge.

**Decision needed from the user (D3): accept or reject the q98 candidate.** If
accepted, integration needs:
- the atlas hash constant updated in `connector-surface-residency/external-srgb.mjs`;
- the release package rebuilt with the lossy atlas, including the external glTF fallback;
- the release QA's original-appearance baseline replaced by these measured differences;
- a hosted measurement, before the 4 MiB gate is claimed.

Until then the lossless release stays published. Limits: software rendering at one
resolution; no high-DPR or physical-device views; screenshots were not
interpreted for human acceptance.

## Retained files

Source: the released `surface.glb.gz`, 4,036,563 bytes, SHA-256
`181d06fd9259a2769b6b732b1d1b7da6ac61e8ee63c4d10dd0a5b234a0e3dd67`
(`connector-surface-release/package/release-20261202/model/`). Photograph and
derived surface: Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `trial.json` | 3,194 | `23a4a1d0e8f02c98fb0227f22f4d78d66aa8dad7a06f3c39b15f3b591b774b4e` |
| `lossy-sweep.json` | 2,072 | `248c8413eefc47017fc1f22af7548bee9971ed0962b2d6b68eb8a609200d0622` |
| `candidate-q98.json` | 845 | `755bebbbb26e8a104a4fc39cdc29a4fb9c96ffc8ba68f0a2a4f86caba65aa5c2` |
| `view-comparison.json` | 1,821 | `27b4f1433335ab650c262de90e1ba0369b012206f1fd30bcd6b1f02ea186e3c7` |
| `compare-view-45.png` | 492,422 | `e882c0c210b545aa09d3883d6c2f5764d99d70582693513b327045fe0b372e51` |
| `compare-view-46.png` | 310,247 | `1fedb2ab4c5bd460d256f382afa6493809ae1bd29f8e442d56a7009efe2173e1` |
| `compare-view-47.png` | 297,395 | `544013a5b6b17d106daf6e80802d995731157108651ddfccac00fdd7b02f5b83` |
| `compare-view-48.png` | 467,063 | `bb14384cfa43b3db1f62167e4edfe996ecd9a6ef1f07c19bd2bd2cedd4b6277a` |
| `compare-view-closeup-47.png` | 605,386 | `f429da7388b4a80873e610015a85ad99a4a91045c7b294c24c4cfb936cfc31a6` |
