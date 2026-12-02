import argparse
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import shutil

import numpy as np
import pycolmap


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "experience/evidence/realism-01/connector-east-geometry"
INTAKE = ROOT / "experience/evidence/realism-01/connector-east-images"
EVIDENCE = ROOT / "experience/evidence/realism-01/connector-east-geometry-qa"
WORKSPACE = ROOT / "artifacts/realism-01/connector-east-geometry-qa"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def identity(path):
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": sha(data)}


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def array_identity(array):
    values = np.ascontiguousarray(array)
    return {"shape": list(values.shape), "dtype": str(values.dtype), "sha256": sha(values.tobytes())}


def camera_record(camera):
    return {"id": camera.camera_id, "model": camera.model_name, "width": camera.width,
        "height": camera.height, "params": camera.params.tolist(), "hasPriorFocalLength": camera.has_prior_focal_length}


def database_observations(database_path, output, original):
    expected = original["database"]
    assert identity(database_path) == expected
    before = database_path.read_bytes()
    copy = output / "database-copy.db"
    shutil.copyfile(database_path, copy)
    assert copy.read_bytes() == before
    database = pycolmap.Database.open(copy)
    images = sorted(database.read_all_images(), key=lambda image: image.image_id)
    feature_rows = []
    for image in images:
        keypoints = database.read_keypoints(image.image_id)
        descriptors = database.read_descriptors(image.image_id)
        assert len(descriptors.data) == len(keypoints)
        feature_rows.append({"imageId": image.image_id, "name": image.name, "cameraId": image.camera_id,
            "keypoints": array_identity(keypoints), "descriptors": array_identity(descriptors.data), "descriptorType": str(descriptors.type)})
    stored_pairs, stored_matches = database.read_all_matches()
    stored_geometry_ids, stored_geometry = database.read_two_view_geometries()
    pair_rows = []
    for pair_id, matches in zip(stored_pairs, stored_matches, strict=True):
        pair_rows.append({"pairId": pair_id, "imageIds": list(pycolmap.pair_id_to_image_pair(pair_id)), "matches": array_identity(matches)})
    priors = []
    for prior in database.read_all_pose_priors():
        priors.append({"id": prior.pose_prior_id, "imageId": prior.corr_data_id.id,
            "hasPosition": prior.has_position(), "coordinateSystem": str(prior.coordinate_system),
            "position": [float(value) if np.isfinite(value) else None for value in prior.position],
            "hasGravity": prior.has_gravity(), "gravity": prior.gravity.tolist()})
    cameras = [camera_record(camera) for camera in database.read_all_cameras()]
    database.close()
    assert database_path.read_bytes() == before
    return {"source": expected, "originalUnchanged": True, "openedCopyOnly": True,
        "cameras": cameras, "images": feature_rows, "matches": sorted(pair_rows, key=lambda item: item["pairId"]),
        "twoViewGeometryRows": len(stored_geometry_ids), "twoViewGeometryPairIds": stored_geometry_ids,
        "posePriors": sorted(priors, key=lambda item: item["id"]),
        "limitations": "Actual native API inspection of an isolated database copy. Retained offline replay checks these observations against pair arrays; the raw database remains an ignored run artifact."}


def options(protocol):
    reader = pycolmap.ImageReaderOptions()
    reader.camera_model = protocol["cameraModel"]
    extraction = pycolmap.FeatureExtractionOptions()
    extraction.num_threads = protocol["threads"]
    extraction.use_gpu = False
    extraction.max_image_size = protocol["maximumFeatureImageSize"]
    extraction.sift.max_num_features = protocol["maximumFeaturesPerImage"]
    matching = pycolmap.FeatureMatchingOptions()
    matching.num_threads = protocol["threads"]
    matching.use_gpu = False
    verification = pycolmap.TwoViewGeometryOptions()
    verification.compute_relative_pose = True
    verification.ransac.random_seed = protocol["randomSeed"]
    mapping = pycolmap.IncrementalPipelineOptions()
    mapping.min_model_size = protocol["minimumModelSize"]
    mapping.num_threads = protocol["threads"]
    mapping.random_seed = protocol["randomSeed"]
    mapping.ba_use_gpu = False
    mapping.ba_refine_focal_length = protocol["refineFocalLength"]
    mapping.ba_refine_extra_params = protocol["refineDistortion"]
    mapping.ba_refine_principal_point = protocol["refinePrincipalPoint"]
    mapping.use_prior_position = False
    mapping.mapper.num_threads = protocol["threads"]
    mapping.mapper.random_seed = protocol["randomSeed"]
    mapping.triangulation.random_seed = protocol["randomSeed"]
    return {"reader": reader, "extraction": extraction, "matching": matching, "verification": verification, "mapping": mapping}


def measure(native):
    dependencies = []

    def read(path):
        dependencies.append(identity(path))
        return json.loads(path.read_bytes())

    report = read(SOURCE / "run-02/result.json")
    protocol = read(SOURCE / "run-02/protocol.json")
    settings = read(SOURCE / "run-02/settings.json")
    assignment = read(SOURCE / "inputs/assignment.json")
    acquisition = read(SOURCE / "inputs/acquisition.json")
    intake_assignment = read(INTAKE / "assignment.json")
    intake_acquisition = read(INTAKE / "acquisition.json")
    assert assignment == intake_assignment and acquisition == intake_acquisition
    assert report["completed"] and report["stage"] == "complete"
    assert report["modelCount"] == len(report["models"]) == 0
    assert report["registeredPhotoNames"] == []
    assert report["heldoutPixelsUsedForFitting"] is False and report["sourceGeolocationUsedForFitting"] is False
    assert report["subjectIdentityVerified"] is False and report["surfaceQualified"] is False and report["routeQualified"] is False
    assert report["focalPriorImported"] is True
    assert report["database"] == native["source"] and native["originalUnchanged"] and native["openedCopyOnly"]
    assert identity(SOURCE / "run-02/executed-run.py")["sha256"] == report["producer"]["sha256"]
    dependencies.append(identity(SOURCE / "run-02/executed-run.py"))
    assert identity(SOURCE / "run-02/protocol.json")["sha256"] == report["protocol"]["sha256"]
    assert identity(SOURCE / "inputs/assignment.json")["sha256"] == report["assignment"]["sha256"]
    assert identity(SOURCE / "inputs/acquisition.json")["sha256"] == report["acquisition"]["sha256"]
    fit = {item["id"] + ".jpg": item for item in assignment["records"] if item["role"] == "fit"}
    assert len(fit) == 6 and sorted(item["rank"] for item in fit.values()) == protocol["fitRanks"]
    assert set(report["unregisteredPhotoNames"]) == set(fit)
    native_images = {item["imageId"]: item for item in native["images"]}
    assert {item["name"] for item in native_images.values()} == set(fit)
    assert len(native_images) == 6 and len(native["cameras"]) == 1
    assert native["cameras"] == report["initialCameras"]
    assert len(native["posePriors"]) == 6
    assert all(not prior["hasPosition"] and prior["position"] == [None, None, None] for prior in native["posePriors"])
    assert all(prior["coordinateSystem"] == "PosePriorCoordinateSystem.UNDEFINED" for prior in native["posePriors"])
    assert {prior["imageId"] for prior in native["posePriors"]} == set(native_images)
    assert native["twoViewGeometryRows"] == 0 and native["twoViewGeometryPairIds"] == []

    expected_options = options(protocol)
    assert {name: option.summary() for name, option in expected_options.items()} == settings
    assert expected_options["mapping"].use_prior_position is False
    observed_camera = native["cameras"][0]
    camera = pycolmap.Camera.create_from_model_name(observed_camera["id"], observed_camera["model"],
        observed_camera["params"][0], observed_camera["width"], observed_camera["height"])
    camera.params = np.asarray(observed_camera["params"])
    camera.has_prior_focal_length = observed_camera["hasPriorFocalLength"]
    assert camera_record(camera) == observed_camera
    feature_path = SOURCE / "run-02/pair-observations.npz"
    dependencies.append(identity(feature_path))
    arrays = np.load(feature_path, allow_pickle=False)
    assert len(arrays.files) == 6 + 2 * 15
    feature_counts = []
    for feature in report["features"]:
        identifier = feature["imageId"]
        values = arrays["points_" + str(identifier)]
        assert np.isfinite(values).all() and values.shape[1] == 6
        assert native_images[identifier]["keypoints"] == array_identity(values)
        assert native_images[identifier]["name"] == feature["image"]
        assert len(values) == feature["count"] == native_images[identifier]["descriptors"]["shape"][0]
        feature_counts.append({"imageId": identifier, "image": feature["image"], "count": len(values)})

    # 独立重算全部官方两视图验证，同时区分数据库持久化记录与默认返回值。
    saved = {item["pairId"]: item for item in native["matches"]}
    expected_pairs = {tuple(sorted(pair)) for pair in itertools.combinations(native_images, 2)}
    actual_pairs, recomputed = set(), []
    for pair in report["pairs"]:
        first, second = pair["imageIds"]
        pair_id = pycolmap.image_pair_to_pair_id(first, second)
        actual_pairs.add(tuple(sorted([first, second])))
        key = f"{first}_{second}"
        matches, inliers = arrays["tentative_" + key], arrays["inliers_" + key]
        assert matches.shape == (pair["tentativeMatches"], 2) and inliers.shape == (pair["verifiedInliers"], 2)
        assert pair["images"] == [native_images[first]["name"], native_images[second]["name"]]
        assert pair["verifiedInliers"] == 0
        if pair_id in saved:
            canonical = matches[:, ::-1] if first > second else matches
            assert saved[pair_id]["matches"] == array_identity(canonical)
        else:
            assert len(matches) == 0
        assert pair["configuration"] == "TwoViewGeometryConfiguration.DEGENERATE"
        assert pair["cam2FromCam1"] is None and all(pair[name] is None for name in ["E", "F", "H"])
        first_points, second_points = arrays["points_" + str(first)][:, :2], arrays["points_" + str(second)][:, :2]
        assert not len(matches) or (int(matches[:, 0].max()) < len(first_points) and int(matches[:, 1].max()) < len(second_points))
        geometry = pycolmap.estimate_two_view_geometry(camera, first_points, camera, second_points, matches, expected_options["verification"])
        assert len(geometry.inlier_matches) == 0
        recomputed.append({"imageIds": [first, second], "tentativeMatches": len(matches),
            "storedTentativeRow": pair_id in saved, "storedTwoViewGeometryRow": False,
            "reestimatedConfiguration": str(pycolmap.TwoViewGeometryConfiguration(geometry.config)),
            "reestimatedInliers": len(geometry.inlier_matches)})
    assert actual_pairs == expected_pairs and len(recomputed) == 15
    assert len(saved) == sum(row["storedTentativeRow"] for row in recomputed)
    assert sum(row["tentativeMatches"] for row in recomputed) == 196
    for item in dependencies:
        assert identity(ROOT / item["path"]) == item
    return {"features": feature_counts, "keypoints": sum(row["count"] for row in feature_counts), "pairs": recomputed,
        "storedTentativeRows": len(saved), "tentativeMatches": sum(row["tentativeMatches"] for row in recomputed),
        "storedTwoViewGeometryRows": 0, "reestimatedVerifiedPairs": 0, "reportedModels": 0,
        "focalPriorPixels": observed_camera["params"][0], "validPositionPriors": 0,
        "posePriorRecords": len(native["posePriors"]), "mappingUsesPositionPriors": False,
        "dependencies": dependencies, "routeQualified": False,
        "limitations": "Independent native database-copy observation plus native two-view re-estimation from retained feature/match arrays. Feature extraction, descriptor matching and mapping were not rerun. The actual producer reports zero models; absent stored verification and independently re-estimated zero inliers agree. Photo subjects, source geolocation, ground, scale, surface and route quality remain unverified."}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    parser.add_argument("--database", type=Path)
    parser.add_argument("--retain", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.verify:
        manifest = json.loads((EVIDENCE / "manifest.json").read_bytes())
        for item in manifest["files"]:
            value = (EVIDENCE / item["path"]).read_bytes()
            assert len(value) == item["bytes"] and sha(value) == item["sha256"]
        native = json.loads((EVIDENCE / "native-database.json").read_bytes())
        report = json.loads((EVIDENCE / "report.json").read_bytes())
        assert report["producerSha256"] == sha(Path(__file__).read_bytes())
        assert measure(native) == report["measurements"]
        print(json.dumps({"verifiedFiles": len(manifest["files"]), "nativeObservedDatabaseRows": 9,
            "reestimatedPairs": 15, "verifiedPairs": 0, "rawDatabaseOpened": False, "routeQualified": False}))
        return
    assert args.output is not None and args.database is not None
    output = args.output.resolve()
    assert output.is_relative_to(WORKSPACE) and not output.exists()
    output.mkdir(parents=True)
    original = json.loads((SOURCE / "run-02/result.json").read_bytes())
    native = database_observations(args.database.resolve(), output, original)
    write(output / "native-database.json", native)
    measurement = measure(native)
    report = {"date": datetime.now(timezone.utc).isoformat(), "measurements": measurement,
        "producerSha256": sha(Path(__file__).read_bytes()), "libraries": {"pycolmap": pycolmap.__version__, "numpy": np.__version__}}
    write(output / "report.json", report)
    shutil.copyfile(__file__, output / "executed-audit.py")
    if args.retain:
        assert not EVIDENCE.exists()
        EVIDENCE.mkdir(parents=True)
        files = []
        for source in [output / "report.json", output / "native-database.json", output / "executed-audit.py", Path(__file__).with_name("requirements.txt")]:
            destination = EVIDENCE / source.name
            shutil.copyfile(source, destination)
            value = destination.read_bytes()
            files.append({"path": source.name, "bytes": len(value), "sha256": sha(value), "source": str(source.relative_to(ROOT)),
                "date": report["date"], "rights": "Repository-authored numerical verification; source image derivatives retain CC BY-SA4.0 attribution from source intake",
                "location": "Six metadata-selected Nikon photographs associated with the eastern Kyoto route candidate; subjects and physical location unverified",
                "method": "Native database API on an isolated copy, native array identities and independent native two-view estimation",
                "limitations": measurement["limitations"]})
        write(EVIDENCE / "manifest.json", {"schemaVersion": 1, "files": files, "rawDatabaseRetained": False, "routeQualified": False})
    print(json.dumps({"output": str(output.relative_to(ROOT)), "nativeStoredTentativeRows": len(native["matches"]),
        "reestimatedPairs": len(measurement["pairs"]), "verifiedPairs": 0, "routeQualified": False}))


if __name__ == "__main__":
    main()
