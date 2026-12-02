# Native sRGB mip transfer and residency

This bounded investigation preserves the original 4096² captured atlas, all
geometry and UV values, thirteen native mip levels, four-sample antialiasing and
final canvas resolution. It uses public WebGL2 and Three.js `ExternalTexture`,
`getContext()` and `resetState()` APIs. It does not change the scene shader.

The direct `SRGB8` mip-generation probe fails with `INVALID_OPERATION`, because
the tested format is not color-renderable. The working approach generates the
original mip chain in `SRGB8_ALPHA8`, checks/readbacks the RGB values, releases
that temporary texture, and uploads those exact levels to `SRGB8`. Rendering
then uses the documented external-texture API. The temporary drawing buffer is
1×1 before any visible 3D frame; the visible frame uses the original dimensions.

`external-srgb.mjs` owns its raw GL texture and lower-level CPU arrays. Call
`contextLost()` when the context is lost, then `restore()` after Three restores
its context, before rendering. Call `dispose()` during final scene cleanup.
Physical driver storage is unknown even when the logical storage budget passes.

The helper yields between 128-row readback blocks. Native generation/upload waits
use public GPU fences with zero-timeout polling on animation frames and a 30 s
deadline. A verified opaque-source certificate can skip the base-level alpha
readback: the caller must verify the actual loaded container's SHA-256 before
passing `verifiedOpaqueSource`. The certificate must identify the exact image
object, 4096² dimensions, opacity, container hash and the retained source's decoded
RGBA hash. Without that certificate, every base alpha is checked. Diagnostic
`retainBaseForVerification=true` always checks and retains all thirteen levels.

The retained prototype comparisons predate the later scheduling/certificate
integration; they prove the native conversion and measured allocation. The final
runtime integration needs its separate browser, lifecycle and release checks.
No speed claim follows from the earlier exploratory timings.

Reproduce the API probe and UV audit from the repository root:

```sh
node experience/tools/connector-surface-residency/format-probe.mjs artifacts/realism-01/surface-release/memory/format-N
node experience/tools/connector-surface-residency/inspect-atlas.mjs artifacts/realism-01/surface-performance/assets/deps artifacts/realism-01/surface-release/memory/uv-N
```

The UV tool uses pinned glTF Transform 4.5.1 NodeIO. The format probe uses installed
Chromium and the repository's Playwright dependency. Each run requires a new
ignored output directory. Browser and cache directories stay under workspace
artifacts. The local server needs network permission; no TLS bypass is used.

Prepare an experiment package by copying the original committed package, then
the two complete experiment modules; production evidence stays unchanged:

```sh
mkdir -p artifacts/realism-01/surface-release/memory/native-rgb-N
cp -a experience/evidence/realism-01/connector-surface-review/package artifacts/realism-01/surface-release/memory/native-rgb-N/package
cp experience/tools/connector-surface-residency/surface-app.js experience/tools/connector-surface-residency/external-srgb.mjs artifacts/realism-01/surface-release/memory/native-rgb-N/package/
node experience/tools/connector-surface-residency/compare-browser.mjs artifacts/realism-01/surface-release/memory/compare-N artifacts/realism-01/surface-release/memory/native-rgb-N/package --verify-mips
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/ground-coverage-delivery/python python experience/tools/connector-surface-residency/compare-pixels.py artifacts/realism-01/surface-release/memory/compare-N
```

The copied package manifest still identifies the preserved baseline; it is not a
new publishable package manifest. The trial's own evidence binds its actual
module overrides. Run browser comparisons sequentially. All screenshots are
fully scrolled into view and compared numerically, without visual grading.

The initial retained bundle is assembled once from `format-01`, `uv-01`,
`compare-01` (MIME setup failure), `compare-02` (all native mip bytes), and
`compare-03` (production-sized CPU retention and GL storage accounting):

```sh
node experience/tools/connector-surface-residency/retain.mjs capture
node experience/tools/connector-surface-residency/retain.mjs verify
```

Offline verification needs only Node and committed files. Recomputing all
screenshot pixels additionally needs Pillow 12.3.0. Upstream reference download
hashes and rights, immutable source dependencies, complete trial producers and
actual failures are recorded with the evidence.
