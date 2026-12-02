# Kyoto release QA · published and verified · 2 December 2026

The [published preview](https://paperstrange.github.io/TourGuideAI/previews/kyoto-source-review/)
passes both the local and actual HTTPS walkthroughs and exact image checks.
The package manifest is
`3aef866457a6e1a42f507b570c019a75f1e9f4ef1ba3abcf0332d0c9e068a977`.

| Check | Actual result |
| --- | --- |
| Served package files | 208 exact files, plus the package manifest, in each run |
| Native browser assertions | 169 local and 169 hosted pass across desktop/mobile, EN/ZH, touch, drag, keyboard, direct links and recovery |
| Reset redraw comparisons | All 32 full-buffer/compositor comparisons exact in each run across four cameras, two languages and two viewports |
| Original captured appearance | All 32 full-buffer comparisons exact against the original retained baseline in each run |
| Recovered appearance | All seven network-retry, restored-context and fallback buffers exact against the original baseline in each run |
| Local versus hosted output | All 64 corresponding full-buffer/compositor PNG arrays exact |
| Complete first-view bodies | Local 5,099,339 bytes; hosted 4,489,757 bytes, both viewports |
| Complete first-view HTTP responses | Local 5,100,425 bytes; hosted 4,493,752 desktop / 4,493,728 mobile; 4 MiB gate remains open |
| Logical texture/target allocation | 85,592,099 bytes desktop; 70,961,987 bytes mobile; both below 96 MiB, physical allocation unknown |
| Deferred evaluation images | Four comparison images load only after their disclosure is opened |
| Historical content | Previous content bytes retained; original index and manifest archived |

The [final local report](runs/local-03/result.json) and
[actual HTTPS report](runs/public-01/result.json) include every request,
native control event, viewport, full-buffer capture, compositor frame and recovery
state. Independent [local analysis](runs/local-03/comparison.json) and
[hosted analysis](runs/public-01/comparison.json) decode the images
with Pillow and recomputes accounting from raw CDP events. The cold ledger includes
navigation, the bundled module, data, original source photo and complete model.
Request headers and DNS/TCP/TLS costs are excluded; no missing response quantity
is invented. Both six-request cold loads completed without accounting ambiguity.
The hosted run uses actual HTTP compression, while the local server sends
uncompressed modules; their difference is not a separate code-change benchmark.
TLS verification remained enabled using the task-local trust configuration.

The earlier compositor bottom-row failure is addressed by verified capture
framing: the entire rounded canvas rectangle is inside the viewport before the
normal screenshot, with camera and draw count unchanged. No cropping, pixel
tolerance or runtime CSS change hides a difference. All native buffers remain
760 × 760 desktop and 347 × 347 mobile. No screenshot was interpreted visually.

The walkthrough intentionally fails the initial photograph, model load and a
later photograph, then uses the visible retry controls. It confirms the requested
capture returns, previous views remain usable and stale error messages disappear.
It also loses and restores a real WebGL context, verifies restored pixels and
controls, and exercises the uncompressed fallback with decompression support
disabled by the test.

All four actual attempts remain retained:

- `local-01`, package-02: stopped after 150 passing assertions when photo
  reselection after an injected failure timed out. Its executed producer,
  intermediate images and full error are preserved.
- `local-02`, package-03: 169 checks and all 71 independent pixel comparisons pass.
- `local-03`, package-05: final opaque-source certificate and allocation path;
  169 checks and all 71 independent pixel comparisons pass.
- `public-01`, package-05: actual canonical GitHub Pages entry; 169 checks and all
  71 independent pixel comparisons pass. All 64 matched local/hosted captures
  are independently compared again by the portable verifier.

Each trial package can be reconstructed from its inventory and
`trial-packages/<run>/bindings.json`. Unchanged files bind the tracked original
or final package; distinct earlier runtime bytes are retained under
`trial-inputs/`. No ignored source download or browser profile is needed for
portable verification. The [manifest](manifest.json) binds 316 files and three
source manifests. [Reproduction instructions](../../../tools/connector-surface-release-qa/README.md)
describe browser and offline checks.

Source photographs and derived surfaces are Irvin Chen / Panoramax Taiwan,
CC BY-SA 4.0. These tests use Chromium/ANGLE SwiftShader. Software rendering,
emulated touch and logical allocation estimates do not establish physical-device
fluency or human realism. The complete 1.35 km walking route and independent
recognition remain separate open milestones.
