# Independent captured-surface performance QA

This tool owns the independent comparison of the original Kyoto surface package
and the isolated lossless WebP/external-buffer candidate. It does not modify the
viewer, source geometry, lighting or publication branch. Browser comparisons run
sequentially in fresh contexts with cache disabled and native trusted controls.

From the repository root, with the existing experience npm dependencies and
system Chromium available:

```sh
node experience/tools/connector-surface-performance-qa/browser.mjs experience/evidence/realism-01/connector-surface-review/package artifacts/realism-01/surface-performance/candidate-01 artifacts/realism-01/surface-performance/qa/browser-N
```

Use a fresh output directory for every attempt. The harness sets browser temporary
and cache directories under ignored `artifacts/`. It records cold navigation,
modules, early lazy images, model assets and cancelled requests before the complete
first-view boundary. Finished requests use CDP's final encoded-response total.
A CDP-failed stream can still have a complete ResourceTiming body; when its body
matches Content-Length and exact HTTP headers are observed, those quantities are
reported separately and combined with an explicit method. Otherwise the row is
only a lower bound. The initial CDP response prefix is never assumed to contain
headers alone. Request headers and DNS/TCP/TLS overhead remain excluded.

Each of four source cameras is captured before and after a trusted Reset redraw,
at desktop and mobile viewports. Full drawing-buffer PNGs and compositor element
screenshots have separate comparisons. These can have different dimensions.
No screenshot receives visual interpretation or human realism acceptance.

Independent source decoding uses the recorded glTF Transform 4.5.1 dependencies
installed according to the [asset tool instructions](../connector-surface-performance-assets/README.md):

```sh
node experience/tools/connector-surface-performance-qa/source.mjs artifacts/realism-01/surface-performance/assets/deps experience/evidence/realism-01/connector-surface-review/package/surface/model/scene_textured.gltf experience/evidence/realism-01/connector-surface-performance-assets/external-webp/surface.gltf artifacts/realism-01/surface-performance/qa/source-result.json
```

`analyze.py` and `verify.py` require NumPy and Pillow with WebP support. The
retained environment used NumPy 2.5.4 and Pillow 12.3.0. With those imports
available, portable verification needs only tracked files:

```sh
PYTHONDONTWRITEBYTECODE=1 python experience/tools/connector-surface-performance-qa/verify.py
```

The verifier rechecks all retained hashes, the complete baseline inventory, the
candidate inventory against retained assets and unchanged baseline files, every
matched/repeated pixel comparison and every first-view byte sum. Historical failed
and superseded runs remain included. Repeating the native glTF decode additionally
requires the documented Node dependencies; its input files are tracked.

The [result table](../../evidence/realism-01/connector-surface-performance-qa/README.md)
keeps the six compositor repeat failures and unmet performance gates explicit.
