# Independent native photo-geometry verification

The verifier uses official PyCOLMAP APIs to inspect an isolated copy of the
completed database. It binds cameras, all six image/feature records, stored match
rows, absent two-view rows and pose-prior observations to the
[retained experiment](../../evidence/realism-01/connector-east-geometry/README.md).
It independently re-estimates all fifteen two-view results from the committed
native feature/match arrays. The original fitting/evaluation roles stay fixed.

Pinned dependencies are in [requirements.txt](requirements.txt). The recorded
environment is available under ignored `artifacts/realism-01/connector-ground/python`.
Offline verification needs neither HD photographs nor the ignored database:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-ground/python OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 python experience/tools/connector-east-geometry-qa/audit.py --verify
```

To repeat the native database observation, restore the exact experiment database
and choose a fresh ignored output path:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-ground/python OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 python experience/tools/connector-east-geometry-qa/audit.py --database artifacts/realism-01/connector-east-geometry/run-02/database.db --output artifacts/realism-01/connector-east-geometry-qa/run-new
```

The original database hash must match the completed producer receipt before any
copy is opened, and its complete bytes must remain unchanged afterward. `--retain`
creates the reviewed evidence directory and requires that destination to be absent.
The recorded observation retains descriptor hashes, while offline verification
can only repeat the committed keypoint/match comparisons and geometry estimation.
It does not repeat image feature extraction, descriptor matching or mapping.

All current pair estimations produce zero inliers. This is the outcome of the
frozen source/settings combination; it does not establish impossibility for
other photographs or methods. Subject identity, geographic registration, ground,
metric scale and route acceptance remain unverified.
