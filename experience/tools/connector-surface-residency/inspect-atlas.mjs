import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const [dependencies, target] = process.argv.slice(2);
const output = resolve(target);
assert(output.startsWith(resolve(root, 'artifacts/realism-01/surface-release/memory') + sep) && !existsSync(output));
mkdirSync(output, { recursive: true });
const require = createRequire(resolve(dependencies, 'package.json'));
const { NodeIO } = require('@gltf-transform/core');
const { KHRMaterialsUnlit } = require('@gltf-transform/extensions');
const io = new NodeIO().registerExtensions([KHRMaterialsUnlit]);
const source = resolve(root, 'experience/evidence/realism-01/connector-surface-review/package/surface/model/scene_textured.gltf');
const document = await io.read(source);
const primitive = document.getRoot().listMeshes()[0].listPrimitives()[0];
const uv = primitive.getAttribute('TEXCOORD_0').getArray();
const indices = primitive.getIndices().getArray();
assert.equal(indices.length, 200265);
const ranges = [[Infinity, -Infinity], [Infinity, -Infinity]];
for (let index = 0; index < uv.length; index++) {
  assert(Number.isFinite(uv[index]));
  ranges[index % 2][0] = Math.min(ranges[index % 2][0], uv[index]);
  ranges[index % 2][1] = Math.max(ranges[index % 2][1], uv[index]);
}
const tiles = new Set();
const grid = 8;
for (let index = 0; index < indices.length; index += 3) {
  const us = [uv[indices[index] * 2], uv[indices[index + 1] * 2], uv[indices[index + 2] * 2]];
  const vs = [uv[indices[index] * 2 + 1], uv[indices[index + 1] * 2 + 1], uv[indices[index + 2] * 2 + 1]];
  // 包围框保守覆盖所有三角形，结果不代表像素级占用率或可卸载区域。
  const minX = Math.max(0, Math.min(grid - 1, Math.floor(Math.min(...us) * grid)));
  const maxX = Math.max(0, Math.min(grid - 1, Math.floor(Math.max(...us) * grid)));
  const minY = Math.max(0, Math.min(grid - 1, Math.floor(Math.min(...vs) * grid)));
  const maxY = Math.max(0, Math.min(grid - 1, Math.floor(Math.max(...vs) * grid)));
  for (let y = minY; y <= maxY; y++) for (let x = minX; x <= maxX; x++) tiles.add(`${x},${y}`);
}
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const producer = readFileSync(fileURLToPath(import.meta.url));
writeFileSync(resolve(output, 'executed-driver.mjs'), producer);
const result = { recordedAt: new Date().toISOString(), source: { path: relative(root, source), sha256: sha(readFileSync(source)),
  rights: 'Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0', location: 'Kyoto Shijo–Karasuma captured surface west of route start',
  method: 'glTF Transform NodeIO reads native UV/index accessor arrays; whole-mesh UV extent and conservative triangle bounding-box tiles',
  producerSha256: sha(producer) }, vertices: uv.length / 2, triangles: indices.length / 3, uvRanges: ranges,
  grid, tileEdge: 4096 / grid, wholeMeshBoundingBoxTiles: [...tiles].sort(), coveredTiles: tiles.size, totalTiles: grid * grid,
  limitations: ['Conservative bounding-box coverage may include empty pixels; no tile is qualified for eviction from this result.',
    'Trilinear filtering/mip footprints cross base-level tile boundaries. Any residency implementation needs full mip/border fidelity and peak accounting.',
    'UV extents and tile counts do not establish camera visibility, image content, or physical GPU savings.'] };
writeFileSync(resolve(output, 'result.json'), JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify({ output: relative(root, output), uvRanges: ranges, conservativeCoveredTiles: tiles.size, totalTiles: grid * grid }));
