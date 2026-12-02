import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { dirname, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const evidence = resolve(root, 'experience/evidence/realism-01/connector-surface-performance-memory');
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const read = path => JSON.parse(readFileSync(path));
const identity = path => { const bytes = readFileSync(path); return { path: relative(root, path), bytes: bytes.length, sha256: sha(bytes) }; };
const walk = directory => readdirSync(directory).flatMap(name => {
  const path = resolve(directory, name); return statSync(path).isDirectory() ? walk(path) : [path];
}).sort();
const write = (name, value) => writeFileSync(resolve(evidence, name), JSON.stringify(value, null, 2) + '\n');
const sources = [
  'experience/tools/connector-surface-review/surface-app.js',
  'experience/evidence/realism-01/connector-surface-review/package/package-manifest.json',
  'experience/evidence/realism-01/connector-surface-review/package/surface-data.json',
  'experience/evidence/realism-01/connector-surface-review/package/surface/vendor/three.module.js',
  'experience/evidence/realism-01/connector-surface-review/package/surface/vendor/three.core.js',
  'experience/evidence/realism-01/connector-surface-review/package/surface/vendor/LICENSE',
  'experience/evidence/realism-01/connector-surface-review/qa/1-local/result.json',
  'experience/tools/connector-surface-performance-memory/browser.mjs',
  'experience/tools/connector-surface-performance-memory/compare.py',
  'experience/tools/connector-surface-performance-memory/audit.mjs'
];
function validateResult(report, comparison) {
  assert(report.completed && report.runs.length === 2);
  assert.equal(comparison.browserReportSha256, sha(readFileSync(resolve(evidence, 'browser/result.json'))));
  assert.equal(comparison.comparisons.length, 4);
  assert(comparison.exactAllViews && comparison.comparisons.every(item => item.exact && item.differingPixels === 0));
  for (const run of report.runs) {
    assert.equal(run.checks.length, 13);
    assert(run.checks.every(check => check.pass));
    assert.equal(run.captures.length, 4);
    const first = run.states[0], last = run.states.at(-1);
    assert.equal(first.ledger.actualContextAttributes.preserveDrawingBuffer, run.preserveDrawingBuffer);
    assert.deepEqual(first.ledger.live, last.ledger.live);
    assert.deepEqual(first.ledger.storage, last.ledger.storage);
    assert.deepEqual(first.ledger.storage, [{ method: 'texStorage2D', arguments: [3553, 13, 35907, 4096, 4096] }]);
    assert.equal(first.review.allocations.estimatedTextureAndAttachmentBytes, 107961684);
    for (const image of run.captures) {
      const bytes = readFileSync(resolve(evidence, 'browser', image.path));
      assert.equal(bytes.length, image.bytes); assert.equal(sha(bytes), image.sha256);
    }
  }
}
if (process.argv[2] === 'capture') {
  const runDirectory = resolve(process.argv[3]);
  assert(runDirectory.startsWith(resolve(root, 'artifacts/realism-01/surface-performance/memory') + sep));
  assert(!existsSync(resolve(evidence, 'manifest.json')));
  mkdirSync(resolve(evidence, 'browser'), { recursive: true });
  for (const file of readdirSync(runDirectory)) {
    const source = resolve(runDirectory, file); if (statSync(source).isFile()) copyFileSync(source, resolve(evidence, 'browser', file));
  }
  const report = read(resolve(evidence, 'browser/result.json'));
  const comparison = read(resolve(evidence, 'browser/pixel-comparison.json'));
  validateResult(report, comparison);
  let pixels = 0; const mipLevels = [];
  for (let width = 4096; width >= 1; width = Math.floor(width / 2)) { pixels += width * width; mipLevels.push({ width, pixels: width * width }); }
  const allocation = report.runs[0].states[0].review.allocations;
  const textureBytes = pixels * 4;
  assert.equal(textureBytes, allocation.estimatedTextureBytes);
  const placeholderBytes = (1 + 6 + 1 + 1) * 4;
  write('findings.json', {
    recordedAt: new Date().toISOString(), sourceDate: '2026-12-02', source: report.source,
    observed: { mipLevels, sizedAtlasFormat: 'SRGB8_ALPHA8', atlasLevels: 13, atlasDimensions: [4096, 4096],
      atlasLogicalBytes: textureBytes, defaultFramebufferAttachmentEstimate: allocation.estimatedAttachmentBytes,
      oldAtlasAndAttachmentEstimate: allocation.estimatedTextureAndAttachmentBytes,
      placeholderLogicalBytesFromPinnedSource: placeholderBytes,
      correctedLogicalEstimate: textureBytes + placeholderBytes + allocation.estimatedAttachmentBytes,
      physicalAllocationKnown: false, exactCompositorViews: 4, nativeChecks: 26, cyclesPerVariant: 12,
      liveObjectsAfterCycles: report.runs.map(run => ({ preserveDrawingBuffer: run.preserveDrawingBuffer, ...run.states.at(-1).ledger.live })) },
    decisions: [
      { candidate: 'preserveDrawingBuffer=false', status: 'measured; no demonstrated allocation benefit',
        evidence: 'Four exact compositor views and unchanged logical storage/object counts. Keep current runtime until a material benefit and recovery/readback behavior are established.' },
      { candidate: 'RGBFormat/SRGB8 drop-in', status: 'not qualified by pinned renderer contract; not a runtime failure test',
        evidence: 'getInternalFormat has no automatic unsigned-byte RGB sized-format branch. verifyColorSpace explicitly requests RGBAFormat and UnsignedByteType for uncompressed sRGB. No private renderer patch or hidden warning is proposed.' },
      { candidate: 'texture disposal during photo mode', status: 'no leak observed in bounded lifecycle test',
        evidence: 'Five GL texture objects include four renderer placeholders; one atlas is retained deliberately. Twelve native photo/surface/camera cycles allocate no additional storage or objects. Disposing the live atlas would require re-upload on return.' },
      { candidate: 'remove mipmaps, lower resolution or reduce MSAA', status: 'quality-changing candidates excluded from this lossless iteration',
        evidence: 'These changes alter minification or edge sampling. Budget arithmetic does not qualify visual fidelity.' }
    ],
    sourcePointers: [
      { path: sources[3], lines: [10066, 10097], purpose: 'Complete four-placeholder constructor and calls; nine RGBA8 texels' },
      { path: sources[3], lines: [11147, 11269], purpose: 'Complete automatic internal-format selection' },
      { path: sources[3], lines: [11342, 11425], purpose: 'Texture disposal and source reference accounting' },
      { path: sources[3], lines: [13450, 13483], purpose: 'Complete uncompressed color-space verification' },
      { path: sources[4], lines: [7428, 7453], purpose: 'Public texture format, internalFormat and type documentation' },
      { path: sources[3], lines: [16496, 16498], purpose: 'Three constructor scratch/src/dst framebuffer objects' }
    ],
    limitations: [...report.limitations, 'Placeholder bytes are derived from the pinned constructor and observed object count; driver storage/padding remains unknown.',
      'The observation concerns this single desktop viewport and bounded lifecycle, not every navigation or memory-pressure scenario.']
  });
  const failed = resolve(runDirectory, '../run-01/result.json');
  assert(existsSync(failed));
  mkdirSync(resolve(evidence, 'attempts'), { recursive: true });
  copyFileSync(failed, resolve(evidence, 'attempts/run-01-result.json'));
  write('attempts/index.json', {
    attempts: [
      { id: 'run-01', status: 'incomplete', result: 'run-01-result.json', explanation: 'The default sandbox rejected local server bind: listen EPERM 127.0.0.1. Browser had not launched; no rendering outcome.' },
      { id: 'run-02', status: 'completed', result: '../browser/result.json', explanation: 'Same driver, network permission enabled for local listener; all actual outcomes retained.' }
    ]
  });
  write('manifest.json', {
    id: 'realism-01-surface-performance-memory', recordedAt: new Date().toISOString(),
    source: report.source, limitations: report.limitations,
    dependencies: sources.map(path => identity(resolve(root, path))),
    files: walk(evidence).filter(path => !path.endsWith('/manifest.json')).map(path => ({ ...identity(path), path: relative(evidence, path) }))
  });
}
assert(['capture', 'verify'].includes(process.argv[2]));
const manifest = read(resolve(evidence, 'manifest.json'));
for (const item of manifest.files) {
  const bytes = readFileSync(resolve(evidence, item.path)); assert.equal(bytes.length, item.bytes, item.path); assert.equal(sha(bytes), item.sha256, item.path);
}
for (const item of manifest.dependencies) assert.deepEqual(identity(resolve(root, item.path)), item);
validateResult(read(resolve(evidence, 'browser/result.json')), read(resolve(evidence, 'browser/pixel-comparison.json')));
const findings = read(resolve(evidence, 'findings.json'));
assert.equal(findings.observed.correctedLogicalEstimate, 107961720);
assert(findings.observed.correctedLogicalEstimate > 96 * 1048576);
console.log(JSON.stringify({ files: manifest.files.length, dependencies: manifest.dependencies.length, exactViews: 4, checks: 26, logicalBytes: findings.observed.correctedLogicalEstimate, physicalAllocationKnown: false }));
