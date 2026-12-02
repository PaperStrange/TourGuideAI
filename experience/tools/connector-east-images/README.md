# Eastward source image intake

`intake.py` acquires the 14 explicitly assigned MapComplete sources from the
retained route audit. It preserves service bytes, checks creator/license/camera
metadata, resolves current item asset URLs with `urllib.parse.urljoin`, and uses
Pillow for primary-image decoding and native EXIF. No image reprojection,
resampling, EXIF rewrite or embedded-frame extraction is performed.

Dependencies are Python 3.12, Requests 2.32.5 and Pillow 12.3.0. In the recorded
environment, Requests is in the ignored route-source dependency directory and
Pillow is already installed. The [source evidence](../../evidence/realism-01/connector-east-images/README.md)
contains the source roles, actual container details and limits.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-route-sources/python python experience/tools/connector-east-images/intake.py verify
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-route-sources/python python experience/tools/connector-east-images/intake.py verify-run --run artifacts/realism-01/connector-east-images/run-03
PYTHONDONTWRITEBYTECODE=1 python experience/tools/connector-east-images/gallery.py verify
```

`verify` reads committed evidence only. It verifies all 105 files, exact source
metadata binding, fixed member roles, receipt timestamps, primary SD pixels and
all 14 HD hash/size receipts. `verify-run` additionally decodes and verifies all
14 actual HD primary images in the ignored run. Each role directory must contain
exactly its assigned image IDs. Successful verification establishes source
integrity; camera baseline and reconstruction quality remain separate checks.
The separate [fourteen-photo contact board](../../evidence/realism-01/connector-east-gallery/README.md)
references original SD files. `gallery.py verify` checks its authored document,
all 14 unchanged image bindings, source roles and intake manifests.

For a fresh acquisition, choose a new ignored run identity:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-route-sources/python python experience/tools/connector-east-images/intake.py acquire --run artifacts/realism-01/connector-east-images/run-new
```

Fresh service responses may differ; the retained acquisition binds this dated
result. The `retain` operation creates an evidence directory once and accepts
`--previous-run` and `--log` inputs for actual acquisition history. Original
download receipts keep their acquisition times. Roles remain fixed through all
attempts; the earliest retained declaration must predate every image receipt.
Source HD files, browser profiles and caches stay ignored. No existing route
audit or fitting source is replaced by this intake.
