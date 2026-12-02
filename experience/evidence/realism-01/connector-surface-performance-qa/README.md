# Independent lossless-candidate checks · 2 December 2026

The isolated candidate preserves all source pixels and geometry, and its rendered
output matches the original at the four tested cameras. Its complete first-view
HTTP response size is **18.36% lower** in this local uncompressed test. The
4 MiB first-view target still fails. No candidate was published by this trial.

| Measurement | Original | Candidate | Boundary |
| --- | ---: | ---: | --- |
| Complete first-view body bytes | 10,681,607 | 8,719,691 | Cold page, modules, early lazy images and complete model; same result at both viewports |
| Complete first-view response bytes | 10,684,668 | 8,722,943 | Body plus observed HTTP response overhead; request headers and transport overhead excluded |
| HTTP response overhead | 3,061 | 3,252 | Additional external binary request is counted |
| 4 MiB first-view budget | Fail | Fail | Full first view; not photo-only or model-only |
| Source accessor bytes | 1,547,040 | Exact | Independent native glTF decoding; all 66,755 triangles, UVs, topology and sampler/material values retained |
| Full-resolution texture | 4096 × 4096 PNG | Exact decoded RGBA | Independent Pillow decode of lossless WebP |
| Matched image comparisons | 32 total | All exact | 16 full drawing-buffer and 16 compositor comparisons across both viewports and captures |
| Full-buffer Reset redraws | 16 comparisons | All exact | Actual trusted Reset caused another draw at the same camera |
| Compositor Reset redraws | 16 comparisons | Six failures retained | Desktop ranks 69–71 fail identically in original and candidate |
| Native/browser assertions | 102 | Pass | Four cases cover explicit loading, source cameras, turn/drag/zoom, keyboard, photo return, Reset, EN/ZH and layout |

Full drawing buffers are 760 × 760 desktop and 347 × 347 mobile. Compositor
captures have their own element bounds. The six repeat failures each affect
754 pixels / 2,262 RGB channels, with maximum channel difference 46. Their exact
changed rectangle is x=2–755, y=758 in a 758 × 759 compositor capture. These
differences occupy its bottom row; no visual cause is claimed. Full drawing
buffers remain exact and the matched original/candidate compositor outputs are
also exact. Absolute compositor repeatability remains unqualified.

The final candidate desktop run records two CDP `net::ERR_ABORTED` events after
the glTF and binary streams supplied complete ResourceTiming bodies. Those rows
retain both the failed CDP observations and the complete body plus exact observed
header text accounting. The fully rendered native triangle count, body lengths
and source identities are separately checked. No aborted request is silently
omitted or counted twice. The [final report](runs/browser-04/result.json) includes
every request and its accounting method.

The ledger also exposes work beyond model download: 1,162,107 body bytes of
reserved-view comparison images are requested before the first-view boundary.
The six vendored rendering modules total 2,328,457 bytes. These actual requests
remain included even though the initial photograph-only report excluded later
loads. They identify possible follow-up work, without demonstrating a new gain.

Evidence:

- [Independent image/transfer recomputation](comparison.json).
- [Independent native geometry and sampling checks](source-result.json).
- [Final browser report](runs/browser-04/result.json) and its retained full-frame
  PNGs; [candidate inventory](candidate/package-manifest.json) binds the actual
  tested bytes, including unchanged runtime and all three derivative assets.
- Earlier actual attempts remain under `runs/`: browser-01 failed to bind a local
  server in the sandbox; browser-02 stopped on an overly strict all-streams-finished
  assertion; browser-03 measured duplicate reads without Reset and used an
  original-only lazy-asset prefix. Browser-04 fixes those measurement limitations.
  Historical JSON is stored losslessly as gzip with its executed driver and images.
- [Producers and reproduction](../../../tools/connector-surface-performance-qa/README.md).

The [manifest](manifest.json) binds 146 files and two source manifests; portable
verification checks 197 baseline files and 200 candidate files without ignored
source downloads or browser profiles. Original sources are Irvin Chen / Panoramax
Taiwan, CC BY-SA 4.0. This is local HTTP with Chromium/ANGLE SwiftShader, not a
hosted performance run or physical-device test. Compression does not reduce the
full-resolution texture allocation. Human realism, independent place discovery,
the 96 MiB allocation gate and the complete Kyoto walking route remain open.
