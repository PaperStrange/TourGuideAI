import argparse
import hashlib
import json
import math
import shutil
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image


parser = argparse.ArgumentParser()
parser.add_argument("action", choices=("retain", "verify"))
parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3])
args = parser.parse_args()
root = args.root.resolve()
evidence = root / "experience/evidence/realism-01/connector-surface-recovery"
workspace = root / "artifacts/realism-01/surface-recovery"


def record(path, base):
    data = path.read_bytes()
    return {"path": path.relative_to(base).as_posix(), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def pixels(path):
    with Image.open(path) as image:
        return np.asarray(image.convert("RGBA"))


def verify_run(directory):
    report = json.loads((directory / "result.json").read_text())
    comparison = json.loads((directory / "comparison.json").read_text())
    assert report["completed"]
    assert comparison["reportSha256"] == hashlib.sha256((directory / "result.json").read_bytes()).hexdigest()
    if "producerSha256" in report:
        assert report["producerSha256"] == hashlib.sha256((directory / "executed-probe.mjs").read_bytes()).hexdigest()
    rows = []
    for case in report["cases"]:
        for rank in (68, 69, 70, 71):
            captures = [item for item in case["captures"] if item["rank"] == rank]
            assert len(captures) == 2
            arrays = []
            for item in captures:
                source = directory / item["image"]["path"]
                assert record(source, directory) == item["image"]
                arrays.append(pixels(source))
                if "buffer" in item:
                    buffer = directory / item["buffer"]["path"]
                    actual = record(buffer, directory)
                    assert all(actual[key] == item["buffer"][key] for key in actual)
                    assert pixels(buffer).shape[:2] == (item["buffer"]["height"], item["buffer"]["width"])
                if case["variant"] == "centered":
                    framed = item["framed"]
                    box = framed["canvas"]
                    assert math.floor(box["x"]) >= 0 and math.floor(box["y"]) >= 0
                    assert math.ceil(box["x"] + box["width"]) <= framed["innerWidth"]
                    assert math.ceil(box["bottom"]) <= framed["innerHeight"]
                    assert framed["review"]["camera"] == item["before"]["review"]["camera"]
                    assert framed["review"]["draws"] == item["before"]["review"]["draws"]
            assert arrays[0].shape == arrays[1].shape
            difference = np.abs(arrays[0].astype(np.int16) - arrays[1])
            changed = np.any(difference != 0, axis=2)
            ys, xs = np.where(changed)
            row = next(item for item in comparison["rows"] if item["variant"] == case["variant"] and item["rank"] == rank
                       and item.get("viewport") == case.get("viewport") and item.get("language") == case.get("language"))
            assert row["changedPixels"] == int(changed.sum()) and row["maxDifference"] == int(difference.max())
            assert row["bounds"] == ([int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if xs.size else None)
            if "buffer" in captures[0]:
                assert np.array_equal(pixels(directory / captures[0]["buffer"]["path"]), pixels(directory / captures[1]["buffer"]["path"]))
                assert row["bufferExact"] is True
                assert captures[1]["before"]["review"]["draws"] > captures[0]["after"]["review"]["draws"]
                assert np.allclose(captures[0]["before"]["review"]["camera"]["world"], captures[1]["before"]["review"]["camera"]["world"], rtol=0, atol=1e-8)
            rows.append(row)
    return report, rows


if args.action == "retain":
    assert not (evidence / "manifest.json").exists()
    evidence.mkdir(parents=True, exist_ok=True)
    for name in ("probe-01", "probe-02"):
        assert json.loads((workspace / name / "result.json").read_text())["completed"]
        shutil.copytree(workspace / name, evidence / name)
    dependencies = [
        "experience/evidence/realism-01/connector-surface-review/package/package-manifest.json",
        "experience/evidence/realism-01/connector-surface-review/package/surface-style.css",
        "experience/evidence/realism-01/connector-surface-review/package/surface-app.js",
        "experience/evidence/realism-01/connector-surface-performance-qa/manifest.json",
        "experience/tools/connector-surface-recovery/probe.mjs",
        "experience/tools/connector-surface-recovery/analyze.py",
        "experience/tools/connector-surface-recovery/audit.py",
    ]
    now = datetime.now(timezone.utc).isoformat()
    provenance = {
        "source": "Unchanged published Kyoto captured-surface package and actual sequential Chromium captures",
        "date": now, "rights": "Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0; Three.js MIT; repository-authored diagnostics",
        "location": "Kyoto Shijo–Karasuma source study west of route start; Cloud browser",
        "method": "Numeric DOM/framebuffer observations, trusted native view/Reset/language input and full-image RGBA comparison",
        "limitations": "Capture-framing diagnosis; no visual grading, physical-device timing, memory or complete-route acceptance",
    }
    manifest = {"schemaVersion": 1, "id": "realism-01-surface-repeatability-recovery", **provenance,
                "files": [{**record(path, evidence), **provenance} for path in sorted(evidence.rglob("*")) if path.is_file()],
                "dependencies": [record(root / path, root) for path in dependencies]}
    (evidence / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

manifest = json.loads((evidence / "manifest.json").read_text())
for item in manifest["files"]:
    actual = record(evidence / item["path"], evidence)
    assert all(actual[key] == item[key] for key in actual)
for item in manifest["dependencies"]:
    assert record(root / item["path"], root) == item
first, first_rows = verify_run(evidence / "probe-01")
final, rows = verify_run(evidence / "probe-02")
assert len(first["cases"]) == 3 and sum(item["changedPixels"] > 0 for item in first_rows) == 9
assert len(final["cases"]) == 8
centered = [item for item in rows if item["variant"] == "centered"]
assert len(centered) == 16 and all(item["changedPixels"] == 0 and item["bufferExact"] for item in centered)
cross_buffers = 0
for case in final["cases"]:
    if case["variant"] != "centered":
        continue
    baseline = next(item for item in final["cases"] if item["variant"] == "baseline"
                    and item["viewport"] == case["viewport"] and item["language"] == case["language"])
    for left, right in zip(baseline["captures"], case["captures"], strict=True):
        assert left["rank"] == right["rank"] and left["repeat"] == right["repeat"]
        assert np.array_equal(pixels(evidence / "probe-02" / left["buffer"]["path"]), pixels(evidence / "probe-02" / right["buffer"]["path"]))
        cross_buffers += 1
assert cross_buffers == 32
print(json.dumps({"files": len(manifest["files"]), "dependencies": len(manifest["dependencies"]), "centeredRepeatViewsExact": len(centered),
                  "crossFramingDrawingBuffersExact": cross_buffers,
                  "preservedFirstTrialFailures": 9, "finalUncenteredFailures": sum(item["changedPixels"] > 0 for item in rows if item["variant"] == "baseline"),
                  "runtimeModified": False}))
