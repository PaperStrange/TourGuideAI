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
const sceneSignature = document => {
  const sceneRoot = document.getRoot(), meshes = sceneRoot.listMeshes(), materials = sceneRoot.listMaterials(), nodes = sceneRoot.listNodes();
  const textureInfo = material => material.getBaseColorTextureInfo();
  return {
    meshes: meshes.map(mesh => ({ weights: mesh.getWeights(), primitives: mesh.listPrimitives().map(primitive => ({
      mode: primitive.getMode(), semantics: primitive.listSemantics().sort(), material: materials.indexOf(primitive.getMaterial()),
      targets: primitive.listTargets().length, indices: primitive.getIndices().getName(),
      attributes: primitive.listSemantics().map(semantic => [semantic, primitive.getAttribute(semantic).getName()]).sort(),
    })) })),
    materials: materials.map(material => ({ doubleSided: material.getDoubleSided(), alphaMode: material.getAlphaMode(),
      alphaCutoff: material.getAlphaCutoff(), baseColor: material.getBaseColorFactor(), metallic: material.getMetallicFactor(),
      roughness: material.getRoughnessFactor(), emissive: material.getEmissiveFactor(), unlit: Boolean(material.getExtension('KHR_materials_unlit')),
      texCoord: textureInfo(material).getTexCoord(), minFilter: textureInfo(material).getMinFilter(), magFilter: textureInfo(material).getMagFilter(),
      wrapS: textureInfo(material).getWrapS(), wrapT: textureInfo(material).getWrapT() })),
    nodes: nodes.map(node => ({ matrix: node.getMatrix(), mesh: meshes.indexOf(node.getMesh()), children: node.listChildren().map(child => nodes.indexOf(child)) })),
    scenes: sceneRoot.listScenes().map(scene => scene.listChildren().map(node => nodes.indexOf(node))),
    defaultScene: sceneRoot.listScenes().indexOf(sceneRoot.getDefaultScene()),
    cameras: sceneRoot.listCameras().length, skins: sceneRoot.listSkins().length, animations: sceneRoot.listAnimations().length,
  };
};
const gzip = readFileSync(resolve(evidence, 'selected/surface.glb.gz'));
const binary = gunzipSync(gzip);
const streamed = new Uint8Array(await new Response(new Blob([gzip]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
assert.deepEqual(streamed, new Uint8Array(binary));
const report = read(resolve(evidence, 'gzip-result.json'));
assert.equal(sha(binary), report.originalBinary.sha256); assert.equal(binary.length, report.originalBinary.bytes);
assert.deepEqual(arrays(await io.readBinary(binary)), arrays(source));
const candidate = (await io.readBinary(binary)).getRoot();
assert.deepEqual(sceneSignature(await io.readBinary(binary)), sceneSignature(source));
assert.equal(candidate.listTextures().length, 1); assert.equal(sourceRoot.listTextures().length, 1);
assert.deepEqual(new Uint8Array(candidate.listTextures()[0].getImage()), new Uint8Array(sourceRoot.listTextures()[0].getImage()));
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
for (const item of arrays(failed).filter(item => item.name !== 'triangleAccessor')) assert.deepEqual(item, arrays(source).find(before => before.name === item.name));
const sequence = await io.read(resolve(evidence, 'sequence/surface.gltf'));
assert.deepEqual(arrays(sequence), arrays(source));
assert.deepEqual(sceneSignature(sequence), sceneSignature(source));
const sequenceReport = read(resolve(evidence, 'sequence/result.json'));
const sequencePacked = readFileSync(resolve(evidence, 'sequence/geometry.meshopt.bin.gz'));
assert.equal(sha(sequencePacked), sequenceReport.gzipGeometry.sha256);
assert.deepEqual(gunzipSync(sequencePacked), readFileSync(resolve(evidence, 'sequence/geometry.meshopt.bin')));
assert.equal(sha(sequence.getRoot().listTextures()[0].getImage()), sha(sourceRoot.listTextures()[0].getImage()));
assert.equal(sequence.getRoot().listMeshes()[0].listPrimitives()[0].getMode(), 4);
const separate = await io.read(resolve(evidence, 'sequence-separate/surface.gltf'));
assert.deepEqual(arrays(separate), arrays(source));
assert.deepEqual(sceneSignature(separate), sceneSignature(source));
assert.equal(sha(separate.getRoot().listTextures()[0].getImage()), sha(sourceRoot.listTextures()[0].getImage()));
const separateReport = read(resolve(evidence, 'sequence-separate/result.json'));
assert.deepEqual(gunzipSync(readFileSync(resolve(evidence, 'sequence-separate/geometry.meshopt.bin.gz'))),
  readFileSync(resolve(evidence, 'sequence-separate/geometry.meshopt.bin')));
console.log(JSON.stringify({ files: manifest.files.length, dependencies: manifest.dependencies.length, selectedGzipBytes: gzip.length,
  decodedBinaryBytes: binary.length, allSelectedAccessorAndTextureBytesExact: true, nativeDecompressionStreamExact: true,
  rejectedMeshoptDifferingIndices: differingIndices, rejectedMeshoptDifferingTriangles: differingTriangles,
  exactSequenceBodiesWithGzipGeometry: sequenceReport.totalBodiesWithGzipGeometry,
  exactSeparateBodiesWithGzipGeometry: separateReport.totalBodiesWithGzipGeometry,
  completeFirstViewQualified: false, browserAcceptance: false }));
