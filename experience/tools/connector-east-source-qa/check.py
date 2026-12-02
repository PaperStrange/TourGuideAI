import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
from urllib.parse import urljoin

import numpy as np
from PIL import ExifTags, Image
import pycolmap


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "experience/evidence/realism-01/connector-east-images"
WORKSPACE = ROOT / "artifacts/realism-01/connector-east-source-qa"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def decode(path):
    with Image.open(path) as image:
        container = image.format
        frame_count = getattr(image, "n_frames", 1)
        image.seek(0)
        image.load()
        assert image.mode == "RGB"
        image_exif = image.getexif()
        photo_exif = image_exif.get_ifd(ExifTags.IFD.Exif)
        pixels = np.asarray(image.convert("RGB")).copy()
        focal = photo_exif.get(ExifTags.Base.FocalLength)
        fields = {"size": list(image.size), "format": container, "mode": image.mode,
            "decodedFrameIndex": image.tell(), "declaredFrameCount": frame_count,
            "orientation": image_exif.get(ExifTags.Base.Orientation, 1), "decodedRgbSha256": sha(pixels.tobytes()),
            "nativeExif": {"make": image_exif.get(ExifTags.Base.Make), "model": image_exif.get(ExifTags.Base.Model),
                "focalLengthMm": float(focal) if focal is not None else None,
                "focalLength35mm": photo_exif.get(ExifTags.Base.FocalLengthIn35mmFilm),
                "dateTimeOriginal": photo_exif.get(ExifTags.Base.DateTimeOriginal)}}
        return fields, pixels


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-root", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    assert output.is_relative_to(WORKSPACE) and not output.exists()
    output.mkdir(parents=True)
    producer = Path(__file__).read_bytes()
    (output / "executed-check.py").write_bytes(producer)
    dependencies = {}

    def bind(path):
        data = path.read_bytes()
        dependencies[str(path.relative_to(ROOT))] = {"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": sha(data)}
        return data

    def read(path):
        return json.loads(bind(path))

    manifest = read(SOURCE / "manifest.json")
    listed = {record["path"] for record in manifest["files"]}
    assert len(listed) == len(manifest["files"]) == 105
    actual = {str(path.relative_to(SOURCE)) for path in SOURCE.rglob("*") if path.is_file() and path.name not in {"manifest.json", "README.md"}}
    assert actual == listed
    for record in manifest["files"]:
        data = bind(SOURCE / record["path"])
        assert len(data) == record["bytes"] and sha(data) == record["sha256"]
    for record in [manifest["source"], manifest["producer"]]:
        assert sha(bind(ROOT / record["path"])) == record["sha256"]
    catalog = json.loads(gzip.decompress(bind(ROOT / manifest["source"]["path"])))
    catalog_by_id = {item["id"]: item for item in catalog["features"]}
    assignment = read(SOURCE / "assignment.json")
    acquisition = read(SOURCE / "acquisition.json")
    assert assignment["sourceSha256"] == manifest["source"]["sha256"]
    assert acquisition["assignmentSha256"] == sha((SOURCE / "assignment.json").read_bytes())
    assert acquisition["completed"] and acquisition["geometryQualified"] is False
    roles = {row["id"]: row for row in assignment["records"]}
    assert len(roles) == len(assignment["records"]) == 14
    assert Counter(row["role"] for row in roles.values()) == {"fit": 6, "reserved": 2, "phone": 6}
    expected_ranks = {"fit": [888, 889, 890, 891, 892, 894], "reserved": [885, 893], "phone": [895, 896, 897, 898, 21799, 21800]}
    for role, ranks in expected_ranks.items():
        assert sorted(row["rank"] for row in roles.values() if row["role"] == role) == ranks
    declarations = [assignment]
    declarations.extend(read(SOURCE / path) for path in manifest["previousAssignments"])
    assert len(declarations) == 3
    assert all(declaration["records"] == assignment["records"] for declaration in declarations)
    earliest = min(datetime.fromisoformat(item["declaredAt"]) for item in declarations)
    assert earliest == datetime.fromisoformat(read(SOURCE / "history/run-01/assignment.json")["declaredAt"])
    image_receipts = []
    for path in sorted(listed):
        if path.endswith(".jpg.http.json"):
            receipt = read(SOURCE / path)
            assert datetime.fromisoformat(receipt["collectedAt"]) > earliest
            image_receipts.append({"path": path, "collectedAt": receipt["collectedAt"], "status": receipt["status"]})
    acquired = {row["id"]: row for row in acquisition["records"]}
    assert set(acquired) == set(roles)
    images, dates, hd_actual = [], [], []
    byte_groups = {"hd": defaultdict(list), "sd": defaultdict(list)}
    rgb_groups = {"hd": defaultdict(list), "sd": defaultdict(list)}
    raw_bindings = []
    for identifier, role in roles.items():
        record = acquired[identifier]
        assert record["role"] == role["role"] and record["rank"] == role["rank"]
        item = read(SOURCE / record["metadata"])
        assert sha((SOURCE / record["metadata"]).read_bytes()) == record["metadataSha256"]
        assert item["id"] == identifier and item["collection"] == role["collection"]
        historical_item = catalog_by_id[identifier]
        for source in [item, historical_item]:
            assert source["properties"]["license"] == role["license"] == "CC-BY-SA-4.0"
            assert source["providers"] == role["providers"]
            assert "ravidwivedi" in [provider["name"] for provider in source["providers"]]
            assert source["properties"]["pers:interior_orientation"] == role["camera"]
            assert source["geometry"]["coordinates"] == role["declaredCoordinates"]
        exif = item["properties"]["exif"]
        assert exif.get("Exif.Image.DateTime") == role["imageDateTime"]
        assert exif.get("Exif.Photo.DateTimeOriginal") == role["originalDateTime"]
        assert item["properties"]["datetime"] == role["datetime"]
        image_clock = datetime.strptime(role["imageDateTime"], "%Y:%m:%d %H:%M:%S")
        original_clock = datetime.fromisoformat(role["originalDateTime"])
        stac_clock = datetime.fromisoformat(role["datetime"])
        dates.append({"id": identifier, "rank": role["rank"], "role": role["role"], "stacDateTime": role["datetime"],
            "imageDateTime": role["imageDateTime"], "dateTimeOriginal": role["originalDateTime"],
            "calendarDateConflict": image_clock.date() != original_clock.date(),
            "naiveClockDifferenceSeconds": (image_clock - original_clock).total_seconds(),
            "stacOriginalWholeSecondFieldsEqual": stac_clock.replace(tzinfo=None, microsecond=0) == original_clock,
            "timezoneInterpretationVerified": False})
        for resolution, image in record["images"].items():
            assert resolution in {"hd", "sd"}
            receipt = read(SOURCE / image["receipt"])
            assert all(receipt[key] == image[key] for key in ["url", "finalUrl", "status", "collectedAt", "bytes", "sha256"])
            assert receipt["status"] == 200
            assert image["url"] == urljoin(role["source"], item["assets"][resolution]["href"])
            assert image["catalogAssetUrl"] == historical_item["assets"][resolution]["href"]
            assert datetime.fromisoformat(image["collectedAt"]) > datetime.fromisoformat(assignment["declaredAt"])
            assert image["decodedFrameIndex"] == 0 and image["mode"] == "RGB" and image["orientation"] == 1
            byte_groups[resolution][image["sha256"]].append(identifier)
            rgb_groups[resolution][image["decodedRgbSha256"]].append(identifier)
            if resolution == "sd":
                path = SOURCE / image["path"]
                data = bind(path)
                assert len(data) == image["bytes"] and sha(data) == image["sha256"]
                decoded, _ = decode(path)
                assert all(decoded[key] == image[key] for key in decoded)
            if resolution == "hd":
                assert image["size"] == role["camera"]["sensor_array_dimensions"]
                assert image["nativeExif"]["dateTimeOriginal"] == role["originalDateTime"]
                if role["role"] in {"fit", "reserved"}:
                    assert image["format"] == "MPO" and image["declaredFrameCount"] == 3
                    assert image["nativeExif"]["model"] == "NIKON D5300" and image["nativeExif"]["focalLengthMm"] == 18.0
                else:
                    assert image["format"] == "JPEG" and image["declaredFrameCount"] == 1
                if args.raw_root:
                    path = args.raw_root.resolve() / image["path"]
                    data = path.read_bytes()
                    assert len(data) == image["bytes"] and sha(data) == image["sha256"]
                    raw_bindings.append({"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": sha(data)})
                    decoded, pixels = decode(path)
                    assert all(decoded[key] == image[key] for key in decoded)
                    bitmap = pycolmap.Bitmap.read(path, as_rgb=True)
                    assert bitmap is not None
                    native = bitmap.to_array()
                    assert native.shape == pixels.shape and native.dtype == pixels.dtype == np.uint8
                    equal = np.array_equal(native, pixels)
                    assert equal
                    hd_actual.append({"id": identifier, "rank": role["rank"], "role": role["role"],
                        "fileSha256": image["sha256"], "pillowPrimaryRgbSha256": decoded["decodedRgbSha256"],
                        "nativeRgbSha256": sha(native.tobytes()), "equalChannels": int(native.size),
                        "nativeDimensions": [bitmap.width, bitmap.height], "primaryFrame": 0,
                        "container": decoded["format"], "declaredFrames": decoded["declaredFrameCount"]})
            images.append({"id": identifier, "rank": role["rank"], "role": role["role"], "resolution": resolution,
                "fileSha256": image["sha256"], "decodedRgbSha256": image["decodedRgbSha256"], "bytes": image["bytes"],
                "width": image["size"][0], "height": image["size"][1], "format": image["format"], "primaryFrame": 0})
    assert len(images) == acquisition["decodedImages"] == 28
    assert sum(row["bytes"] for row in images) == acquisition["imageBytes"]
    duplicate_groups = []
    for mode, groups in [("bytes", byte_groups), ("decodedPrimaryRGB", rgb_groups)]:
        for resolution, hashes in groups.items():
            for digest, identifiers in hashes.items():
                if len(identifiers) > 1:
                    duplicate_groups.append({"resolution": resolution, "method": mode, "sha256": digest,
                        "ids": identifiers, "roles": sorted({roles[identifier]["role"] for identifier in identifiers})})
    assert not duplicate_groups
    assert sorted(row["rank"] for row in dates if row["calendarDateConflict"]) == [21799, 21800]
    for record in dependencies.values():
        data = (ROOT / record["path"]).read_bytes()
        assert len(data) == record["bytes"] and sha(data) == record["sha256"]
    for record in raw_bindings:
        data = (ROOT / record["path"]).read_bytes()
        assert len(data) == record["bytes"] and sha(data) == record["sha256"]
    result = {"schemaVersion": 1, "completed": True, "date": datetime.now(timezone.utc).isoformat(),
        "producer": {"path": str(Path(__file__).relative_to(ROOT)), "sha256": sha(producer)},
        "bindings": list(dependencies.values()), "frozenInputsUnchanged": True,
        "portable": {"sourceManifestFiles": len(manifest["files"]), "roleCounts": dict(Counter(row["role"] for row in roles.values())),
            "earliestRoleDeclaration": earliest.isoformat(), "unchangedAssignments": 3,
            "datedImageReceipts": image_receipts, "images": images, "clockFields": dates,
            "recordedExactDuplicateGroups": duplicate_groups, "retainedSdDecodes": 14,
            "boundHdReceipts": 14, "bytes": acquisition["imageBytes"], "captureFamilyIndependenceVerified": False},
        "acquisitionDependent": {"hdPrimaryDecodingRepeated": args.raw_root is not None,
            "nativeDecoderRepeated": args.raw_root is not None, "rawBindings": raw_bindings, "nativeDecodes": hd_actual},
        "geometryQualified": False, "routeQualified": False,
        "limitations": ["Exact byte/RGB identity checks establish no perceptual uniqueness, overlap or capture-family independence.",
            "HD means the highest-resolution service response; original camera-file identity is unknown.",
            "Primary frame0 only; additional MPO frames are not decoded or assigned independent camera identities.",
            "Clock-field differences retain their original values; timezones and true capture epochs remain unverified.",
            "Offline mode decodes retained SD images and checks recorded HD receipts; repeating native HD decodes requires exact external source files."]}
    (output / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"completed": True, "sourceFiles": len(manifest["files"]), "retainedSdDecodes": 14,
        "nativeHdDecodes": len(hd_actual), "dateConflicts": 2, "exactDuplicateGroups": len(duplicate_groups), "geometryQualified": False}))


if __name__ == "__main__":
    main()
