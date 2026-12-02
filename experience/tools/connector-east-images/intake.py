import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import ssl
from urllib.parse import urljoin, urlparse

from PIL import ExifTags, Image
import requests


ROOT = Path(__file__).resolve().parents[3]
WORKSPACE = ROOT / "artifacts/realism-01/connector-east-images"
EVIDENCE = ROOT / "experience/evidence/realism-01/connector-east-images"
SOURCE = ROOT / "experience/evidence/realism-01/connector-route-sources/responses/origin-panoramax.mapcomplete.org-001.json.gz"
FITTING_RANKS = [888, 889, 890, 891, 892, 894]
RESERVED_RANKS = [885, 893]
PRIMARY = "a7cf963f-8d1c-4bac-9717-e3149f5f9fff"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def assignment():
    payload = json.loads(gzip.decompress(SOURCE.read_bytes()))
    rows = []
    for item in payload["features"]:
        properties = item["properties"]
        rank = properties["geovisio:rank_in_collection"]
        camera = properties["pers:interior_orientation"]
        assert properties["license"] == "CC-BY-SA-4.0"
        assert "ravidwivedi" in [provider["name"] for provider in item["providers"]]
        if item["collection"] == PRIMARY and rank in FITTING_RANKS + RESERVED_RANKS:
            assert camera["camera_model"] == "NIKON D5300"
            assert camera["sensor_array_dimensions"] == [6000, 4000] and camera["focal_length"] == 18.0
            role = "fit" if rank in FITTING_RANKS else "reserved"
        else:
            assert camera["camera_model"] == "QCAM-AA"
            role = "phone"
        exif = properties.get("exif", {})
        rows.append({"id": item["id"], "collection": item["collection"], "rank": rank, "role": role,
            "source": next(link["href"] for link in item["links"] if link["rel"] == "self"),
            "license": properties["license"], "providers": item["providers"], "camera": camera,
            "declaredCoordinates": item["geometry"]["coordinates"], "datetime": properties["datetime"],
            "imageDateTime": exif.get("Exif.Image.DateTime"), "originalDateTime": exif.get("Exif.Photo.DateTimeOriginal"),
            "shutterCount": exif.get("Exif.Nikon3.ShutterCount"), "assets": item["assets"],
            "captureFamilyIndependence": "unverified; same photographer and conflicting date fields on two phone records",
            "roleLimit": "fitting only" if role == "fit" else "excluded from geometry fitting; evaluation candidate only"})
    rows.sort(key=lambda row: (row["role"], row["rank"], row["id"]))
    assert len(rows) == 14
    assert sorted(row["rank"] for row in rows if row["role"] == "fit") == FITTING_RANKS
    assert sorted(row["rank"] for row in rows if row["role"] == "reserved") == RESERVED_RANKS
    assert sum(row["role"] == "phone" for row in rows) == 6
    return rows


def fetch(run, name, url):
    assert urlparse(url).scheme == "https" and urlparse(url).netloc == "panoramax.mapcomplete.org"
    path = run / name
    assert not path.exists()
    response = requests.get(url, timeout=(15, 180), verify=ssl.get_default_verify_paths().cafile,
        headers={"User-Agent": "TourGuideAI-east-image-intake/1.0"})
    data = response.content
    assert len(data) < 64 * 1024 * 1024
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    receipt = {"url": url, "finalUrl": response.url, "status": response.status_code,
        "collectedAt": datetime.now(timezone.utc).isoformat(), "headers": dict(response.headers),
        "bytes": len(data), "sha256": sha(data)}
    save(path.with_name(path.name + ".http.json"), receipt)
    response.raise_for_status()
    assert response.status_code == 200
    return receipt


def decode(path):
    with Image.open(path) as image:
        assert image.format in {"JPEG", "MPO"}
        frame_count = getattr(image, "n_frames", 1)
        image.seek(0)
        image.load()
        assert image.mode == "RGB"
        exif = image.getexif()
        photo = exif.get_ifd(ExifTags.IFD.Exif)
        focal = photo.get(ExifTags.Base.FocalLength)
        return {"size": list(image.size), "format": image.format, "mode": image.mode,
            "decodedFrameIndex": 0, "declaredFrameCount": frame_count,
            "orientation": exif.get(ExifTags.Base.Orientation, 1), "decodedRgbSha256": sha(image.tobytes()),
            "nativeExif": {"make": exif.get(ExifTags.Base.Make), "model": exif.get(ExifTags.Base.Model),
                "focalLengthMm": float(focal) if focal is not None else None,
                "focalLength35mm": photo.get(ExifTags.Base.FocalLengthIn35mmFilm),
                "dateTimeOriginal": photo.get(ExifTags.Base.DateTimeOriginal)}}


def acquire(run):
    assert not run.exists() and run.is_relative_to(WORKSPACE)
    run.mkdir(parents=True)
    rows = assignment()
    plan = {"schemaVersion": 1, "declaredAt": datetime.now(timezone.utc).isoformat(),
        "source": str(SOURCE.relative_to(ROOT)), "sourceSha256": sha(SOURCE.read_bytes()), "records": rows,
        "method": "Roles declared from existing metadata before this run's image downloads; unchanged highest-resolution and SD service image bytes; primary JPEG image decoded through Pillow, including MPO-marked inputs; no GPS camera poses.",
        "limitations": "HD means highest-resolution service image; native camera-original byte identity, additional declared MPO frame availability, optical centers, calibration, overlap, metric scale, ground and capture-family independence remain unverified."}
    save(run / "assignment.json", plan)
    shutil.copyfile(__file__, run / "executed-intake.py")

    def acquire_one(row):
        identifier = row["id"]
        metadata_name = "metadata/" + identifier + ".json"
        metadata_receipt = fetch(run, metadata_name, row["source"])
        metadata = json.loads((run / metadata_name).read_bytes())
        assert metadata["id"] == identifier and metadata["collection"] == row["collection"]
        assert metadata["properties"]["license"] == row["license"]
        assert metadata["providers"] == row["providers"]
        assert metadata["properties"]["pers:interior_orientation"] == row["camera"]
        images = {}
        for resolution in ["hd", "sd"]:
            asset_url = urljoin(row["source"], metadata["assets"][resolution]["href"])
            filename = (row["role"] if resolution == "hd" else "sd") + "/" + identifier + ".jpg"
            receipt = fetch(run, filename, asset_url)
            decoded = decode(run / filename)
            if resolution == "hd":
                assert decoded["size"] == row["camera"]["sensor_array_dimensions"], identifier
            images[resolution] = {"path": filename, "receipt": filename + ".http.json",
                "catalogAssetUrl": row["assets"][resolution]["href"], **receipt, **decoded}
        print(json.dumps({"id": identifier, "rank": row["rank"], "role": row["role"], "hdSize": images["hd"]["size"]}), flush=True)
        return {"id": identifier, "rank": row["rank"], "role": row["role"],
            "metadata": metadata_name, "metadataReceipt": metadata_name + ".http.json", "metadataSha256": metadata_receipt["sha256"], "images": images}

    with ThreadPoolExecutor(max_workers=3) as executor:
        acquired = list(executor.map(acquire_one, rows))
    save(run / "acquisition.json", {"completed": True, "finishedAt": datetime.now(timezone.utc).isoformat(),
        "assignmentSha256": sha((run / "assignment.json").read_bytes()), "records": acquired,
        "imageBytes": sum(record["images"][resolution]["bytes"] for record in acquired for resolution in ["hd", "sd"]),
        "decodedImages": 28, "geometryQualified": False})
    verify_run(run)


def verify_run(run):
    plan = json.loads((run / "assignment.json").read_bytes())
    acquired = json.loads((run / "acquisition.json").read_bytes())
    assert plan["records"] == assignment()
    assert acquired["completed"] and acquired["assignmentSha256"] == sha((run / "assignment.json").read_bytes())
    expected = {row["id"]: row for row in plan["records"]}
    for row in acquired["records"]:
        assert row["role"] == expected[row["id"]]["role"]
        for resolution, image in row["images"].items():
            path = run / image["path"]
            data = path.read_bytes()
            assert len(data) == image["bytes"] and sha(data) == image["sha256"]
            assert json.loads((run / image["receipt"]).read_bytes())["sha256"] == image["sha256"]
            assert datetime.fromisoformat(plan["declaredAt"]) < datetime.fromisoformat(image["collectedAt"])
            assert decode(path) == {key: image[key] for key in ["size", "format", "mode", "decodedFrameIndex", "declaredFrameCount", "orientation", "decodedRgbSha256", "nativeExif"]}
    for role in ["fit", "reserved", "phone"]:
        assert {path.stem for path in (run / role).glob("*.jpg")} == {row["id"] for row in plan["records"] if row["role"] == role}
    print(json.dumps({"verifiedImages": acquired["decodedImages"], "fit": 6, "reserved": 2, "phone": 6,
        "bytes": acquired["imageBytes"], "geometryQualified": False}))


def retain(run, previous_runs=(), logs=()):
    verify_run(run)
    assert not EVIDENCE.exists()
    EVIDENCE.mkdir(parents=True)
    records = []
    sources = [run / "assignment.json", run / "acquisition.json", run / "executed-intake.py"]
    sources += sorted((run / "metadata").glob("*")) + sorted((run / "sd").glob("*"))
    for role in ["fit", "reserved", "phone"]:
        sources += sorted((run / role).glob("*.http.json"))
    files = [(path, path.relative_to(run)) for path in sources]
    current_plan = json.loads((run / "assignment.json").read_bytes())
    for previous in previous_runs:
        assert previous.is_relative_to(WORKSPACE) and previous != run
        previous_plan = json.loads((previous / "assignment.json").read_bytes())
        assert previous_plan["records"] == current_plan["records"]
        for path in sorted(previous.rglob("*")):
            if path.is_file() and path.suffix in {".json", ".py"}:
                files.append((path, Path("history") / previous.name / path.relative_to(previous)))
    for path in logs:
        assert path.is_relative_to(WORKSPACE) and path.suffix == ".txt"
        files.append((path, Path("history") / path.name))
    for path, relative in files:
        destination = EVIDENCE / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        data = path.read_bytes()
        destination.write_bytes(data)
        records.append({"path": str(relative), "bytes": len(data), "sha256": sha(data),
            "source": str(path.relative_to(ROOT)), "date": datetime.now(timezone.utc).isoformat(),
            "rights": "Photographs ravidwivedi / MapComplete, CC BY-SA 4.0; unchanged service JPEGs and metadata; project producer retains repository license.",
            "location": "Declared Kyoto route chainage approximately863–869metres; exact optical centers unverified",
                "method": "Predeclared source roles, original HTTPS response bytes, complete primary-image RGB decoding; HD hashes/receipts retained and unchanged SD photographs retained",
                "limitations": "Primary JPEG only; extra MPO frame availability unverified. Same-photographer sources and two phone date conflicts. Actual overlap, camera poses, metric scale, ground and independent capture-family status remain unverified."})
    save(EVIDENCE / "manifest.json", {"schemaVersion": 1, "files": records,
        "previousAssignments": ["history/" + previous.name + "/assignment.json" for previous in previous_runs],
        "producer": {"path": str(Path(__file__).relative_to(ROOT)), "sha256": sha(Path(__file__).read_bytes())},
        "source": {"path": str(SOURCE.relative_to(ROOT)), "sha256": sha(SOURCE.read_bytes())}})
    verify()


def verify():
    manifest = json.loads((EVIDENCE / "manifest.json").read_bytes())
    for record in [manifest["producer"], manifest["source"]]:
        assert sha((ROOT / record["path"]).read_bytes()) == record["sha256"]
    listed = {record["path"] for record in manifest["files"]}
    actual = {str(path.relative_to(EVIDENCE)) for path in EVIDENCE.rglob("*") if path.is_file() and path.name not in {"manifest.json", "README.md"}}
    assert listed == actual and len(listed) == len(manifest["files"])
    for record in manifest["files"]:
        data = (EVIDENCE / record["path"]).read_bytes()
        assert len(data) == record["bytes"] and sha(data) == record["sha256"]
    plan = json.loads((EVIDENCE / "assignment.json").read_bytes())
    acquired = json.loads((EVIDENCE / "acquisition.json").read_bytes())
    assert plan["records"] == assignment()
    assert acquired["assignmentSha256"] == sha((EVIDENCE / "assignment.json").read_bytes()) and acquired["completed"]
    declarations = [plan["declaredAt"]]
    for name in manifest["previousAssignments"]:
        previous = json.loads((EVIDENCE / name).read_bytes())
        assert previous["records"] == plan["records"]
        declarations.append(previous["declaredAt"])
    first_declaration = min(datetime.fromisoformat(value) for value in declarations)
    for record in manifest["files"]:
        if record["path"].endswith(".jpg.http.json"):
            receipt = json.loads((EVIDENCE / record["path"]).read_bytes())
            assert first_declaration < datetime.fromisoformat(receipt["collectedAt"])
    for record in acquired["records"]:
        assert record["role"] == next(row["role"] for row in plan["records"] if row["id"] == record["id"])
        metadata = (EVIDENCE / record["metadata"]).read_bytes()
        assert sha(metadata) == record["metadataSha256"]
        for resolution, image in record["images"].items():
            receipt = json.loads((EVIDENCE / image["receipt"]).read_bytes())
            assert receipt["sha256"] == image["sha256"] and receipt["bytes"] == image["bytes"]
            assert datetime.fromisoformat(plan["declaredAt"]) < datetime.fromisoformat(receipt["collectedAt"])
            if resolution == "sd":
                decoded = decode(EVIDENCE / image["path"])
                assert decoded == {key: image[key] for key in ["size", "format", "mode", "decodedFrameIndex", "declaredFrameCount", "orientation", "decodedRgbSha256", "nativeExif"]}
    print(json.dumps({"verifiedFiles": len(manifest["files"]), "retainedSdImages": 14, "boundHdReceipts": 14,
        "fit": 6, "reserved": 2, "phone": 6, "geometryQualified": False}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["acquire", "verify-run", "retain", "verify"])
    parser.add_argument("--run", type=Path)
    parser.add_argument("--previous-run", type=Path, action="append", default=[])
    parser.add_argument("--log", type=Path, action="append", default=[])
    arguments = parser.parse_args()
    if arguments.stage == "verify":
        verify()
    else:
        assert arguments.run is not None and arguments.run.resolve().is_relative_to(WORKSPACE)
        if arguments.stage == "retain":
            retain(arguments.run.resolve(), [path.resolve() for path in arguments.previous_run], [path.resolve() for path in arguments.log])
        else:
            globals()[arguments.stage.replace("-", "_")](arguments.run.resolve())
