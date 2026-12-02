import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const packageDirectory = resolve(process.argv[2]), revision = process.argv[3], output = resolve(process.argv[4]);
const retained = 'experience/evidence/realism-01/connector-surface-release/package/';
assert.match(revision || '', /^[a-f0-9]{40}$/);
assert(output.startsWith(resolve(root, 'artifacts/realism-01/surface-release') + sep));
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const committed = path => execFileSync('git', ['show', `${revision}:${path}`], { cwd: root, maxBuffer: 64 * 1024 * 1024 });
const manifestBytes = readFileSync(resolve(packageDirectory, 'package-manifest.json'));
const manifest = JSON.parse(manifestBytes);
assert.equal(manifest.releaseVersion, '20261202');
const verified = [];
for (const file of [...manifest.files, { path: 'package-manifest.json', bytes: manifestBytes.length, sha256: sha(manifestBytes) }]) {
  const bytes = committed(retained + file.path);
  assert.equal(bytes.length, file.bytes, file.path); assert.equal(sha(bytes), file.sha256, file.path);
  assert.equal(sha(readFileSync(resolve(packageDirectory, file.path))), file.sha256, file.path);
  verified.push(file.path);
}
for (const source of [manifest.producer, ...manifest.producers, ...manifest.sourceBindings]) {
  assert.equal(sha(committed(source.path)), source.sha256, source.path);
}
const report = { recordedAt: new Date().toISOString(), sourceCommit: revision, files: verified,
  packageManifestSha256: sha(manifestBytes), producer: manifest.producer, sources: [...manifest.producers, ...manifest.sourceBindings],
  verifier: { path: relative(root, fileURLToPath(import.meta.url)), sha256: sha(readFileSync(fileURLToPath(import.meta.url))) },
  method: 'Exact git blobs for the retained tested package, producers, runtime helper, dependency lock and native source evidence',
  limitations: 'Source/package identity only; browser, HTTPS and human acceptance require separate evidence.' };
mkdirSync(dirname(output), { recursive: true }); writeFileSync(output, JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ sourceCommit: revision, files: verified.length, packageManifestSha256: report.packageManifestSha256 }));
