# R27-D 无损首屏试验：在不改变任何解码值的前提下缩小已发布的 surface.glb.gz。
# 用法：python3 -I trial.py RELEASED_GLB_GZ OUTPUT_DIR
# 依赖：Pillow（WebP 编解码）与 zopfli（标准 gzip 格式的更高压缩率实现），版本见 README。
import gzip
import hashlib
import json
import os
import struct
import sys
import zlib
from io import BytesIO

from PIL import Image
import zopfli.gzip

FIRST_VIEW_HOSTED_BYTES = 4_493_752
FOUR_MIB = 4 * 1024 * 1024
UNSIGNED_INT, UNSIGNED_SHORT = 5125, 5123


def sha(data):
    return hashlib.sha256(data).hexdigest()


def parse_glb(raw):
    magic, version, _ = struct.unpack_from('<4sII', raw, 0)
    if magic != b'glTF' or version != 2:
        raise ValueError('Not a glTF 2.0 binary')
    json_length, json_type = struct.unpack_from('<I4s', raw, 12)
    document = json.loads(raw[20:20 + json_length])
    offset = 20 + json_length
    bin_length, bin_type = struct.unpack_from('<I4s', raw, offset)
    if json_type != b'JSON' or bin_type != b'BIN\x00':
        raise ValueError('Unexpected GLB chunk layout')
    return document, raw[offset + 8:offset + 8 + bin_length]


def view_bytes(document, binary, index):
    view = document['bufferViews'][index]
    start = view.get('byteOffset', 0)
    return binary[start:start + view['byteLength']]


# 按原顺序重新打包所有缓冲视图（4 字节对齐），可替换指定视图的字节并更新访问器字段
def rebuild_glb(document, binary, replacements, accessor_updates=None):
    document = json.loads(json.dumps(document))
    for accessor_index, fields in (accessor_updates or {}).items():
        document['accessors'][accessor_index].update(fields)
    chunks, offset = [], 0
    for index, view in enumerate(document['bufferViews']):
        data = replacements.get(index, view_bytes(document, binary, index))
        padding = (-offset) % 4
        chunks.append(b'\x00' * padding)
        offset += padding
        view['byteOffset'] = offset
        view['byteLength'] = len(data)
        chunks.append(data)
        offset += len(data)
    padding = (-offset) % 4
    chunks.append(b'\x00' * padding)
    offset += padding
    document['buffers'][0]['byteLength'] = offset
    new_binary = b''.join(chunks)
    json_bytes = json.dumps(document, separators=(',', ':')).encode()
    json_bytes += b' ' * ((-len(json_bytes)) % 4)
    total = 12 + 8 + len(json_bytes) + 8 + len(new_binary)
    return (struct.pack('<4sII', b'glTF', 2, total) + struct.pack('<I4s', len(json_bytes), b'JSON') + json_bytes
            + struct.pack('<I4s', len(new_binary), b'BIN\x00') + new_binary), document


def decoded_accessor(document, binary, index):
    accessor = document['accessors'][index]
    view = view_bytes(document, binary, accessor['bufferView'])
    width = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[accessor['type']]
    code = {5126: 'f', 5125: 'I', 5123: 'H', 5121: 'B'}[accessor['componentType']]
    size = struct.calcsize(code)
    start = accessor.get('byteOffset', 0)
    count = accessor['count'] * width
    return struct.unpack_from(f'<{count}{code}', view, start) if size else ()


def decoded_pixels(webp_bytes):
    with Image.open(BytesIO(webp_bytes)) as image:
        image.load()
        return image.mode, image.size, image.tobytes()


def main():
    source, output = sys.argv[1], sys.argv[2]
    os.makedirs(output, exist_ok=True)
    released = open(source, 'rb').read()
    raw = gzip.decompress(released)
    document, binary = parse_glb(raw)
    image_views = {image['bufferView'] for image in document.get('images', [])}
    index_accessors = [i for i, a in enumerate(document['accessors']) if a['type'] == 'SCALAR' and a['componentType'] == UNSIGNED_INT]
    vertex_count = max(a['count'] for a in document['accessors'] if a['type'] in ('VEC2', 'VEC3'))

    # 变体 1：索引值均小于 65536，改为 16 位存储；解码后的索引值逐一相同
    index_replacements, index_updates = {}, {}
    if vertex_count <= 65536:
        for accessor_index in index_accessors:
            values = decoded_accessor(document, binary, accessor_index)
            if max(values) >= 65536 or document['accessors'][accessor_index].get('byteOffset', 0):
                raise ValueError('Index accessor cannot be stored losslessly in 16 bits')
            index_replacements[document['accessors'][accessor_index]['bufferView']] = struct.pack(f'<{len(values)}H', *values)
            index_updates[accessor_index] = {'componentType': UNSIGNED_SHORT}

    # 变体 2：以最高压缩力度重新无损编码 WebP 纹理；解码后的每个像素须完全相同
    texture_replacements = {}
    for view_index in image_views:
        original = view_bytes(document, binary, view_index)
        mode, size, pixels = decoded_pixels(original)
        with Image.open(BytesIO(original)) as image:
            image.load()
            buffer = BytesIO()
            image.save(buffer, format='WEBP', lossless=True, quality=100, method=6, exact=True)
        candidate = buffer.getvalue()
        if decoded_pixels(candidate) != (mode, size, pixels):
            raise ValueError('Re-encoded texture changed decoded pixels')
        if len(candidate) < len(original):
            texture_replacements[view_index] = candidate

    variants = {
        'released': (raw, document),
        'uint16-indices': rebuild_glb(document, binary, index_replacements, index_updates),
        'webp-max-effort': rebuild_glb(document, binary, texture_replacements),
        'uint16-and-webp': rebuild_glb(document, binary, {**index_replacements, **texture_replacements}, index_updates),
    }
    rows = []
    for name, (glb, variant_document) in variants.items():
        _, variant_binary = parse_glb(glb)
        # 逐一核对所有访问器的解码值（索引按数值比较）与纹理像素
        for accessor_index in range(len(document['accessors'])):
            if decoded_accessor(document, binary, accessor_index) != decoded_accessor(variant_document, variant_binary, accessor_index):
                raise ValueError(f'{name}: accessor {accessor_index} decoded values differ')
        for view_index in image_views:
            if decoded_pixels(view_bytes(document, binary, view_index)) != decoded_pixels(view_bytes(variant_document, variant_binary, view_index)):
                raise ValueError(f'{name}: texture pixels differ')
        for method, compressed in (('gzip-9', gzip.compress(glb, compresslevel=9, mtime=0)),
                                   ('zopfli', zopfli.gzip.compress(glb))):
            if gzip.decompress(compressed) != glb:
                raise ValueError(f'{name}/{method}: round trip failed')
            projected = FIRST_VIEW_HOSTED_BYTES - len(released) + len(compressed)
            rows.append({'variant': name, 'compression': method, 'glbBytes': len(glb), 'compressedBytes': len(compressed),
                         'savedVsReleased': len(released) - len(compressed), 'projectedFirstViewBytes': projected,
                         'fourMiBGate': 'pass' if projected <= FOUR_MIB else 'fail', 'sha256': sha(compressed)})
            if name == 'uint16-and-webp' and method == 'zopfli':
                open(os.path.join(output, 'surface.glb.gz'), 'wb').write(compressed)
    report = {'schemaVersion': 1, 'source': os.path.basename(source), 'sourceBytes': len(released), 'sourceSha256': sha(released),
              'firstViewHostedBytes': FIRST_VIEW_HOSTED_BYTES, 'fourMiB': FOUR_MIB, 'vertexCount': vertex_count,
              'checks': 'Every accessor decodes to identical values and every texture pixel is identical in every variant; every compressed file round-trips.',
              'projection': 'Projected first view replaces only the model response in the measured hosted ledger; headers and other requests unchanged. A hosted measurement is still required.',
              'rows': rows}
    open(os.path.join(output, 'trial.json'), 'w').write(json.dumps(report, indent=2) + '\n')
    for row in rows:
        print(f"{row['variant']:18} {row['compression']:7} {row['compressedBytes']:>10,} saved {row['savedVsReleased']:>9,} first view {row['projectedFirstViewBytes']:>10,} {row['fourMiBGate']}")


if __name__ == '__main__':
    main()
