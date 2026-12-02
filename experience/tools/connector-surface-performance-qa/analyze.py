import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pixels(path):
    with Image.open(path) as image:
        return np.array(image.convert("RGBA"))


def compare(left_path, right_path):
    left = pixels(left_path)
    right = pixels(right_path)
    assert left.shape == right.shape
    difference = np.abs(left.astype(np.int16) - right.astype(np.int16))
    changed = np.argwhere(np.any(difference, axis=2))
    return {
        "width": left.shape[1], "height": left.shape[0],
        "changedPixels": int(np.count_nonzero(np.any(difference, axis=2))),
        "changedChannels": int(np.count_nonzero(difference)),
        "maximumChannelDifference": int(difference.max()),
        "absoluteDifferenceSum": int(difference.sum()),
        "changedBoundingBoxXY": [int(changed[:, 1].min()), int(changed[:, 0].min()), int(changed[:, 1].max()), int(changed[:, 0].max())] if len(changed) else None,
        "leftRgbaSha256": hashlib.sha256(left.tobytes()).hexdigest(),
        "rightRgbaSha256": hashlib.sha256(right.tobytes()).hexdigest(),
    }


def analyze(run, root):
    report = json.loads((run / "result.json").read_text())
    assert report["completed"] and len(report["cases"]) == 4
    assert all(item["pass"] for item in report["checks"])
    images = {}
    for case in report["cases"]:
        for item in case["screenshots"]:
            path = run / item["file"]
            assert digest(path) == item["sha256"]
            images[(case["label"], case["viewport"]["width"], item["rank"], item["repeat"], item["kind"])] = path
    comparisons = []
    repeats = []
    for viewport in (1280, 375):
        for rank in (68, 69, 70, 71):
            for kind in ("drawing-buffer", "compositor"):
                for repeat in (1, 2):
                    comparisons.append({"viewport": viewport, "rank": rank, "repeat": repeat, "kind": kind,
                                        **compare(images[("baseline", viewport, rank, repeat, kind)], images[("candidate", viewport, rank, repeat, kind)])})
                for label in ("baseline", "candidate"):
                    repeats.append({"label": label, "viewport": viewport, "rank": rank, "kind": kind,
                                    **compare(images[(label, viewport, rank, 1, kind)], images[(label, viewport, rank, 2, kind)])})
    baseline_atlas = root / "experience/evidence/realism-01/connector-surface-review/package/surface/model/scene_textured_0.png"
    candidate_atlas = root / "experience/evidence/realism-01/connector-surface-performance-assets/external-webp/atlas-lossless.webp"
    atlas = compare(baseline_atlas, candidate_atlas)
    assert atlas["width"] == 4096 and atlas["height"] == 4096 and atlas["changedChannels"] == 0
    transfer = []
    for case in report["cases"]:
        totals = case["transfer"]
        assert totals["completeFirstViewEncodedResponseBytes"] == sum(row["encodedResponseBytes"] for row in totals["rows"])
        assert totals["knownCompleteBodyBytes"] == sum(row["encodedBodyBytes"] or 0 for row in totals["rows"])
        assert totals["completeFirstViewEncodedResponseBytes"] > 4 * 1048576
        assert totals["fourMiBResponseBudget"] is False
        for row in totals["rows"]:
            if row["complete"]:
                assert row["encodedResponseBytes"] == row["cdpObservedEncodedBytes"]
            elif row["responseBytesComplete"]:
                assert row["bodyComplete"] and row["observedHeaderBytes"] is not None
                assert row["encodedResponseBytes"] == row["encodedBodyBytes"] + row["observedHeaderBytes"]
        transfer.append({"id": case["id"], "bodyBytes": totals["knownCompleteBodyBytes"],
                         "responseBytes": totals["completeFirstViewEncodedResponseBytes"],
                         "responseOverheadBytes": totals["knownResponseOverheadBytes"],
                         "canceledRequests": totals["canceledRequests"], "responseBytesComplete": totals["responseBytesComplete"],
                         "fourMiBResponseBudget": False})
    return {"schemaVersion": 1, "source": "Sequential browser baseline/candidate and retained native PNG/WebP",
            "date": report["finishedAt"], "rights": report["rights"], "location": report["location"],
            "method": "Independent Pillow RGBA decode, complete-array differences and request-ledger recomputation",
            "atlas": atlas, "matchedViews": comparisons, "resetRedrawRepeats": repeats,
            "allMatchedPixelsExact": all(item["changedChannels"] == 0 for item in comparisons),
            "allResetRedrawPixelsExact": all(item["changedChannels"] == 0 for item in repeats),
            "transfers": transfer,
            "limitations": ["No visual interpretation, human recognition or physical-device acceptance.",
                            "Full drawing-buffer pixels and compositor pixels are reported separately; they can have different dimensions.",
                            "HTTP response totals exclude request headers, DNS/TCP/TLS overhead; cancelled CDP streams retain their actual accounting method."]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3])
    args = parser.parse_args()
    result = analyze(args.run, args.root)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"allMatchedPixelsExact": result["allMatchedPixelsExact"],
                      "allResetRedrawPixelsExact": result["allResetRedrawPixelsExact"],
                      "matchedComparisons": len(result["matchedViews"]), "redrawComparisons": len(result["resetRedrawRepeats"]),
                      "transfers": result["transfers"]}))


if __name__ == "__main__":
    main()
