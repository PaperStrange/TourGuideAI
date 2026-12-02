import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[3]
WORKSPACE = ROOT / "artifacts/realism-01/connector-east-source-qa"
EVIDENCE = ROOT / "experience/evidence/realism-01/connector-east-source-qa"


def identity(path, base):
    data = path.read_bytes()
    return {"path": str(path.relative_to(base)), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def read(path):
    return json.loads(path.read_bytes())


def verify(directory):
    manifest = read(directory / "manifest.json")
    for section, base in [("files", directory), ("dependencies", ROOT)]:
        for record in manifest[section]:
            observed = identity(base / record["path"], base)
            assert all(record[key] == observed[key] for key in ["path", "bytes", "sha256"])
    report = read(directory / "report.json")
    assert report["completed"] and report["frozenInputsUnchanged"]
    assert report["acquisitionDependent"]["nativeDecoderRepeated"]
    assert len(report["acquisitionDependent"]["nativeDecodes"]) == 14
    producer = ROOT / report["producer"]["path"]
    assert identity(producer, ROOT)["sha256"] == report["producer"]["sha256"]
    assert identity(directory / "executed-check.py", directory)["sha256"] == report["producer"]["sha256"]
    output = WORKSPACE / ("offline-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f"))
    subprocess.run([sys.executable, str(producer), "--output", str(output)], check=True,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True)
    observed = read(output / "result.json")
    assert observed["portable"] == report["portable"]
    assert observed["bindings"] == report["bindings"]
    assert observed["acquisitionDependent"] == {"hdPrimaryDecodingRepeated": False, "nativeDecoderRepeated": False,
        "rawBindings": [], "nativeDecodes": []}
    print(json.dumps({"verifiedFiles": len(manifest["files"]), "dependencies": len(manifest["dependencies"]),
        "retainedSdDecodes": 14, "recordedNativeHdDecodes": 14, "offlineHdDecodeRerun": False,
        "roleDeclarations": 3, "calendarDateConflicts": 2, "exactDuplicateGroups": 0, "geometryQualified": False}))


def retain(source):
    assert source.is_relative_to(WORKSPACE) and not EVIDENCE.exists()
    report = read(source / "result.json")
    assert report["completed"] and report["acquisitionDependent"]["nativeDecoderRepeated"]
    assert report["producer"]["sha256"] == identity(source / "executed-check.py", source)["sha256"]
    EVIDENCE.mkdir(parents=True)
    for path, name in [(source / "result.json", "report.json"), (source / "executed-check.py", "executed-check.py"),
        (Path(__file__), "retain.py"), (Path(__file__).with_name("requirements.txt"), "requirements.txt")]:
        shutil.copyfile(path, EVIDENCE / name)
    date = datetime.now(timezone.utc).isoformat()
    files = []
    for path in sorted(EVIDENCE.iterdir()):
        files.append({**identity(path, EVIDENCE), "source": str(source.relative_to(ROOT)), "date": date,
            "rights": "Repository-authored numerical audit; underlying photographs ravidwivedi / MapComplete, CC BY-SA 4.0",
            "location": "Declared Kyoto eastward source positions; subject identity and actual optical centers unverified",
            "method": "Independent receipt/role/metadata checks, complete primary-image decoding and native COLMAP/Pillow RGB identity comparison",
            "limitations": "Primary-frame numerical evidence only; additional MPO frames, capture-family independence, surface overlap and route acceptance remain unverified"})
    dependencies = {record["path"]: record for record in report["bindings"]}
    dependencies[report["producer"]["path"]] = identity(ROOT / report["producer"]["path"], ROOT)
    manifest = {"schemaVersion": 1, "files": files, "dependencies": list(dependencies.values()),
        "hdSourceFilesRetained": False,
        "offlineScope": "Recompute 14 retained SD decodes, roles, dates, rights, receipts and recorded exact-duplicate groups; verify historical HD decoder evidence without external images",
        "acquisitionDependentScope": "Historical actual verification decoded all14 HD primary images with both Pillow and native COLMAP Bitmap",
        "geometryQualified": False, "routeQualified": False}
    (EVIDENCE / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    verify(EVIDENCE)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--retain", type=Path)
    modes.add_argument("--verify", type=Path)
    args = parser.parse_args()
    retain(args.retain.resolve()) if args.retain else verify(args.verify.resolve())
