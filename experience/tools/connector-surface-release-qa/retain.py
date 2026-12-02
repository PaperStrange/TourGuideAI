import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from analyze import summarize


parser = argparse.ArgumentParser()
parser.add_argument("--local", required=True)
parser.add_argument("--public")
args = parser.parse_args()
root = Path(__file__).resolve().parents[3]
workspace = root / "artifacts/realism-01/surface-release"
evidence = root / "experience/evidence/realism-01/connector-surface-release-qa"
final_package = root / "experience/evidence/realism-01/connector-surface-release/package"
baseline_package = root / "experience/evidence/realism-01/connector-surface-review/package"
assert final_package.is_dir()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def copy(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)


def inventory(folder):
    manifest = json.loads((folder / "package-manifest.json").read_text())
    return {item["sha256"]: folder / item["path"] for item in manifest["files"]}


packages = {digest(folder / "package-manifest.json"): folder for folder in workspace.glob("package-*") if (folder / "package-manifest.json").is_file()}
known = {**inventory(baseline_package), **inventory(final_package)}
if evidence.exists():
    previous_path = evidence / "manifest.json"
    previous = json.loads(previous_path.read_text())
    assert previous["finalPublic"] is None and args.public, "Only append the hosted proof to the validated local checkpoint"
    for item in previous["files"]:
        path = evidence / item["file"]
        assert path.stat().st_size == item["bytes"] and digest(path) == item["sha256"], str(path)
    copy(previous_path, evidence / "history/manifest-local.json")
else:
    evidence.mkdir()
runs = []
for run in sorted((workspace / "qa").iterdir()):
    if not run.is_dir() or not (run.name.startswith("local-") or run.name.startswith("public-")):
        continue
    if not (run / "result.json").is_file():
        continue
    report = json.loads((run / "result.json").read_text())
    for path in run.iterdir():
        assert path.is_file() and path.suffix in (".json", ".mjs", ".png"), str(path)
        copy(path, evidence / "runs" / run.name / path.name)
    package = packages[report["packageManifestSha256"]]
    copy(package / "package-manifest.json", evidence / "trial-packages" / run.name / "package-manifest.json")
    bindings = []
    for item in json.loads((package / "package-manifest.json").read_text())["files"]:
        source = package / item["path"]
        assert digest(source) == item["sha256"] and source.stat().st_size == item["bytes"]
        if item["sha256"] not in known:
            retained = evidence / "trial-inputs" / item["sha256"] / Path(item["path"]).name
            copy(source, retained)
            known[item["sha256"]] = retained
        bindings.append({"path": item["path"], "bytes": item["bytes"], "sha256": item["sha256"],
                         "retainedPath": str(known[item["sha256"]].relative_to(root))})
    (evidence / "trial-packages" / run.name / "bindings.json").write_text(json.dumps(bindings, indent=2) + "\n")
    if report["completed"]:
        comparison = summarize(run, root)
        (evidence / "runs" / run.name / "comparison.json").write_text(json.dumps(comparison, indent=2) + "\n")
    runs.append({"name": run.name, "completed": report["completed"], "packageManifestSha256": report["packageManifestSha256"],
                 "checks": len(report["checks"]), "remote": report["remote"]})
assert args.local in {item["name"] for item in runs}
if args.public:
    assert args.public in {item["name"] for item in runs}
for name in (args.local, *([args.public] if args.public else [])):
    report = json.loads((evidence / "runs" / name / "result.json").read_text())
    comparison = json.loads((evidence / "runs" / name / "comparison.json").read_text())
    assert report["completed"] and report["packageManifestSha256"] == digest(final_package / "package-manifest.json")
    assert comparison["allResetPixelsExact"] and comparison["allOriginalBufferPixelsExact"] and comparison["allRecoveryBufferPixelsExact"]
for name in ("browser.mjs", "network.mjs", "analyze.py", "retain.py", "verify.py", "prepare-browser.py", "run-isolated-public.sh"):
    copy(Path(__file__).parent / name, evidence / "producers" / name)
copy(workspace / "qa/browser-trust.json", evidence / "browser-trust.json")
date = datetime.now(timezone.utc).isoformat()
metadata = {"source": "Retained actual Kyoto release packages, browser attempts and independent numeric checks",
            "date": date, "rights": "Irvin Chen / Panoramax Taiwan CC BY-SA 4.0; Three.js MIT; project QA",
            "location": "Kyoto Shijo–Karasuma surface; local and GitHub Pages Chromium software tests",
            "method": "Byte-exact browser/run retention with reconstructable trial package bindings; independent image and raw network analysis",
            "limitations": "No physical-device, human realism, complete-route or independent-recognition acceptance."}
files = [{"file": str(path.relative_to(evidence)), "bytes": path.stat().st_size, "sha256": digest(path), **metadata}
         for path in sorted(evidence.rglob("*")) if path.is_file() and path != evidence / "manifest.json" and path.name != "README.md"]
dependencies = []
for folder in (final_package, baseline_package, root / "experience/evidence/realism-01/connector-surface-performance-qa"):
    name = "package-manifest.json" if folder.name == "package" else "manifest.json"
    path = folder / name
    dependencies.append({"path": str(path.relative_to(root)), "bytes": path.stat().st_size, "sha256": digest(path)})
(evidence / "manifest.json").write_text(json.dumps({"schemaVersion": 1, "files": files, "dependencies": dependencies, "runs": runs,
                                                   "finalLocal": args.local, "finalPublic": args.public,
                                                   "packageManifestSha256": digest(final_package / "package-manifest.json"), **metadata}, indent=2) + "\n")
print(json.dumps({"files": len(files), "runs": len(runs), "manifestSha256": digest(evidence / "manifest.json")}))
