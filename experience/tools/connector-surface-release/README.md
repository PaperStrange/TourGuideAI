# Recoverable Kyoto captured-surface release

The release keeps native geometry, UVs, full source resolution, all native mip
pixels, captured colors and four-sample antialiasing. Native gzip transport uses
the official GLTFLoader after `DecompressionStream`; browsers without that API
load the retained external glTF/WebP assets. Source/camera projection references
load only when the diagnostic API is used. Evaluation photographs load when the
user opens their disclosure. The initial source photograph remains included in
first-view accounting.

The viewer has explicit model and photograph retry, preserves the requested
photo when a retry is needed, and restores a lost WebGL context before redrawing.
Capture selection, source photographs, drag/zoom/keyboard controls and guidance
remain available in English and Chinese. A resize during native mip preparation
cannot expand the temporary one-pixel drawing buffer.

The public-API residency helper generates the original full native mip chain in
a one-pixel drawing buffer, retains exact lower RGB levels, deletes the temporary
RGBA texture, then uses an `ExternalTexture` with explicit `SRGB8` storage.
The original source image supplies its unchanged base level. A SHA-256 check of
the actual decoded GLB binds the offline opacity certificate before skipping
redundant base-alpha readback; fallback assets use the full alpha check.
Context restoration re-uploads the original source and retained lower levels.
Logical allocation and unknown physical driver memory remain separate.

From the repository root with the pinned `experience` npm dependencies installed:

```sh
TMPDIR="$PWD/artifacts/realism-01/surface-release/tmp" node experience/tools/connector-surface-release/package.mjs artifacts/realism-01/surface-release/package-N FULL_SOURCE_COMMIT
```

Use a fresh artifact directory. The builder verifies the entire historical
package, preserves every existing content URL, archives its canonical index and
manifest, bundles the pinned Three.js modules and records all resulting hashes.
Current sources, package lock, native transport and residency evidence are bound
in the generated manifest. The source-map is retained for inspection.

Run the separate [release QA](../connector-surface-release-qa/README.md) on that
exact package, with full-frame Reset comparisons, recovery tests and complete
cold-request accounting. After qualification, publish only the scoped preview
folder with the isolated-index publication tool. Verify actual HTTPS files and
the same browser journey before reporting a usable public release. Preserve
failed attempts and the existing independent source/transport/residency evidence.

The complete first-view 4 MiB and ordinary-section 2 MiB targets are not satisfied
by a model-only size. Local software rendering is not physical-device fluency or
human realism acceptance. The captured surface remains a bounded study west of
the approved full Kyoto route, with its original ground/scale/coverage limits.
