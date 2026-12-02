import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


root = Path(__file__).resolve().parents[3]
artifact = root / "artifacts/realism-01/surface-release/transport"
evidence = root / "experience/evidence/realism-01/connector-surface-transport"
tools = root / "experience/tools/connector-surface-transport"


def identity(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


parser = argparse.ArgumentParser()
parser.add_argument("action", choices=("retain", "refresh", "verify"))
args = parser.parse_args()
if args.action in ("retain", "refresh"):
    if args.action == "retain":
        assert not (evidence / "manifest.json").exists()
    else:
        assert (artifact / "verification-01/prior-manifest.json").exists()
    pairs = [
        (artifact / "gzip-01/result.json", "gzip-result.json", "analysis"),
        (artifact / "gzip-01/independent-source.json", "independent-source.json", "analysis"),
        (artifact / "gzip-01/surface-level-6.glb.gz", "selected/surface.glb.gz", "surface"),
        (artifact / "meshopt-01/result.json", "meshopt-result.json", "analysis"),
        (artifact / "meshopt-01/surface-meshopt-level-9.glb.gz", "rejected/meshopt.glb.gz", "surface"),
        (artifact / "deps/package.json", "dependencies/package.json", "analysis"),
        (artifact / "deps/package-lock.json", "dependencies/package-lock.json", "analysis"),
        (artifact / "verification-01/result.json", "attempts/verification-01/result.json", "analysis"),
        (artifact / "verification-01/executed-verify.mjs", "attempts/verification-01/executed-verify.mjs", "analysis"),
        (artifact / "verification-01/prior-manifest.json", "attempts/verification-01/prior-manifest.json", "analysis"),
    ]
    for source_name, target_name in (("sequence-01", "sequence"), ("sequence-separate-01", "sequence-separate")):
        for file in sorted((artifact / source_name).iterdir()):
            if file.is_file():
                pairs.append((file, target_name + "/" + file.name, "analysis" if file.suffix == ".json" else "surface"))
    for file in sorted(tools.iterdir()):
        if file.is_file() and file.name != "README.md":
            pairs.append((file, "producers/" + file.name, "analysis"))
    dependency_root = artifact / "deps/node_modules"
    for relative in ("meshoptimizer/README.md", "meshoptimizer/LICENSE.md", "meshoptimizer/meshopt_encoder.d.ts",
                     "@gltf-transform/extensions/src/ext-meshopt-compression/meshopt-compression.ts",
                     "@gltf-transform/extensions/src/ext-meshopt-compression/encoder.ts",
                     "@gltf-transform/extensions/src/ext-meshopt-compression/constants.ts",
                     "@gltf-transform/core/src/io/platform-io.ts",
                     "@gltf-transform/core/src/constants.ts",
                     "@gltf-transform/core/LICENSE.md"):
        pairs.append((dependency_root / relative, "upstream/" + relative.replace("@", ""), "upstream"))
    now = datetime.now(timezone.utc).isoformat()
    rights = {
        "analysis": "Repository-authored analysis and tooling; native zlib gzip, glTF Transform and meshoptimizer retain their upstream licenses",
        "surface": "Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0 source surface derivative",
        "upstream": "MIT; complete relevant upstream licenses retained",
    }
    files = []
    for source, relative, category in pairs:
        target = evidence / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        files.append({"path": relative, **identity(target), "source": source.relative_to(root).as_posix(), "date": now,
                      "rights": rights[category], "location": "Kyoto four-panorama source-relative surface west of route start",
                      "method": "Native NodeIO serialization, gzip and official meshopt round-trip; all source arrays compared",
                      "limitations": "Transport experiment only. Failed meshopt index identity retained. No full-first-view, GPU allocation or browser acceptance."})
    dependencies = []
    for relative in ("experience/evidence/realism-01/connector-surface-performance-assets/manifest.json",
                     "experience/evidence/realism-01/connector-surface-performance-assets/external-webp/surface.gltf",
                     "experience/evidence/realism-01/connector-surface-performance-assets/external-webp/geometry.bin",
                     "experience/evidence/realism-01/connector-surface-performance-assets/external-webp/atlas-lossless.webp",
                     "experience/tools/connector-surface-performance-qa/source.mjs"):
        dependencies.append({"path": relative, **identity(root / relative)})
    (evidence / "manifest.json").write_text(json.dumps({"schemaVersion": 1, "createdAt": now, "files": files,
        "dependencies": dependencies, "selected": "selected/surface.glb.gz", "completeFirstViewQualified": False,
        "physicalMemoryQualified": False, "routeQualified": False}, indent=2) + "\n")
manifest = json.loads((evidence / "manifest.json").read_text())
for record in manifest["files"]:
    assert identity(evidence / record["path"]) == {key: record[key] for key in ("bytes", "sha256")}, record["path"]
for record in manifest["dependencies"]:
    assert identity(root / record["path"]) == {key: record[key] for key in ("bytes", "sha256")}, record["path"]
for file in ("trial.mjs", "meshopt.mjs", "sequence.mjs", "sequence-separate.mjs", "verify.mjs", "retain.py"):
    assert (tools / file).read_bytes() == (evidence / "producers" / file).read_bytes()
print(json.dumps({"files": len(manifest["files"]), "dependencies": len(manifest["dependencies"]), "integrity": True}))
