import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const baseline = resolve(root, 'experience/evidence/realism-01/connector-surface-review/package');
const workspace = resolve(root, 'artifacts/realism-01/surface-performance');
const assets = resolve(process.argv[2]);
const output = resolve(process.argv[3]);
assert(output.startsWith(workspace + sep) && !existsSync(output), 'Use a fresh ignored trial directory');
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const sourceManifestBytes = readFileSync(resolve(baseline, 'package-manifest.json'));
assert.equal(sha(sourceManifestBytes), '5625b6dd2289308c7629d74c3c10d05fea8c0f1e1a275f3126725af52b5f2c8e');
const sourceManifest = JSON.parse(sourceManifestBytes);
const files = new Map();
const put = (path, bytes, source) => {
  const target = resolve(output, path);
  assert(target.startsWith(output + sep));
  mkdirSync(dirname(target), { recursive: true });
  writeFileSync(target, bytes);
  files.set(path, { path, bytes: bytes.length, sha256: sha(bytes), source });
};
for (const record of sourceManifest.files) {
  const source = resolve(baseline, record.path);
  assert(source.startsWith(baseline + sep));
  const bytes = readFileSync(source);
  assert.equal(bytes.length, record.bytes); assert.equal(sha(bytes), record.sha256);
  put(record.path, bytes, relative(root, source));
}
// 仅生成隔离实验的数据入口，原始运行时代码和已发布文件保持原样。
const prefix = 'surface/model-performance-20261202/';
for (const name of ['surface.gltf', 'geometry.bin', 'atlas-lossless.webp']) {
  const source = resolve(assets, name);
  put(prefix + name, readFileSync(source), relative(root, source));
}
const data = JSON.parse(readFileSync(resolve(baseline, 'surface-data.json')));
const originalModelBytes = data.model.bytes;
data.model.gltf = prefix + 'surface.gltf';
data.model.textures = [prefix + 'atlas-lossless.webp'];
data.model.bytes = [...files.values()].filter(file => file.path.startsWith(prefix)).reduce((sum, file) => sum + file.bytes, 0);
const measurement = data.measurements.find(item => item.label.en === '3D geometry + texture download');
assert(measurement);
measurement.value = `${(data.model.bytes / 1048576).toFixed(2)} MiB`;
put('surface-data.json', Buffer.from(JSON.stringify(data, null, 2) + '\n'), relative(root, fileURLToPath(import.meta.url)));
const manifest = {
  schemaVersion: 1, id: sourceManifest.id, createdAt: new Date().toISOString(),
  baselineManifestSha256: sha(sourceManifestBytes),
  producer: { path: relative(root, fileURLToPath(import.meta.url)), sha256: sha(readFileSync(fileURLToPath(import.meta.url))) },
  scope: 'Isolated lossless transport trial; not a publication package or a route release',
  originalModelBytes, modelBytes: data.model.bytes,
  publicationEligible: false,
  limitations: ['Only generated surface-data.json changes among existing content files. Public history/URL migration is not prepared by this trial tool.',
    'Asset payload is not complete first-view transfer. Texture allocation, physical fluency and route acceptance remain separate.'],
  files: [...files.values()].sort((a, b) => a.path.localeCompare(b.path, 'en')),
};
writeFileSync(resolve(output, 'package-manifest.json'), JSON.stringify(manifest, null, 2) + '\n');
console.log(JSON.stringify({ output: relative(root, output), files: files.size, originalModelBytes, modelBytes: data.model.bytes,
  manifestSha256: sha(readFileSync(resolve(output, 'package-manifest.json'))), publicationEligible: false }));
