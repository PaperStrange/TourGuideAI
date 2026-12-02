# Exact surface transport trials · 2 December 2026

Native gzip of the WebP-containing GLB yields **4,036,563 bytes**, with every
decoded GLB byte, texture payload, accessor and scene/material setting preserved.
The browser can use its native `DecompressionStream('gzip')` before passing the
result to the existing official GLTFLoader. Actual browser behavior and complete
first-view transfer remain release checks owned separately from this trial.

| Variant | Model body bytes | Additional decoder | Exact source result |
| --- | ---: | ---: | --- |
| Prior external binary + WebP | 4,601,842 | Existing GLTFLoader | Preserved baseline |
| Native GLB gzip, level 6 | **4,036,563** | Native gzip support | **All bytes and parsed values exact** |
| Native GLB gzip, level 9 | 4,036,584 | Native gzip support | Exact; 21 bytes larger than level 6 |
| Official meshopt TRIANGLES + gzip 9 | 3,823,650 | 29,019 bytes | **Rejected: 42,579 changed index values across 14,193 triangles** |
| Official meshopt ATTRIBUTES / INDICES, external | 3,923,822 | 29,019 bytes | All accessor bytes and scene/material settings exact |
| Same INDICES variant, geometry gzip 9 | 3,869,364 | 29,019 bytes | Exact; geometry must be explicitly decompressed and URL-remapped |
| Separate POSITION / UV layout + INDICES, geometry gzip 9 | 3,868,741 | 29,019 bytes | Exact; only 623 bytes below interleaved variant |

The exact INDICES option totals 3,898,383 bytes including the raw decoder,
138,180 bytes below the simple native-gzip model. It requires additional loader
integration. The level-6 native gzip is retained as the simplest integration
candidate; selection is not a browser or complete-first-view acceptance result.

The separate-layout trial uses the public `VertexLayout.SEPARATE` option, with
12-byte POSITION and 8-byte UV streams. It saves only 623 compressed bytes after
its extra metadata. The interleaved exact option remains the simpler established
layout; both measured outcomes remain retained.

The TRIANGLES codec preserves positions and UVs, but changes the ordered index
bytes. The strict index-identity gate remains failed. That actual compressed
candidate is retained in [rejected/meshopt.glb.gz](rejected/meshopt.glb.gz), with
its original [measurement](meshopt-result.json), so verification can reproduce
the failure. No quantization, vertex reordering or texture resampling was used.

The exact alternative uses NodeIO's generated JSONDocument and official
`MeshoptEncoder.encodeGltfBuffer` / `MeshoptDecoder.decodeGltfBuffer` functions.
Only standard `EXT_meshopt_compression` buffer-view metadata is added. Attribute
stride remains 20 bytes and ordered uint32 index stride remains four bytes;
`INDICES` preserves every original index. No custom GLB parser or binary container
writer is introduced. All final primitive modes remain TRIANGLES.

The [native-gzip report](gzip-result.json), [independent source comparison](independent-source.json),
[INDICES report](sequence/result.json) and [manifest](manifest.json) bind actual
outputs and producer bytes. Portable verification reads all 35 retained files
and five source dependencies, independently decodes both exact variants and the
rejected variant, and tests Node's native `DecompressionStream` round-trip.
The first verifier's Buffer-versus-Uint8Array assertion error is retained under
[attempts/verification-01](attempts/verification-01/result.json); normalizing the
view type preserves strict comparison of every payload byte.

Source imagery and the relative-scale surface are **Irvin Chen / Panoramax
Taiwan, CC BY-SA 4.0**, west of the Kyoto route's starting edge. glTF Transform
4.5.1 and meshoptimizer 1.3.0 are MIT licensed; relevant complete upstream source,
documentation and licenses are retained. Node 24.19.0 provides native zlib gzip.
The [reproduction instructions](../../../tools/connector-surface-transport/README.md)
record dependencies and exact commands.

Navigation, initial photographs, JavaScript, CSS, HTTP overhead and interrupted
requests are additional. The 4 MiB complete-first-view target is not qualified
by a model-only number. None of these encodings reduces GPU texture allocation
or supplies route streaming. Physical-device fluency, the 96 MiB gate, continuous
ground, real-world scale and the full six-sight route remain separate requirements.
