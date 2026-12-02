import argparse
import gzip
import hashlib
import importlib.metadata
import itertools
import json
import math
import shutil
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pycolmap
from PIL import ExifTags, Image


ROOT = Path(__file__).resolve().parents[3]
WORKSPACE = ROOT / "artifacts/realism-01/connector-east-geometry"
SOURCE = ROOT / "experience/evidence/realism-01/connector-route-sources/responses/origin-panoramax.mapcomplete.org-001.json.gz"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def identity(path):
    return {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "sha256": digest(path)}


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def camera_record(camera):
    return {"id": camera.camera_id, "model": camera.model_name, "width": camera.width,
        "height": camera.height, "params": camera.params.tolist(), "hasPriorFocalLength": camera.has_prior_focal_length}


def model_record(model):
    images = [model.image(identifier) for identifier in sorted(model.reg_image_ids())]
    cameras = [camera_record(camera) for camera in model.cameras.values()]
    records, observation_errors, angles = [], [], []
    nonpositive = 0
    for point_id, point in sorted(model.points3D.items()):
        observations, centers = [], []
        for element in point.track.elements:
            image = model.image(element.image_id)
            camera_point = image.cam_from_world() * point.xyz
            measured = image.points2D[element.point2D_idx].xy
            predicted = model.camera(image.camera_id).img_from_cam(camera_point)
            error = None if predicted is None else float(np.linalg.norm(predicted - measured))
            if camera_point[2] <= 0 or predicted is None:
                nonpositive += 1
            if error is not None:
                observation_errors.append(error)
            centers.append(image.projection_center())
            observations.append({"imageId": image.image_id, "image": image.name, "point2DIndex": element.point2D_idx,
                "xy": measured.tolist(), "predictedXy": None if predicted is None else predicted.tolist(),
                "cameraDepth": float(camera_point[2]), "reprojectionPixels": error})
        parallax = [float(np.degrees(pycolmap.calculate_triangulation_angle(first, second, point.xyz)))
            for first, second in itertools.combinations(centers, 2)]
        maximum_angle = max(parallax) if parallax else None
        if maximum_angle is not None:
            angles.append(maximum_angle)
        records.append({"id": point_id, "xyz": point.xyz.tolist(), "rgb": point.color.tolist(),
            "nativeErrorPixels": point.error, "maximumParallaxDegrees": maximum_angle, "observations": observations})
    centers = [{"imageId": image.image_id, "image": image.name, "cameraId": image.camera_id,
        "center": image.projection_center().tolist(), "camFromWorld": image.cam_from_world().matrix().tolist()} for image in images]
    baselines = [{"images": [first["image"], second["image"]],
        "arbitraryUnits": float(np.linalg.norm(np.asarray(first["center"]) - second["center"]))}
        for first, second in itertools.combinations(centers, 2)]
    return {"registeredImages": len(images), "points3D": len(records), "cameras": cameras, "images": centers,
        "points": records, "baselines": baselines,
        "meanNativeReprojectionErrorPixels": model.compute_mean_reprojection_error() if records else None,
        "maximumObservedReprojectionErrorPixels": max(observation_errors) if observation_errors else None,
        "minimumPointMaximumParallaxDegrees": min(angles) if angles else None,
        "nonpositiveDepthObservations": nonpositive,
        "photoContentGeometryOnly": True, "subjectIdentityVerified": False, "surfaceQualified": False, "routeQualified": False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--intake", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    intake, output = args.intake.resolve(), args.output.resolve()
    assert intake.is_relative_to(ROOT / "artifacts/realism-01/connector-east-images")
    assert output.is_relative_to(WORKSPACE) and not output.exists()
    protocol_path = Path(__file__).with_name("protocol.json")
    protocol = json.loads(protocol_path.read_text())
    sources = json.loads(gzip.decompress(SOURCE.read_bytes()))["features"]
    selected = sorted([row for row in sources if row["collection"] == protocol["sourceCollection"]
        and row["properties"]["geovisio:rank_in_collection"] in protocol["fitRanks"]], key=lambda row: row["properties"]["geovisio:rank_in_collection"])
    assert len(selected) == 6
    assert [row["properties"]["geovisio:rank_in_collection"] for row in selected] == protocol["fitRanks"]
    expected_names = {row["id"] + ".jpg" for row in selected}
    assert {path.name for path in (intake / "fit").glob("*.jpg")} == expected_names
    assignment_path, acquisition_path = intake / "assignment.json", intake / "acquisition.json"
    assignment = json.loads(assignment_path.read_text())
    acquisition = json.loads(acquisition_path.read_text())
    assert assignment["sourceSha256"] == digest(SOURCE)
    assert acquisition["completed"] and acquisition["assignmentSha256"] == digest(assignment_path)
    source_roles = {row["id"]: row["role"] for row in assignment["records"]}
    assert {identifier + ".jpg" for identifier, role in source_roles.items() if role == "fit"} == expected_names
    acquired = {row["id"]: row for row in acquisition["records"]}
    duplicate_groups = {}
    for row in acquisition["records"]:
        assert row["role"] == source_roles[row["id"]]
        duplicate_groups.setdefault(row["images"]["hd"]["decodedRgbSha256"], []).append(row["id"])
    cross_role_duplicates = [identifiers for identifiers in duplicate_groups.values()
        if "fit" in {source_roles[identifier] for identifier in identifiers} and len(identifiers) > 1]
    assert not cross_role_duplicates, "Fitting imagery has decoded duplicates across the assigned inputs."
    output.mkdir(parents=True)
    shutil.copyfile(Path(__file__), output / "executed-run.py")
    shutil.copyfile(protocol_path, output / "protocol.json")
    image_directory = output / "images"
    image_directory.mkdir()
    report = {"schemaVersion": 1, "completed": False, "startedAt": datetime.now(timezone.utc).isoformat(),
        "protocol": identity(protocol_path), "producer": identity(Path(__file__)), "sourceMetadata": identity(SOURCE),
        "assignment": identity(assignment_path), "acquisition": identity(acquisition_path), "crossRoleDecodedDuplicates": cross_role_duplicates,
        "versions": {name: importlib.metadata.version(name) for name in ["pycolmap", "numpy", "Pillow"]},
        "sources": [], "models": [], "sourceGeolocationUsedForFitting": False,
        "heldoutPixelsUsedForFitting": False, "subjectIdentityVerified": False, "surfaceQualified": False, "routeQualified": False}
    write(output / "result.json", report)
    decoded = set()
    for source in selected:
        metadata = source["properties"]["pers:interior_orientation"]
        assert metadata["camera_model"] == "NIKON D5300" and metadata["focal_length"] == 18
        assert metadata["sensor_array_dimensions"] == [6000, 4000]
        assert source["properties"]["license"] == "CC-BY-SA-4.0"
        filename = intake / "fit" / (source["id"] + ".jpg")
        acquired_image = acquired[source["id"]]["images"]["hd"]
        assert acquired_image["path"] == "fit/" + filename.name
        assert acquired_image["bytes"] == filename.stat().st_size and acquired_image["sha256"] == digest(filename)
        bitmap = pycolmap.Bitmap.read(filename, as_rgb=True)
        assert bitmap is not None and bitmap.width == 6000 and bitmap.height == 4000
        native_pixels = bitmap.to_array()
        assert native_pixels.shape == (4000, 6000, 3) and native_pixels.dtype == np.uint8
        with Image.open(filename) as image:
            image.load()
            assert image.size == (6000, 4000)
            exif = image.getexif()
            photo = exif.get_ifd(ExifTags.IFD.Exif)
            assert exif.get(ExifTags.Base.Model) == "NIKON D5300"
            assert float(photo[ExifTags.Base.FocalLength]) == 18
            decoded_hash = hashlib.sha256(image.convert("RGB").tobytes()).hexdigest()
            assert decoded_hash == acquired_image["decodedRgbSha256"]
            primary_pixels = np.asarray(image.convert("RGB"))
            differences = np.abs(native_pixels.astype(np.int16) - primary_pixels.astype(np.int16))
            decoder_comparison = {"nativeRgbSha256": hashlib.sha256(native_pixels.tobytes()).hexdigest(),
                "pillowPrimaryRgbSha256": decoded_hash, "equalChannels": int(np.count_nonzero(differences == 0)),
                "totalChannels": int(differences.size), "maximumAbsoluteChannelDifference": int(differences.max()),
                "meanAbsoluteChannelDifference": float(differences.mean()),
                "nativeDimensions": [bitmap.width, bitmap.height], "pillowContainer": image.format,
                "pillowEmbeddedFrames": getattr(image, "n_frames", 1), "pillowSelectedFrame": image.tell()}
            assert decoder_comparison["maximumAbsoluteChannelDifference"] == 0, "Native image decode differs from the assigned primary frame."
            assert decoded_hash not in decoded
            decoded.add(decoded_hash)
            native_exif = {"model": exif.get(ExifTags.Base.Model), "focalLengthMillimetres": float(photo[ExifTags.Base.FocalLength]),
                "focalLengthIn35mmFilm": photo.get(ExifTags.Base.FocalLengthIn35mmFilm), "orientation": exif.get(ExifTags.Base.Orientation)}
        destination = image_directory / filename.name
        shutil.copyfile(filename, destination)
        assert digest(destination) == digest(filename)
        report["sources"].append({"rank": source["properties"]["geovisio:rank_in_collection"], "sourceId": source["id"],
            "file": identity(filename), "decodedRgbSha256": decoded_hash, "nativeExif": native_exif,
            "nativeDecode": decoder_comparison})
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
    write(output / "settings.json", {name: settings.summary() for name, settings in [
        ("reader", reader), ("extraction", extraction), ("matching", matching), ("verification", verification), ("mapping", mapping)]})
    write(output / "api.txt", {name: getattr(pycolmap, name).__doc__ for name in ["extract_features", "match_exhaustive", "incremental_mapping"]})
    database_path = output / "database.db"
    report["stage"] = "feature-extraction"
    write(output / "result.json", report)
    pycolmap.extract_features(database_path, image_directory, camera_mode=pycolmap.CameraMode.SINGLE,
        reader_options=reader, extraction_options=extraction, device=pycolmap.Device.cpu)
    database = pycolmap.Database.open(database_path)
    report["initialCameras"] = [camera_record(camera) for camera in database.read_all_cameras()]
    assert len(report["initialCameras"]) == 1
    report["focalPriorImported"] = all(camera["hasPriorFocalLength"] for camera in report["initialCameras"])
    database.close()
    write(output / "result.json", report)
    assert report["focalPriorImported"], "Native EXIF did not supply an official reader focal prior; mapping is not admitted."
    report["stage"] = "exhaustive-matching"
    write(output / "result.json", report)
    pycolmap.match_exhaustive(database_path, matching_options=matching, verification_options=verification, device=pycolmap.Device.cpu)
    database = pycolmap.Database.open(database_path)
    images = sorted(database.read_all_images(), key=lambda image: image.name)
    assert len(images) == 6 and {image.name for image in images} == expected_names
    report["features"] = [{"imageId": image.image_id, "image": image.name, "count": len(database.read_keypoints(image.image_id))} for image in images]
    arrays = {"points_" + str(image.image_id): database.read_keypoints(image.image_id) for image in images}
    report["pairs"] = []
    for first, second in itertools.combinations(images, 2):
        pair_key = f"{first.image_id}_{second.image_id}"
        tentative = database.read_matches(first.image_id, second.image_id)
        geometry = database.read_two_view_geometry(first.image_id, second.image_id)
        arrays["tentative_" + pair_key] = tentative
        arrays["inliers_" + pair_key] = geometry.inlier_matches
        pose = geometry.cam2_from_cam1
        report["pairs"].append({"imageIds": [first.image_id, second.image_id], "images": [first.name, second.name],
            "tentativeMatches": len(tentative), "verifiedInliers": len(geometry.inlier_matches),
            "configuration": str(pycolmap.TwoViewGeometryConfiguration(geometry.config)),
            "triangulationAngleDegrees": math.degrees(geometry.tri_angle) if geometry.tri_angle >= 0 else None,
            "cam2FromCam1": None if pose is None else pose.matrix().tolist(),
            "E": None if geometry.E is None else geometry.E.tolist(),
            "F": None if geometry.F is None else geometry.F.tolist(),
            "H": None if geometry.H is None else geometry.H.tolist()})
    database.close()
    np.savez_compressed(output / "pair-observations.npz", **arrays)
    report["stage"] = "incremental-mapping"
    write(output / "result.json", report)
    models = pycolmap.incremental_mapping(database_path, image_directory, output / "sparse", options=mapping)
    for model_id, model in models.items():
        report["models"].append({"id": model_id, **model_record(model)})
    report["completed"] = True
    report["stage"] = "complete"
    report["finishedAt"] = datetime.now(timezone.utc).isoformat()
    report["database"] = identity(database_path)
    report["modelCount"] = len(models)
    report["registeredPhotoNames"] = sorted({image["image"] for model in report["models"] for image in model["images"]})
    report["unregisteredPhotoNames"] = sorted(expected_names - set(report["registeredPhotoNames"]))
    write(output / "result.json", report)
    print(json.dumps({"completed": True, "fittingPhotos": 6, "pairs": len(report["pairs"]),
        "verifiedPairs": sum(pair["verifiedInliers"] > 0 for pair in report["pairs"]), "models": len(models), "routeQualified": False}))


if __name__ == "__main__":
    main()
