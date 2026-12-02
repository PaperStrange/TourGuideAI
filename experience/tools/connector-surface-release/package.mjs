import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { dirname, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { build } from 'vite';

const directory = dirname(fileURLToPath(import.meta.url));
const root = resolve(directory, '../../..');
const output = resolve(process.argv[2]);
const implementationBase = process.argv[3];
assert(output.startsWith(resolve(root, 'artifacts/realism-01/surface-release') + sep) && !existsSync(output));
assert.match(implementationBase || '', /^[a-f0-9]{40}$/);
const baseline = resolve(root, 'experience/evidence/realism-01/connector-surface-review/package');
const assets = resolve(root, 'experience/evidence/realism-01/connector-surface-performance-assets/external-webp');
const gzip = resolve(root, 'experience/evidence/realism-01/connector-surface-transport/selected/surface.glb.gz');
const transport = JSON.parse(readFileSync(resolve(root, 'experience/evidence/realism-01/connector-surface-transport/gzip-result.json')));
const atlas = JSON.parse(readFileSync(resolve(root, 'experience/evidence/realism-01/connector-surface-performance-assets/atlas-result.json')));
const prefix = 'release-20261202/';
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const sourceManifestBytes = readFileSync(resolve(baseline, 'package-manifest.json'));
assert.equal(sha(sourceManifestBytes), '5625b6dd2289308c7629d74c3c10d05fea8c0f1e1a275f3126725af52b5f2c8e');
const original = JSON.parse(sourceManifestBytes), files = new Map();
const put = (path, bytes, source) => {
  const target = resolve(output, path); assert(target.startsWith(output + sep));
  mkdirSync(dirname(target), { recursive: true }); writeFileSync(target, bytes);
  files.set(path, { path, bytes: bytes.length, sha256: sha(bytes), source });
};
const copy = (path, source) => put(path, readFileSync(source), relative(root, source));
for (const record of original.files) {
  const source = resolve(baseline, record.path), bytes = readFileSync(source);
  assert.equal(bytes.length, record.bytes); assert.equal(sha(bytes), record.sha256);
  if (record.path !== 'index.html') copy(record.path, source);
}
const historyArchive = { indexPath: 'index-20261125.html', manifestPath: 'history/package-20261125.json' };
copy(historyArchive.indexPath, resolve(baseline, 'index.html'));
copy(historyArchive.manifestPath, resolve(baseline, 'package-manifest.json'));
copy('index.html', resolve(directory, 'index.html'));
copy(prefix + 'surface-style.css', resolve(directory, 'surface-style.css'));
const buildDirectory = resolve(output, prefix);
await build({ configFile: false, root: directory, logLevel: 'warn', build: {
  target: 'es2022', outDir: buildDirectory, emptyOutDir: false, minify: true, sourcemap: true,
  lib: { entry: resolve(directory, 'surface-app.js'), formats: ['es'], fileName: () => 'surface-app.js' },
  rollupOptions: { output: { codeSplitting: false } },
} });
for (const name of readdirSync(buildDirectory)) {
  if (files.has(prefix + name) || !statSync(resolve(buildDirectory, name)).isFile()) continue;
  const bytes = readFileSync(resolve(buildDirectory, name));
  files.set(prefix + name, { path: prefix + name, bytes: bytes.length, sha256: sha(bytes),
    source: 'Vite 8.3.2 build of pinned Three.js 0.186.1 and release source' });
}
for (const name of ['surface.gltf', 'geometry.bin', 'atlas-lossless.webp']) copy(prefix + 'model/external/' + name, resolve(assets, name));
copy(prefix + 'model/surface.glb.gz', gzip);
const data = JSON.parse(readFileSync(resolve(baseline, 'surface-data.json')));
const projections = {};
for (const view of data.views) { projections[view.id] = view.projectionReferences; delete view.projectionReferences; }
data.projectionReferencePath = prefix + 'source-projections.json';
data.model.gltf = prefix + 'model/surface.glb.gz'; data.model.compression = 'gzip';
data.model.fallbackGltf = prefix + 'model/external/surface.gltf';
data.model.textures = [prefix + 'model/external/atlas-lossless.webp'];
data.model.bytes = files.get(data.model.gltf).bytes;
data.model.transferDescription = 'Native gzip compressed lossless GLB; uncompressed external glTF fallback for browsers without DecompressionStream';
assert(atlas.source.decoded.opaque && atlas.source.decoded.width === 4096 && atlas.source.decoded.height === 4096);
data.model.opaqueCertificate = { containerSha256: transport.originalBinary.sha256,
  encodedImageSha256: transport.sourceFingerprint.textures[0].sha256,
  decodedRGBASha256: atlas.source.decoded.rgbaSha256, width: 4096, height: 4096, opaque: true };
data.measurements.find(item => item.label.en === '3D geometry + texture download').value = `${(data.model.bytes / 1048576).toFixed(2)} MiB`;
data.measurements.find(item => item.label.en === 'Atlas with mipmaps; buffers additional').value = '64.00 MiB';
put(prefix + 'source-projections.json', Buffer.from(JSON.stringify(projections) + '\n'), 'Original complete source-camera projection references, requested only for diagnostic evaluation');
put(prefix + 'surface-data.json', Buffer.from(JSON.stringify(data) + '\n'), relative(root, fileURLToPath(import.meta.url)));
const manifest = { schemaVersion: 1, id: original.id, createdAt: new Date().toISOString(), implementationBase,
  releaseVersion: '20261202', dataPath: prefix + 'surface-data.json', runtimePath: prefix + 'surface-app.js', historyArchive,
  baselineManifestSha256: sha(sourceManifestBytes),
  producer: { path: relative(root, fileURLToPath(import.meta.url)), sha256: sha(readFileSync(fileURLToPath(import.meta.url))) },
  producers: ['surface-app.js', 'surface-style.css', 'index.html'].map(name => ({ path: relative(root, resolve(directory, name)), sha256: sha(readFileSync(resolve(directory, name))) })),
  sourceBindings: ['experience/tools/connector-surface-residency/external-srgb.mjs', 'experience/package-lock.json',
    'experience/evidence/realism-01/connector-surface-performance-assets/manifest.json',
    'experience/evidence/realism-01/connector-surface-transport/manifest.json',
    'experience/evidence/realism-01/connector-surface-residency/manifest.json'].map(path => ({ path, sha256: sha(readFileSync(resolve(root, path))) })),
  scope: 'Recoverable, lossless captured-surface research viewer; full route and human/device acceptance remain open',
  files: [...files.values()].sort((a, b) => a.path.localeCompare(b.path, 'en')) };
writeFileSync(resolve(output, 'package-manifest.json'), JSON.stringify(manifest, null, 2) + '\n');
console.log(JSON.stringify({ output: relative(root, output), files: files.size, runtimeBytes: files.get(manifest.runtimePath).bytes,
  dataBytes: files.get(manifest.dataPath).bytes, modelBytes: data.model.bytes,
  manifestSha256: sha(readFileSync(resolve(output, 'package-manifest.json'))) }));
