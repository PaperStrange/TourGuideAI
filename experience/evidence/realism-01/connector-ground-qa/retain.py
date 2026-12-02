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
EVIDENCE = ROOT / "experience/evidence/realism-01/connector-ground-qa"
WORKSPACE = ROOT / "artifacts/realism-01/connector-ground-qa"


def identity(path, relative):
    data = path.read_bytes()
    return {"path": str(path.relative_to(relative)), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def verify(directory):
    manifest = read(directory / "manifest.json")
    for key, base in [("files", directory), ("dependencies", ROOT)]:
        for record in manifest[key]:
            observed = identity(base / record["path"], base)
            assert all(observed[name] == record[name] for name in ["path", "bytes", "sha256"])
    report = read(directory / "report.json")
    assert report["modelInferenceReexecuted"] and report["completed"] and report["frozenInputsUnchanged"]
    assert report["producer"]["sha256"] == identity(directory / "executed-check.py", directory)["sha256"]
    producer = ROOT / report["producer"]["path"]
    assert report["producer"]["sha256"] == identity(producer, ROOT)["sha256"]
    output = WORKSPACE / ("verification-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f"))
    environment = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "2"}
    subprocess.run([sys.executable, str(producer), "--input", str(ROOT / report["source"]), "--output", str(output)],
        env=environment, check=True, capture_output=True, text=True)
    observed = read(output / "result.json")
    assert observed["modelInferenceReexecuted"] is False
    for key in ["pairs", "components", "mutualRatioMatches", "fixedPoseMatches", "acceptedTracks", "floorQualified", "productionEligible", "bindings"]:
        assert observed[key] == report[key], key
    for actual, expected in zip(observed["views"], report["views"], strict=True):
        assert actual == {**expected, "inference": None}
    print(json.dumps({"verifiedFiles": len(manifest["files"]), "dependencies": len(manifest["dependencies"]),
        "views": len(report["views"]), "pairs": len(report["pairs"]), "recordedActualInferences": 16,
        "offlineInferenceRerun": False, "acceptedTracks": 0, "floorQualified": False}))


def retain(source):
    assert not EVIDENCE.exists()
    report = read(source / "result.json")
    assert report["completed"] and report["modelInferenceReexecuted"] and report["inputMode"] == "retained-evidence"
    assert report["producer"]["sha256"] == identity(source / "executed-check.py", source)["sha256"]
    EVIDENCE.mkdir(parents=True)
    for path, name in [(source / "result.json", "report.json"), (source / "executed-check.py", "executed-check.py"),
        (Path(__file__), "retain.py"), (Path(__file__).with_name("requirements.txt"), "requirements.txt")]:
        shutil.copyfile(path, EVIDENCE / name)
    dependency_paths = {record["path"] for record in report["bindings"]}
    dependency_paths.add(report["producer"]["path"])
    ground = ROOT / "experience/evidence/realism-01/connector-ground"
    for path in [ground / "manifest.json", ground / "model/acquisition.json", ground / "references/model-LICENSE.txt",
        ground / "references/base-model-card.md.txt", ground / "references/base-model.json", ground / "references/model.json",
        ground / "references/onnx-model-card.md.txt"]:
        dependency_paths.add(str(path.relative_to(ROOT)))
    files = []
    date = datetime.now(timezone.utc).isoformat()
    for path in sorted(EVIDENCE.iterdir()):
        files.append({**identity(path, EVIDENCE), "source": str(source.relative_to(ROOT)) if path.name in {"report.json", "executed-check.py"} else str(Path(__file__).parent.relative_to(ROOT)),
            "date": date, "rights": "Repository-authored numerical audit; source photographs CC BY-SA4.0 Irvin Chen/Panoramax Taiwan; model research/evaluation only under retained NVIDIA SegFormer license",
            "location": "Four existing capture positions west of the approved Kyoto route start",
            "method": "Actual CPU ONNX inference replay, exact source/label/probability/mask/SIFT comparison and fixed-camera geometry checks",
            "limitations": "Numerical reproduction and declared source roles only; no human semantic review, physical floor, scale, route or production qualification"})
    manifest = {"schemaVersion": 1, "files": files,
        "dependencies": [identity(ROOT / path, ROOT) for path in sorted(dependency_paths)],
        "modelWeightsRetained": False, "inferenceReplay": "Acquire pinned external ONNX bytes before invoking check.py with --inference-model",
        "offlineScope": "Recompute retained label/probability masks, SIFT features and fixed-pose pair/track outcomes without model weights",
        "floorQualified": False, "productionEligible": False}
    write(EVIDENCE / "manifest.json", manifest)
    verify(EVIDENCE)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--retain", type=Path)
    modes.add_argument("--verify", type=Path)
    args = parser.parse_args()
    retain(args.retain.resolve()) if args.retain else verify(args.verify.resolve())
