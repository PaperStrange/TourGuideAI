# Captured-surface allocation investigation

The trial uses the unchanged published Kyoto package and pinned Three.js 0.186.1.
It compares `preserveDrawingBuffer=true` and `false` through a diagnostic wrapper
around the public canvas `getContext` call. No production source or package is
rewritten. Both contexts retain the same full-resolution captured atlas, normal
mipmaps, four-sample antialiasing, geometry, cameras and bilingual controls.

`browser.mjs` runs fresh desktop Chromium contexts sequentially, observes public
GL object creation/deletion and sized storage calls, captures all four original
camera views through the browser compositor, and exercises twelve native
photo/surface/camera cycles per variant. It also checks native turn/reset and
English/Chinese controls. `compare.py` decodes every screenshot with Pillow and
compares all RGBA pixels. No screenshot receives visual interpretation.

Run from the repository root after restoring the pinned `experience` npm
dependencies and installing Pillow into an ignored task directory:

```sh
node experience/tools/connector-surface-performance-memory/browser.mjs artifacts/realism-01/surface-performance/memory/run-N
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/ground-coverage-delivery/python python experience/tools/connector-surface-performance-memory/compare.py artifacts/realism-01/surface-performance/memory/run-N
```

The browser uses `/usr/bin/chromium`, or `CHROMIUM_PATH`, and sets all temporary
and browser cache/config paths under ignored workspace artifacts. Local server
binding requires the execution environment's network permission. Do not disable
TLS verification. Each run requires a new output directory, preserving failures.
The actual retained run used Chromium 151.0.7922.173 and Pillow 12.3.0.

The initial accepted evidence capture used:

```sh
node experience/tools/connector-surface-performance-memory/audit.mjs capture artifacts/realism-01/surface-performance/memory/run-02
```

Capture refuses to replace an existing manifest. Subsequent verification requires
only committed files and Node; it does not start a browser or fetch dependencies:

```sh
node experience/tools/connector-surface-performance-memory/audit.mjs verify
```

The audit binds the original package, pinned renderer implementation, producers,
actual reports, screenshots, and the first sandbox setup failure. It recomputes
the mip chain and preserves physical-allocation uncertainty. The retained result
establishes no memory-budget improvement; keep current production behavior.
