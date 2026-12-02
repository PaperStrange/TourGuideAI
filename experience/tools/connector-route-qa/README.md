# Independent route-source verification

`audit.py` re-reads the [retained spatial responses](../../evidence/realism-01/connector-route-sources/README.md)
and recomputes source identity, filter/pagination observations and all 9,018
point-to-edge distances. It does not import the acquisition producer or its
calculation functions. PyProj 3.8.0 and Shapely 2.1.2 remain shared mature numeric
dependencies; this is independent producer verification of the same responses.

Install [requirements.txt](requirements.txt) into an ignored environment with
temporary/cache directories under `artifacts/`. The recorded source environment
already supplies these versions:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-route-sources/python python experience/tools/connector-route-qa/audit.py --verify
```

To create a new diagnostic, supply a fresh output directory:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-route-sources/python python experience/tools/connector-route-qa/audit.py --output artifacts/realism-01/connector-route-qa/run-new
```

`--retain` additionally creates the evidence bundle and requires its destination
to be absent. Counts, IDs and decisions compare exactly; each original distance
and chainage must agree within `1e-8` metres. Input hashes are checked again at
completion. Coverage/ground/metric-scale and complete-route acceptance remain
outside these metadata observations.
