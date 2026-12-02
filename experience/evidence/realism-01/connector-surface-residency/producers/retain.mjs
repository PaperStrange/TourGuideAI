import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { dirname, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const workspace = resolve(root, 'artifacts/realism-01/surface-release/memory');
const evidence = resolve(root, 'experience/evidence/realism-01/connector-surface-residency');
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const read = path => JSON.parse(readFileSync(path));
const identity = (path, base = root) => { const bytes = readFileSync(path); return { path: relative(base, path), bytes: bytes.length, sha256: sha(bytes) }; };
const write = (name, data) => { mkdirSync(dirname(resolve(evidence, name)), { recursive: true }); writeFileSync(resolve(evidence, name), JSON.stringify(data, null, 2) + '\n'); };
const copy = (source, name) => { mkdirSync(dirname(resolve(evidence, name)), { recursive: true }); copyFileSync(source, resolve(evidence, name)); };
const walk = path => readdirSync(path).flatMap(name => { const child = resolve(path, name); return statSync(child).isDirectory() ? walk(child) : [child]; }).sort();
function validate() {
  const format = read(resolve(evidence, 'format/result.json'));
  assert(format.completed && format.trials.length === 3);
  const rgb = format.trials.find(trial => trial.kind === 'SRGB8');
  assert.equal(rgb.storageError, 0); assert.equal(rgb.uploadError, 0); assert.equal(rgb.mipmapError, 1282); assert.equal(rgb.completeFramebuffer, false);
  for (const folder of ['full-mips', 'allocation']) {
    const report = read(resolve(evidence, folder, 'result.json'));
    const comparison = read(resolve(evidence, folder, 'pixel-comparison.json'));
    assert(report.completed && report.runs.length === 2);
    assert.equal(comparison.browserReportSha256, sha(readFileSync(resolve(evidence, folder, 'result.json'))));
    assert(comparison.exactAllViews && comparison.comparisons.length === 4);
    for (const run of report.runs) {
      assert(run.checks.length === 13 && run.checks.every(check => check.pass));
      for (const capture of run.captures) {
        const record = identity(resolve(evidence, folder, capture.path));
        assert.equal(record.sha256, capture.sha256); assert.equal(record.bytes, capture.bytes);
      }
    }
  }
  const report = read(resolve(evidence, 'full-mips/result.json'));
  const full = report.runs[1].states[0].review.residency[0];
  assert(full.verification.exact && full.verification.rows.length === 13);
  assert.equal(full.verification.rows.reduce((sum, row) => sum + row.comparedRGBBytes, 0), 67108863);
  assert(full.verification.rows.every(row => row.differentChannels === 0 && row.nonOpaque === 0));
  const measured = read(resolve(evidence, 'allocation/result.json')).runs[1].states[0];
  assert.equal(measured.ledger.logical.peakLogicalBytes, 89478552);
  assert.equal(measured.ledger.logical.total, 85592099);
  assert(measured.ledger.logical.peakLogicalBytes < 96 * 1048576);
  assert.equal(measured.review.residency[0].report.retainedRGBBytes, 16777215);
  const uv = read(resolve(evidence, 'uv/result.json'));
  assert.equal(uv.triangles, 66755); assert.equal(uv.coveredTiles, 16);
}

if (process.argv[2] === 'capture') {
  assert(!existsSync(resolve(evidence, 'manifest.json')));
  for (const [from, to] of [['format-01', 'format'], ['uv-01', 'uv'], ['compare-02', 'full-mips'], ['compare-03', 'allocation']]) {
    for (const path of walk(resolve(workspace, from))) copy(path, `${to}/${relative(resolve(workspace, from), path)}`);
  }
  copy(resolve(workspace, 'compare-01/result.json'), 'attempts/compare-01-result.json');
  copy(resolve(workspace, 'compare-01/executed-driver.mjs'), 'attempts/compare-01-driver.mjs');
  copy(resolve(workspace, 'compare-01.log'), 'attempts/compare-01.log');
  for (const [from, to] of [['native-rgb-01', 'full-mips'], ['native-rgb-02', 'allocation']]) {
    for (const name of ['surface-app.js', 'external-srgb.mjs']) copy(resolve(workspace, from, 'package', name), `${to}/candidate/${name}`);
  }
  write('attempts/index.json', { attempts: [
    { name: 'format-01', status: 'completed with rejected SRGB8 native-mipmap candidate', result: '../format/result.json' },
    { name: 'compare-01', status: 'setup failure', result: 'compare-01-result.json', details: 'The local server initially served .mjs as application/octet-stream. Browser rejected the module; no candidate rendering result. Correct MIME was applied for subsequent runs.' },
    { name: 'compare-02', status: 'completed', result: '../full-mips/result.json', details: 'All native mip pixels, four camera screenshots and native controls preserved.' },
    { name: 'compare-03', status: 'completed', result: '../allocation/result.json', details: 'Explicit GL storage accounting and reduced CPU retention; possible concurrent cloud work makes timing observations non-comparative.' }
  ] });
  const records = [
    ['webgl2.html', 'https://raw.githubusercontent.com/KhronosGroup/WebGL/main/specs/latest/2.0/index.html', 'Copyright 2015 Khronos Group; reference download retained only in ignored artifacts; redistribution rights not established here'],
    ['glGenerateMipmap.xhtml', 'https://raw.githubusercontent.com/KhronosGroup/OpenGL-Refpages/main/es3/html/glGenerateMipmap.xhtml', 'Copyright 2010–2015 Khronos Group; Open Publication License v1.0 notice in the reference page'],
    ['ExternalTexture.js', 'https://raw.githubusercontent.com/mrdoob/three.js/r186/src/textures/ExternalTexture.js', 'Three.js MIT; exact pinned implementation separately retained in original package']
  ];
  write('upstream/records.json', { date: '2026-12-02', purpose: 'Public API and format requirements read before implementation',
    references: records.map(([name, url, rights]) => ({ name, url, rights, ...identity(resolve(workspace, 'upstream', name)),
      method: 'Complete raw reference downloaded over HTTPS; complete relevant API sections inspected; raw downloads remain ignored.' })) });
  copy(resolve(root, 'experience/tools/connector-surface-residency/compare-pixels.py'), 'producers/compare-pixels.py');
  copy(resolve(root, 'experience/tools/connector-surface-residency/retain.mjs'), 'producers/retain.mjs');
  validate();
  const dependencies = [
    'experience/evidence/realism-01/connector-surface-review/package/package-manifest.json',
    'experience/evidence/realism-01/connector-surface-review/package/surface-data.json',
    'experience/evidence/realism-01/connector-surface-review/package/surface/model/scene_textured.gltf',
    'experience/evidence/realism-01/connector-surface-review/package/surface/model/scene_textured_0.png',
    'experience/evidence/realism-01/connector-surface-review/package/surface/vendor/three.core.js',
    'experience/evidence/realism-01/connector-surface-review/package/surface/vendor/three.module.js',
    'experience/evidence/realism-01/connector-surface-review/package/surface/vendor/LICENSE',
    'experience/evidence/realism-01/connector-surface-performance-assets/atlas-result.json'
  ].map(path => identity(resolve(root, path)));
  write('manifest.json', {
    schemaVersion: 1, id: 'realism-01-native-srgb-residency', recordedAt: new Date().toISOString(),
    source: { date: '2026-12-02', location: 'Kyoto Shijo–Karasuma surface west of route start',
      rights: 'Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0; Three.js MIT', sourceCommit: 'e3a57cb817ea14aa7a891be60de37ef8280cf329',
      method: 'Public API format probe, native mip transfer, all-mip texel comparison, four-camera compositor comparisons, public GL storage and lifecycle observations' },
    limitations: ['SwiftShader logical storage, not physical device allocation or latency acceptance.',
      'Historical prototypes predate final scheduling/certificate/context-restoration integration; subsequent release QA is required.',
      'The allocation run may overlap other cloud work; its timings are not comparative performance evidence.',
      'No full-route, visual/human, floor or metric-scale admission.'],
    dependencies, files: walk(evidence).filter(path => !path.endsWith('/manifest.json')).map(path => identity(path, evidence))
  });
}
assert(['capture', 'verify'].includes(process.argv[2]));
const manifest = read(resolve(evidence, 'manifest.json'));
for (const file of manifest.files) assert.deepEqual(identity(resolve(evidence, file.path), evidence), file);
for (const file of manifest.dependencies) assert.deepEqual(identity(resolve(root, file.path)), file);
validate();
console.log(JSON.stringify({ files: manifest.files.length, dependencies: manifest.dependencies.length, checks: 52,
  exactRenderedViews: 8, exactNativeRGBBytes: 67108863, peakLogicalBytes: 89478552, finalLogicalBytes: 85592099, physicalAllocationKnown: false }));
