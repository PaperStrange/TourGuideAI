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
assert(!existsSync(output), 'Use a new retained attempt'); mkdirSync(output, { recursive: true });
const require = createRequire(resolve(dependencies, 'package.json'));
const { NodeIO } = require('@gltf-transform/core');
const { KHRMaterialsUnlit, EXTTextureWebP, EXTMeshoptCompression } = require('@gltf-transform/extensions');
const { MeshoptEncoder, MeshoptDecoder } = await import(pathToFileURL(require.resolve('meshoptimizer')));
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
const io = new NodeIO().registerExtensions([KHRMaterialsUnlit, EXTTextureWebP, EXTMeshoptCompression])
  .registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const record = bytes => ({ bytes: bytes.length, sha256: sha(bytes) });
const fingerprint = document => document.getRoot().listAccessors().map(accessor => {
  const array = accessor.getArray();
  return { name: accessor.getName(), type: accessor.getType(), componentType: accessor.getComponentType(), count: accessor.getCount(),
    normalized: accessor.getNormalized(), bytes: array.byteLength, sha256: sha(new Uint8Array(array.buffer, array.byteOffset, array.byteLength)) };
});
const source = await io.read(input), expected = fingerprint(source);
source.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
// 不调用量化或重排转换；QUANTIZE 选项这里只选择不应用有损过滤器。
const binary = await io.writeBinary(source);
writeFileSync(resolve(output, 'surface-meshopt.glb'), binary);
const decoded = await io.readBinary(binary), actual = fingerprint(decoded);
const differences = expected.map((before, index) => ({ name: before.name, before, after: actual[index], exact: JSON.stringify(before) === JSON.stringify(actual[index]) }));
const variants = [];
for (const level of [6, 9]) {
  const bytes = gzipSync(binary, { level }); assert.deepEqual(gunzipSync(bytes), Buffer.from(binary));
  const name = `surface-meshopt-level-${level}.glb.gz`; writeFileSync(resolve(output, name), bytes);
  variants.push({ path: name, level, ...record(bytes) });
}
const decoder = readFileSync(require.resolve('meshoptimizer/decoder'));
const result = { schemaVersion: 1, recordedAt: new Date().toISOString(),
  source: { path: inputArgument, ...record(readFileSync(input)) }, method: 'Official NodeIO EXT_meshopt_compression without quantize/reorder transforms; all native accessors compared',
  rights: 'Irvin Chen / Panoramax Taiwan CC BY-SA 4.0; glTF Transform and meshoptimizer MIT', location: 'Kyoto source-relative four-panorama surface',
  toolchain: { node: process.version, gltfTransform: '4.5.1', meshoptimizer: '1.3.0' },
  binary: record(binary), decoder: { ...record(decoder), gzipBytes: gzipSync(decoder, { level: 9 }).length },
  allAccessorsExact: differences.every(item => item.exact), differences, variants,
  limitations: ['Measured byte identity is mandatory; a failed triangle-index comparison cannot be qualified by geometric equivalence.', 'Includes model only; decoder and complete navigation are separate.', 'No browser acceptance or allocation improvement.'] };
writeFileSync(resolve(output, 'result.json'), JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify({ binary: result.binary, decoder: result.decoder, allAccessorsExact: result.allAccessorsExact, differences: differences.map(item => ({ name: item.name, exact: item.exact })), variants }));
