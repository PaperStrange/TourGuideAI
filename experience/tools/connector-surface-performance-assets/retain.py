import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image


root = Path(__file__).resolve().parents[3]
tools = root / "experience/tools/connector-surface-performance-assets"
evidence = root / "experience/evidence/realism-01/connector-surface-performance-assets"
artifact = root / "artifacts/realism-01/surface-performance/assets"
baseline = root / "experience/evidence/realism-01/connector-surface-review/package"


def record(path):
    content = path.read_bytes()
    return {"bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}


def retain():
    assert not evidence.exists(), "Retained output must be new"
    evidence.mkdir(parents=True)
    pairs = [
        (artifact / "atlas-01/atlas-result.json", "atlas-result.json"),
        (artifact / "geometry-01/geometry-result.json", "geometry-result.json"),
        (artifact / "deps/package.json", "dependencies/package.json"),
        (artifact / "deps/package-lock.json", "dependencies/package-lock.json"),
        (root / "artifacts/realism-01/ground-coverage-delivery/python/pillow-12.3.0.dist-info/licenses/LICENSE", "upstream/pillow/LICENSE"),
    ]
    for path in sorted((artifact / "geometry-01/external-webp").iterdir()):
        pairs.append((path, f"external-webp/{path.name}"))
    for path in sorted(tools.iterdir()):
        if path.is_file() and path.name != "README.md":
            pairs.append((path, f"producers/{path.name}"))
    upstream = artifact / "deps/node_modules/@gltf-transform"
    for package, relative in [
        ("core", "LICENSE.md"),
        ("core", "README.md"),
        ("core", "src/io/node-io.ts"),
        ("extensions", "src/ext-texture-webp/texture-webp.ts"),
        ("extensions", "src/khr-materials-unlit/materials-unlit.ts"),
    ]:
        pairs.append((upstream / package / relative, f"upstream/{package}/{relative}"))
    now = datetime.now(timezone.utc).isoformat()
    files = []
    for source, relative in pairs:
        target = evidence / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        if relative.startswith("upstream/pillow/"):
            rights = "Pillow MIT-CMU as stated by installed 12.3.0 distribution, plus bundled third-party notices including libwebp BSD-3-Clause; complete installed LICENSE retained"
        elif relative.startswith("upstream/"):
            rights = "glTF Transform MIT"
        elif relative.startswith("external-webp/"):
            rights = "CC BY-SA 4.0 image/surface derivative; Irvin Chen / Panoramax Taiwan"
        elif relative.startswith("dependencies/"):
            rights = "Repository dependency declaration; referenced glTF Transform, property-graph and ktx-parse packages are MIT per npm lock"
        else:
            rights = "Repository-authored analysis/tooling; referenced imagery and surface retain Irvin Chen / Panoramax Taiwan CC BY-SA 4.0 rights"
        files.append({
            "path": relative, **record(target), "source": source.relative_to(root).as_posix(),
            "date": now,
            "rights": rights,
            "location": "Kyoto; fixed original four-panorama surface west of route edge 1",
            "method": "Lossless Pillow image encoding and mature glTF Transform NodeIO reserialization; exact source pixel/accessor comparison",
            "limitations": "Asset-body experiment. Browser output and transfer, physical device performance, allocation, measured ground and route acceptance require separate evidence. Nonselected encoding outputs remain in ignored artifacts; their observed file hashes and outcomes remain in reports.",
        })
    dependencies = []
    for relative in [
        "package-manifest.json", "surface-data.json", "surface/model/scene_textured.gltf",
        "surface/model/scene_textured_0.png", "surface/evidence/source-cameras.json",
    ]:
        path = baseline / relative
        dependencies.append({"path": path.relative_to(root).as_posix(), **record(path)})
    manifest = {
        "schemaVersion": 1, "createdAt": now, "files": sorted(files, key=lambda item: item["path"]),
        "dependencies": dependencies,
        "selectedCandidate": "external-webp/surface.gltf", "routeQualified": False,
        "sourceCheckpoint": "e3a57cb817ea14aa7a891be60de37ef8280cf329",
        "fullFirstViewBudgetQualified": False, "graphicsBudgetQualified": False,
    }
    (evidence / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


def verify():
    manifest = json.loads((evidence / "manifest.json").read_text())
    for item in manifest["files"]:
        assert record(evidence / item["path"]) == {key: item[key] for key in ("bytes", "sha256")}, item["path"]
    for item in manifest["dependencies"]:
        assert record(root / item["path"]) == {key: item[key] for key in ("bytes", "sha256")}, item["path"]
    atlas = json.loads((evidence / "atlas-result.json").read_text())
    geometry = json.loads((evidence / "geometry-result.json").read_text())
    original = baseline / "surface/model/scene_textured_0.png"
    candidate = evidence / "external-webp/atlas-lossless.webp"
    with Image.open(original) as source_image, Image.open(candidate) as candidate_image:
        source_image.load()
        candidate_image.load()
        assert source_image.size == candidate_image.size == (4096, 4096)
        source_rgba = source_image.convert("RGBA").tobytes()
        candidate_rgba = candidate_image.convert("RGBA").tobytes()
        assert source_rgba == candidate_rgba
        assert hashlib.sha256(source_rgba).hexdigest() == atlas["source"]["decoded"]["rgbaSha256"]
    assert record(original) == {key: atlas["source"][key] for key in ("bytes", "sha256")}
    selected_atlas = next(item for item in atlas["variants"] if item["path"] == "atlas-lossless.webp")
    assert record(candidate) == {key: selected_atlas[key] for key in ("bytes", "sha256")}
    selected_geometry = next(item for item in geometry["variants"] if item["name"] == "external-webp")
    for item in selected_geometry["files"]:
        assert record(evidence / "external-webp" / item["path"]) == {key: item[key] for key in ("bytes", "sha256")}
    for variant in geometry["variants"]:
        assert variant["bodyBytes"] == sum(item["bytes"] for item in variant["files"])
        assert variant["bytesSavedAgainstSource"] == geometry["source"]["bodyBytes"] - variant["bodyBytes"]
    assert selected_geometry["bodyBytes"] > 4 * 1024 * 1024
    assert manifest["fullFirstViewBudgetQualified"] is False
    assert manifest["graphicsBudgetQualified"] is False
    assert manifest["routeQualified"] is False
    for name in ("atlas.py", "geometry.mjs", "requirements.txt", "retain.py"):
        assert (tools / name).read_bytes() == (evidence / "producers" / name).read_bytes()
    print(json.dumps({
        "verifiedFiles": len(manifest["files"]), "verifiedDependencies": len(manifest["dependencies"]),
        "sourceAndCandidateRgbaExact": True, "candidateBodyBytes": selected_geometry["bodyBytes"],
        "nonselectedOutputs": "Historical measured hashes retained; use run commands to regenerate",
    }))


parser = argparse.ArgumentParser()
parser.add_argument("action", choices=("retain", "verify"))
arguments = parser.parse_args()
if arguments.action == "retain":
    retain()
verify()
