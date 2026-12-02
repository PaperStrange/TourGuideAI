import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / "experience/evidence/realism-01/connector-east-gallery"
INTAKE = ROOT / "experience/evidence/realism-01/connector-east-images"


def identity(path):
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def expected():
    assignment = json.loads((INTAKE / "assignment.json").read_bytes())
    acquired = json.loads((INTAKE / "acquisition.json").read_bytes())
    lookup = {record["id"]: record for record in acquired["records"]}
    images = []
    for row in assignment["records"]:
        image = lookup[row["id"]]["images"]["sd"]
        record = identity(INTAKE / image["path"])
        assert record["bytes"] == image["bytes"] and record["sha256"] == image["sha256"]
        images.append({**record, "id": row["id"], "rank": row["rank"], "role": row["role"],
            "source": row["source"], "license": row["license"], "providers": row["providers"]})
    assert len(images) == 14
    return images


def create():
    assert not (EVIDENCE / "manifest.json").exists()
    record = identity(EVIDENCE / "README.md")
    record["path"] = "README.md"
    record.update({"source": "Original SD photographs bound to the unchanged connector-east-images acquisition",
        "date": datetime.now(timezone.utc).isoformat(), "rights": "Photographs ravidwivedi / MapComplete, CC BY-SA 4.0; authored board retains repository licensing",
        "location": "Declared Kyoto eastward route chainage approximately863–869metres",
        "method": "Markdown contact board references original SD bytes, with predeclared source ranks and roles; no composite or subject inference",
        "limitations": "Recorded photographs supply no automatic overlap, camera-pose, ground, scale, independent-capture-family or route qualification"})
    manifest = {"schemaVersion": 1, "files": [record], "images": expected(),
        "dependencies": [identity(INTAKE / name) for name in ["assignment.json", "acquisition.json", "manifest.json"]],
        "producer": identity(Path(__file__))}
    (EVIDENCE / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    verify()


def verify():
    manifest = json.loads((EVIDENCE / "manifest.json").read_bytes())
    assert {path.name for path in EVIDENCE.iterdir() if path.is_file()} == {"README.md", "manifest.json"}
    assert manifest["images"] == expected()
    for record in manifest["files"]:
        current = identity(EVIDENCE / record["path"])
        assert current["bytes"] == record["bytes"] and current["sha256"] == record["sha256"]
    for record in manifest["dependencies"] + [manifest["producer"]]:
        assert identity(ROOT / record["path"]) == record
    print(json.dumps({"verifiedBoardFiles": 1, "boundOriginalSdImages": 14, "compositeCreated": False}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["create", "verify"])
    arguments = parser.parse_args()
    globals()[arguments.stage]()
