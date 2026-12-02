# Lossless surface asset trial · 2 December 2026

The selected external-binary/WebP candidate reduces geometry and texture bodies
from **6,563,792 to 4,601,842 bytes**, saving **1,961,950 bytes (29.89%)**. All
4096 × 4096 decoded atlas pixels and all native geometry/index/UV accessor bytes
remain exact. This is an asset-delivery experiment; the complete first-view and
graphics-allocation gates remain open.

| Measured variant | Asset bodies | Saved against original | Identity result |
| --- | ---: | ---: | --- |
| Published inline glTF + original PNG | 6,563,792 B | — | Preserved baseline |
| External binary + original PNG | 6,048,057 B | 515,735 B | Exact accessors, scene/material semantics and original image bytes |
| **External binary + lossless WebP** | **4,601,842 B** | **1,961,950 B** | **Exact accessors, scene/material semantics and decoded pixels** |
| GLB with embedded lossless WebP | 4,600,940 B | 1,962,852 B | Exact accessors, scene/material semantics and decoded pixels |

GLB saves only another 902 bytes. The selected external resources keep geometry
and texture independently inspectable and cacheable. Neither format is a spatial
streaming solution; these files represent one complete surface study.

| Atlas only | File bytes | Decoded RGB/RGBA |
| --- | ---: | --- |
| Original RGB PNG | 4,498,657 | Source |
| Optimized PNG, compression 9 | 4,380,737 | Exact |
| Lossless WebP, method 6 / quality 100 | 3,052,288 | Exact |

The less effective optimized-PNG result remains in [atlas-result.json](atlas-result.json).
All three measured packaging results and the complete semantic fingerprint are
in [geometry-result.json](geometry-result.json). The selected candidate contains
[surface.gltf](external-webp/surface.gltf), [geometry.bin](external-webp/geometry.bin)
and [atlas-lossless.webp](external-webp/atlas-lossless.webp).

Pillow 12.3.0 / libwebp 1.6.0 decoded the entire opaque source and candidate to
identical RGB and RGBA arrays. glTF Transform 4.5.1 NodeIO reread every candidate
and checked all 37,299 positions, 37,299 UVs and 200,265 indices (66,755 triangles),
their component types, native scene graph/transforms, primitive bindings,
double-sided unlit material and all texture-coordinate/filter/wrap settings.
Only buffer storage is interleaved; no accessor value, triangle order, source
camera metadata or material behavior is changed. WebP requires the declared
`EXT_texture_webp` extension and browser support.

The [manifest](manifest.json) binds 17 retained files and five original source
dependencies. Source package revision is
`e3a57cb817ea14aa7a891be60de37ef8280cf329`. Each record identifies source, date,
rights, location, method, limits and hash. Tool producers, exact dependency lock
and relevant complete upstream source documentation/license are retained.
Original photographs and surface derivatives are credited to **Irvin Chen /
Panoramax Taiwan, CC BY-SA 4.0**. glTF Transform uses the **MIT license**.
The retained installed Pillow 12.3.0 license states **MIT-CMU** and includes the
**BSD-3-Clause** libwebp notice and all other bundled third-party notices.

The native and candidate atlas have no ICC color profile. Actual browser decode,
filtering and rendered output still require separate comparison. These numbers
exclude navigation, application modules, HTTP overhead and interrupted or
prefetched requests. The selected model alone is **4.389 MiB**, exceeding the
4 MiB complete-first-view target before those additional bytes. The WebP file
alone exceeds the 2 MiB section target, and is not a streamed section. Decoded
texture size remains 4096²; graphics memory is unchanged by this encoding.

The original actual runs passed execution and producer equality checks. Portable
verification checks every retained byte, full source/candidate decoded pixels and
selected candidate geometry semantics. Nonselected binary outputs stay ignored;
their recorded outcomes and hashes remain here and their producer commands can
regenerate them. See the [reproduction instructions](../../../tools/connector-surface-performance-assets/README.md).
No browser, physical-device, fresh-participant, floor, metric-scale or full-route
acceptance is claimed by this bundle.
