import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { gzipSync, gunzipSync } from 'node:zlib';

const [dependenciesArgument, inputArgument, outputArgument] = process.argv.slice(2);
assert(dependenciesArgument && inputArgument && outputArgument);
const dependencies = resolve(dependenciesArgument), input = resolve(inputArgument), output = resolve(outputArgument);
assert(!existsSync(output), 'Use a new retained attempt');
mkdirSync(output, { recursive: true });
const require = createRequire(resolve(dependencies, 'package.json'));
const { NodeIO } = require('@gltf-transform/core');
const { KHRMaterialsUnlit, EXTTextureWebP } = require('@gltf-transform/extensions');
const io = new NodeIO().registerExtensions([KHRMaterialsUnlit, EXTTextureWebP]);
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const record = bytes => ({ bytes: bytes.length, sha256: sha(bytes) });
const fingerprint = document => ({
  accessors: document.getRoot().listAccessors().map(accessor => {
    const array = accessor.getArray();
    return { name: accessor.getName(), type: accessor.getType(), componentType: accessor.getComponentType(), count: accessor.getCount(),
      normalized: accessor.getNormalized(), bytes: array.byteLength, sha256: sha(new Uint8Array(array.buffer, array.byteOffset, array.byteLength)) };
  }),
  textures: document.getRoot().listTextures().map(texture => ({ size: texture.getSize(), mimeType: texture.getMimeType(), ...record(texture.getImage()) })),
  nodes: document.getRoot().listNodes().map(node => ({ name: node.getName(), matrix: node.getMatrix() })),
  materials: document.getRoot().listMaterials().map(material => ({ name: material.getName(), doubleSided: material.getDoubleSided(),
    alphaMode: material.getAlphaMode(), alphaCutoff: material.getAlphaCutoff(), baseColorFactor: material.getBaseColorFactor(),
    unlit: Boolean(material.getExtension('KHR_materials_unlit')),
    sampler: { texCoord: material.getBaseColorTextureInfo().getTexCoord(), minFilter: material.getBaseColorTextureInfo().getMinFilter(),
      magFilter: material.getBaseColorTextureInfo().getMagFilter(), wrapS: material.getBaseColorTextureInfo().getWrapS(), wrapT: material.getBaseColorTextureInfo().getWrapT() } })),
});
const source = await io.read(input);
const expected = fingerprint(source);
const binary = await io.writeBinary(source);
assert.deepEqual(fingerprint(await io.readBinary(binary)), expected);
writeFileSync(resolve(output, 'surface.glb'), binary);
const variants = [];
for (const level of [6, 9]) {
  const compressed = gzipSync(binary, { level });
  const decoded = gunzipSync(compressed);
  assert.deepEqual(decoded, Buffer.from(binary));
  assert.deepEqual(fingerprint(await io.readBinary(decoded)), expected);
  const name = `surface-level-${level}.glb.gz`;
  writeFileSync(resolve(output, name), compressed);
  variants.push({ path: name, level, ...record(compressed), allDecodedBytesExact: true, allParsedAccessorsTextureAndMaterialExact: true });
}
const report = { schemaVersion: 1, recordedAt: new Date().toISOString(),
  input: { path: inputArgument, ...record(readFileSync(input)) },
  method: 'glTF Transform NodeIO binary serialization, then Node native deterministic gzip; no numeric or texture transform',
  rights: 'Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0; glTF Transform MIT; Node zlib',
  location: 'Kyoto four-panorama relative surface west of route start',
  toolchain: { node: process.version, gltfTransformCore: '4.5.1', gltfTransformExtensions: '4.5.1', zlib: process.versions.zlib },
  originalBinary: record(binary), sourceFingerprint: expected, variants,
  limitations: ['Asset bytes only; full navigation and browser execution must be measured independently.',
    'Gzip delivery on static Pages requires explicit browser decompression, not assumed Content-Encoding.',
    'Full-resolution texture storage and geometry allocations are unchanged.'],
};
writeFileSync(resolve(output, 'result.json'), JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ originalBinary: record(binary), variants }));
