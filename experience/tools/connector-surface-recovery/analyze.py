import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image


directory = Path(sys.argv[1])
report = json.loads((directory / "result.json").read_text())
rows = []
for case in report["cases"]:
    for rank in (68, 69, 70, 71):
        images = [item for item in case["captures"] if item["rank"] == rank]
        if len(images) != 2:
            continue
        arrays = [np.asarray(Image.open(directory / item["image"]["path"]).convert("RGBA")) for item in images]
        assert arrays[0].shape == arrays[1].shape
        difference = np.abs(arrays[0].astype(np.int16) - arrays[1])
        changed = np.any(difference != 0, axis=2)
        ys, xs = np.where(changed)
        buffers = [np.asarray(Image.open(directory / item["buffer"]["path"]).convert("RGBA")) for item in images] if "buffer" in images[0] else None
        rows.append({"variant": case["variant"], "viewport": case.get("viewport"), "language": case.get("language"),
                     "rank": rank, "shape": list(arrays[0].shape),
                     "changedPixels": int(changed.sum()), "maxDifference": int(difference.max()),
                     "bufferExact": bool(np.array_equal(*buffers)) if buffers else None,
                     "bounds": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if xs.size else None,
                     "positions": [{"before": {key: item["before"][key] for key in ("scrollY", "canvas", "stage")},
                                    "after": {key: item["after"][key] for key in ("scrollY", "canvas", "stage")}} for item in images]})
result = {"reportSha256": hashlib.sha256((directory / "result.json").read_bytes()).hexdigest(), "rows": rows}
(directory / "comparison.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps([{key: row[key] for key in ("variant", "viewport", "language", "rank", "shape", "changedPixels", "bufferExact", "bounds")} for row in rows]))
