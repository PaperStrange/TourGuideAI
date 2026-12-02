import argparse
import gzip
import hashlib
import json
from pathlib import Path

from analyze import analyze


parser = argparse.ArgumentParser()
parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3])
args = parser.parse_args()
root = args.root.resolve()
evidence = root / "experience/evidence/realism-01/connector-surface-performance-qa"
manifest = json.loads((evidence / "manifest.json").read_text())


def verify_file(path, record):
    assert path.is_relative_to(root)
    data = path.read_bytes()
    assert len(data) == record["bytes"], str(path)
    assert hashlib.sha256(data).hexdigest() == record["sha256"], str(path)


assert len({item["file"] for item in manifest["files"]}) == len(manifest["files"])
for item in manifest["files"]:
    for key in ("source", "date", "rights", "location", "method", "limitations"):
        assert item[key]
    verify_file((evidence / item["file"]).resolve(), item)
for item in manifest["dependencies"]:
    verify_file((root / item["path"]).resolve(), item)
baseline = root / "experience/evidence/realism-01/connector-surface-review/package"
baseline_manifest = json.loads((baseline / "package-manifest.json").read_text())
baseline_files = {item["path"]: item for item in baseline_manifest["files"]}
for item in baseline_files.values():
    verify_file(baseline / item["path"], item)
candidate = json.loads((evidence / "candidate/package-manifest.json").read_text())
assert candidate["publicationEligible"] is False
assert candidate["baselineManifestSha256"] == hashlib.sha256((baseline / "package-manifest.json").read_bytes()).hexdigest()
assert candidate["producer"]["sha256"] == hashlib.sha256((evidence / "producers/prepare.mjs").read_bytes()).hexdigest()
prefix = "surface/model-performance-20261202/"
for item in candidate["files"]:
    if item["path"].startswith(prefix):
        verify_file(root / "experience/evidence/realism-01/connector-surface-performance-assets/external-webp" / Path(item["path"]).name, item)
    elif item["path"] == "surface-data.json":
        verify_file(evidence / "candidate/surface-data.json", item)
    else:
        assert item["sha256"] == baseline_files[item["path"]]["sha256"]
        assert item["bytes"] == baseline_files[item["path"]]["bytes"]
assert set(baseline_files).issubset({item["path"] for item in candidate["files"]})
before = json.loads((baseline / "surface-data.json").read_text())
after = json.loads((evidence / "candidate/surface-data.json").read_text())
assert before["views"] == after["views"] and before["heldout"] == after["heldout"]
assert after["model"]["bytes"] == 4601842
assert sum(item["bytes"] for item in candidate["files"] if item["path"].startswith(prefix)) == after["model"]["bytes"]
comparison = analyze(evidence / manifest["finalAttempt"], root)
assert comparison == json.loads((evidence / "comparison.json").read_text())
assert comparison["allMatchedPixelsExact"] and not comparison["allResetRedrawPixelsExact"]
assert sum(item["changedChannels"] > 0 for item in comparison["resetRedrawRepeats"]) == 6
assert all(item["changedChannels"] == 0 for item in comparison["resetRedrawRepeats"] if item["kind"] == "drawing-buffer")
for attempt in ("browser-01", "browser-02", "browser-03"):
    report = json.loads(gzip.decompress((evidence / "runs" / attempt / "result.json.gz").read_bytes()))
    producer = evidence / "runs" / attempt / "executed-browser.mjs"
    assert report["producer"]["sha256"] == hashlib.sha256(producer.read_bytes()).hexdigest()
    assert report["completed"] is (attempt == "browser-03")
    for case in report["cases"]:
        for image in case["screenshots"]:
            verify_file(evidence / "runs" / attempt / image["file"], image)
final = json.loads((evidence / manifest["finalAttempt"] / "result.json").read_text())
assert len(final["checks"]) == manifest["finalChecks"] == 102
assert final["producer"]["sha256"] == hashlib.sha256((evidence / "producers/browser.mjs").read_bytes()).hexdigest()
for case in final["cases"]:
    expected = candidate if case["label"] == "candidate" else baseline_manifest
    inventory = {item["path"]: item for item in expected["files"]}
    for row in case["transfer"]["rows"]:
        assert row["encodedBodyBytes"] == inventory[row["path"]]["bytes"]
    assert case["package"]["sha256"] == hashlib.sha256((evidence / "candidate/package-manifest.json" if case["label"] == "candidate" else baseline / "package-manifest.json").read_bytes()).hexdigest()
source = json.loads((evidence / "source-result.json").read_text())
assert source["geometryAndSamplingExact"] and source["triangles"] == 66755
assert sum(item["bytes"] for item in source["attributes"]) == 1547040
print(json.dumps({"files": len(manifest["files"]), "baselineFiles": len(baseline_files), "candidateFiles": len(candidate["files"]),
                  "browserChecks": 102, "matchedPixelComparisons": len(comparison["matchedViews"]),
                  "retainedCompositorRedrawFailures": 6, "physicalAcceptance": False}))
