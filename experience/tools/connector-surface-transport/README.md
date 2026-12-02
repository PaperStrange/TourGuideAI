# Native lossless transport and meshopt identity trials

These producers preserve the original Kyoto source arrays and full-resolution
WebP texture. `trial.mjs` uses official glTF Transform NodeIO serialization and
native Node gzip. `meshopt.mjs` measures the official extension's default
TRIANGLES codec without quantization/reordering; its changed indices remain a
rejected result. `sequence.mjs` uses NodeIO-generated JSONDocument metadata and
official ATTRIBUTES / INDICES codecs to preserve every ordered index byte.
`sequence-separate.mjs` measures the public separate vertex-layout option with
otherwise identical encoding and identity rules.

Restore pinned tool dependencies into ignored artifact locations:

```sh
mkdir -p artifacts/realism-01/surface-release/transport/deps artifacts/realism-01/surface-release/transport/cache artifacts/realism-01/surface-release/transport/tmp
cp experience/evidence/realism-01/connector-surface-transport/dependencies/package.json experience/evidence/realism-01/connector-surface-transport/dependencies/package-lock.json artifacts/realism-01/surface-release/transport/deps/
TMPDIR="$PWD/artifacts/realism-01/surface-release/transport/tmp" npm ci --prefix artifacts/realism-01/surface-release/transport/deps --cache "$PWD/artifacts/realism-01/surface-release/transport/cache" --ignore-scripts --no-audit --no-fund
```

Run from the repository root, with Node 24 and Python available. Verification
requires only tracked evidence plus the documented Node dependencies:

```sh
PYTHONDONTWRITEBYTECODE=1 python experience/tools/connector-surface-transport/retain.py verify
node experience/tools/connector-surface-transport/verify.mjs artifacts/realism-01/surface-release/transport/deps
```

The Node verifier accepts an optional clean-checkout root after the dependencies
argument. It checks complete native array bytes, texture payload, sampler/material
state, scene topology, gzip round-trips and actual rejected-index differences.
Node's native DecompressionStream is checked separately from native gunzip.
Neither supplies actual browser appearance or performance acceptance.

Reproduce the four original trials using fresh output directories:

```sh
node experience/tools/connector-surface-transport/trial.mjs artifacts/realism-01/surface-release/transport/deps experience/evidence/realism-01/connector-surface-performance-assets/external-webp/surface.gltf artifacts/realism-01/surface-release/transport/gzip-N
node experience/tools/connector-surface-transport/meshopt.mjs artifacts/realism-01/surface-release/transport/deps experience/evidence/realism-01/connector-surface-performance-assets/external-webp/surface.gltf artifacts/realism-01/surface-release/transport/meshopt-N
node experience/tools/connector-surface-transport/sequence.mjs artifacts/realism-01/surface-release/transport/deps experience/evidence/realism-01/connector-surface-performance-assets/external-webp/surface.gltf artifacts/realism-01/surface-release/transport/sequence-N
node experience/tools/connector-surface-transport/sequence-separate.mjs artifacts/realism-01/surface-release/transport/deps experience/evidence/realism-01/connector-surface-performance-assets/external-webp/surface.gltf artifacts/realism-01/surface-release/transport/sequence-separate-N
```

`retain.py` captures the original runs and their producers. Its guarded refresh
also preserves the first verifier and prior manifest; a subclass mismatch in a
strict payload assertion was corrected by comparing normalized byte views.
Historical nonselected gzip files remain ignored, while their actual hashes and
sizes remain in the reports. The rejected meshopt candidate is retained and
decoded again by verification.

For static hosting, a `.gz` filename does not imply a Content-Encoding response.
The simple candidate needs an explicit fetch, native gzip decompression and
official GLTFLoader `parseAsync`. The smaller INDICES option also needs its
official MeshoptDecoder and decompressed buffer URL mapping. Preserve exact
response accounting, cancellation/recovery and native controls in either release.
Source attribution remains Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0; tool
licenses and source limitations remain in the retained evidence.
