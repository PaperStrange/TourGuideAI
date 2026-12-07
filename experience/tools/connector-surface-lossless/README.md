# Kyoto surface first-view trial tools (R27-D)

Measurement tools for the 4 MiB first-view gate of the Kyoto surface preview. They
read the released `surface.glb.gz` and write results only to the output path given.
Results: [connector-surface-lossless evidence](../../evidence/realism-01/connector-surface-lossless/README.md).

| Script | What it does |
| --- | --- |
| `trial.py RELEASED_GLB_GZ OUTPUT_DIR` | Lossless variants: 16-bit indices when every index fits; the WebP atlas re-encoded at maximum lossless effort; gzip −9 and zopfli. Every variant must decode to identical accessor values and texture pixels, and every compressed file must round-trip. Writes `trial.json` and the best lossless `surface.glb.gz` |
| `lossy-sweep.py RELEASED_GLB_GZ OUTPUT_JSON` | Lossy texture measurements only (decision D3): size, projected first view and error statistics per WebP quality. Writes nothing that could be shipped |

Pinned dependencies, installed into ignored `artifacts/` (never into `experience/`):
Pillow 12.3.0 and numpy 2.5.4 (as in `sprints/realism-01/requirements.txt`), and
zopfli 0.2.3.post1.

```sh
mkdir -p artifacts/t
TMPDIR="$PWD/artifacts/t" python3 -m pip install --target artifacts/realism-01/tooling-k2 "zopfli==0.2.3.post1"
PYTHONPATH=artifacts/realism-01/tooling:artifacts/realism-01/tooling-k2 python3 experience/tools/connector-surface-lossless/trial.py \
  experience/evidence/realism-01/connector-surface-release/package/release-20261202/model/surface.glb.gz artifacts/realism-01/value-test/k2/out
```

The projection replaces only the model response in the retained hosted ledger.
A hosted measurement of an actual release is still required before claiming the gate.
