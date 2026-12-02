import argparse
import hashlib
import itertools
import json
import shutil
from datetime import datetime, timezone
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
WORKSPACE = ROOT / "artifacts/realism-01/connector-ground"
ORIGINAL = ROOT / "experience/evidence/realism-01/connector-rig/run-02"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def identity(path):
    return {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "sha256": digest(path)}


def triangulate(views, protocol):
    model = pycolmap.Reconstruction(ORIGINAL / "sparse/0")
    results, nodes, edges, keypoints = [], {}, [], {}
    ratio = protocol["feature"]["ratioThreshold"]
    maximum_error = protocol["geometry"]["maximumReprojectionPixels"]
    minimum_angle = protocol["geometry"]["minimumParallaxDegrees"]
    matcher = cv2.BFMatcher(cv2.NORM_L2)
    for view in views:
        image = model.image(view["imageId"])
        view["transform"] = image.cam_from_world().matrix()
        view["center"] = image.projection_center()
        view["camera"] = model.camera(image.camera_id)
        view["projection"] = view["camera"].calibration_matrix() @ view["transform"]
    for first, second in itertools.combinations(views, 2):
        if first["sourceId"] == second["sourceId"]:
            continue
        record = {"imageIds": [first["imageId"], second["imageId"]], "physicalSources": [first["sourceId"], second["sourceId"]],
            "features": [len(first["points"]), len(second["points"])], "mutualRatioMatches": 0, "fixedPoseMatches": 0, "matches": []}
        results.append(record)
        if min(record["features"]) < 2:
            continue
        forward = matcher.knnMatch(first["descriptors"], second["descriptors"], k=2)
        backward = matcher.knnMatch(second["descriptors"], first["descriptors"], k=2)
        reverse = {pair[0].queryIdx: pair[0].trainIdx for pair in backward if len(pair) == 2 and pair[0].distance < ratio * pair[1].distance}
        matches = [(pair[0].queryIdx, pair[0].trainIdx) for pair in forward if len(pair) == 2 and pair[0].distance < ratio * pair[1].distance
            and reverse.get(pair[0].trainIdx) == pair[0].queryIdx]
        record["mutualRatioMatches"] = len(matches)
        if not matches:
            continue
        first_indices, second_indices = np.asarray(matches).T
        pixels = [first["points"][first_indices], second["points"][second_indices]]
        homogeneous = cv2.triangulatePoints(first["projection"], second["projection"], pixels[0].T, pixels[1].T).T
        usable = np.isfinite(homogeneous).all(axis=1) & (np.abs(homogeneous[:, 3]) > 1e-12)
        points = np.full((len(matches), 3), np.nan)
        points[usable] = homogeneous[usable, :3] / homogeneous[usable, 3, None]
        positive, errors = np.ones(len(matches), dtype=bool), []
        for view, expected in zip([first, second], pixels, strict=True):
            camera_points = points @ view["transform"][:, :3].T + view["transform"][:, 3]
            positive &= camera_points[:, 2] > 0
            projected = view["camera"].img_from_cam(camera_points)
            errors.append(np.linalg.norm(projected - expected, axis=1))
        directions = [points - view["center"] for view in [first, second]]
        dot = np.sum(directions[0] * directions[1], axis=1) / np.linalg.norm(directions[0], axis=1) / np.linalg.norm(directions[1], axis=1)
        angles = np.degrees(np.arccos(np.clip(dot, -1, 1)))
        accepted = usable & positive & (np.maximum(*errors) <= maximum_error) & (angles >= minimum_angle)
        for match_index in np.flatnonzero(accepted):
            pair_nodes = []
            for view, point_index in zip([first, second], matches[match_index], strict=True):
                key = (view["imageId"], point_index)
                if key not in nodes:
                    nodes[key] = len(nodes)
                    keypoints[nodes[key]] = {"imageId": key[0], "keypointIndex": key[1], "sourceId": view["sourceId"]}
                pair_nodes.append(nodes[key])
            edges.append(pair_nodes)
            record["matches"].append({"keypointIndices": list(matches[match_index]), "point": points[match_index].tolist(),
                "reprojectionPixels": [float(error[match_index]) for error in errors], "parallaxDegrees": float(angles[match_index])})
        record["fixedPoseMatches"] = int(np.count_nonzero(accepted))
    tracks = []
    if edges:
        pairs = np.asarray(edges)
        graph = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(nodes), len(nodes)))
        count, labels = connected_components(graph, directed=False)
        by_id = {view["imageId"]: view for view in views}
        for component in range(count):
            members = [keypoints[int(index)] for index in np.flatnonzero(labels == component)]
            physical = {member["sourceId"] for member in members}
            track = {"members": members, "physicalSources": len(physical), "accepted": False}
            tracks.append(track)
            if len(physical) < protocol["geometry"]["minimumPhysicalSources"]:
                track["reason"] = "Fewer than three distinct physical sources"
                continue
            if len(physical) != len(members):
                track["reason"] = "Ambiguous component repeats a physical source"
                continue
            selected = [by_id[member["imageId"]] for member in members]
            pixels = [view["points"][member["keypointIndex"]] for view, member in zip(selected, members, strict=True)]
            rays = [np.r_[view["camera"].cam_from_img(pixel), 1.0] for view, pixel in zip(selected, pixels, strict=True)]
            point = pycolmap.triangulate_multi_view_point([view["transform"] for view in selected], np.asarray(rays))
            if point is None or not np.isfinite(point).all():
                track["reason"] = "Native multi-view triangulation did not return a finite point"
                continue
            observations = []
            for view, pixel in zip(selected, pixels, strict=True):
                camera_point = view["transform"][:, :3] @ point + view["transform"][:, 3]
                error = float(np.linalg.norm(view["camera"].img_from_cam(camera_point) - pixel))
                observations.append({"imageId": view["imageId"], "pixel": pixel.tolist(), "depth": float(camera_point[2]), "reprojectionPixels": error})
            angles = [float(np.degrees(pycolmap.calculate_triangulation_angle(first["center"], second["center"], point)))
                for first, second in itertools.combinations(selected, 2)]
            track.update({"point": point.tolist(), "observations": observations, "maximumParallaxDegrees": max(angles),
                "accepted": all(row["depth"] > 0 and row["reprojectionPixels"] <= maximum_error for row in observations) and max(angles) >= minimum_angle})
            if not track["accepted"]:
                track["reason"] = "Multi-view positive-depth, reprojection or parallax criterion failed"
    return {"pairs": results, "tracks": tracks, "acceptedTracks": sum(track["accepted"] for track in tracks),
        "mutualRatioMatches": sum(row["mutualRatioMatches"] for row in results), "fixedPoseMatches": sum(row["fixedPoseMatches"] for row in results),
        "cameraUpdates": 0, "scaleUpdates": 0, "floorQualified": False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    assert output.is_relative_to(WORKSPACE) and not output.exists()
    output.mkdir(parents=True)
    shutil.copyfile(Path(__file__), output / "executed-run.py")
    protocol_path = Path(__file__).with_name("protocol.json")
    shutil.copyfile(protocol_path, output / "protocol.json")
    protocol = json.loads(protocol_path.read_text())
    report = {"schemaVersion": 1, "completed": False, "startedAt": datetime.now(timezone.utc).isoformat(),
        "protocol": identity(protocol_path), "producer": identity(Path(__file__)), "views": [], "floorQualified": False,
        "geometryQualified": False, "humanReviewedMasks": False, "productionEligible": False}
    write(output / "result.json", report)
    original = json.loads((ORIGINAL / "result.json").read_text())
    rows = json.loads((ORIGINAL / "selected.json").read_text())
    assert [row["rank"] for row in rows] == protocol["sourceRanks"]
    assert Path(panorama.__file__).read_bytes() == (ORIGINAL / "producers/upstream-panorama.py").read_bytes()
    cv2.setNumThreads(2)
    processor = panorama.PanoProcessor(WORKSPACE / "sources", output / "projected", output / "partitions",
        panorama.PANO_RENDER_OPTIONS[panorama.PanoRenderType.PERSPECTIVE_OVERLAPPING])
    camera = panorama.create_virtual_camera(pano_width=6080, pano_height=3040, hfov_deg=90, vfov_deg=90)
    rays = panorama.get_virtual_camera_rays(camera)
    model = pycolmap.Reconstruction(ORIGINAL / "sparse/0")
    by_name = {image.name: image for image in model.images.values()}
    preprocessing = json.loads((WORKSPACE / "model/preprocessor_config.json").read_text())
    configuration = json.loads((WORKSPACE / "model/config.json").read_text())
    candidate_ids = [int(index) for index, name in configuration["id2label"].items() if name in protocol["candidateLabels"]]
    assert candidate_ids == [6, 11]
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    session = ort.InferenceSession(str(WORKSPACE / "model/onnx/model.onnx"), sess_options=options, providers=["CPUExecutionProvider"])
    assert session.get_providers() == ["CPUExecutionProvider"]
    detector = cv2.SIFT_create(nfeatures=protocol["feature"]["maximumFeatures"], contrastThreshold=protocol["feature"]["contrastThreshold"])
    selected_views = []
    for source in rows:
        source_path = WORKSPACE / "sources" / (source["id"] + ".jpg")
        source_record = next(record for record in original["sources"] if record["id"] == source["id"])
        assert digest(source_path) == source_record["file"]["sha256"]
        processor.process(source_path.name)
        for camera_index in protocol["virtualCameraIndices"]:
            name = f"pano_camera{camera_index}/{source_path.name}"
            image_path = output / "projected" / name
            expected = next(row for row in original["rendered"] if row["cameraIndex"] == camera_index and row["sourceId"] == source["id"])
            assert digest(image_path) == expected["image"]["sha256"]
            folder = output / f"rank-{source['rank']}-view-{camera_index}"
            folder.mkdir()
            shutil.copyfile(image_path, folder / "reference.jpg")
            with Image.open(image_path) as image:
                rgb = np.asarray(image.convert("RGB"))
                resized = image.convert("RGB").resize((preprocessing["size"]["width"], preprocessing["size"]["height"]), Image.Resampling(preprocessing["resample"]))
                values = np.asarray(resized, dtype=np.float32) * np.float32(preprocessing["rescale_factor"])
            values = (values - np.asarray(preprocessing["image_mean"], dtype=np.float32)) / np.asarray(preprocessing["image_std"], dtype=np.float32)
            logits = session.run(["logits"], {"pixel_values": np.ascontiguousarray(values.transpose(2, 0, 1)[None])})[0][0]
            assert logits.shape == (150, 128, 128) and np.isfinite(logits).all()
            labels = np.argmax(logits, axis=0).astype(np.uint8)
            shifted = logits - logits.max(axis=0, keepdims=True)
            confidence = (1 / np.exp(shifted).sum(axis=0)).astype(np.float32)
            np.savez_compressed(folder / "prediction.npz", labels=labels, confidence=confidence, logits=logits)
            label_pixels = cv2.resize(labels, (1520, 1520), interpolation=cv2.INTER_NEAREST)
            probability_pixels = cv2.resize(confidence, (1520, 1520), interpolation=cv2.INTER_NEAREST)
            directions = rays @ processor.cams_from_pano_rotation[camera_index]
            downward = np.degrees(np.arcsin(np.clip(directions[:, 1], -1, 1))).reshape(camera.width, camera.height).T
            partition_path = output / "partitions" / (name + ".png")
            with Image.open(partition_path) as image:
                partition = np.asarray(image) > 0
            assert int(np.count_nonzero(partition)) == expected["partitionPixels"]
            angular = partition & (downward > protocol["minimumDownwardDegrees"]) & (downward <= protocol["maximumDownwardDegrees"])
            semantic = np.isin(label_pixels, candidate_ids)
            thresholded = semantic & (probability_pixels >= protocol["minimumPredictedProbability"])
            mask = (angular & thresholded).astype(np.uint8) * 255
            Image.fromarray(mask).save(folder / "predicted-mask.png")
            Image.fromarray(labels).save(folder / "labels.png")
            points, descriptors = detector.detectAndCompute(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), mask)
            # OpenCV 像素中心从零开始；COLMAP 左上像素中心为 (0.5, 0.5)。
            coordinates = np.asarray([point.pt for point in points], dtype=np.float64).reshape(-1, 2) + 0.5
            descriptors = descriptors if descriptors is not None else np.zeros((0, 128), dtype=np.float32)
            np.savez_compressed(folder / "features.npz", points=coordinates, descriptors=descriptors)
            native = by_name[name]
            record = {"rank": source["rank"], "sourceId": source["id"], "cameraIndex": camera_index, "imageId": native.image_id,
                "reference": identity(folder / "reference.jpg"), "prediction": identity(folder / "prediction.npz"),
                "mask": identity(folder / "predicted-mask.png"), "featuresFile": identity(folder / "features.npz"),
                "partitionPixels": int(np.count_nonzero(partition)), "angularCandidatePixels": int(np.count_nonzero(angular)),
                "predictedRoadPixels": int(np.count_nonzero(angular & (label_pixels == 6))),
                "predictedSidewalkPixels": int(np.count_nonzero(angular & (label_pixels == 11))),
                "thresholdedCandidatePixels": int(np.count_nonzero(mask)), "selectedFeatures": len(points),
                "featureCoordinateConvention": "Native COLMAP pixel-edge coordinates; OpenCV keypoint coordinates plus0.5",
                "featureMaskScope": "SIFT keypoint centers only; descriptor support can extend outside predicted mask",
                "camFromWorld": native.cam_from_world().matrix().tolist(),
                "candidateLabelCounts": {configuration["id2label"][str(index)]: int(np.count_nonzero(angular & (label_pixels == index))) for index in [3, 6, 11, 12, 13, 20, 80, 83, 116, 127]}}
            report["views"].append(record)
            selected_views.append({"imageId": native.image_id, "sourceId": source["id"], "points": coordinates, "descriptors": descriptors})
            write(output / "result.json", report)
            print(json.dumps({"rank": source["rank"], "cameraIndex": camera_index, "maskPixels": record["thresholdedCandidatePixels"], "features": len(points)}), flush=True)
    geometry = triangulate(selected_views, protocol)
    write(output / "geometry.json", geometry)
    report.update({"completed": True, "finishedAt": datetime.now(timezone.utc).isoformat(),
        "model": identity(WORKSPACE / "model/onnx/model.onnx"), "modelConfiguration": identity(WORKSPACE / "model/config.json"),
        "preprocessing": identity(WORKSPACE / "model/preprocessor_config.json"), "geometry": identity(output / "geometry.json"),
        "physicalSources": len(rows), "virtualViews": len(report["views"]), "acceptedModelRelativeTracks": geometry["acceptedTracks"],
        "limits": [protocol["limitations"], protocol["modelUse"], "No dense surface, ground plane, collision, gravity or metric transformation was produced."]})
    write(output / "result.json", report)
    print(json.dumps({"completed": True, "views": len(report["views"]), "acceptedTracks": geometry["acceptedTracks"], "floorQualified": False}))


if __name__ == "__main__":
    main()
