# R27-D 有损候选包（决定 D3，仅供用户审阅，不发布）：
# 在已构建的发布包副本中替换模型（16 位索引 + 有损 WebP 纹理 + zopfli），并重新生成不透明源证书。
# 用法：python3 -I candidate.py PACKAGE_COPY_DIR WEBP_QUALITY OUTPUT_JSON
import gzip
import hashlib
import json
import os
import struct
import sys
from io import BytesIO

from PIL import Image
import zopfli.gzip

sys.path.insert(0, os.path.dirname(__file__))
from trial import UNSIGNED_INT, UNSIGNED_SHORT, decoded_accessor, parse_glb, rebuild_glb, view_bytes

ORIGINAL_DECODED_RGBA_SHA256 = '3cac945570f25f9cee5850d7fa57d69cc055f0b1eaf95eaa8abc71258cdae08c'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    package, quality, output = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    data_path = os.path.join(package, 'release-20261202', 'surface-data.json')
    data = json.load(open(data_path))
    model_path = os.path.join(package, data['model']['gltf'])
    released = open(model_path, 'rb').read()
    document, binary = parse_glb(gzip.decompress(released))
    image_view = document['images'][0]['bufferView']
    with Image.open(BytesIO(view_bytes(document, binary, image_view))) as image:
        image.load()
        rgb = image.convert('RGB')
    buffer = BytesIO()
    rgb.save(buffer, format='WEBP', lossless=False, quality=quality, method=6)
    texture = buffer.getvalue()
    with Image.open(BytesIO(texture)) as decoded:
        decoded.load()
        rgba = decoded.convert('RGBA').tobytes()
    if any(alpha != 255 for alpha in rgba[3::4]):
        raise ValueError('Candidate texture must stay opaque')
    replacements, updates = {image_view: texture}, {}
    for accessor_index, accessor in enumerate(document['accessors']):
        if accessor['type'] == 'SCALAR' and accessor['componentType'] == UNSIGNED_INT:
            values = decoded_accessor(document, binary, accessor_index)
            replacements[accessor['bufferView']] = struct.pack(f'<{len(values)}H', *values)
            updates[accessor_index] = {'componentType': UNSIGNED_SHORT}
    glb, _ = rebuild_glb(document, binary, replacements, updates)
    compressed = zopfli.gzip.compress(glb)
    if gzip.decompress(compressed) != glb:
        raise ValueError('Candidate model does not round-trip')
    open(model_path, 'wb').write(compressed)

    # 重新生成证书：容器、编码纹理与解码 RGBA 的哈希都对应候选模型
    certificate = {'containerSha256': sha(glb), 'encodedImageSha256': sha(texture), 'decodedRGBASha256': sha(rgba),
                   'width': rgb.width, 'height': rgb.height, 'opaque': True}
    data['model']['opaqueCertificate'] = certificate
    data['model']['bytes'] = len(compressed)
    data['model']['transferDescription'] = f'REVIEW CANDIDATE ONLY: lossy WebP q{quality} atlas, 16-bit indices, zopfli gzip. Not a release.'
    json.dump(data, open(data_path, 'w'), indent=2)

    # 打包后的运行时把原图集的解码哈希写成常量，用于绑定证书；候选包内替换为新哈希，并如实记录
    runtime_path = os.path.join(package, 'release-20261202', 'surface-app.js')
    runtime = open(runtime_path, encoding='utf-8').read()
    if runtime.count(ORIGINAL_DECODED_RGBA_SHA256) != 1:
        raise ValueError('Expected exactly one bound atlas hash in the packaged runtime')
    open(runtime_path, 'w', encoding='utf-8').write(runtime.replace(ORIGINAL_DECODED_RGBA_SHA256, certificate['decodedRGBASha256']))

    report = {'schemaVersion': 1, 'kind': 'lossy review candidate; not a release', 'webpQuality': quality,
              'releasedModelBytes': len(released), 'candidateModelBytes': len(compressed),
              'candidateModelSha256': sha(compressed), 'textureBytes': len(texture), 'certificate': certificate,
              'runtimeChange': 'Bound atlas hash constant replaced in the packaged runtime copy only; source unchanged.',
              'fallbackNote': 'The uncompressed external glTF fallback is not part of the candidate.'}
    json.dump(report, open(output, 'w'), indent=2)
    print(json.dumps({k: report[k] for k in ('webpQuality', 'releasedModelBytes', 'candidateModelBytes', 'textureBytes')}))


if __name__ == '__main__':
    main()
