import argparse
import hashlib
import json
from pathlib import Path

from analyze import difference, summarize


parser = argparse.ArgumentParser()
parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3])
args = parser.parse_args()
root = args.root.resolve()
evidence = root / "experience/evidence/realism-01/connector-surface-release-qa"
manifest = json.loads((evidence / "manifest.json").read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_file(path, item):
    assert path.resolve().is_relative_to(root)
    assert path.stat().st_size == item["bytes"] and digest(path) == item["sha256"], str(path)


assert len({item["file"] for item in manifest["files"]}) == len(manifest["files"])
for item in manifest["files"]:
    for key in ("source", "date", "rights", "location", "method", "limitations"):
        assert item[key]
    verify_file(evidence / item["file"], item)
for item in manifest["dependencies"]:
    verify_file(root / item["path"], item)
for run in manifest["runs"]:
    folder = evidence / "runs" / run["name"]
    report = json.loads((folder / "result.json").read_text())
    assert report["producer"]["sha256"] == digest(folder / "executed-browser.mjs")
    assert report["networkProducer"]["sha256"] == digest(folder / "executed-network.mjs")
    assert report["completed"] == run["completed"] and len(report["checks"]) == run["checks"]
    trial = evidence / "trial-packages" / run["name"]
    assert digest(trial / "package-manifest.json") == run["packageManifestSha256"] == report["packageManifestSha256"]
    package = json.loads((trial / "package-manifest.json").read_text())
    bindings = json.loads((trial / "bindings.json").read_text())
    assert len(bindings) == len(package["files"])
    records = {item["path"]: item for item in package["files"]}
    for binding in bindings:
        assert binding["bytes"] == records[binding["path"]]["bytes"] and binding["sha256"] == records[binding["path"]]["sha256"]
        verify_file(root / binding["retainedPath"], binding)
    for served in report["verifiedFiles"]:
        assert served["status"] == 200 and served["bytes"] == records[served["path"]]["bytes"] and served["sha256"] == records[served["path"]]["sha256"]
    if report["completed"]:
        comparison = summarize(folder, root)
        assert comparison == json.loads((folder / "comparison.json").read_text())
    if run["name"] in (manifest["finalLocal"], manifest["finalPublic"]):
        assert report["completed"] and len(report["verifiedFiles"]) == len(records)
        assert run["packageManifestSha256"] == manifest["packageManifestSha256"]
        assert comparison["allResetPixelsExact"] and comparison["allOriginalBufferPixelsExact"] and comparison["allRecoveryBufferPixelsExact"]
        assert report["tlsVerificationDisabled"] is False
        assert report["remote"] is (run["name"] == manifest["finalPublic"])
local_folder = evidence / "runs" / manifest["finalLocal"]
local = json.loads((local_folder / "result.json").read_text())
local_images = {(case["viewport"]["width"], image["language"], image["rank"], image["repeat"], image["kind"]): local_folder / image["file"]
                for case in local["cases"] for image in case["screenshots"]}
comparisons = 0
public_checks = None
if manifest["finalPublic"]:
    public_folder = evidence / "runs" / manifest["finalPublic"]
    public = json.loads((public_folder / "result.json").read_text())
    public_checks = len(public["checks"])
    for case in public["cases"]:
        for image in case["screenshots"]:
            key = (case["viewport"]["width"], image["language"], image["rank"], image["repeat"], image["kind"])
            assert difference(local_images[key], public_folder / image["file"])["changedChannels"] == 0
            comparisons += 1
print(json.dumps({"files": len(manifest["files"]), "runs": len(manifest["runs"]), "finalLocalChecks": len(local["checks"]),
                  "finalPublicChecks": public_checks, "localPublicPixelComparisons": comparisons, "physicalAcceptance": False}))
