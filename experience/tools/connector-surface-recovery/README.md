# Full-visibility screenshot diagnosis

The diagnostic uses the unchanged committed Kyoto surface package. It records
DOM bounds, scroll positions, computed dimensions and source-camera state before
and after every full-element screenshot. Native selection and Reset produce
distinct draws; no renderer endpoint substitutes for user input.

`probe.mjs` runs the original capture policy and a centered full-visibility policy
sequentially, for four views, English/Chinese, 1280 × 900 and 375 × 812 viewports.
Both compositor PNGs and complete drawing-buffer PNGs are retained. It sets browser
temporary/cache paths under ignored workspace artifacts. Use a fresh run directory
and the existing Playwright/system Chromium setup:

```sh
node experience/tools/connector-surface-recovery/probe.mjs artifacts/realism-01/surface-recovery/probe-N
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/ground-coverage-delivery/python python experience/tools/connector-surface-recovery/analyze.py artifacts/realism-01/surface-recovery/probe-N
```

The first historical diagnostic's executed producer is retained separately. It
tested original CSS, absolute positioning and square edges. Its failures must
remain historical evidence; the current producer applies no CSS mutation.

Portable verification uses only tracked data plus NumPy/Pillow. The recorded
environment uses NumPy 2.5.4 and Pillow 12.3.0:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/ground-coverage-delivery/python python experience/tools/connector-surface-recovery/audit.py verify
```

The verifier independently decodes all retained PNGs, recomputes every differing
pixel and rectangle, checks full visibility, unchanged camera/draw state, distinct
Reset draws and all original/centered drawing buffers. It hashes the source package,
runtime, prior QA evidence and producers. `--root` accepts an isolated checkout.
`audit.py retain` packages the two original completed diagnostic runs once and
refuses to replace a retained manifest. No production changes or Git actions are
performed by these tools.
