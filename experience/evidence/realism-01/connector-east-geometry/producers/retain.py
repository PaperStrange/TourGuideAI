import argparse
import hashlib
import importlib.metadata
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pycolmap

from run import model_record


ROOT = Path(__file__).resolve().parents[3]
WORKSPACE = ROOT / "artifacts/realism-01/connector-east-geometry"
EVIDENCE = ROOT / "experience/evidence/realism-01/connector-east-geometry"
INTAKE = ROOT / "experience/evidence/realism-01/connector-east-images"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text())


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def compare(actual, expected):
    if isinstance(expected, dict):
        assert actual.keys() == expected.keys()
        for key, value in expected.items():
            compare(actual[key], value)
    elif isinstance(expected, list):
        assert len(actual) == len(expected)
        for left, right in zip(actual, expected, strict=True):
            compare(left, right)
    elif isinstance(expected, float):
        assert np.isclose(actual, expected, rtol=1e-10, atol=1e-8)
    else:
        assert actual == expected


def plot(report, target):
    ranks = {source["sourceId"] + ".jpg": source["rank"] for source in report["sources"]}
    names = [source["sourceId"] + ".jpg" for source in report["sources"]]
    tentative, verified = np.zeros((6, 6)), np.zeros((6, 6))
    for pair in report["pairs"]:
        first, second = [names.index(name) for name in pair["images"]]
        tentative[first, second] = tentative[second, first] = pair["tentativeMatches"]
        verified[first, second] = verified[second, first] = pair["verifiedInliers"]
    figure, axes = plt.subplots(1, 2, figsize=(10, 5))
    for axis, matrix, title in zip(axes, [tentative, verified], ["Tentative descriptor matches", "Verified geometric inliers"], strict=True):
        axis.imshow(matrix, vmin=0, vmax=max(1, int(tentative.max())), cmap="YlGnBu")
        axis.set_xticks(range(6), [ranks[name] for name in names])
        axis.set_yticks(range(6), [ranks[name] for name in names])
        axis.set_xlabel("Nikon fitting rank")
        axis.set_ylabel("Nikon fitting rank")
        axis.set_title(title)
        for first in range(6):
            for second in range(6):
                text = "—" if first == second else str(int(matrix[first, second]))
                axis.text(second, first, text, ha="center", va="center", color="white" if matrix[first, second] > 20 else "black")
    figure.suptitle("Six native photographs · fixed source roles · 15 image pairs")
    figure.text(0.5, 0.025, "0 sparse models. Subjects, surface identity, ground, scale and route connection remain unverified.", ha="center", fontsize=9)
    figure.tight_layout(rect=[0, 0.05, 1, 0.93])
    with matplotlib.rc_context({"svg.hashsalt": "connector-east-geometry-20261202"}):
        figure.savefig(target, metadata={"Date": "2026-12-02"})
    plt.close(figure)


def retain():
    assert not EVIDENCE.exists()
    final = WORKSPACE / "run-02"
    report = load(final / "result.json")
    assert report["completed"] and report["stage"] == "complete"
    assert digest(final / "executed-run.py") == report["producer"]["sha256"]
    assert digest(INTAKE / "assignment.json") == report["assignment"]["sha256"]
    assert digest(INTAKE / "acquisition.json") == report["acquisition"]["sha256"]
    EVIDENCE.mkdir(parents=True)
    sources = {}

    def copy(path, name):
        destination = EVIDENCE / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, destination)
        sources[name] = str(path.relative_to(ROOT))

    for attempt in ["run-01", "run-02"]:
        directory = WORKSPACE / attempt
        for name in ["result.json", "protocol.json", "executed-run.py", "settings.json", "api.txt"]:
            copy(directory / name, attempt + "/" + name)
        copy(WORKSPACE / (attempt + "-execution.txt"), attempt + "/execution.txt")
    copy(final / "pair-observations.npz", "run-02/pair-observations.npz")
    for model in report["models"]:
        for path in sorted((final / "sparse" / str(model["id"])).glob("*")):
            assert path.is_file()
            copy(path, "run-02/sparse/" + str(model["id"]) + "/" + path.name)
    copy(INTAKE / "assignment.json", "inputs/assignment.json")
    copy(INTAKE / "acquisition.json", "inputs/acquisition.json")
    for name in ["run.py", "retain.py", "requirements.txt", "protocol.json"]:
        copy(Path(__file__).with_name(name), "producers/" + name)
    copy(ROOT / "experience/evidence/realism-01/connector-reconstruction/spherical/producers/colmap-license.txt", "licenses/colmap-license.txt")
    plot(report, EVIDENCE / "pair-board.svg")
    summary = {"schemaVersion": 1, "date": datetime.now(timezone.utc).isoformat(),
        "fitRanks": load(final / "protocol.json")["fitRanks"], "fittingPhotos": len(report["sources"]),
        "extractedFeatures": sum(row["count"] for row in report["features"]), "pairs": len(report["pairs"]),
        "tentativeMatches": sum(row["tentativeMatches"] for row in report["pairs"]),
        "verifiedPairs": sum(row["verifiedInliers"] > 0 for row in report["pairs"]),
        "verifiedInliers": sum(row["verifiedInliers"] for row in report["pairs"]), "models": report["modelCount"],
        "nativePrimaryDecoderMaximumDifference": max(source["nativeDecode"]["maximumAbsoluteChannelDifference"] for source in report["sources"]),
        "nativeFocalPriorPixels": report["initialCameras"][0]["params"][0],
        "reservedPhotosUsedForFitting": 0, "independentQueryEvaluationPerformed": False,
        "subjectIdentityVerified": False, "floorQualified": False, "routeQualified": False,
        "plottingVersion": importlib.metadata.version("matplotlib"),
        "limitations": "One frozen metadata-selected six-photo protocol. Zero verified overlap does not prove other images or methods cannot recover structure; actual subjects and route surfaces remain unverified."}
    write(EVIDENCE / "summary.json", summary)
    files = []
    for path in sorted(EVIDENCE.rglob("*")):
        if not path.is_file():
            continue
        name = str(path.relative_to(EVIDENCE))
        files.append({"path": name, "bytes": path.stat().st_size, "sha256": digest(path),
            "source": sources.get(name, "Actual native photo-content reconstruction measurements"),
            "date": summary["date"], "rights": "Photograph-derived measurements: ravidwivedi / MapComplete, CC BY-SA 4.0. COLMAP BSD license retained; project producers retain repository licensing.",
            "location": "Declared photo positions near Kyoto route chainage 863–869 metres; actual optical centers and visible subjects unverified",
            "method": "Exact primary-frame decoder comparison, official CPU COLMAP feature extraction, exhaustive matching and sparse mapping with predeclared source roles",
            "limitations": "Camera prior is estimated from EXIF; GPS is not used for fitting. No reserved image pixels, metric registration, ground or surface qualification."})
    dependencies = [INTAKE / "assignment.json", INTAKE / "acquisition.json", INTAKE / "manifest.json",
        ROOT / report["sourceMetadata"]["path"], Path(__file__).with_name("run.py"), Path(__file__).with_name("protocol.json")]
    write(EVIDENCE / "manifest.json", {"schemaVersion": 1, "files": files,
        "dependencies": [{"path": str(path.relative_to(ROOT)), "sha256": digest(path)} for path in dependencies],
        "routeQualified": False})
    verify()


def verify():
    manifest = load(EVIDENCE / "manifest.json")
    listed = {record["path"] for record in manifest["files"]}
    actual = {str(path.relative_to(EVIDENCE)) for path in EVIDENCE.rglob("*") if path.is_file() and path.name not in {"manifest.json", "README.md"}}
    assert listed == actual and len(listed) == len(manifest["files"])
    for record in manifest["files"]:
        path = EVIDENCE / record["path"]
        assert path.stat().st_size == record["bytes"] and digest(path) == record["sha256"]
        assert all(record[key] for key in ["source", "date", "rights", "location", "method", "limitations"])
    for record in manifest["dependencies"]:
        assert digest(ROOT / record["path"]) == record["sha256"]
    report = load(EVIDENCE / "run-02/result.json")
    protocol = load(EVIDENCE / "run-02/protocol.json")
    assert digest(EVIDENCE / "run-02/executed-run.py") == report["producer"]["sha256"]
    assert digest(EVIDENCE / "run-02/protocol.json") == report["protocol"]["sha256"]
    assignment = load(EVIDENCE / "inputs/assignment.json")
    acquisition = load(EVIDENCE / "inputs/acquisition.json")
    assert digest(EVIDENCE / "inputs/assignment.json") == report["assignment"]["sha256"]
    assert digest(EVIDENCE / "inputs/acquisition.json") == report["acquisition"]["sha256"]
    assigned = {row["id"]: row for row in assignment["records"]}
    acquired = {row["id"]: row for row in acquisition["records"]}
    assert [row["rank"] for row in report["sources"]] == protocol["fitRanks"]
    for source in report["sources"]:
        assert assigned[source["sourceId"]]["role"] == "fit"
        hd = acquired[source["sourceId"]]["images"]["hd"]
        assert hd["sha256"] == source["file"]["sha256"] and hd["bytes"] == source["file"]["bytes"]
        assert hd["decodedRgbSha256"] == source["decodedRgbSha256"]
        native = source["nativeDecode"]
        assert native["nativeRgbSha256"] == native["pillowPrimaryRgbSha256"] == source["decodedRgbSha256"]
        assert native["equalChannels"] == native["totalChannels"] == 6000 * 4000 * 3
        assert native["maximumAbsoluteChannelDifference"] == native["meanAbsoluteChannelDifference"] == 0
    assert report["completed"] and report["focalPriorImported"]
    assert not report["sourceGeolocationUsedForFitting"] and not report["heldoutPixelsUsedForFitting"]
    features = {row["imageId"]: row for row in report["features"]}
    assert len(features) == 6 and len(report["pairs"]) == 15
    pairs_seen = set()
    with np.load(EVIDENCE / "run-02/pair-observations.npz", allow_pickle=False) as arrays:
        for image_id, feature in features.items():
            points = arrays["points_" + str(image_id)]
            assert points.shape[0] == feature["count"] and np.isfinite(points).all()
        for pair in report["pairs"]:
            first, second = pair["imageIds"]
            assert pair["images"] == [features[first]["image"], features[second]["image"]]
            assert first != second and (first, second) not in pairs_seen
            pairs_seen.add((first, second))
            key = f"{first}_{second}"
            tentative, inliers = arrays["tentative_" + key], arrays["inliers_" + key]
            assert len(tentative) == pair["tentativeMatches"] and len(inliers) == pair["verifiedInliers"]
            assert set(map(tuple, inliers)) <= set(map(tuple, tentative))
            for matches in [tentative, inliers]:
                assert matches.shape[1:] == (2,)
                if len(matches):
                    assert matches.min() >= 0 and matches[:, 0].max() < features[first]["count"] and matches[:, 1].max() < features[second]["count"]
    assert report["modelCount"] == len(report["models"])
    for model in report["models"]:
        native = pycolmap.Reconstruction(EVIDENCE / "run-02/sparse" / str(model["id"]))
        compare({"id": model["id"], **model_record(native)}, model)
    summary = load(EVIDENCE / "summary.json")
    assert summary["extractedFeatures"] == sum(row["count"] for row in report["features"])
    assert summary["tentativeMatches"] == sum(row["tentativeMatches"] for row in report["pairs"])
    assert summary["verifiedInliers"] == sum(row["verifiedInliers"] for row in report["pairs"])
    assert summary["models"] == report["modelCount"]
    print(json.dumps({"verifiedFiles": len(manifest["files"]), "dependencies": len(manifest["dependencies"]),
        "fittingPhotos": 6, "pairs": len(pairs_seen), "models": summary["models"], "routeQualified": False}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--retain", action="store_true")
    mode.add_argument("--verify", action="store_true")
    arguments = parser.parse_args()
    retain() if arguments.retain else verify()
