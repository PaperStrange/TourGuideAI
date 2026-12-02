# Bounded lower-view diagnostic

This research tool evaluates the exact four existing fitting panoramas with
their original native camera poses. It projects actual source pixels, runs a
pinned CPU ONNX segmentation model, records unreviewed lower-view masks, and
tests descriptor observations through fixed-pose triangulation. The
[recorded result](../../evidence/realism-01/connector-ground/README.md) contains
zero tracks meeting the three-physical-source criterion.

Install the pinned [dependencies](requirements.txt) under ignored artifacts.
All source downloads, native model weights, temporary files, dependency caches,
full logits and generated runs remain there. Use Python 3.12 and set temporary
and Matplotlib directories before executing:

```sh
mkdir -p artifacts/realism-01/connector-ground/python artifacts/realism-01/connector-ground/temporary artifacts/realism-01/connector-ground/cache artifacts/realism-01/connector-ground/matplotlib
export TMPDIR="$PWD/artifacts/realism-01/connector-ground/temporary"
export PIP_CACHE_DIR="$PWD/artifacts/realism-01/connector-ground/cache"
export MPLCONFIGDIR="$PWD/artifacts/realism-01/connector-ground/matplotlib"
export PYTHONPATH=artifacts/realism-01/connector-ground/python
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=2
export OPENBLAS_NUM_THREADS=1
python -m pip install --target artifacts/realism-01/connector-ground/python --requirement experience/tools/connector-ground/requirements.txt
python experience/tools/connector-ground/acquire.py
python experience/tools/connector-ground/run.py --output artifacts/realism-01/connector-ground/run-new
python experience/tools/connector-ground/retain.py --verify experience/evidence/realism-01/connector-ground
```

`acquire.py` verifies cache bytes before reuse and requires original fitting
image hashes. The model revision is pinned; its native output is generated with
CPUExecutionProvider. NVIDIA's license permits research/evaluation use only.
Weights and this masking method are outside production eligibility. Consult
the complete retained license before using the research model.

`run.py` requires a fresh output directory and copies its executed producer and
declared protocol before work. It retains all native128-square logits, predictions,
reference images, masks, features, pair outcomes and track components. The
current convention adds0.5 to OpenCV keypoint positions before native COLMAP
projection. Original fit cameras and scale are never changed.

`retain.py --retain` packages the named original attempts and requires the final
evidence directory to be absent. It is a historical packaging command. For
repetition, preserve the original evidence and use a separately named evidence
bundle with its actual run identities. `--verify` works from the committed
bundle and original source evidence without native downloads. It recomputes
mask mapping, SIFT features and matching/triangulation; it does not rerun neural
inference. Full inference replay requires the exact ignored model bytes.

The 128-square predicted classes map to source-size cells by nearest-neighbor
sampling. The counts describe that policy. Predictions, camera upright
orientation, moving-content exclusion, physical scale and ground remain
unverified. Ranks67/72 are previously evaluated regression sources and are
excluded from this fitting diagnostic.
