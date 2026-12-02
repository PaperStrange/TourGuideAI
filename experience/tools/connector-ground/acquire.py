import hashlib
import json
import shutil
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[3]
WORKSPACE = ROOT / "artifacts/realism-01/connector-ground"
MODEL_REVISION = "d3e5499fa8701ff0453ca940a8dfeae39b2f1504"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def download(url, path):
    receipt_path = path.with_name(path.name + ".receipt.json")
    if path.exists():
        receipt = json.loads(receipt_path.read_text())
        assert receipt["url"] == url
        assert receipt["sha256"] == digest(path.read_bytes())
        return receipt
    path.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "TourGuideAI-ground-research/1.0"})
    with urllib.request.urlopen(request, timeout=90) as response:
        data = response.read(64 * 1024 * 1024 + 1)
        assert len(data) <= 64 * 1024 * 1024 and response.status == 200
        receipt = {"url": url, "finalUrl": response.url, "status": response.status,
            "date": datetime.now(timezone.utc).isoformat(), "bytes": len(data), "sha256": digest(data)}
    path.write_bytes(data)
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
    return receipt


def main():
    sources = ROOT / "experience/evidence/realism-01/connector-source-intake/selection"
    rows = json.loads((sources / "selected.json").read_text())
    assert [row["rank"] for row in rows] == [68, 69, 70, 71]
    images = WORKSPACE / "sources"
    images.mkdir(parents=True, exist_ok=True)
    records = []
    for row in rows:
        original = json.loads((sources / (row["id"] + "-hd.jpg.receipt.json")).read_text())
        receipt = download(row["assets"]["hd"]["href"], images / (row["id"] + ".jpg"))
        assert receipt["sha256"] == original["sha256"] and receipt["bytes"] == original["bytes"]
        with Image.open(images / (row["id"] + ".jpg")) as image:
            image.load()
            assert image.size == (6080, 3040)
        records.append({"rank": row["rank"], "sourceId": row["id"], **receipt})
    model = WORKSPACE / "model"
    for name in ["config.json", "preprocessor_config.json", "README.md", "onnx/model.onnx"]:
        download(f"https://huggingface.co/Xenova/segformer-b0-finetuned-ade-512-512/resolve/{MODEL_REVISION}/{name}", model / name)
    acquisition = {"schemaVersion": 1, "completed": True, "date": datetime.now(timezone.utc).isoformat(),
        "sourceImages": records, "modelRevision": MODEL_REVISION,
        "rights": "Photographs CC BY-SA 4.0, Irvin Chen / Panoramax Taiwan. SegFormer is licensed for research/evaluation only; excluded from production use.",
        "sourceRoles": "Four existing fitting sources only; ranks67/72 are excluded and already evaluated regression queries."}
    (WORKSPACE / "acquisition.json").write_text(json.dumps(acquisition, indent=2) + "\n")
    shutil.copyfile(Path(__file__), WORKSPACE / "executed-acquire.py")
    print(json.dumps({"completed": True, "sources": len(records), "modelRevision": MODEL_REVISION}))


if __name__ == "__main__":
    main()
