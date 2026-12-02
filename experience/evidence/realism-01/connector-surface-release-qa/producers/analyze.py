import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def decode(path):
    with Image.open(path) as image:
        return np.array(image.convert("RGBA"))


def difference(left, right):
    a, b = decode(left), decode(right)
    assert a.shape == b.shape, (str(left), str(right), a.shape, b.shape)
    delta = np.abs(a.astype(np.int16) - b.astype(np.int16))
    changed = np.argwhere(np.any(delta, axis=2))
    return {"width": a.shape[1], "height": a.shape[0], "changedPixels": len(changed),
            "changedChannels": int(np.count_nonzero(delta)), "maximumChannelDifference": int(delta.max()),
            "absoluteDifferenceSum": int(delta.sum()),
            "changedBoundingBoxXY": [int(changed[:, 1].min()), int(changed[:, 0].min()), int(changed[:, 1].max()), int(changed[:, 0].max())] if len(changed) else None,
            "leftRgbaSha256": hashlib.sha256(a.tobytes()).hexdigest(), "rightRgbaSha256": hashlib.sha256(b.tobytes()).hexdigest()}


def summarize(run, root):
    report = json.loads((run / "result.json").read_text())
    assert report["completed"] and len(report["cases"]) == 2 and len(report["recoveries"]) == 2
    assert all(check["pass"] for check in report["checks"])
    original_root = root / "experience/evidence/realism-01/connector-surface-performance-qa/runs/browser-04"
    original = json.loads((original_root / "result.json").read_text())
    baseline = {(case["viewport"]["width"], image["rank"], image["repeat"]): original_root / image["file"]
                for case in original["cases"] if case["label"] == "baseline"
                for image in case["screenshots"] if image["kind"] == "drawing-buffer"}
    repeats, references, frames, transfers, recovery_images = [], [], [], [], []
    for case in report["cases"]:
        images = {}
        for image in case["screenshots"]:
            path = run / image["file"]
            assert digest(path) == image["sha256"] and path.stat().st_size == image["bytes"]
            values = decode(path)
            images[(image["language"], image["rank"], image["repeat"], image["kind"])] = path
            if image["kind"] == "drawing-buffer":
                assert (values.shape[1], values.shape[0]) == (image["width"], image["height"])
                foreground = np.any(np.abs(values[:, :, :3].astype(np.int16) - np.array([230, 236, 229])) > 2, axis=2)
                assert np.count_nonzero(foreground) > 100 and np.all(values[:, :, 3] == 255)
                frames.append({"viewport": case["viewport"]["width"], "language": image["language"], "rank": image["rank"],
                               "repeat": image["repeat"], "width": image["width"], "height": image["height"],
                               "foregroundPixels": int(np.count_nonzero(foreground)), "opaquePixels": int(np.count_nonzero(values[:, :, 3] == 255))})
                references.append({"viewport": case["viewport"]["width"], "language": image["language"], "rank": image["rank"], "repeat": image["repeat"],
                                   **difference(baseline[(case["viewport"]["width"], image["rank"], image["repeat"])], path)})
            else:
                assert all(image["framing"]["framed"][key] == image["framing"]["after"][key] for key in ("x", "y", "width", "height"))
        for language in ("en", "zh"):
            for rank in (68, 69, 70, 71):
                for kind in ("drawing-buffer", "compositor"):
                    repeats.append({"viewport": case["viewport"]["width"], "language": language, "rank": rank, "kind": kind,
                                    **difference(images[(language, rank, 1, kind)], images[(language, rank, 2, kind)])})
        transfer = case["transfer"]
        assert transfer["responseBytes"] == sum(row["responseBytes"] for row in transfer["rows"])
        assert transfer["knownBodyBytes"] == sum(row["bodyBytes"] or 0 for row in transfer["rows"])
        for row in transfer["rows"]:
            request = next(item for item in transfer["raw"] if item["requestId"] == row["requestId"])
            completed = "finishedAt" in request and request["finishedAt"] <= transfer["boundary"]
            response = request.get("response") or {}
            observed = request["finalEncodedResponseBytes"] if completed else response.get("encodedDataLength", 0) + sum(
                item["encodedBytes"] for item in request["data"] if item["timestamp"] <= transfer["boundary"])
            resources = [item for item in transfer["timing"] if item["name"] == request["url"]]
            duplicate = len(resources) > 1 or sum(item["url"] == request["url"] for item in transfer["raw"]) > 1
            resource = resources[0] if resources and not duplicate else None
            body = resource["encodedBodySize"] if resource else None
            headers = {key.lower(): value for key, value in response.get("headers", {}).items()}
            header_text = (request.get("extraInfo") or {}).get("headersText")
            header_bytes = len(header_text.encode()) if header_text else None
            content_length = int(headers["content-length"]) if "content-length" in headers else None
            body_complete = body is not None and content_length is not None and body == content_length and content_length > 0
            reconstructed = body + header_bytes if body_complete and header_bytes is not None else None
            response_bytes = observed if completed else reconstructed if reconstructed is not None else max(observed, body or 0)
            exact = (completed or reconstructed is not None) and not duplicate and not request.get("redirects") and (body is None or response_bytes >= body)
            assert row["completed"] == completed and row["observedBytes"] == observed
            assert row["bodyBytes"] == body and row["headerBytes"] == header_bytes and row["bodyComplete"] == body_complete
            assert row["responseBytes"] == response_bytes and row["responseBytesComplete"] == exact
        budget = "fail" if transfer["responseBytes"] > 4 * 1048576 else "pass" if transfer["responseBytesComplete"] else "unverified"
        assert transfer["fourMiBResponseBudget"] == budget
        transfers.append({"viewport": case["viewport"]["width"], "responseBytes": transfer["responseBytes"], "knownBodyBytes": transfer["knownBodyBytes"],
                          "responseBytesComplete": transfer["responseBytesComplete"], "fourMiBResponseBudget": budget, "canceledRequests": transfer["canceledRequests"]})
    for item in [*report["recoveries"], *([report["fallback"]] if "fallback" in report else [])]:
        for image in item["recoveryImages"]:
            path = run / image["file"]
            assert digest(path) == image["sha256"] and path.stat().st_size == image["bytes"]
            values = decode(path)
            assert np.all(values[:, :, 3] == 255)
            assert np.count_nonzero(np.any(np.abs(values[:, :, :3].astype(np.int16) - np.array([230, 236, 229])) > 2, axis=2)) > 100
            recovery_images.append({"language": item.get("language", "en"), "phase": image["phase"], "rank": image["rank"],
                                    **difference(baseline[(1280, image["rank"], 1)], path)})
    return {"schemaVersion": 1, "date": report["finishedAt"], "source": report["source"], "rights": report["rights"], "location": report["location"],
            "method": "Independent Pillow RGBA decode and complete-array comparison; raw request ledger recomputed",
            "packageManifestSha256": report["packageManifestSha256"], "remote": report["remote"],
            "resetComparisons": repeats, "originalBufferComparisons": references, "recoveryBufferComparisons": recovery_images, "actualFrames": frames, "transfers": transfers,
            "allResetPixelsExact": all(item["changedChannels"] == 0 for item in repeats),
            "allOriginalBufferPixelsExact": all(item["changedChannels"] == 0 for item in references),
            "allRecoveryBufferPixelsExact": all(item["changedChannels"] == 0 for item in recovery_images),
            "browserChecks": len(report["checks"]),
            "limitations": report["limitations"]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3])
    args = parser.parse_args()
    result = summarize(args.run, args.root)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"allResetPixelsExact": result["allResetPixelsExact"], "allOriginalBufferPixelsExact": result["allOriginalBufferPixelsExact"],
                      "resetComparisons": len(result["resetComparisons"]), "originalComparisons": len(result["originalBufferComparisons"]),
                      "allRecoveryBufferPixelsExact": result["allRecoveryBufferPixelsExact"], "recoveryComparisons": len(result["recoveryBufferComparisons"]),
                      "browserChecks": result["browserChecks"], "transfers": result["transfers"]}))
    assert result["allResetPixelsExact"] and result["allOriginalBufferPixelsExact"] and result["allRecoveryBufferPixelsExact"], "Exact image comparison failed; measured report retained"


if __name__ == "__main__":
    main()
