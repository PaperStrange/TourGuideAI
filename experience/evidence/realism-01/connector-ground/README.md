# Actual lower-view observation trial · 2 December 2026

![Measured prediction and fixed-pose matching results](comparison.svg)

Four original fitting panoramas were projected into their 16 native downward
views. An actual CPU segmentation experiment and fixed-pose matching produced
**zero tracks supported by three physical positions**. This trial supplies no
admissible ground surface or walking floor.

| Measured stage | Result |
| --- | ---: |
| Original physical fitting sources | 4, ranks 68–71 |
| Original downward virtual views | 16, camera directions 0–3 |
| Pixels within the original partition and 0–60° downward band | 11,874,912 |
| Pixels mapped from unreviewed road/sidewalk predictions at score ≥0.90 | 1,431,731 |
| Selected SIFT keypoints | 449 |
| Distinct-physical view pairs tested | 96 |
| Mutual 0.75-ratio descriptor matches | 2 |
| Pairs passing positive depth, ≤4 px reprojection and ≥1.5° parallax | 1 |
| Tracks with at least three physical positions | 0 |

[Per-view observations](run-03/result.json), [every pair and track](run-03/geometry.json),
and the [compact totals](summary.json) retain the actual outcomes. A single valid
pair has two physical positions and remains ineligible under the declared
three-position criterion. Model coordinates, original cameras, calibration and
scale remain fixed. No plane, dense surface, collision volume or runtime asset
was generated.

| Fitting rank | Mapped candidate pixels | SIFT keypoints |
| --- | ---: | ---: |
| 68 | 289,147 | 48 |
| 69 | 326,041 | 48 |
| 70 | 349,791 | 185 |
| 71 | 466,752 | 168 |

## Prediction and measurement boundaries

The [declared protocol](run-03/protocol.json) selects native directions 0–3,
the original nearest-camera partition and a panorama-relative downward band
above the 60° nadir cutoff. SegFormer receives 512-square RGB images with the
retained normalization settings. Softmax and argmax operate on its native
128-square logits. Native labels and maximum scores map to 1520-square virtual
images with nearest-neighbor sampling. The pixel counts describe these mapped
cells; they provide no area or semantic-accuracy measurement. A score of 0.90
has no demonstrated 90% accuracy interpretation on these Kyoto images.

Only predicted `road` (6) and `sidewalk` (11) enter the candidate masks. Other
predicted classes, including people and vehicles, are excluded. The predictions
remain unreviewed: false labels, road reflections, capture-device content and
moving objects may remain. The nadir cutoff supplies an angular restriction,
with no independently verified device silhouette. SIFT masks restrict keypoint
centers; descriptor neighborhoods may extend beyond them. All 16 masks, original
reference JPEGs, native labels, maximum scores and descriptors are retained.

OpenCV keypoint coordinates receive the required +0.5 conversion to COLMAP
pixel-edge coordinates. Pair triangulation uses OpenCV with the original native
camera matrices. Connected observation components require at least three distinct
physical sources and reject repeated-source ambiguity before native PyCOLMAP
multi-view triangulation. No component reaches that stage in this trial.

Ranks 67/72 were evaluated previously and remain excluded. They cannot serve as
fresh held-out evidence. The fitting camera positions remain west of route edge
1; their four-metre GPS accuracy declarations provide no physical scale,
eye-height, surveyed gravity or floor control. These observations do not qualify
eastward continuity or the 1.35 km / six-sight route.

## Provenance and reproducibility

Photographs: Irvin Chen / Panoramax Taiwan, 17 February 2026, CC BY-SA 4.0.
[Acquisition](acquisition.json) verifies exact original HD hashes and JPEG
decoding. Native projected JPEGs match the earlier frozen projections exactly.
The [model receipt](model/acquisition.json) binds the actual ONNX bytes to
Xenova revision `d3e5499fa8701ff0453ca940a8dfeae39b2f1504`; original
[model documentation](references/base-model-card.md.txt) and the complete
[NVIDIA license](references/model-LICENSE.txt) are retained. That license permits
research/evaluation only. This model is outside production eligibility.

The [manifest](manifest.json) hashes 143 retained files and binds nine original
inputs. Native weights and full logits remain ignored. Each prediction summary
binds its omitted raw tensor by byte hash, shape and dtype. Offline verification
recomputes masks, class counts, exact SIFT features and every fixed-pose match
from retained files. Recomputing softmax/argmax requires restoring the exact model
and replaying inference; the compact summaries alone cannot establish that step.

All actual attempts remain identifiable: [run-01](attempts/run-01/execution.txt)
records a preparation failure; [run-02](attempts/run-02/geometry.json) retains its
original coordinate convention and output; run-03 is the current native-coordinate
result. Its reference images, masks, labels, confidence values and logits match
run-02 exactly; native coordinate observations remain separate. The
[reproduction instructions](../../../tools/connector-ground/README.md) preserve
the inputs, protocol and output identities.

## Required next artifact

A new ground candidate needs reusable overlapping observations with independently
reviewed capture-device, reflection and moving-content masks, useful static
features in at least three distinct physical positions, and fresh evaluation
roles declared before fitting. Metric floor admission additionally needs measured
gravity/scale control, surface continuity, curb/threshold/obstacle detail and
independent pedestrian validation. The present result applies to this source set,
prediction policy and matcher; it does not establish that every possible method
or source will fail.
