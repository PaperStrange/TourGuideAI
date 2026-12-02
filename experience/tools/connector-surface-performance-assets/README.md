# Lossless Kyoto surface delivery trial

This tool measures lossless transfer variants for the published four-camera Kyoto
surface. It preserves the original 4096-pixel atlas, all accessor bytes, native
coordinates and material/sampler semantics. It uses Pillow 12.3.0 with libwebp
1.6.0 and glTF Transform 4.5.1 NodeIO. No custom glTF/GLB parser, quantization,
decimation, vertex reordering or image resampling is used. NodeIO interleaves
position/UV buffer storage; decoded accessor bytes remain identical.

The [retained result](../../evidence/realism-01/connector-surface-performance-assets/README.md)
contains the selected external WebP candidate, both measured atlas outcomes and
all three packaging outcomes. Original images and surface remain credited to
Irvin Chen / Panoramax Taiwan under CC BY-SA 4.0. glTF Transform uses the MIT
license. WebP is declared through required `EXT_texture_webp`; there is no PNG
fallback in the selected asset. Actual browser decoding and rendering need their
own comparison before publication.

Use ignored task directories for dependencies, caches and temporary files. Install
Python dependencies from [requirements.txt](requirements.txt) into an ignored
target; the current environment reuses the pinned Pillow installation at
`artifacts/realism-01/ground-coverage-delivery/python`. Restore Node dependencies
from the retained npm lock:

```sh
mkdir -p artifacts/realism-01/surface-performance/assets/deps artifacts/realism-01/surface-performance/assets/cache artifacts/realism-01/surface-performance/assets/tmp
cp experience/evidence/realism-01/connector-surface-performance-assets/dependencies/package.json experience/evidence/realism-01/connector-surface-performance-assets/dependencies/package-lock.json artifacts/realism-01/surface-performance/assets/deps/
TMPDIR="$PWD/artifacts/realism-01/surface-performance/assets/tmp" npm ci --prefix artifacts/realism-01/surface-performance/assets/deps --cache "$PWD/artifacts/realism-01/surface-performance/assets/cache" --ignore-scripts --no-audit --no-fund
```

Portable verification from committed bytes, with dependencies installed:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/ground-coverage-delivery/python python experience/tools/connector-surface-performance-assets/retain.py verify
node experience/tools/connector-surface-performance-assets/geometry.mjs verify-selected artifacts/realism-01/surface-performance/assets/deps experience/evidence/realism-01/connector-surface-review/package/surface/model/scene_textured.gltf experience/evidence/realism-01/connector-surface-performance-assets/external-webp/atlas-lossless.webp experience/evidence/realism-01/connector-surface-performance-assets
```

The first command verifies source/dependency hashes, every retained file, full
source/candidate RGBA pixels and recorded byte arithmetic. The second rereads the
native and selected candidate through NodeIO, comparing every position, UV and
index value by exact typed-array hash, counts/types, scene graph, transforms,
primitive/material bindings, double-sided unlit shading and texture settings.
These producer checks are complemented by separate independent/browser QA.

Reproduce all original experiments into new run directories:

```sh
TMPDIR="$PWD/artifacts/realism-01/surface-performance/assets/tmp" PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/ground-coverage-delivery/python python experience/tools/connector-surface-performance-assets/atlas.py run experience/evidence/realism-01/connector-surface-review/package/surface/model/scene_textured_0.png artifacts/realism-01/surface-performance/assets/atlas-new
node experience/tools/connector-surface-performance-assets/geometry.mjs run artifacts/realism-01/surface-performance/assets/deps experience/evidence/realism-01/connector-surface-review/package/surface/model/scene_textured.gltf artifacts/realism-01/surface-performance/assets/atlas-new/atlas-lossless.webp artifacts/realism-01/surface-performance/assets/geometry-new
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/ground-coverage-delivery/python python experience/tools/connector-surface-performance-assets/atlas.py verify experience/evidence/realism-01/connector-surface-review/package/surface/model/scene_textured_0.png artifacts/realism-01/surface-performance/assets/atlas-new/atlas-result.json
node experience/tools/connector-surface-performance-assets/geometry.mjs verify artifacts/realism-01/surface-performance/assets/deps experience/evidence/realism-01/connector-surface-review/package/surface/model/scene_textured.gltf artifacts/realism-01/surface-performance/assets/atlas-new/atlas-lossless.webp artifacts/realism-01/surface-performance/assets/geometry-new
```

The original actual run directories are `atlas-01` and `geometry-01`. No trial
failed execution or equality checks. None meets the complete first-3D-view budget:
even the smallest asset alone exceeds 4 MiB. Nonselected output binaries stay
ignored; their actual measurements and hashes remain in the retained reports.
Regeneration checks their pixels, semantics and measured byte counts, while
timestamps and execution duration naturally change.

`retain.py retain` packages the original measured runs into a new evidence
directory and refuses to replace an existing bundle. The selected external
candidate saves 1,961,950 bytes; download compression leaves texture dimensions
and GPU texture allocation unchanged. Full navigation transfer, cancellation,
prefetch, actual browser appearance and physical-device latency are separate
measurements. The 1.35 km route, ground, scale and human acceptance remain open.
