import argparse
import hashlib
import importlib.metadata
import importlib.util
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pycolmap.panorama as panorama
from PIL import Image


ROOT = Path(__file__).resolve().parents[3]
WORKSPACE = ROOT / "artifacts/realism-01/connector-ground"
EVIDENCE = ROOT / "experience/evidence/realism-01/connector-ground"
ORIGINAL = ROOT / "experience/evidence/realism-01/connector-rig/run-02"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def array_identity(value):
    return {"shape": list(value.shape), "dtype": str(value.dtype), "sha256": hashlib.sha256(value.tobytes()).hexdigest()}


def compare(actual, expected):
    if isinstance(expected, dict):
        assert actual.keys() == expected.keys()
        for key in expected:
            compare(actual[key], expected[key])
    elif isinstance(expected, list):
        assert len(actual) == len(expected)
        for left, right in zip(actual, expected, strict=True):
            compare(left, right)
    elif isinstance(expected, float):
        np.testing.assert_allclose(actual, expected, rtol=1e-10, atol=1e-10)
    else:
        assert actual == expected


def verify(directory):
    manifest = json.loads((directory / "manifest.json").read_text())
    for record in manifest["files"]:
        path = directory / record["path"]
        assert path.stat().st_size == record["bytes"] and digest(path) == record["sha256"]
    for record in manifest["dependencies"]:
        path = ROOT / record["path"]
        assert path.stat().st_size == record["bytes"] and digest(path) == record["sha256"]
    protocol = json.loads((directory / "run-03/protocol.json").read_text())
    report = json.loads((directory / "run-03/result.json").read_text())
    config = json.loads((directory / "model/config.json").read_text())
    assert [row["rank"] for row in report["views"]] == [rank for rank in [68, 69, 70, 71] for _ in range(4)]
    camera = panorama.create_virtual_camera(pano_width=6080, pano_height=3040, hfov_deg=90, vfov_deg=90)
    rays = panorama.get_virtual_camera_rays(camera)
    rotations = panorama.get_virtual_rotations(4, [-35, 0, 35])
    axes = np.asarray(rotations)[:, 2, :]
    angular_masks = {}
    for index in range(4):
        directions = rays @ rotations[index]
        partition = np.argmax(directions @ axes.T, axis=1) == index
        downward = np.degrees(np.arcsin(np.clip(directions[:, 1], -1, 1)))
        angular_masks[index] = (partition & (downward > 0) & (downward <= 60)).reshape(1520, 1520).T
    detector = cv2.SIFT_create(nfeatures=protocol["feature"]["maximumFeatures"], contrastThreshold=protocol["feature"]["contrastThreshold"])
    selected = []
    for view in report["views"]:
        folder = directory / "run-03" / f"rank-{view['rank']}-view-{view['cameraIndex']}"
        with np.load(folder / "prediction-summary.npz") as predictions:
            labels, confidence = predictions["labels"], predictions["confidence"]
        origin = json.loads((folder / "prediction-source.json").read_text())
        assert array_identity(labels) == origin["labels"] and array_identity(confidence) == origin["confidence"]
        assert labels.shape == confidence.shape == (128, 128)
        assert confidence.min() >= 0 and confidence.max() <= 1
        label_pixels = cv2.resize(labels, (1520, 1520), interpolation=cv2.INTER_NEAREST)
        scores = cv2.resize(confidence, (1520, 1520), interpolation=cv2.INTER_NEAREST)
        angular = angular_masks[view["cameraIndex"]]
        expected = (angular & np.isin(label_pixels, [6, 11]) & (scores >= protocol["minimumPredictedProbability"])).astype(np.uint8) * 255
        with Image.open(folder / "predicted-mask.png") as image:
            np.testing.assert_array_equal(np.asarray(image), expected)
        assert int(np.count_nonzero(expected)) == view["thresholdedCandidatePixels"]
        assert int(np.count_nonzero(angular)) == view["angularCandidatePixels"]
        for label_id in [3, 6, 11, 12, 13, 20, 80, 83, 116, 127]:
            assert int(np.count_nonzero(angular & (label_pixels == label_id))) == view["candidateLabelCounts"][config["id2label"][str(label_id)]]
        assert digest(folder / "reference.jpg") == view["reference"]["sha256"]
        with Image.open(folder / "reference.jpg") as image:
            rgb = np.asarray(image.convert("RGB"))
        keypoints, descriptors = detector.detectAndCompute(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), expected)
        points = np.asarray([point.pt for point in keypoints], dtype=np.float64).reshape(-1, 2) + 0.5
        descriptors = descriptors if descriptors is not None else np.zeros((0, 128), dtype=np.float32)
        with np.load(folder / "features.npz") as features:
            np.testing.assert_array_equal(points, features["points"])
            np.testing.assert_array_equal(descriptors, features["descriptors"])
        assert len(points) == view["selectedFeatures"]
        selected.append({"imageId": view["imageId"], "sourceId": view["sourceId"], "points": points, "descriptors": descriptors})
    specification = importlib.util.spec_from_file_location("ground_producer", Path(__file__).with_name("run.py"))
    producer = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(producer)
    observed = producer.triangulate(selected, protocol)
    expected = json.loads((directory / "run-03/geometry.json").read_text())
    compare(observed, expected)
    assert report["acceptedModelRelativeTracks"] == observed["acceptedTracks"] == 0
    result = {"verifiedFiles": len(manifest["files"]), "dependencies": len(manifest["dependencies"]), "views": len(selected),
        "recomputedMasksFeaturesAndTriangulation": True, "inferenceRerun": False,
        "mutualRatioMatches": observed["mutualRatioMatches"], "fixedPoseMatches": observed["fixedPoseMatches"], "acceptedTracks": observed["acceptedTracks"],
        "floorQualified": False, "limitations": "Portable verification uses saved labels/probabilities. Recomputing softmax/argmax requires the hash-matched ignored model and a separately recorded inference replay."}
    print(json.dumps(result))


def retain():
    assert not EVIDENCE.exists()
    EVIDENCE.mkdir(parents=True)
    sources = {}

    def copy(source, relative):
        path = EVIDENCE / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, path)
        sources[relative] = str(source.relative_to(ROOT))

    for name in ["run.py", "acquire.py", "retain.py", "requirements.txt", "protocol.json"]:
        copy(Path(__file__).with_name(name), "producers/" + name)
    for name in ["model.json", "base-model.json", "base-model-card.md.txt", "model-LICENSE.txt"]:
        copy(WORKSPACE / "references" / name, "references/" + name)
    for name in ["config.json", "preprocessor_config.json"]:
        copy(WORKSPACE / "model" / name, "model/" + name)
    copy(WORKSPACE / "model/README.md", "references/onnx-model-card.md.txt")
    receipt = json.loads((WORKSPACE / "model/onnx/model.onnx.receipt.json").read_text())
    write(EVIDENCE / "model/acquisition.json", {key: receipt[key] for key in ["url", "status", "date", "bytes", "sha256"]} |
        {"redirectedHost": urlsplit(receipt["finalUrl"]).netloc, "weightsRetained": False,
        "use": "Research/evaluation only; native weights stay in ignored artifacts and are outside production."})
    copy(WORKSPACE / "acquisition.json", "acquisition.json")
    copy(WORKSPACE / "executed-acquire.py", "producers/executed-acquire.py")
    for run in ["run-01", "run-02", "run-03"]:
        destination = run if run == "run-03" else "attempts/" + run
        for name in ["executed-run.py", "protocol.json", "result.json"]:
            copy(WORKSPACE / run / name, destination + "/" + name)
        copy(WORKSPACE / (run + ".txt"), destination + "/execution.txt")
        if run != "run-01":
            copy(WORKSPACE / run / "geometry.json", destination + "/geometry.json")
    report = json.loads((WORKSPACE / "run-03/result.json").read_text())
    for view in report["views"]:
        name = f"rank-{view['rank']}-view-{view['cameraIndex']}"
        source, destination = WORKSPACE / "run-03" / name, EVIDENCE / "run-03" / name
        for filename in ["reference.jpg", "predicted-mask.png", "labels.png", "features.npz"]:
            copy(source / filename, "run-03/" + name + "/" + filename)
        with np.load(source / "prediction.npz") as predictions:
            labels, confidence, logits = predictions["labels"], predictions["confidence"], predictions["logits"]
            np.savez_compressed(destination / "prediction-summary.npz", labels=labels, confidence=confidence)
            write(destination / "prediction-source.json", {"nativePredictionFile": view["prediction"],
                "logits": array_identity(logits), "labels": array_identity(labels), "confidence": array_identity(confidence),
                "method": "Exact native labels and maximum softmax probabilities extracted from the original full128-square logits output.",
                "limitations": "Original logits remain ignored. Offline masks/counts can be recomputed; complete inference replay needs the pinned external model."})
        copy(WORKSPACE / "run-02" / name / "features.npz", "attempts/run-02/" + name + "/features.npz")
        with np.load(WORKSPACE / "run-02" / name / "prediction.npz") as earlier:
            np.testing.assert_array_equal(labels, earlier["labels"])
            np.testing.assert_array_equal(confidence, earlier["confidence"])
            np.testing.assert_array_equal(logits, earlier["logits"])
        assert digest(source / "reference.jpg") == digest(WORKSPACE / "run-02" / name / "reference.jpg")
        assert digest(source / "predicted-mask.png") == digest(WORKSPACE / "run-02" / name / "predicted-mask.png")
    geometry = json.loads((WORKSPACE / "run-03/geometry.json").read_text())
    summary = {"physicalSources": 4, "virtualViews": len(report["views"]),
        "angularCandidatePixels": sum(view["angularCandidatePixels"] for view in report["views"]),
        "mappedCandidatePixels": sum(view["thresholdedCandidatePixels"] for view in report["views"]),
        "siftKeypoints": sum(view["selectedFeatures"] for view in report["views"]), "pairs": len(geometry["pairs"]),
        "mutualRatioMatches": geometry["mutualRatioMatches"], "fixedPosePairs": geometry["fixedPoseMatches"], "threeSourceTracks": geometry["acceptedTracks"],
        "inferenceLabelsVerifiedBetweenAttempts": True, "floorQualified": False,
        "versions": {name: importlib.metadata.version(name) for name in ["numpy", "Pillow", "pycolmap", "opencv-python-headless", "onnxruntime", "scipy", "matplotlib"]}}
    write(EVIDENCE / "summary.json", summary)
    figure, axes = plt.subplots(1, 2, figsize=(12, 5), gridspec_kw={"width_ratios": [2, 1]})
    labels = [f"{view['rank']} / {view['cameraIndex']}" for view in report["views"]]
    counts = [view["thresholdedCandidatePixels"] for view in report["views"]]
    axes[0].barh(labels, counts, color="#406e5a")
    axes[0].set(xlabel="Mapped virtual-image pixels", ylabel="Physical rank / downward view", title="Unreviewed road/sidewalk predictions, score ≥0.90")
    axes[0].invert_yaxis()
    axes[1].bar(["Mutual\nmatches", "Fixed-pose\npair", "3-source\ntracks"], [summary["mutualRatioMatches"], summary["fixedPosePairs"], summary["threeSourceTracks"]], color=["#879c90", "#527463", "#b78268"])
    axes[1].set(ylim=(0, 3), ylabel="Actual count", title="Fixed original poses")
    figure.suptitle("Kyoto lower-view diagnostic · four original panorama positions")
    figure.supxlabel("Predictions are unreviewed; relative tracks provide no floor, scale or walking acceptance.\nIrvin Chen / Panoramax Taiwan · CC BY-SA4.0; SegFormer research/evaluation restriction retained.", fontsize=9)
    figure.tight_layout()
    figure.savefig(EVIDENCE / "comparison.svg", metadata={"Date": None})
    plt.close(figure)
    dependency_paths = [ORIGINAL / "result.json", ORIGINAL / "selected.json", ORIGINAL / "producers/upstream-panorama.py",
        *sorted((ORIGINAL / "sparse/0").glob("*.bin")), Path(__file__).with_name("run.py")]
    dependencies = [{"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "sha256": digest(path)} for path in dependency_paths]
    timestamp = datetime.now(timezone.utc).isoformat()
    records = []
    for path in sorted(EVIDENCE.rglob("*")):
        if path.is_file():
            name = str(path.relative_to(EVIDENCE))
            records.append({"path": name, "bytes": path.stat().st_size, "sha256": digest(path), "source": sources.get(name, "Measured diagnostic derived from retained source/projection/model inputs"),
                "date": timestamp, "rights": "Photographic derivatives CC BY-SA4.0, Irvin Chen / Panoramax Taiwan. Upstream SegFormer license permits research/evaluation only; complete terms retained.",
                "location": "Four original panorama positions west of Shijō–Karasuma route start",
                "method": "Actual CPU segmentation predictions, original calibrated projections, SIFT matching and fixed-pose triangulation",
                "limitations": "Predicted masks unreviewed; native128-square labels map to source-size cells. No ground, scale, production or route qualification."})
    write(EVIDENCE / "manifest.json", {"schemaVersion": 1, "files": records, "dependencies": dependencies,
        "floorQualified": False, "productionEligible": False, "retainedRawWeights": False})
    verify(EVIDENCE)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--retain", action="store_true")
    group.add_argument("--verify", type=Path)
    arguments = parser.parse_args()
    retain() if arguments.retain else verify(arguments.verify.resolve())
