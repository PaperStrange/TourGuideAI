# Independent Kyoto surface release checks

This harness checks an actual prepared package locally and at its HTTPS preview.
It uses the same native controls and image comparison method in both runs. It
preserves the earlier R26 failures and uses a measured framing correction for
compositor captures: center the complete canvas, assert its rounded bounds fit
inside the viewport, and confirm neither camera nor render state changed. No
cropping, pixel tolerance or runtime CSS change hides the earlier bottom-row
failure.

With the existing experience npm dependencies and system Chromium installed,
start a local run from the repository root:

```sh
node experience/tools/connector-surface-release-qa/browser.mjs EXPECTED_PACKAGE LOCAL_PACKAGE artifacts/realism-01/surface-release/qa/local-N
```

The package manifest must identify `dataPath`, `runtimePath` and
`historyArchive.indexPath` / `historyArchive.manifestPath`. Every package file is
read and hashed before interaction tests, in a separate browser context. The
prior package's content paths must retain their original bytes, with its index
and manifest archived. Every visible evidence link must return 200 with the
expected bytes. Profiles and temporary files stay under ignored `artifacts/`.

The walkthrough measures cold navigation through the complete first source view
before later actions. It includes all observed HTTP requests, navigation,
modules, model data and cancelled streams. The request ledger distinguishes CDP
final totals, exact complete body/header reconstruction and incomplete lower
bounds. HTTP/2 may omit raw header text; the harness never invents it. Request
headers and DNS/TCP/TLS overhead remain excluded. A first-view budget cannot pass
when required response accounting remains incomplete.

Tests cover four capture cameras in English and Chinese at desktop and mobile
viewports, trusted Reset redraws, drag/keyboard/zoom, mobile touch, explicit
comparison-image loading, direct Chinese entry, network retry, failed photo
selection and recovery, real WebGL context loss/restoration and the uncompressed
fallback when decompression support is disabled by the test.

For HTTPS through the managed environment proxy, prepare task-local NSS trust
once and run with the isolated wrapper. These commands preserve the existing
managed CA and keep TLS verification enabled:

```sh
PYTHONDONTWRITEBYTECODE=1 python experience/tools/connector-surface-release-qa/prepare-browser.py
bash experience/tools/connector-surface-release-qa/run-isolated-public.sh experience/tools/connector-surface-release-qa/browser.mjs EXPECTED_PACKAGE https://paperstrange.github.io/TourGuideAI/previews/kyoto-source-review/ artifacts/realism-01/surface-release/qa/public-N
```

Use a fresh run directory for every attempt. Do not rerun trust preparation over
an existing NSS database. `browser-trust.json` retains the CA identity and exact
commands. The wrapper mounts that database only for its child process; shared
trust and `HOME` remain unchanged.

Independent numeric analysis uses NumPy and Pillow (the retained environment has
NumPy 2.5.4 and Pillow 12.3.0):

```sh
PYTHONDONTWRITEBYTECODE=1 python experience/tools/connector-surface-release-qa/analyze.py artifacts/realism-01/surface-release/qa/local-N artifacts/realism-01/surface-release/qa/local-N-comparison.json
```

Analysis compares all full-buffer and compositor Reset images, requires actual
opaque foreground content, compares native buffers against the original
published surface's retained baseline, and recomputes transfer rows. Pixel
failures are retained as measured results. Screenshots are not interpreted
visually. Software rendering and emulated mobile input do not establish human
realism, physical-device fluency or the complete Kyoto walking route.

## Race and failure-path checks

`race-checks.mjs` (added 2 December 2026 with the R27 pre-sprint review) serves a
prepared package locally and forces three paths the walkthrough does not: missing
`surface-data.json`, a superseded failing photo request, and a view change while
the surface loads. It writes a small JSON result:

```sh
cd experience
EXPERIENCE_QA_CHROMIUM=/path/to/chrome node tools/connector-surface-release-qa/race-checks.mjs ../artifacts/realism-01/surface-release/package-N ../artifacts/realism-01/surface-release/qa/race-N.json
```

Keep `TMPDIR` short for every browser run here: Chromium aborts with "Socket path
too long" when its temporary directory path is long.
[Results and the fixes they verify](../../evidence/realism-01/pre-sprint-code-review/README.md).
