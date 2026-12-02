# Independent ground-candidate checks

`check.py` independently reloads the original four-camera model, retained source
projections, predicted labels/probabilities, masks and descriptors. It reconstructs
the native angular partitions, re-extracts SIFT features, checks the OpenCV-to-COLMAP
pixel-center conversion and recomputes all 96 distinct-physical-source view pairs.
Source cameras, scale and files remain unchanged.

The recorded execution also reran all sixteen actual ONNX inferences. Native
128-square logits, labels and maximum probabilities matched exactly. The full
logits and external model weights remain in ignored artifacts; their original
hashes bind the actual execution. Offline verification repeats mask, feature and
fixed-camera geometry calculations from committed evidence without rerunning the
model. It does not measure semantic accuracy, ground truth or navigable floors.

From the repository root, with the pinned dependencies in `requirements.txt`
available in the ignored ground tool environment:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-ground/python OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 python experience/tools/connector-ground-qa/retain.py --verify experience/evidence/realism-01/connector-ground-qa
```

For an actual inference replay, restore the pinned external model through the
ground acquisition tool and choose a fresh ignored output directory:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=artifacts/realism-01/connector-ground/python OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 python experience/tools/connector-ground-qa/check.py --input experience/evidence/realism-01/connector-ground/run-03 --inference-model artifacts/realism-01/connector-ground/model/onnx/model.onnx --output artifacts/realism-01/connector-ground-qa/replay-new
```

The model's retained NVIDIA license limits its use to research/evaluation. Neither
the model nor these unreviewed masks are production-qualified. All file creation
requires new output identities. Actual recorded inference is distinguished from
the later offline replay in both reports.
