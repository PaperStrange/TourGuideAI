# Native eastward photograph geometry diagnostic

The [retained experiment](../../evidence/realism-01/connector-east-geometry/README.md)
uses six unchanged primary Nikon images from the separate
[source intake](../connector-east-images/README.md). Source roles are fixed before
feature inspection. The [protocol](protocol.json) defines the fitting ranks,
excluded evaluation candidates, common camera model, CPU settings and limits.

Python 3.12 uses [requirements.txt](requirements.txt). Install dependencies in an
ignored project environment and place `TMPDIR`, package caches and
`MPLCONFIGDIR` under `artifacts/realism-01/connector-east-geometry/`.

For a fresh bounded run after restoring and verifying the original source bytes:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-ground/python python experience/tools/connector-east-geometry/run.py --intake artifacts/realism-01/connector-east-images/run-03 --output artifacts/realism-01/connector-east-geometry/run-new
```

The output directory must be new. Preserve stdout/stderr in a separate ignored
execution file. The tool checks acquisition hashes, source roles, decoded-image
duplicates, native EXIF and the exact primary-frame agreement of official COLMAP
and Pillow. It copies only six fitting images into the feature directory. Native
EXIF must supply a focal prior before matching and mapping are admitted.

Official CPU SIFT uses two threads, a 3200-pixel maximum feature-image size and
the recorded library feature limit of 8192. Returned keypoint counts are measured
directly; native orientation handling can produce counts beyond that nominal
setting. All 15 fitting pairs are matched exhaustively. Sparse mapping preserves
the library's geometric thresholds and automatic initialization behavior, with
seed zero and a minimum model size of three. All returned models are recorded.
Declared GPS values do not enter fitting; focal length and radial distortion
are estimates that may refine. The principal point remains fixed.

The original completed run is `run-02`; `run-01` retains an interrupted producer
attempt. `retain.py --retain` packages that recorded pair into a new evidence
directory and refuses to replace existing evidence. Raw databases stay ignored;
keypoints, tentative matches, verified inliers and any native model files are
retained for independent checking.

Offline verification from committed evidence:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-ground/python MPLCONFIGDIR=artifacts/realism-01/connector-east-geometry/matplotlib python experience/tools/connector-east-geometry/retain.py --verify
```

The verifier binds exact source/dependency hashes and roles, recomputes all pair
array counts and memberships, checks recorded primary-decoder identities and
loads any retained native model through PyCOLMAP. It needs no raw HD images or
database. Pixel decoding and feature extraction are historical measured results;
re-executing them requires the original HD sources. New live downloads may differ
from the retained snapshot and require their own recorded identities.

Photographic inputs and derivatives are credited to ravidwivedi / MapComplete
under CC BY-SA 4.0. The model outcome supplies no street-subject, ground, metric
scale, independent appearance or complete-route acceptance.
