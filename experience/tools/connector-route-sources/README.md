# Kyoto route source audit

`audit.py` compares the global Panoramax spatial search, every collection returned
by its current catalog, the five previously excluded broad albums, and the two
origins already present in the licensed source record. All queries use the
original 54-edge route bounding rectangle expanded by 100 metres.

The supported collection filter is `GET /api/search?collections=UUID&bbox=...`.
The official `/api/collections/{id}/items` operation does not document `bbox`.
Every returned point is checked against the frozen bounds, every collection
query checks exact membership, and every page retains its actual response and
HTTPS receipt. Terminal responses must be unsaturated or agree with an explicit
matched count. Duplicate UUIDs within a query fail verification. Distinct UUIDs
and distinct declared coordinates are reported separately.

The recorded environment used Python 3.12, Requests 2.32.5, PyProj 3.8.0
(PROJ 9.8.1), Shapely 2.1.2, NumPy 2.5.5 and Matplotlib 3.10.8.
From the repository root:

```sh
mkdir -p artifacts/realism-01/connector-route-sources/temporary artifacts/realism-01/connector-route-sources/pip-cache
TMPDIR="$PWD/artifacts/realism-01/connector-route-sources/temporary" PIP_CACHE_DIR="$PWD/artifacts/realism-01/connector-route-sources/pip-cache" python -m pip install --target artifacts/realism-01/connector-route-sources/python --requirement experience/tools/connector-route-sources/requirements.txt numpy==2.5.5
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-route-sources/python python experience/tools/connector-route-sources/audit.py verify
```

Offline verification needs only committed evidence, the original geography and
the prior source records. It checks stored and decoded hashes, receipt bindings,
query membership and bounds, exact inventories, prior IDs and all edge distances.
The source catalogue's global completeness remains outside these measurements.

Fresh acquisition requires a new ignored run directory:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-route-sources/python python experience/tools/connector-route-sources/audit.py acquire --run artifacts/realism-01/connector-route-sources/run-new
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-route-sources/python python experience/tools/connector-route-sources/audit.py audit --run artifacts/realism-01/connector-route-sources/run-new
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-route-sources/python python experience/tools/connector-route-sources/audit.py plot --run artifacts/realism-01/connector-route-sources/run-new
```

`retain` creates the reviewed evidence directory once, with 45 content-addressed
records for this run. The original `executed-audit.py` snapshot identifies the
acquisition producer. The manifest identifies the current offline verifier.
The current source roles remain unchanged; this tool acquires metadata only.
The [retained board and results](../../evidence/realism-01/connector-route-sources/README.md)
describe the measured geographic boundary.
