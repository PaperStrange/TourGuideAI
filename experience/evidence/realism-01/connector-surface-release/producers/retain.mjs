import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { dirname, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const evidence = resolve(root, 'experience/evidence/realism-01/connector-surface-release');
const directory = dirname(fileURLToPath(import.meta.url));
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const walk = path => readdirSync(path).flatMap(name => { const item = resolve(path, name); return statSync(item).isDirectory() ? walk(item) : [item]; }).sort();
const record = path => { const bytes = readFileSync(path); return { bytes: bytes.length, sha256: sha(bytes) }; };
const copy = (source, target) => { mkdirSync(dirname(target), { recursive: true }); copyFileSync(source, target); };
if (process.argv[2] === 'retain') {
  const packageDirectory = resolve(process.argv[3]);
  assert(packageDirectory.startsWith(resolve(root, 'artifacts/realism-01/surface-release') + sep));
  const manifest = JSON.parse(readFileSync(resolve(packageDirectory, 'package-manifest.json')));
  for (const item of manifest.files) {
    const source = resolve(packageDirectory, item.path); assert(source.startsWith(packageDirectory + sep));
    assert.deepEqual(record(source), { bytes: item.bytes, sha256: item.sha256 });
    copy(source, resolve(evidence, 'package', item.path));
  }
  copy(resolve(packageDirectory, 'package-manifest.json'), resolve(evidence, 'package/package-manifest.json'));
  for (const source of walk(directory)) {
    const name = relative(directory, source);
    copy(source, resolve(evidence, 'producers', name.endsWith('.md') ? name + '.txt' : name));
  }
  for (const receipt of process.argv.slice(4)) {
    const source = resolve(receipt);
    assert(source.startsWith(resolve(root, 'artifacts/realism-01/surface-release') + sep));
    copy(source, resolve(evidence, 'receipts', relative(resolve(root, 'artifacts/realism-01/surface-release'), source)));
  }
  const metadata = { source: 'Versioned Kyoto captured-surface release; original and derivative artifacts bound in package manifest',
    date: new Date().toISOString(), rights: 'Irvin Chen / Panoramax Taiwan CC BY-SA 4.0; Three.js MIT; repository-authored release evidence',
    location: 'Kyoto, Shijo–Karasuma, west of approved route start',
    method: 'Exact package, producer and actual publication receipt retention',
    limitations: 'Bounded surface study; physical GPU/device latency, human realism and full route remain separate.' };
  const files = walk(evidence).filter(path => !['manifest.json', 'README.md'].includes(relative(evidence, path))).map(path => ({
    path: relative(evidence, path), ...record(path), ...metadata,
  }));
  writeFileSync(resolve(evidence, 'manifest.json'), JSON.stringify({ id: 'realism-01-surface-release', ...metadata, files }, null, 2) + '\n');
}
assert(['retain', 'verify'].includes(process.argv[2]));
const manifest = JSON.parse(readFileSync(resolve(evidence, 'manifest.json')));
for (const item of manifest.files) assert.deepEqual(record(resolve(evidence, item.path)), { bytes: item.bytes, sha256: item.sha256 }, item.path);
const pack = JSON.parse(readFileSync(resolve(evidence, 'package/package-manifest.json')));
for (const item of pack.files) assert.deepEqual(record(resolve(evidence, 'package', item.path)), { bytes: item.bytes, sha256: item.sha256 }, item.path);
for (const item of [pack.producer, ...pack.producers, ...pack.sourceBindings]) assert.equal(record(resolve(root, item.path)).sha256, item.sha256, item.path);
console.log(JSON.stringify({ files: manifest.files.length, packageFiles: pack.files.length + 1, releaseVersion: pack.releaseVersion }));
