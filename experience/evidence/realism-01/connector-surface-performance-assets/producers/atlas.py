import argparse
import hashlib
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, features


def digest(data):
    return hashlib.sha256(data).hexdigest()


def record(path):
    content = path.read_bytes()
    return {"bytes": len(content), "sha256": digest(content)}


def inspect(path):
    with Image.open(path) as image:
        image.load()
        assert image.mode in ("RGB", "RGBA"), image.mode
        rgba = image.convert("RGBA")
        alpha = rgba.getchannel("A")
        assert alpha.getextrema() == (255, 255), "Atlas must remain opaque"
        return {
            "format": image.format,
            "mode": image.mode,
            "width": image.width,
            "height": image.height,
            "metadataKeys": sorted(image.info),
            "rgbSha256": digest(image.convert("RGB").tobytes()),
            "rgbaSha256": digest(rgba.tobytes()),
            "opaque": True,
        }


def run(source, output):
    output.mkdir(parents=True, exist_ok=False)
    baseline = inspect(source)
    assert baseline["metadataKeys"] == [], "Color metadata requires explicit review"
    attempts = []
    configurations = [
        ("atlas-lossless.webp", {"format": "WEBP", "lossless": True, "quality": 100, "method": 6, "exact": True}),
        ("atlas-optimized.png", {"format": "PNG", "optimize": True, "compress_level": 9}),
    ]
    with Image.open(source) as original:
        original.load()
        for name, options in configurations:
            target = output / name
            start = time.perf_counter()
            original.save(target, **options)
            seconds = time.perf_counter() - start
            decoded = inspect(target)
            assert decoded["rgbSha256"] == baseline["rgbSha256"], name
            assert decoded["rgbaSha256"] == baseline["rgbaSha256"], name
            assert decoded["width"] == baseline["width"] and decoded["height"] == baseline["height"]
            attempts.append({
                "path": name, "options": options, "encodingSeconds": seconds,
                **record(target), "decoded": decoded,
                "bytesSaved": source.stat().st_size - target.stat().st_size,
                "allSourceRgbAndOpaqueAlphaExact": True,
            })
    report = {
        "schemaVersion": 1,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "method": "Pillow native lossless WebP and optimized PNG; full decoded RGB/RGBA identity",
        "location": "Kyoto; original four-panorama model-relative surface, west of route edge 1",
        "rights": "Source photographs and surface: Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0",
        "toolchain": {"python": platform.python_version(), "pillow": Image.__version__, "libwebp": features.version("webp")},
        "source": {"path": source.as_posix(), **record(source), "decoded": baseline},
        "variants": attempts,
        "limitations": [
            "File-body bytes only; complete first-view navigation and browser transfer remain separate.",
            "Lossless transport does not reduce decoded texture dimensions or graphics allocation.",
            "Browser color handling, filtering and rendered appearance require separate actual-browser comparison.",
            "No new surface, floor, scale, lighting or continuous-route qualification.",
        ],
    }
    (output / "atlas-result.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


def verify(source, report_path):
    report = json.loads(report_path.read_text())
    assert record(source) == {key: report["source"][key] for key in ("bytes", "sha256")}
    assert inspect(source) == report["source"]["decoded"]
    for variant in report["variants"]:
        path = report_path.parent / variant["path"]
        assert record(path) == {key: variant[key] for key in ("bytes", "sha256")}
        assert inspect(path) == variant["decoded"]
        for key in ("rgbSha256", "rgbaSha256", "width", "height", "opaque"):
            assert variant["decoded"][key] == report["source"]["decoded"][key], (path, key)
        assert variant["allSourceRgbAndOpaqueAlphaExact"] is True
        assert variant["bytesSaved"] == source.stat().st_size - path.stat().st_size
    print(json.dumps({"verifiedVariants": len(report["variants"]), "allSourcePixelsExact": True}))


parser = argparse.ArgumentParser()
parser.add_argument("action", choices=("run", "verify"))
parser.add_argument("source", type=Path)
parser.add_argument("output", type=Path)
arguments = parser.parse_args()
if arguments.action == "run":
    run(arguments.source, arguments.output)
else:
    verify(arguments.source, arguments.output)
