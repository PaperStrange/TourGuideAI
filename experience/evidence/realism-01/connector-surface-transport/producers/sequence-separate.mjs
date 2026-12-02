import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { gzipSync, gunzipSync } from 'node:zlib';
import { pathToFileURL } from 'node:url';

const [dependenciesArgument, inputArgument, outputArgument] = process.argv.slice(2);
assert(dependenciesArgument && inputArgument && outputArgument);
const dependencies = resolve(dependenciesArgument), input = resolve(inputArgument), output = resolve(outputArgument);
assert(!existsSync(output)); mkdirSync(output, { recursive: true });
const require = createRequire(resolve(dependencies, 'package.json'));
const { NodeIO, BufferUtils, VertexLayout } = require('@gltf-transform/core');
const { KHRMaterialsUnlit, EXTTextureWebP, EXTMeshoptCompression } = require('@gltf-transform/extensions');
const { MeshoptEncoder, MeshoptDecoder } = await import(pathToFileURL(require.resolve('meshoptimizer')));
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
const io = new NodeIO().setVertexLayout(VertexLayout.SEPARATE).registerExtensions([KHRMaterialsUnlit, EXTTextureWebP, EXTMeshoptCompression])
  .registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const record = bytes => ({ bytes: bytes.length, sha256: sha(bytes) });
const fingerprint = document => document.getRoot().listAccessors().map(accessor => {
  const array = accessor.getArray();
  return { name: accessor.getName(), type: accessor.getType(), componentType: accessor.getComponentType(), count: accessor.getCount(),
    normalized: accessor.getNormalized(), bytes: array.byteLength, sha256: sha(new Uint8Array(array.buffer, array.byteOffset, array.byteLength)) };
});
const source = await io.read(input), expected = fingerprint(source);
const jsonDocument = await io.writeJSON(source);
const { json, resources } = jsonDocument;
assert.equal(json.buffers.length, 1);
assert.equal(json.meshes.length, 1); assert.equal(json.meshes[0].primitives.length, 1);
assert.equal(json.meshes[0].primitives[0].mode ?? 4, 4);
const originalResource = json.buffers[0].uri;
const raw = resources[originalResource], chunks = [], views = [];
let offset = 0;
for (const [index, view] of json.bufferViews.entries()) {
  assert.equal(view.buffer, 0);
  const bytes = raw.subarray(view.byteOffset ?? 0, (view.byteOffset ?? 0) + view.byteLength);
  assert.equal(bytes.length, view.byteLength);
  const mode = view.target === 34963 ? 'INDICES' : 'ATTRIBUTES';
  const stride = mode === 'INDICES' ? 4 : view.byteStride;
  assert(stride && stride % 4 === 0 && bytes.length % stride === 0);
  const count = bytes.length / stride;
  const encoded = MeshoptEncoder.encodeGltfBuffer(bytes, count, stride, mode);
  const decoded = new Uint8Array(bytes.length);
  MeshoptDecoder.decodeGltfBuffer(decoded, count, stride, encoded, mode);
  assert.deepEqual(decoded, new Uint8Array(bytes));
  // 使用官方 NodeIO 生成的视图元数据，官方 codec 仅替换传输字节；不解析或重写 GLB 容器。
  view.extensions = { ...(view.extensions || {}), EXT_meshopt_compression: {
    buffer: 1, byteOffset: offset, byteLength: encoded.length, byteStride: stride, count, mode,
  } };
  chunks.push(BufferUtils.pad(encoded));
  offset += chunks.at(-1).length;
  views.push({ index, mode, count, stride, source: record(bytes), compressed: record(encoded), exact: true });
}
delete json.buffers[0].uri;
json.buffers[0].extensions = { EXT_meshopt_compression: { fallback: true } };
const compressed = BufferUtils.concat(chunks);
json.buffers.push({ uri: 'geometry.meshopt.bin', byteLength: compressed.length });
json.extensionsUsed = [...new Set([...(json.extensionsUsed || []), 'EXT_meshopt_compression'])];
json.extensionsRequired = [...new Set([...(json.extensionsRequired || []), 'EXT_meshopt_compression'])];
delete resources[originalResource]; resources['geometry.meshopt.bin'] = compressed;
const decodedDocument = await io.readJSON(jsonDocument);
assert.deepEqual(fingerprint(decodedDocument), expected);
assert.equal(decodedDocument.getRoot().listMeshes()[0].listPrimitives()[0].getMode(), 4);
assert.equal(sha(decodedDocument.getRoot().listTextures()[0].getImage()), sha(source.getRoot().listTextures()[0].getImage()));
writeFileSync(resolve(output, 'surface.gltf'), JSON.stringify(json));
for (const [name, data] of Object.entries(resources)) writeFileSync(resolve(output, name), data);
const packed = gzipSync(compressed, { level: 9 }); assert.deepEqual(gunzipSync(packed), Buffer.from(compressed));
writeFileSync(resolve(output, 'geometry.meshopt.bin.gz'), packed);
const files = [{ path: 'surface.gltf', ...record(readFileSync(resolve(output, 'surface.gltf'))) },
  ...Object.entries(resources).map(([path, data]) => ({ path, ...record(data) }))];
const result = { schemaVersion: 1, recordedAt: new Date().toISOString(), source: { path: inputArgument, ...record(readFileSync(input)) },
  method: 'NodeIO VertexLayout.SEPARATE JSONDocument output with standard EXT_meshopt_compression metadata; official ATTRIBUTES/INDICES codecs, no reorder/quantize/filter',
  rights: 'Irvin Chen / Panoramax Taiwan CC BY-SA 4.0; glTF Transform and meshoptimizer MIT', location: 'Kyoto source-relative four-panorama surface',
  toolchain: { gltfTransform: '4.5.1', meshoptimizer: '1.3.0', node: process.version }, sourceAccessors: expected,
  views, files, totalBodies: files.reduce((sum, file) => sum + file.bytes, 0), gzipGeometry: record(packed),
  totalBodiesWithGzipGeometry: files.reduce((sum, file) => sum + file.bytes, 0) - compressed.length + packed.length,
  decoder: record(readFileSync(require.resolve('meshoptimizer/decoder'))), allDecodedAccessorsExact: true,
  limitations: ['External gzip geometry requires explicit decompression and URL remapping before official GLTFLoader.',
    'Decoder, navigation and other application requests are additional; no full-view budget claim.', 'Rendering and physical allocation are separate tests.'] };
writeFileSync(resolve(output, 'result.json'), JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify({ totalBodies: result.totalBodies, totalBodiesWithGzipGeometry: result.totalBodiesWithGzipGeometry,
  views, gzipGeometry: result.gzipGeometry, decoder: result.decoder, allDecodedAccessorsExact: true }));
