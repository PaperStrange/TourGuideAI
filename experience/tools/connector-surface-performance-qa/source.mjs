import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

const [dependencies, baselineArgument, candidateArgument, outputArgument] = process.argv.slice(2);
assert(dependencies && baselineArgument && candidateArgument && outputArgument);
const require = createRequire(resolve(dependencies, 'package.json'));
const { NodeIO } = require('@gltf-transform/core');
const { KHRMaterialsUnlit, EXTTextureWebP } = require('@gltf-transform/extensions');
const io = new NodeIO().registerExtensions([KHRMaterialsUnlit, EXTTextureWebP]);
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const baseline = await io.read(baselineArgument), candidate = await io.read(candidateArgument);
const left = baseline.getRoot(), right = candidate.getRoot();
const attributes = [], materials = [], nodes = [];
assert.equal(left.listMeshes().length, right.listMeshes().length);
const arraysEqual = (name, a, b) => {
  assert.equal(a.getType(), b.getType()); assert.equal(a.getComponentType(), b.getComponentType());
  assert.equal(a.getNormalized(), b.getNormalized()); assert.equal(a.getCount(), b.getCount());
  const aArray = a.getArray(), bArray = b.getArray();
  const aBytes = Buffer.from(aArray.buffer, aArray.byteOffset, aArray.byteLength), bBytes = Buffer.from(bArray.buffer, bArray.byteOffset, bArray.byteLength);
  assert(aBytes.equals(bBytes), name);
  attributes.push({ name, count: a.getCount(), type: a.getType(), componentType: a.getComponentType(), bytes: aBytes.length, sha256: sha(aBytes) });
};
for (const [meshIndex, mesh] of left.listMeshes().entries()) {
  const other = right.listMeshes()[meshIndex]; assert.equal(mesh.listPrimitives().length, other.listPrimitives().length);
  assert.deepEqual(mesh.getWeights(), other.getWeights());
  for (const [index, primitive] of mesh.listPrimitives().entries()) {
    const second = other.listPrimitives()[index]; assert.equal(primitive.getMode(), second.getMode());
    assert.deepEqual(primitive.listSemantics().sort(), second.listSemantics().sort());
    arraysEqual(`${meshIndex}/${index}/indices`, primitive.getIndices(), second.getIndices());
    for (const semantic of primitive.listSemantics()) arraysEqual(`${meshIndex}/${index}/${semantic}`, primitive.getAttribute(semantic), second.getAttribute(semantic));
  }
}
assert.equal(left.listMaterials().length, right.listMaterials().length);
for (const [index, material] of left.listMaterials().entries()) {
  const other = right.listMaterials()[index];
  const signature = item => ({ doubleSided: item.getDoubleSided(), alphaMode: item.getAlphaMode(), alphaCutoff: item.getAlphaCutoff(),
    baseColorFactor: item.getBaseColorFactor(), metallicFactor: item.getMetallicFactor(), roughnessFactor: item.getRoughnessFactor(),
    emissiveFactor: item.getEmissiveFactor(), unlit: Boolean(item.getExtension('KHR_materials_unlit')),
    texCoord: item.getBaseColorTextureInfo().getTexCoord(), minFilter: item.getBaseColorTextureInfo().getMinFilter(),
    magFilter: item.getBaseColorTextureInfo().getMagFilter(), wrapS: item.getBaseColorTextureInfo().getWrapS(), wrapT: item.getBaseColorTextureInfo().getWrapT() });
  assert.deepEqual(signature(material), signature(other)); materials.push(signature(material));
}
assert.equal(left.listNodes().length, right.listNodes().length);
for (const [index, node] of left.listNodes().entries()) {
  const other = right.listNodes()[index]; assert.deepEqual(node.getMatrix(), other.getMatrix());
  assert.deepEqual(node.listChildren().map(child => left.listNodes().indexOf(child)), other.listChildren().map(child => right.listNodes().indexOf(child)));
  assert.equal(left.listMeshes().indexOf(node.getMesh()), right.listMeshes().indexOf(other.getMesh()));
  nodes.push({ matrix: node.getMatrix(), mesh: left.listMeshes().indexOf(node.getMesh()) });
}
assert.equal(left.listScenes().length, right.listScenes().length);
assert.deepEqual(left.listScenes().map(scene => scene.listChildren().map(node => left.listNodes().indexOf(node))),
  right.listScenes().map(scene => scene.listChildren().map(node => right.listNodes().indexOf(node))));
assert.equal(left.listScenes().indexOf(left.getDefaultScene()), right.listScenes().indexOf(right.getDefaultScene()));
assert.equal(left.listAnimations().length, 0); assert.equal(right.listAnimations().length, 0);
assert.equal(left.listSkins().length, 0); assert.equal(right.listSkins().length, 0);
assert.equal(left.listCameras().length, 0); assert.equal(right.listCameras().length, 0);
const report = { schemaVersion: 1, date: new Date().toISOString(), method: 'Independent NodeIO decode and complete typed-array byte comparisons; scene topology/material sampling compared separately',
  source: { path: baselineArgument, sha256: sha(readFileSync(baselineArgument)) },
  candidate: { path: candidateArgument, sha256: sha(readFileSync(candidateArgument)) },
  toolchain: { core: '4.5.1', extensions: '4.5.1', node: process.version }, attributes, materials, nodes,
  geometryAndSamplingExact: true, triangles: attributes.find(item => item.name.endsWith('/indices')).count / 3,
  limitations: 'Image pixels are verified separately. Native model has arbitrary scale and incomplete surface coverage; equality does not qualify a walking route.' };
writeFileSync(outputArgument, JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ geometryAndSamplingExact: true, triangles: report.triangles, accessorBytes: attributes.reduce((sum, item) => sum + item.bytes, 0) }));
