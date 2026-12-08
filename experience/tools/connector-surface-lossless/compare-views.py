# R27-D：比较无损包与有损候选包在四个拍摄位置的渲染画面，输出差异统计与审阅用拼图（之前 | 之后 | 差异×8）。
# 用法：python3 -I compare-views.py BEFORE_DIR AFTER_DIR OUTPUT_DIR
import json
import os
import sys

import numpy as np
from PIL import Image


def main():
    before_dir, after_dir, output = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(output, exist_ok=True)
    before_capture = json.load(open(os.path.join(before_dir, 'capture.json')))
    rows = []
    for view in before_capture['views']:
        before = np.asarray(Image.open(os.path.join(before_dir, view['file'])).convert('RGB'), dtype=np.int16)
        after = np.asarray(Image.open(os.path.join(after_dir, view['file'])).convert('RGB'), dtype=np.int16)
        if before.shape != after.shape:
            raise ValueError(f"{view['file']}: frame sizes differ")
        difference = np.abs(after - before)
        mse = float(np.mean(difference.astype(np.float64) ** 2))
        rows.append({'viewId': view['viewId'], 'referenceImage': view['referenceImage'], 'width': before.shape[1], 'height': before.shape[0],
                     'psnrDb': round(10 * np.log10(255 ** 2 / mse), 2) if mse else None,
                     'meanAbsoluteError255': round(float(difference.mean()), 3),
                     'p99ChannelError255': int(np.percentile(difference, 99)), 'maxChannelError255': int(difference.max()),
                     'pixelsChanged': round(float(np.mean(np.any(difference > 0, axis=2))), 4),
                     'pixelsChangedOver8': round(float(np.mean(np.any(difference > 8, axis=2))), 4)})
        # 拼图：左为无损，中为候选，右为放大 8 倍的差异
        amplified = np.clip(difference * 8, 0, 255).astype(np.uint8)
        height, width = before.shape[:2]
        composite = Image.new('RGB', (width * 3 + 20, height), (255, 255, 255))
        composite.paste(Image.fromarray(before.astype(np.uint8)), (0, 0))
        composite.paste(Image.fromarray(after.astype(np.uint8)), (width + 10, 0))
        composite.paste(Image.fromarray(amplified), (2 * width + 20, 0))
        composite.save(os.path.join(output, f"compare-view-{view['viewId']}.png"), optimize=True)
        print(json.dumps(rows[-1]))
    json.dump({'schemaVersion': 1, 'method': 'Canvas screenshots at 1280x900, DPR 1, software WebGL; same browser and camera per view',
               'layout': 'compare-view-*.png: lossless | candidate | absolute difference x8', 'rows': rows},
              open(os.path.join(output, 'view-comparison.json'), 'w'), indent=2)


if __name__ == '__main__':
    main()
