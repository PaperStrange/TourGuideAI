# Independent eastward image-source checks

`check.py` verifies the frozen intake manifest, its source metadata, all three
role declarations and every retained download receipt. It checks original rights,
provider attribution, source/asset identities, date fields and exact byte/RGB
duplicate groups. Every invocation decodes the fourteen committed SD images.

With `--raw-root`, the checker additionally reopens all fourteen exact HD files,
decodes primary frame 0 through Pillow and compares every RGB channel with native
COLMAP `Bitmap`. The recorded execution passes for eight Nikon MPO-marked primary
images and six phone JPEGs. No image is visually inspected and no additional MPO
frame is assigned a separate camera identity.

Offline reproduction uses the pinned dependencies in `requirements.txt`:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-ground/python python experience/tools/connector-east-source-qa/retain.py --verify experience/evidence/realism-01/connector-east-source-qa
```

For acquisition-dependent repetition, restore the exact HD images according to
the east-image intake and choose a fresh ignored output directory:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-ground/python python experience/tools/connector-east-source-qa/check.py --raw-root artifacts/realism-01/connector-east-images/run-03 --output artifacts/realism-01/connector-east-source-qa/native-new
```

The offline verifier repeats the portable checks and validates the historical HD
decoder report without requiring HD source files. Recorded hashes distinguish
byte/RGB duplicates only. They establish no perceptual uniqueness, overlapping
surface, independent capture family, metric scale or route acceptance.
