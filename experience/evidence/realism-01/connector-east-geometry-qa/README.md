# Independent eastern-photo geometry audit · 2 December 2026

The [native database observations](native-database.json) were collected through
official PyCOLMAP APIs on an isolated copy of the frozen six-photo database.
The original database's bytes were unchanged. The [independent report](report.json)
also re-estimates every two-view result from the retained native feature arrays
and matches, with the complete recorded verification options.

| Observation | Verified result |
| --- | ---: |
| Fitting images / cameras | 6 / 1 |
| Native keypoints | 48,551, each with six stored components |
| Requested exhaustive image pairs | 15 |
| Stored tentative-match rows / matches | 9 / 196 |
| Stored two-view geometry rows | 0 |
| Independently re-estimated pairs / verified pairs | 15 / 0 |
| Native focal prior | 4499.647998036871 px |
| Pose-prior records / valid position priors | 6 / 0 |
| Models reported by the completed producer | 0 |

The single camera is `SIMPLE_RADIAL`, 6000 × 4000 pixels, with principal point
`(3000, 2000)` and initial radial parameter zero. All six pose-prior records have
undefined coordinates, unavailable positions and gravity vector `(0, 1, 0)`.
The mapping option `use_prior_position` is false. An imported focal prior supplies
an estimate; it establishes no physical calibration or metric scale.

All fifteen queried geometry objects carry the native API's default `DEGENERATE`
configuration because no two-view rows were stored. The independent estimator
also returns zero inliers for every pair. These observations remain separate
from claims about classifications persisted in the database.

Native database feature and canonical pair-array hashes agree with the
[geometry evidence](../connector-east-geometry/README.md). The fitting filenames
agree with the frozen six-source assignment; reserved photographs are absent
from all observed image and match rows. [Independent source QA](../connector-east-source-qa/README.md)
checks original bytes, primary-frame decoding, rights and role timing separately.

The [four-record manifest](manifest.json) preserves the actual database audit,
independent numeric result and executed producer. Its offline command repeats
two-view estimation from committed arrays and checks the saved native-row
observations. It opens no raw database. Original source image decoding, feature
extraction, descriptor matching and mapping are outside this offline replay.
The completed producer's zero-model outcome is retained; this audit supplies no
surface, ground, scale, subject-identity, geographic or full-route acceptance.
This README is outside the frozen manifest.

[Reproduction instructions](../../../tools/connector-east-geometry-qa/README.md)
describe both offline replay and optional native database acquisition checks.
