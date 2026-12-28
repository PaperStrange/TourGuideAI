import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
RESULT_FILE = HERE / "phone-check.json"


def compare(picture, row, shot):
    # 截图里的每个像素，与图片上对应位置的像素逐个相减；没有人看过截图
    seen = np.asarray(Image.open(shot["file"]).convert("RGB")).astype(np.int16)
    ratio = row["device_pixel_ratio"] * row["visual_viewport"]["scale"]
    top = round(shot["image_top_in_view_css"] * ratio)
    left = round(shot["image_left_in_view_css"] * ratio)
    y0, y1 = max(top, 0), min(top + picture.shape[0], seen.shape[0])
    x0, x1 = max(left, 0), min(left + picture.shape[1], seen.shape[1])
    if y1 <= y0 or x1 <= x0:
        return {"compared": False, "why": "the picture is not inside this screenshot"}
    part = seen[y0:y1, x0:x1]
    crop = picture[y0 - top:y1 - top, x0 - left:x1 - left]
    difference = np.abs(part - crop).max(axis=2)
    off = np.argwhere(difference > 2)
    outcome = {
        "compared": True,
        "screenshot_px": [int(seen.shape[1]), int(seen.shape[0])],
        "picture_rows_compared": [int(y0 - top), int(y1 - top)],
        "pixels_compared": int(difference.size),
        "share_of_screenshot_compared": round(difference.size / (seen.shape[0] * seen.shape[1]), 4),
        "largest_difference_of_255": int(difference.max()),
        "pixels_differing_by_more_than_2": int(len(off)),
        "share_identical": round(float((difference == 0).mean()), 6),
    }
    if len(off):
        outcome["differing_pixels_lie_in_columns"] = [int(off[:, 1].min() + x0), int(off[:, 1].max() + x0)]
        outcome["differing_pixels_lie_in_rows"] = [int(off[:, 0].min() + y0), int(off[:, 0].max() + y0)]
    return outcome


def main():
    result = json.loads(RESULT_FILE.read_text(encoding="utf-8"))
    picture = np.asarray(Image.open(HERE / result["picture"]["file"]).convert("RGB")).astype(np.int16)
    if [picture.shape[1], picture.shape[0]] != [result["picture"]["width_px"], result["picture"]["height_px"]]:
        raise SystemExit("the picture on disk is not the one the phone check measured: run check_on_phone.cjs again")
    all_exact = True
    compared = 0
    for row in result["cases"]:
        one_to_one = abs(row["screen_pixels_per_picture_pixel"] - 1) < 1e-6
        for shot in row["shots"]:
            if not one_to_one:
                shot["comparison"] = {"compared": False, "why": "the picture is not shown one picture pixel to one screen pixel"}
                all_exact = False
                continue
            shot["comparison"] = compare(picture, row, shot)
            compared += 1
            if not shot["comparison"]["compared"] or shot["comparison"]["pixels_differing_by_more_than_2"] > 0:
                all_exact = False
            print(row["case"], "| scroll", shot["scroll_y_css"], "|", json.dumps(shot["comparison"]))
    result["pixel_comparison"] = {
        "screenshots_compared": compared,
        "every_compared_pixel_matches_the_picture": bool(all_exact),
        "method": "each screenshot taken in the phone-sized browser is subtracted, pixel by pixel, from the same rows of the picture",
    }
    # 截图和临时网页只是中间产物：比完就删，只留数字
    for name in result.pop("scratch_files", []):
        Path(name).unlink(missing_ok=True)
    for row in result["cases"]:
        for shot in row["shots"]:
            shot["file"] = Path(shot["file"]).name + " (scratch, deleted after the comparison)"
    RESULT_FILE.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("every compared pixel matches:", all_exact)
    if not all_exact:
        sys.exit(1)


if __name__ == "__main__":
    main()
