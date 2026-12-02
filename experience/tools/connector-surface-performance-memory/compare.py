import hashlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops


directory = Path(sys.argv[1]).resolve()
report = json.loads((directory / "result.json").read_text())
assert report["completed"] and len(report["runs"]) == 2
baseline, candidate = report["runs"]
assert baseline["preserveDrawingBuffer"] and not candidate["preserveDrawingBuffer"]
rows = []
for original, changed in zip(baseline["captures"], candidate["captures"], strict=True):
    assert original["rank"] == changed["rank"]
    original_path, changed_path = directory / original["path"], directory / changed["path"]
    assert hashlib.sha256(original_path.read_bytes()).hexdigest() == original["sha256"]
    assert hashlib.sha256(changed_path.read_bytes()).hexdigest() == changed["sha256"]
    with Image.open(original_path) as image:
        left = image.convert("RGBA")
    with Image.open(changed_path) as image:
        right = image.convert("RGBA")
    assert left.size == right.size
    difference = ImageChops.difference(left, right)
    values = difference.tobytes()
    pixels = sum(any(values[index:index + 4]) for index in range(0, len(values), 4))
    rows.append({"rank": original["rank"], "width": left.width, "height": left.height,
                 "differingPixels": pixels, "differingChannels": sum(value != 0 for value in values),
                 "maximumChannelDifference": max(values), "exact": left.tobytes() == right.tobytes(),
                 "baseline": original, "candidate": changed})
summary = {"method": "Pillow RGBA decoding of compositor screenshots; every pixel/channel compared",
           "browserReportSha256": hashlib.sha256((directory / "result.json").read_bytes()).hexdigest(),
           "exactAllViews": all(row["exact"] for row in rows), "comparisons": rows,
           "limitations": "Numerical comparison on one cloud browser, not visual review or physical-device acceptance"}
(directory / "pixel-comparison.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps({"exactAllViews": summary["exactAllViews"], "views": len(rows),
                  "differingPixels": [row["differingPixels"] for row in rows]}))
