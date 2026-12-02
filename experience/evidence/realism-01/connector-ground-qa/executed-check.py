import argparse
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort
import pycolmap
import pycolmap.panorama as panorama
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


ROOT = Path(__file__).resolve().parents[3]
ORIGINAL = ROOT / "experience/evidence/realism-01/connector-rig/run-02"
WORKSPACE = ROOT / "artifacts/realism-01/connector-ground-qa"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--raw", action="store_true")
    parser.add_argument("--inference-model", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = args.input.resolve()
    output = args.output.resolve()
    assert output.is_relative_to(WORKSPACE) and not output.exists()
    output.mkdir(parents=True)
    producer_bytes = Path(__file__).read_bytes()
    (output / "executed-check.py").write_bytes(producer_bytes)
    bindings = {}

    def bind(path):
        data = path.read_bytes()
        bindings[str(path.relative_to(ROOT))] = {"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": sha(data)}
        return data

    def read(path):
        return json.loads(bind(path))

    def array_file(path):
        bind(path)
        return np.load(path, allow_pickle=False)

    report = read(source / "result.json")
    assert report["completed"] and len(report["views"]) == 16
    assert all(report[key] is False for key in ["floorQualified", "geometryQualified", "humanReviewedMasks", "productionEligible"])
    protocol = read(source / "protocol.json")
    assert sha((source / "protocol.json").read_bytes()) == report["protocol"]["sha256"]
    expected = read(source / "geometry.json")
    source_root = ROOT / "artifacts/realism-01/connector-ground" if args.raw else source.parent
    configuration = read(source_root / "model/config.json")
    preprocessing = read(source_root / "model/preprocessor_config.json")
    assert sha((source_root / "model/config.json").read_bytes()) == report["modelConfiguration"]["sha256"]
    assert sha((source_root / "model/preprocessor_config.json").read_bytes()) == report["preprocessing"]["sha256"]
    original = read(ORIGINAL / "result.json")
    selections = read(ORIGINAL / "selected.json")
    model = pycolmap.Reconstruction(ORIGINAL / "sparse/0")
    for path in sorted((ORIGINAL / "sparse/0").iterdir()):
        if path.is_file():
            bind(path)
    assert [row["rank"] for row in selections] == protocol["sourceRanks"] == [68, 69, 70, 71]
    assert protocol["virtualCameraIndices"] == [0, 1, 2, 3]
    assert {int(index) for index, label in configuration["id2label"].items() if label in protocol["candidateLabels"]} == {6, 11}
    assert preprocessing["size"] == {"height": 512, "width": 512}
    assert all(preprocessing[key] is True for key in ["do_resize", "do_normalize", "do_rescale"])
    assert preprocessing["resample"] == 2
    assert report["producer"]["sha256"] == sha(bind(source / "executed-run.py"))
    assert sha(bind(ORIGINAL / "producers/upstream-panorama.py")) == sha(Path(panorama.__file__).read_bytes())

    session = None
    if args.inference_model:
        model_bytes = args.inference_model.read_bytes()
        assert sha(model_bytes) == report["model"]["sha256"] == "3e5c18a4be395f16646438d54c42377ddc202edfa33d5eced0c9506de75c44c2"
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        session = ort.InferenceSession(str(args.inference_model), sess_options=options, providers=["CPUExecutionProvider"])
        assert session.get_providers() == ["CPUExecutionProvider"]
    cv2.setNumThreads(2)
    camera = panorama.create_virtual_camera(pano_width=6080, pano_height=3040, hfov_deg=90.0, vfov_deg=90.0)
    rotations = panorama.get_virtual_rotations(4, [-35.0, 0.0, 35.0])
    centers = np.asarray([rotation.T @ [0.0, 0.0, 1.0] for rotation in rotations])
    pixel_y, pixel_x = np.indices((camera.height, camera.width))
    pixels = np.column_stack([pixel_x.ravel() + 0.5, pixel_y.ravel() + 0.5])
    directions = np.column_stack([camera.cam_from_img(pixels), np.ones(len(pixels))])
    directions /= np.linalg.norm(directions, axis=1, keepdims=True)
    angular_masks = {}
    partitions = {}
    for index in protocol["virtualCameraIndices"]:
        panorama_rays = directions @ rotations[index]
        partition = (np.argmax(panorama_rays @ centers.T, axis=1) == index).reshape(camera.height, camera.width)
        downward = np.degrees(np.arcsin(np.clip(panorama_rays[:, 1], -1, 1))).reshape(camera.height, camera.width)
        partitions[index] = partition
        angular_masks[index] = partition & (downward > protocol["minimumDownwardDegrees"]) & (downward <= protocol["maximumDownwardDegrees"])

    views = []
    feature_sets = {}
    for row in report["views"]:
        folder = source / f"rank-{row['rank']}-view-{row['cameraIndex']}"
        reference = folder / "reference.jpg"
        original_view = next(item for item in original["rendered"] if item["sourceId"] == row["sourceId"] and item["cameraIndex"] == row["cameraIndex"])
        assert sha(bind(reference)) == original_view["image"]["sha256"] == row["reference"]["sha256"]
        assert row["rank"] in [68, 69, 70, 71]
        source_record = next(item for item in selections if item["rank"] == row["rank"])
        assert source_record["id"] == row["sourceId"]
        prediction = array_file(folder / ("prediction.npz" if args.raw else "prediction-summary.npz"))
        labels = prediction["labels"]
        confidence = prediction["confidence"]
        if not args.raw:
            prediction_source = read(folder / "prediction-source.json")
            assert prediction_source["nativePredictionFile"]["sha256"] == row["prediction"]["sha256"]
            assert sha(labels.tobytes()) == prediction_source["labels"]["sha256"]
            assert sha(confidence.tobytes()) == prediction_source["confidence"]["sha256"]
        assert labels.shape == confidence.shape == (128, 128)
        assert labels.dtype == np.uint8 and confidence.dtype == np.float32
        assert np.isfinite(confidence).all() and ((confidence >= 0) & (confidence <= 1)).all()
        with Image.open(reference) as image:
            rgb = np.asarray(image.convert("RGB"))
            resized = image.convert("RGB").resize((512, 512), Image.Resampling.BILINEAR)
        inference = None
        if session:
            values = np.asarray(resized, dtype=np.float32) * np.float32(preprocessing["rescale_factor"])
            values = (values - np.asarray(preprocessing["image_mean"], dtype=np.float32)) / np.asarray(preprocessing["image_std"], dtype=np.float32)
            actual_logits = session.run(["logits"], {"pixel_values": np.ascontiguousarray(values.transpose(2, 0, 1)[None])})[0][0]
            assert actual_logits.shape == (150, 128, 128) and np.isfinite(actual_logits).all()
            actual_labels = np.argmax(actual_logits, axis=0).astype(np.uint8)
            normalizer = np.exp(actual_logits - actual_logits.max(axis=0, keepdims=True)).sum(axis=0)
            actual_confidence = (1 / normalizer).astype(np.float32)
            assert np.array_equal(actual_labels, labels) and np.array_equal(actual_confidence, confidence)
            if args.raw:
                assert np.array_equal(actual_logits, prediction["logits"])
            else:
                assert sha(actual_logits.tobytes()) == prediction_source["logits"]["sha256"]
            inference = {"logitsSha256": sha(actual_logits.tobytes()), "shape": list(actual_logits.shape), "dtype": str(actual_logits.dtype),
                "labelsExact": True, "confidenceExact": True}
        sampled_labels = cv2.resize(labels, (1520, 1520), interpolation=cv2.INTER_NEAREST)
        sampled_confidence = cv2.resize(confidence, (1520, 1520), interpolation=cv2.INTER_NEAREST)
        angular = angular_masks[row["cameraIndex"]]
        mask = angular & np.isin(sampled_labels, [6, 11]) & (sampled_confidence >= protocol["minimumPredictedProbability"])
        mask_path = folder / "predicted-mask.png"
        assert sha(bind(mask_path)) == row["mask"]["sha256"]
        with Image.open(mask_path) as image:
            assert np.array_equal(np.asarray(image), mask.astype(np.uint8) * 255)
        with Image.open(folder / "labels.png") as image:
            assert np.array_equal(np.asarray(image), labels)
        bind(folder / "labels.png")
        counts = {"partitionPixels": int(partitions[row["cameraIndex"]].sum()), "angularCandidatePixels": int(angular.sum()),
            "predictedRoadPixels": int((angular & (sampled_labels == 6)).sum()),
            "predictedSidewalkPixels": int((angular & (sampled_labels == 11)).sum()),
            "thresholdedCandidatePixels": int(mask.sum())}
        assert all(row[key] == value for key, value in counts.items())
        for name, count in row["candidateLabelCounts"].items():
            index = configuration["label2id"][name]
            assert count == int((angular & (sampled_labels == index)).sum())
        features = array_file(folder / "features.npz")
        assert sha((folder / "features.npz").read_bytes()) == row["featuresFile"]["sha256"]
        detector = cv2.SIFT_create(nfeatures=protocol["feature"]["maximumFeatures"], contrastThreshold=protocol["feature"]["contrastThreshold"])
        points, descriptors = detector.detectAndCompute(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), mask.astype(np.uint8) * 255)
        native_pixels = np.asarray([point.pt for point in points], dtype=np.float64).reshape(-1, 2) + 0.5
        descriptors = descriptors if descriptors is not None else np.zeros((0, 128), dtype=np.float32)
        assert np.array_equal(features["points"], native_pixels) and np.array_equal(features["descriptors"], descriptors)
        assert len(points) == row["selectedFeatures"]
        native = model.image(row["imageId"])
        assert native.name == f"pano_camera{row['cameraIndex']}/{row['sourceId']}.jpg"
        assert np.array_equal(native.cam_from_world().matrix(), row["camFromWorld"])
        feature_sets[row["imageId"]] = {"pixels": native_pixels, "descriptors": descriptors, "sourceId": row["sourceId"],
            "transform": native.cam_from_world().matrix(), "camera": model.camera(native.camera_id), "center": native.projection_center()}
        views.append({"rank": row["rank"], "cameraIndex": row["cameraIndex"], "imageId": row["imageId"],
            **counts, "features": len(points), "inference": inference})

    pairs = []
    graph_nodes = {}
    graph_edges = []
    matcher = cv2.BFMatcher(cv2.NORM_L2)
    for expected_pair in expected["pairs"]:
        first_id, second_id = expected_pair["imageIds"]
        first, second = feature_sets[first_id], feature_sets[second_id]
        assert first["sourceId"] != second["sourceId"]
        matches = []
        if min(len(first["pixels"]), len(second["pixels"])) >= 2:
            forward = matcher.knnMatch(first["descriptors"], second["descriptors"], k=2)
            backward = matcher.knnMatch(second["descriptors"], first["descriptors"], k=2)
            ratio = protocol["feature"]["ratioThreshold"]
            reverse = {a.queryIdx: a.trainIdx for a, b in backward if a.distance < ratio * b.distance}
            matches = [(a.queryIdx, a.trainIdx) for a, b in forward if a.distance < ratio * b.distance and reverse.get(a.trainIdx) == a.queryIdx]
        assert len(matches) == expected_pair["mutualRatioMatches"]
        accepted = []
        for left, right in matches:
            observations = [first["pixels"][left], second["pixels"][right]]
            matrices = [item["camera"].calibration_matrix() @ item["transform"] for item in [first, second]]
            homogeneous = cv2.triangulatePoints(matrices[0], matrices[1], observations[0].reshape(2, 1), observations[1].reshape(2, 1)).ravel()
            if not np.isfinite(homogeneous).all() or abs(homogeneous[3]) <= 1e-12:
                continue
            point = homogeneous[:3] / homogeneous[3]
            transformed = [item["transform"][:, :3] @ point + item["transform"][:, 3] for item in [first, second]]
            if min(value[2] for value in transformed) <= 0:
                continue
            errors = [float(np.linalg.norm(item["camera"].img_from_cam(transformed[index]) - observations[index])) for index, item in enumerate([first, second])]
            rays = [point - item["center"] for item in [first, second]]
            angle = float(np.degrees(np.arccos(np.clip(np.dot(*rays) / np.linalg.norm(rays[0]) / np.linalg.norm(rays[1]), -1, 1))))
            if min(value[2] for value in transformed) <= 0 or max(errors) > protocol["geometry"]["maximumReprojectionPixels"] or angle < protocol["geometry"]["minimumParallaxDegrees"]:
                continue
            accepted.append({"keypointIndices": [left, right], "point": point.tolist(), "reprojectionPixels": errors, "parallaxDegrees": angle})
            nodes = []
            for key in [(first_id, left), (second_id, right)]:
                if key not in graph_nodes:
                    graph_nodes[key] = len(graph_nodes)
                nodes.append(graph_nodes[key])
            graph_edges.append(nodes)
        assert len(accepted) == expected_pair["fixedPoseMatches"] == len(expected_pair["matches"])
        for actual, recorded in zip(accepted, expected_pair["matches"], strict=True):
            assert actual["keypointIndices"] == recorded["keypointIndices"]
            for key in ["point", "reprojectionPixels", "parallaxDegrees"]:
                assert np.allclose(actual[key], recorded[key], rtol=1e-10, atol=1e-10)
        pairs.append({"imageIds": [first_id, second_id], "mutualRatioMatches": len(matches), "fixedPoseMatches": len(accepted)})
    assert len(pairs) == 96
    components = []
    if graph_edges:
        edges = np.asarray(graph_edges)
        graph = coo_matrix((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(len(graph_nodes), len(graph_nodes)))
        count, labels = connected_components(graph, directed=False)
        for component in range(count):
            members = sorted(key for key, value in graph_nodes.items() if labels[value] == component)
            physical = {feature_sets[key[0]]["sourceId"] for key in members}
            assert len(physical) < protocol["geometry"]["minimumPhysicalSources"]
            components.append({"members": members, "physicalSources": len(physical)})
    assert len(components) == len(expected["tracks"])
    actual_components = sorted((tuple(row["members"]), row["physicalSources"]) for row in components)
    expected_components = sorted((tuple(sorted((member["imageId"], member["keypointIndex"]) for member in row["members"])), row["physicalSources"]) for row in expected["tracks"])
    assert actual_components == expected_components
    assert expected["acceptedTracks"] == report["acceptedModelRelativeTracks"] == 0
    assert sum(pair["mutualRatioMatches"] for pair in pairs) == expected["mutualRatioMatches"]
    assert sum(pair["fixedPoseMatches"] for pair in pairs) == expected["fixedPoseMatches"]
    assert expected["cameraUpdates"] == expected["scaleUpdates"] == 0 and expected["floorQualified"] is False
    for binding in bindings.values():
        data = (ROOT / binding["path"]).read_bytes()
        assert len(data) == binding["bytes"] and sha(data) == binding["sha256"]
    result = {"schemaVersion": 1, "completed": True, "date": datetime.now(timezone.utc).isoformat(),
        "producer": {"path": str(Path(__file__).relative_to(ROOT)), "sha256": sha(producer_bytes)},
        "source": str(source.relative_to(ROOT)), "inputMode": "original-run" if args.raw else "retained-evidence",
        "modelInferenceReexecuted": session is not None, "modelSha256": report["model"]["sha256"],
        "bindings": list(bindings.values()), "views": views, "pairs": pairs, "components": components,
        "mutualRatioMatches": expected["mutualRatioMatches"], "fixedPoseMatches": expected["fixedPoseMatches"], "acceptedTracks": 0,
        "frozenInputsUnchanged": True, "floorQualified": False, "productionEligible": False,
        "limitations": ["Predicted ADE20K classes and model-relative feature geometry only; no ground-truth semantic or floor accuracy.",
            "Native128-grid labels and maximum probabilities use the declared nearest-neighbor source-view policy.",
            "SIFT mask constrains feature centers; descriptor support can extend beyond selected mask pixels.",
            "Research/evaluation-only SegFormer model; no production deployment or physical scale acceptance."]}
    (output / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"completed": True, "views": len(views), "pairs": len(pairs), "inferenceReexecuted": session is not None,
        "mutualRatioMatches": expected["mutualRatioMatches"], "fixedPoseMatches": expected["fixedPoseMatches"], "acceptedTracks": 0}))


if __name__ == "__main__":
    main()
