# R27-D 有损候选的度量（决定 D3）：只测量，不产出发布文件。
# 对纹理做若干质量档的有损 WebP 编码，与原始解码像素比较差异，并在 16 位索引 + zopfli 的基础上估算首屏字节。
# 用法：python3 -I lossy-sweep.py RELEASED_GLB_GZ OUTPUT_JSON
import gzip
import json
import struct
import sys
from io import BytesIO

import numpy as np
from PIL import Image
import zopfli.gzip

sys.path.insert(0, __import__('os').path.dirname(__file__))
from trial import FIRST_VIEW_HOSTED_BYTES, FOUR_MIB, UNSIGNED_INT, UNSIGNED_SHORT, decoded_accessor, parse_glb, rebuild_glb, view_bytes

QUALITIES = (98, 95, 92, 90, 85)


def main():
    source, output = sys.argv[1], sys.argv[2]
    released = open(source, 'rb').read()
    document, binary = parse_glb(gzip.decompress(released))
    image_view = document['images'][0]['bufferView']
    with Image.open(BytesIO(view_bytes(document, binary, image_view))) as image:
        image.load()
        original = image.convert('RGB')
    reference = np.asarray(original, dtype=np.int16)
    index_replacements, index_updates = {}, {}
    for accessor_index, accessor in enumerate(document['accessors']):
        if accessor['type'] == 'SCALAR' and accessor['componentType'] == UNSIGNED_INT:
            values = decoded_accessor(document, binary, accessor_index)
            index_replacements[accessor['bufferView']] = struct.pack(f'<{len(values)}H', *values)
            index_updates[accessor_index] = {'componentType': UNSIGNED_SHORT}
    rows = []
    for quality in QUALITIES:
        buffer = BytesIO()
        original.save(buffer, format='WEBP', lossless=False, quality=quality, method=6)
        texture = buffer.getvalue()
        with Image.open(BytesIO(texture)) as decoded_image:
            decoded = np.asarray(decoded_image.convert('RGB'), dtype=np.int16)
        difference = np.abs(decoded - reference)
        mse = float(np.mean(difference.astype(np.float64) ** 2))
        glb, _ = rebuild_glb(document, binary, {**index_replacements, image_view: texture}, index_updates)
        compressed = zopfli.gzip.compress(glb)
        projected = FIRST_VIEW_HOSTED_BYTES - len(released) + len(compressed)
        rows.append({'webpQuality': quality, 'textureBytes': len(texture), 'compressedModelBytes': len(compressed),
                     'projectedFirstViewBytes': projected, 'marginBelowFourMiB': FOUR_MIB - projected,
                     'fourMiBGate': 'pass' if projected <= FOUR_MIB else 'fail',
                     'psnrDb': round(10 * np.log10(255 ** 2 / mse), 2) if mse else None,
                     'meanAbsoluteError255': round(float(difference.mean()), 3),
                     'p99ChannelError255': int(np.percentile(difference, 99)), 'maxChannelError255': int(difference.max()),
                     'pixelsChanged': round(float(np.mean(np.any(difference > 0, axis=2))), 4)})
        print(json.dumps(rows[-1]))
    json.dump({'schemaVersion': 1, 'kind': 'lossy candidate measurement only; nothing here is a release output',
               'baseline': 'released model, lossless WebP atlas', 'geometry': '16-bit indices (lossless), zopfli gzip',
               'rows': rows}, open(output, 'w'), indent=2)


if __name__ == '__main__':
    main()
