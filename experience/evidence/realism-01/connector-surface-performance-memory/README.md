# Kyoto surface allocation trial · 2 December 2026

Changing `preserveDrawingBuffer` to `false` preserved all four tested camera
screenshots exactly, but **did not demonstrate a memory reduction**. The current
runtime remains the baseline. Both variants passed thirteen checks and preserved
the full-resolution atlas, mipmaps, four-sample antialiasing and EN/ZH controls.

| Observation | Preserved buffer | Discardable buffer |
| --- | --- | --- |
| Four matched compositor views | Baseline | Zero differing pixels or channels |
| Actual atlas storage request | `SRGB8_ALPHA8`, 4096 × 4096, 13 levels | Identical |
| Atlas logical storage | 89,478,484 bytes | Identical |
| Default-framebuffer attachment estimate | 18,483,200 bytes | Identical |
| Prior atlas + attachment estimate | 107,961,684 bytes / 102.96 MiB | Identical |
| Four renderer placeholder textures | Nine RGBA8 texels, 36 additional logical bytes derived from pinned source | Identical constructor and observed object count |
| Corrected logical estimate | **107,961,720 bytes**, above 96 MiB | Identical |
| Twelve photo/surface/camera cycles | No added GL storage or live objects | Same |
| Page, HTTP and observed GL errors | Zero | Zero |

The five observed live GL textures comprise one atlas and four renderer
placeholders. The three GL framebuffer objects originate from the renderer's
scratch/source/destination constructor allocation; their count alone does not
establish three populated render targets. Original material disposal and camera
control disposal already exist. No leak appeared in these bounded cycles;
discarding the still-used atlas on each photo switch would require re-upload.

The pinned renderer's internal-format selection has no automatic unsigned-byte
RGB sized-format branch. Its complete color-space verification function explicitly
requires `RGBAFormat` and `UnsignedByteType` for ordinary uncompressed sRGB.
Consequently, an RGB/SRGB8 replacement is **not qualified as a supported drop-in**.
This is a source-contract finding, not a claim that an unperformed runtime trial
failed. Private renderer patches and suppressed warnings are not proposed.

Reducing resolution, omitting mipmaps or reducing antialiasing changes sampling
quality and is excluded from this lossless iteration. Lossless file compression
can reduce transport while leaving this atlas allocation unchanged. A future
residency experiment would first need measured visible-atlas coverage, correct
border/mip sampling and matched-camera output before claiming a memory benefit.

The [browser report](browser/result.json), [all-pixel comparison](browser/pixel-comparison.json)
and [source-bound findings](findings.json) retain the observations. Eight screenshots
are included without visual grading. The [attempt index](attempts/index.json)
preserves the first run's local-listener sandbox failure separately from the
completed rendering trial. [Reproduction and offline verification](../../../tools/connector-surface-performance-memory/README.md)
use the unchanged committed package and pinned dependencies.

Source photographs and derived surfaces are Irvin Chen / Panoramax Taiwan,
CC BY-SA 4.0, from the Kyoto Shijō–Karasuma study west of the route start. Three.js
is MIT licensed. The source package identity, date, location, rights, method,
limitations, file hashes and upstream dependencies are in [the manifest](manifest.json).

This is one desktop viewport on Chromium/SwiftShader. Physical driver padding,
backing buffers, compositor storage, memory-pressure behavior and physical-device
fluency remain unknown. Instrumentation is not a latency benchmark. The 96 MiB
gate and complete 1.35 km / six-sight route remain open; no production changes or
human/visual acceptance are claimed.
