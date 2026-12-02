# Kyoto release QA · local checkpoint · 2 December 2026

The final prepared package passes its local walkthrough and exact image checks.
Hosted verification is pending. The package manifest is
`3aef866457a6e1a42f507b570c019a75f1e9f4ef1ba3abcf0332d0c9e068a977`.

| Check | Actual local result |
| --- | --- |
| Served package files | 208 exact files, plus the package manifest |
| Native browser assertions | 169 pass across desktop/mobile, EN/ZH, touch, drag, keyboard, direct links and recovery |
| Reset redraw comparisons | All 32 full-buffer/compositor comparisons exact across four cameras, two languages and two viewports |
| Original captured appearance | All 32 full-buffer comparisons exact against the original retained baseline |
| Recovered appearance | All seven network-retry, restored-context and fallback buffers exact against the original baseline |
| Complete first-view bodies | 5,099,339 bytes at both viewports |
| Complete first-view HTTP responses | 5,100,425 bytes at both viewports; 4 MiB gate remains open |
| Logical texture/target allocation | 85,592,099 bytes desktop; 70,961,987 bytes mobile; both below 96 MiB, physical allocation unknown |
| Deferred evaluation images | Four comparison images load only after their disclosure is opened |
| Historical content | Previous content bytes retained; original index and manifest archived |

The [final local report](runs/local-03/result.json) includes every request,
native control event, viewport, full-buffer capture, compositor frame and recovery
state. [Independent analysis](runs/local-03/comparison.json) decodes the images
with Pillow and recomputes accounting from raw CDP events. The cold ledger includes
navigation, the bundled module, data, original source photo and complete model.
Request headers and DNS/TCP/TLS costs are excluded; no missing response quantity
is invented. Its six requests completed with no accounting ambiguity.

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

All three actual attempts remain retained:

- `local-01`, package-02: stopped after 150 passing assertions when photo
  reselection after an injected failure timed out. Its executed producer,
  intermediate images and full error are preserved.
- `local-02`, package-03: 169 checks and all 71 independent pixel comparisons pass.
- `local-03`, package-05: final opaque-source certificate and allocation path;
  169 checks and all 71 independent pixel comparisons pass.

Each trial package can be reconstructed from its inventory and
`trial-packages/<run>/bindings.json`. Unchanged files bind the tracked original
or final package; distinct earlier runtime bytes are retained under
`trial-inputs/`. No ignored source download or browser profile is needed for
portable verification. The [manifest](manifest.json) binds 238 files and three
source manifests. [Reproduction instructions](../../../tools/connector-surface-release-qa/README.md)
describe browser and offline checks.

Source photographs and derived surfaces are Irvin Chen / Panoramax Taiwan,
CC BY-SA 4.0. These tests use Chromium/ANGLE SwiftShader. Software rendering,
emulated touch and logical allocation estimates do not establish physical-device
fluency or human realism. The complete 1.35 km walking route and independent
recognition remain separate open milestones.
