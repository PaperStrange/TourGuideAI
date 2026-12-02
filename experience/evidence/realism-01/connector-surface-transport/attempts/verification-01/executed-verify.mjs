import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { gunzipSync } from 'node:zlib';

const root = resolve(process.argv[3] || resolve(dirname(fileURLToPath(import.meta.url)), '../../..'));
const evidence = resolve(root, 'experience/evidence/realism-01/connector-surface-transport');
const require = createRequire(resolve(process.argv[2], 'package.json'));
const { NodeIO } = require('@gltf-transform/core');
const { KHRMaterialsUnlit, EXTTextureWebP, EXTMeshoptCompression } = require('@gltf-transform/extensions');
const { MeshoptDecoder } = await import(pathToFileURL(require.resolve('meshoptimizer')));
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions([KHRMaterialsUnlit, EXTTextureWebP, EXTMeshoptCompression])
  .registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const sha = data => createHash('sha256').update(data).digest('hex');
const read = file => JSON.parse(readFileSync(file));
const manifest = read(resolve(evidence, 'manifest.json'));
for (const item of [...manifest.files.map(item => ({ ...item, filename: resolve(evidence, item.path) })),
  ...manifest.dependencies.map(item => ({ ...item, filename: resolve(root, item.path) }))]) {
  const bytes = readFileSync(item.filename); assert.equal(bytes.length, item.bytes); assert.equal(sha(bytes), item.sha256);
}
const source = await io.read(resolve(root, 'experience/evidence/realism-01/connector-surface-performance-assets/external-webp/surface.gltf'));
const sourceRoot = source.getRoot();
const arrays = document => document.getRoot().listAccessors().map(accessor => {
  const array = accessor.getArray();
  return { name: accessor.getName(), type: accessor.getType(), componentType: accessor.getComponentType(), count: accessor.getCount(),
    normalized: accessor.getNormalized(), bytes: array.byteLength,
    sha256: sha(new Uint8Array(array.buffer, array.byteOffset, array.byteLength)) };
});
const gzip = readFileSync(resolve(evidence, 'selected/surface.glb.gz'));
const binary = gunzipSync(gzip);
const streamed = new Uint8Array(await new Response(new Blob([gzip]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
assert.deepEqual(streamed, new Uint8Array(binary));
const report = read(resolve(evidence, 'gzip-result.json'));
assert.equal(sha(binary), report.originalBinary.sha256); assert.equal(binary.length, report.originalBinary.bytes);
assert.deepEqual(arrays(await io.readBinary(binary)), arrays(source));
const candidate = (await io.readBinary(binary)).getRoot();
assert.equal(candidate.listTextures().length, 1); assert.equal(sourceRoot.listTextures().length, 1);
assert.deepEqual(candidate.listTextures()[0].getImage(), sourceRoot.listTextures()[0].getImage());
assert.deepEqual(candidate.listTextures()[0].getSize(), [4096, 4096]);
assert.equal(candidate.listMeshes()[0].listPrimitives()[0].getMode(), sourceRoot.listMeshes()[0].listPrimitives()[0].getMode());
const failedBinary = gunzipSync(readFileSync(resolve(evidence, 'rejected/meshopt.glb.gz')));
const failed = await io.readBinary(failedBinary), failureReport = read(resolve(evidence, 'meshopt-result.json'));
assert.equal(sha(failedBinary), failureReport.binary.sha256);
assert.equal(failureReport.allAccessorsExact, false);
const before = sourceRoot.listMeshes()[0].listPrimitives()[0].getIndices().getArray();
const after = failed.getRoot().listMeshes()[0].listPrimitives()[0].getIndices().getArray();
let differingIndices = 0, differingTriangles = 0;
for (let index = 0; index < before.length; index += 3) {
  let changed = false;
  for (let corner = 0; corner < 3; corner++) if (before[index + corner] !== after[index + corner]) { differingIndices++; changed = true; }
  if (changed) differingTriangles++;
}
assert(differingIndices > 0);
const expectedFailure = failureReport.differences.find(item => item.name === 'triangleAccessor');
assert.equal(sha(new Uint8Array(after.buffer, after.byteOffset, after.byteLength)), expectedFailure.after.sha256);
assert(failureReport.differences.filter(item => item.name !== 'triangleAccessor').every(item => item.exact));
console.log(JSON.stringify({ files: manifest.files.length, dependencies: manifest.dependencies.length, selectedGzipBytes: gzip.length,
  decodedBinaryBytes: binary.length, allSelectedAccessorAndTextureBytesExact: true, nativeDecompressionStreamExact: true,
  rejectedMeshoptDifferingIndices: differingIndices, rejectedMeshoptDifferingTriangles: differingTriangles,
  completeFirstViewQualified: false, browserAcceptance: false }));
