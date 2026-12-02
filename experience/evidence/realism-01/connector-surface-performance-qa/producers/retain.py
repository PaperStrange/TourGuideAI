import gzip
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from analyze import analyze


root = Path(__file__).resolve().parents[3]
workspace = root / "artifacts/realism-01/surface-performance"
evidence = root / "experience/evidence/realism-01/connector-surface-performance-qa"
evidence.mkdir(exist_ok=False)


def copy(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)


for attempt in ("browser-01", "browser-02", "browser-03", "browser-04"):
    source = workspace / "qa" / attempt
    destination = evidence / "runs" / attempt
    destination.mkdir(parents=True)
    for file in source.iterdir():
        if file.name == "result.json" and attempt != "browser-04":
            (destination / "result.json.gz").write_bytes(gzip.compress(file.read_bytes(), mtime=0))
        else:
            copy(file, destination / file.name)
copy(workspace / "qa/source-result.json", evidence / "source-result.json")
copy(workspace / "candidate-01/package-manifest.json", evidence / "candidate/package-manifest.json")
copy(workspace / "candidate-01/surface-data.json", evidence / "candidate/surface-data.json")
comparison = analyze(workspace / "qa/browser-04", root)
(evidence / "comparison.json").write_text(json.dumps(comparison, indent=2) + "\n")
for name in ("browser.mjs", "source.mjs", "analyze.py", "retain.py", "verify.py"):
    copy(Path(__file__).parent / name, evidence / "producers" / name)
copy(root / "experience/tools/connector-surface-performance/prepare.mjs", evidence / "producers/prepare.mjs")
date = datetime.now(timezone.utc).isoformat()
metadata = {"source": "Retained Kyoto baseline/candidate browser runs and independent numeric checks",
            "date": date, "rights": "Irvin Chen / Panoramax Taiwan CC BY-SA 4.0; Three.js and glTF Transform MIT; project QA",
            "location": "Kyoto Shijo–Karasuma captured surface; local software Chromium test",
            "method": "Byte-exact retention, gzip transport for historical JSON only; independent image and request recomputation",
            "limitations": "No physical device, visual/human acceptance, published candidate or route completion; all failed attempts preserved."}
files = [{"file": str(path.relative_to(evidence)), "bytes": path.stat().st_size,
          "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), **metadata}
         for path in sorted(evidence.rglob("*")) if path.is_file()]
dependencies = []
for name in ("experience/evidence/realism-01/connector-surface-review/package/package-manifest.json",
             "experience/evidence/realism-01/connector-surface-performance-assets/manifest.json"):
    path = root / name
    dependencies.append({"path": name, "bytes": path.stat().st_size, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
(evidence / "manifest.json").write_text(json.dumps({"schemaVersion": 1, "files": files, "dependencies": dependencies,
                                                   "finalAttempt": "runs/browser-04", "candidatePublished": False,
                                                   "finalChecks": 102, "allMatchedPixelsExact": True,
                                                   "compositorResetRepeatFailures": 6, **metadata}, indent=2) + "\n")
print(json.dumps({"files": len(files), "dependencies": len(dependencies), "manifestSha256": hashlib.sha256((evidence / "manifest.json").read_bytes()).hexdigest()}))
