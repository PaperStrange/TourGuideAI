# Eastward photo-content geometry · 2 December 2026

![Actual tentative matches and verified inliers for all six fitting photographs](pair-board.svg)

The six predeclared Nikon photographs produce **zero verified image pairs and
zero sparse models** under this recorded native COLMAP protocol. This is an
actual photo-content diagnostic. Visible subjects, association with the street,
ground and connection to the earlier crossing model remain unverified.

| Measured item | Result |
| --- | ---: |
| Fitting ranks | 888, 889, 890, 891, 892, 894 |
| Unchanged primary source dimensions | 6000 × 4000 for all six |
| Official COLMAP / Pillow primary decoder difference | 0 in every RGB channel |
| Native EXIF focal prior | 4499.647998 pixels; estimated camera prior |
| Extracted keypoints | 48,551 |
| Exhaustive fitting-image pairs | 15 |
| Tentative descriptor matches | 196 |
| Persisted tentative-match / two-view-geometry rows | 9 / 0 |
| Verified geometric pairs / inliers | 0 / 0 |
| Recovered models | 0 |
| Reserved photographs used for fitting | 0 |

The [source intake](../connector-east-images/README.md) fixes source roles before
downloads. Nikon ranks 885/893 and all six phone photographs remain excluded from
feature extraction, matching and mapping. Their capture-family independence is
unverified. No query localization or independent appearance evaluation occurred,
because this trial produced no fitted model.

The unchanged Nikon service files are MPO-marked JPEG-compatible containers.
Official `pycolmap.Bitmap` and Pillow decode exactly the same primary RGB frame:
72 million channels per photograph. Embedded frames supply no extra camera
observations. Native EXIF identifies the common Nikon D5300 and 18 mm lens setting;
COLMAP imports its own focal prior. The shared `SIMPLE_RADIAL` model allows focal
and radial refinement while keeping the principal point fixed. These settings
provide no measured lens calibration.

All [options](run-02/settings.json), [source and pair measurements](run-02/result.json),
[native keypoint/match arrays](run-02/pair-observations.npz) and the complete
[execution log](run-02/execution.txt) remain retained. The mapping option
`use_prior_position` is false. Independent native-database inspection finds six
frame-prior records with undefined position coordinates and default gravity
vectors; no valid geographic position prior is present. Repeated declared GPS
coordinates supply no measured camera-center relationship. Nine persisted
tentative-match rows contain all 196 matches. The database contains no persisted
two-view-geometry rows; the report's `DEGENERATE` values are the native API's
returned defaults for absent geometry.

The [initial producer attempt](run-01/result.json) completed extraction/matching
and stopped while serializing absent native geometry matrices, before mapping.
Its original producer, settings and log remain separate. The completed attempt
uses the same source roles and geometric settings and records absent matrices as
`null`. The [summary](summary.json) concerns the completed attempt only.

This result establishes the outcome of one fixed source selection and method.
It does not establish that every existing image or reconstruction method has
been exhausted. Provider-generated descriptions are unverified annotations;
they do not qualify actual street or façade content. Geometry fitting requires
overlapping photographic evidence with actual translation support. Continuous
eastward surfaces, scale, ground, lighting, independent discovery and the complete
1,353.444 m route remain open.

The [22-file manifest](manifest.json) binds retained outcomes, exact executed
producers, source-role records, native arrays and six source/dependency hashes.
Raw HD files and databases remain ignored. Photographic inputs and derived
measurements are credited to **ravidwivedi / MapComplete, CC BY-SA 4.0**; the
COLMAP BSD license is retained. [Reproduction and offline verification](../../../tools/connector-east-geometry/README.md)
require no guessed camera locations.
