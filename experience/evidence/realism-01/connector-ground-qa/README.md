# Independent ground-candidate audit · 2 December 2026

| Independently reproduced observation | Actual result |
| --- | ---: |
| Existing physical fitting positions / downward virtual views | 4 / 16 |
| Exact source-projection image identities | 16 / 16 |
| Re-executed CPU ONNX inference outputs | 16 / 16 exact logits, labels and maximum probabilities |
| Predicted road/sidewalk candidate pixels after declared exclusions | 1,431,731 / 11,874,912 angular pixels |
| Re-extracted SIFT feature centers | 449 |
| Distinct-physical-source virtual-view pairs | 96 |
| Mutual-ratio feature matches / valid fixed-pose pair matches | 2 / 1 |
| Tracks supported by at least three physical positions | 0 |

The [recorded audit](report.json) binds all source images, label/probability grids,
native cameras, masks, features and the exact executed checker. All sixteen
inferences were rerun using the pinned ONNX model and compared numerically.
The one valid pair remains a two-source component. No ground surface, physical
scale, collision or route qualification follows from this result.

The declared policy classifies the native 128-square logits and maps labels and
maximum probabilities by nearest-neighbor sampling. The probabilities have no
measured calibration. The masks have no human semantic review. SIFT masks
constrain feature centers; descriptor patches can include surrounding pixels.
Only original ranks 68–71 are used. Previously evaluated ranks 67/72 remain
excluded. The four captures share the original source family and arbitrary scale.

The [manifest](manifest.json) retains four audit/producer records and binds 118
dependencies, including the model license and source cards. Source photographs
retain Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0 attribution. The NVIDIA SegFormer
license permits research/evaluation use; this model and the unreviewed output
remain outside production. Model weights and full logits stay ignored.

[Reproduction instructions](../../../tools/connector-ground-qa/README.md) distinguish
actual model replay from offline checks. Offline verification recomputes masks,
features and fixed-camera pair/track outcomes from committed evidence, with exact
counts and numerical geometry tolerance of 1 × 10⁻¹⁰. It checks the recorded
inference identity without repeating inference or requiring external model bytes.
