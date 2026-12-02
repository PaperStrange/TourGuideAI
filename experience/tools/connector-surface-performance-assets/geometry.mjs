import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import fs from 'node:fs/promises';
import path from 'node:path';
import { createRequire } from 'node:module';

const [action, dependencies, source, atlas, destination] = process.argv.slice(2);
assert(['run', 'verify', 'verify-selected'].includes(action), 'Use run|verify|verify-selected DEPS SOURCE_GLTF WEBP OUTPUT');
assert(destination);
const require = createRequire(path.resolve(dependencies, 'package.json'));
const { NodeIO } = require('@gltf-transform/core');
const { KHRMaterialsUnlit, EXTTextureWebP } = require('@gltf-transform/extensions');
const io = new NodeIO().registerExtensions([KHRMaterialsUnlit, EXTTextureWebP]);
const digest = (bytes) => createHash('sha256').update(bytes).digest('hex');
const fileRecord = async (file) => {
  const bytes = await fs.readFile(file);
  return { bytes: bytes.length, sha256: digest(bytes) };
};
const accessor = (item) => {
  const array = item.getArray();
  assert(array);
  return {
    name: item.getName(), type: item.getType(), count: item.getCount(),
    componentType: item.getComponentType(), normalized: item.getNormalized(),
    bytes: array.byteLength,
    sha256: digest(new Uint8Array(array.buffer, array.byteOffset, array.byteLength)),
  };
};

function structure(document) {
  const root = document.getRoot();
  const meshes = root.listMeshes();
  const materials = root.listMaterials();
  const nodes = root.listNodes();
  const textures = root.listTextures();
  assert.equal(textures.length, 1);
  assert.equal(root.listCameras().length, 0);
  assert.equal(root.listAnimations().length, 0);
  assert.equal(root.listSkins().length, 0);
  return {
    accessors: root.listAccessors().map(accessor).sort((a, b) => a.name.localeCompare(b.name)),
    meshes: meshes.map((mesh) => ({
      name: mesh.getName(), weights: mesh.getWeights(),
      primitives: mesh.listPrimitives().map((primitive) => ({
        mode: primitive.getMode(), indices: accessor(primitive.getIndices()),
        attributes: Object.fromEntries(primitive.listSemantics().sort().map((semantic) => [semantic, accessor(primitive.getAttribute(semantic))])),
        material: materials.indexOf(primitive.getMaterial()),
        morphTargets: primitive.listTargets().length,
      })),
    })),
    materials: materials.map((material) => {
      const info = material.getBaseColorTextureInfo();
      return {
        name: material.getName(), doubleSided: material.getDoubleSided(),
        alphaMode: material.getAlphaMode(), alphaCutoff: material.getAlphaCutoff(),
        baseColorFactor: material.getBaseColorFactor(), metallicFactor: material.getMetallicFactor(),
        roughnessFactor: material.getRoughnessFactor(), emissiveFactor: material.getEmissiveFactor(),
        unlit: Boolean(material.getExtension('KHR_materials_unlit')),
        textureIndex: textures.indexOf(material.getBaseColorTexture()),
        textureInfo: {
          texCoord: info.getTexCoord(), minFilter: info.getMinFilter(), magFilter: info.getMagFilter(),
          wrapS: info.getWrapS(), wrapT: info.getWrapT(),
        },
      };
    }),
    nodes: nodes.map((node) => ({
      name: node.getName(), translation: node.getTranslation(), rotation: node.getRotation(),
      scale: node.getScale(), matrix: node.getMatrix(), weights: node.getWeights(),
      mesh: meshes.indexOf(node.getMesh()), children: node.listChildren().map((child) => nodes.indexOf(child)),
    })),
    scenes: root.listScenes().map((scene) => ({ name: scene.getName(), children: scene.listChildren().map((child) => nodes.indexOf(child)) })),
    defaultScene: root.listScenes().indexOf(root.getDefaultScene()),
    cameras: 0, animations: 0, skins: 0,
    textureDimensions: textures.map((texture) => texture.getSize()),
  };
}

const sourceDocument = await io.read(source);
const expected = structure(sourceDocument);
assert.equal(expected.meshes.length, 1);
assert.equal(expected.meshes[0].primitives.length, 1);
assert.equal(expected.meshes[0].primitives[0].indices.count, 200265);
const sourceTexture = sourceDocument.getRoot().listTextures()[0];
const sourceImageHash = digest(sourceTexture.getImage());
const sourceBodyBytes = (await fs.stat(source)).size + sourceTexture.getImage().length;

if (action === 'run') {
  await fs.mkdir(destination, { recursive: false });
  const variants = [];
  for (const kind of ['external-png', 'external-webp', 'binary-webp']) {
    const target = path.join(destination, kind);
    await fs.mkdir(target);
    const document = await io.read(source);
    document.getRoot().listBuffers()[0].setURI('geometry.bin');
    const texture = document.getRoot().listTextures()[0];
    if (kind.endsWith('webp')) {
      document.createExtension(EXTTextureWebP).setRequired(true);
      texture.setImage(await fs.readFile(atlas)).setMimeType('image/webp').setURI('atlas-lossless.webp');
    } else {
      texture.setURI('atlas-original.png');
    }
    assert.deepEqual(structure(document), expected);
    const filename = kind === 'binary-webp' ? 'surface.glb' : 'surface.gltf';
    const start = performance.now();
    await io.write(path.join(target, filename), document);
    const milliseconds = performance.now() - start;
    const decoded = await io.read(path.join(target, filename));
    assert.deepEqual(structure(decoded), expected);
    assert.equal(digest(decoded.getRoot().listTextures()[0].getImage()), kind.endsWith('webp') ? digest(await fs.readFile(atlas)) : sourceImageHash);
    const files = [];
    for (const name of (await fs.readdir(target)).sort()) files.push({ path: name, ...await fileRecord(path.join(target, name)) });
    const bytes = files.reduce((sum, file) => sum + file.bytes, 0);
    variants.push({
      name: kind, entry: `${kind}/${filename}`, files, bodyBytes: bytes,
      bytesSavedAgainstSource: sourceBodyBytes - bytes, encodingMilliseconds: milliseconds,
      allAccessorBytesAndSceneSemanticsExact: true,
      imagePayloadSha256: digest(decoded.getRoot().listTextures()[0].getImage()),
      extensionsUsed: decoded.getRoot().listExtensionsUsed().map((extension) => extension.extensionName),
      extensionsRequired: decoded.getRoot().listExtensionsRequired().map((extension) => extension.extensionName),
    });
  }
  const report = {
    schemaVersion: 1, generatedAt: new Date().toISOString(),
    method: 'glTF Transform NodeIO reserialization only; no mesh transforms, quantization, decimation or vertex reorder',
    source: { path: source, ...await fileRecord(source), imageSha256: sourceImageHash, bodyBytes: sourceBodyBytes },
    webp: { path: atlas, ...await fileRecord(atlas) },
    toolchain: { node: process.version, gltfTransformCore: '4.5.1', gltfTransformExtensions: '4.5.1' },
    sourceStructure: expected, variants,
    rights: 'Source photographs and surface: Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0; glTF Transform: MIT',
    location: 'Kyoto; native arbitrary-scale four-panorama surface west of route edge 1',
    limitations: [
      'Asset body bytes exclude navigation, application modules, request overhead and incomplete/cancelled transfers.',
      'Decoded texture dimensions and graphics allocation remain unchanged by packaging.',
      'NodeIO semantic round-trip is not an independent browser rendering or physical-device acceptance test.',
      'WebP variant requires EXT_texture_webp and browser WebP support; no PNG fallback included.',
    ],
  };
  await fs.writeFile(path.join(destination, 'geometry-result.json'), `${JSON.stringify(report, null, 2)}\n`);
  console.log(JSON.stringify({ sourceBodyBytes, variants: variants.map(({ name, bodyBytes, bytesSavedAgainstSource }) => ({ name, bodyBytes, bytesSavedAgainstSource })) }, null, 2));
} else {
  const report = JSON.parse(await fs.readFile(path.join(destination, 'geometry-result.json'), 'utf8'));
  assert.deepEqual(report.sourceStructure, expected);
  assert.equal(report.source.bodyBytes, sourceBodyBytes);
  assert.deepEqual(await fileRecord(source), { bytes: report.source.bytes, sha256: report.source.sha256 });
  assert.deepEqual(await fileRecord(atlas), { bytes: report.webp.bytes, sha256: report.webp.sha256 });
  const variants = action === 'verify-selected' ? report.variants.filter((variant) => variant.name === 'external-webp') : report.variants;
  assert(variants.length > 0);
  for (const variant of variants) {
    const folder = path.join(destination, variant.name);
    assert.deepEqual((await fs.readdir(folder)).sort(), variant.files.map((file) => file.path));
    for (const file of variant.files) assert.deepEqual(await fileRecord(path.join(folder, file.path)), { bytes: file.bytes, sha256: file.sha256 });
    assert.equal(variant.bodyBytes, variant.files.reduce((sum, file) => sum + file.bytes, 0));
    assert.equal(variant.bytesSavedAgainstSource, sourceBodyBytes - variant.bodyBytes);
    assert.equal(variant.allAccessorBytesAndSceneSemanticsExact, true);
    const decoded = await io.read(path.join(destination, variant.entry));
    assert.deepEqual(structure(decoded), expected);
    assert.equal(digest(decoded.getRoot().listTextures()[0].getImage()), variant.imagePayloadSha256);
    assert.equal(variant.imagePayloadSha256, variant.name.endsWith('webp') ? report.webp.sha256 : sourceImageHash);
    assert.deepEqual(decoded.getRoot().listExtensionsUsed().map((extension) => extension.extensionName), variant.extensionsUsed);
    assert.deepEqual(decoded.getRoot().listExtensionsRequired().map((extension) => extension.extensionName), variant.extensionsRequired);
  }
  console.log(JSON.stringify({ verifiedVariants: variants.length, allAccessorBytesAndSceneSemanticsExact: true, omittedVariantOutputs: report.variants.length - variants.length }));
}
