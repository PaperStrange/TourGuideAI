import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { createServer } from 'node:http';
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, extname, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const [baselineArgument, candidateArgument, outputArgument] = process.argv.slice(2);
assert(baselineArgument && candidateArgument && outputArgument, 'baseline candidate output required');
const output = resolve(outputArgument);
assert(output.startsWith(resolve(root, 'artifacts/realism-01/surface-performance/qa') + sep));
assert(!existsSync(output), 'each actual attempt needs a new directory');
mkdirSync(output, { recursive: true });
const temporary = resolve(root, 'artifacts/surface-qa-tmp');
mkdirSync(temporary, { recursive: true });
process.env.TMPDIR = temporary;
process.env.XDG_CACHE_HOME = resolve(temporary, 'cache');
process.env.XDG_CONFIG_HOME = resolve(temporary, 'config');
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const recordFile = path => { const bytes = readFileSync(path); return { path: relative(root, path), bytes: bytes.length, sha256: sha(bytes) }; };
const producer = recordFile(fileURLToPath(import.meta.url));
writeFileSync(resolve(output, 'executed-browser.mjs'), readFileSync(fileURLToPath(import.meta.url)));
const report = { schemaVersion: 1, startedAt: new Date().toISOString(), completed: false, producer,
  source: 'Existing four-position Kyoto captured-surface study', rights: 'Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0; Three.js MIT',
  location: 'Shijo–Karasuma, Kyoto, Japan; reconstructed surface west of route start',
  method: 'Sequential fresh-context Chromium comparisons, native trusted inputs, compositor screenshots and cold-navigation CDP ledger',
  cases: [], checks: [], errors: [],
  limitations: ['Local HTTP and SwiftShader only. No physical-device latency, visual approval or full-route acceptance.',
    'CDP response bytes exclude request headers, DNS/TCP/TLS overhead and unknown browser/driver storage.',
    'Texture/target values are logical estimates; physical allocation remains unknown.'] };
const persist = () => writeFileSync(resolve(output, 'result.json'), JSON.stringify(report, null, 2) + '\n');
const check = (id, pass, details) => { report.checks.push({ id, pass, details }); persist(); assert(pass, id); };
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.gltf': 'model/gltf+json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp' };
const packages = { baseline: resolve(baselineArgument), candidate: resolve(candidateArgument) };
const data = Object.fromEntries(Object.entries(packages).map(([label, directory]) => [label, JSON.parse(readFileSync(resolve(directory, 'surface-data.json')))]));
check('source-roles-and-cameras-unchanged', JSON.stringify(data.baseline.views) === JSON.stringify(data.candidate.views), { ranks: data.baseline.views.map(view => view.rank) });
check('native-triangle-count-preserved', data.baseline.model.triangles === 66755 && data.candidate.model.triangles === 66755,
  { baseline: data.baseline.model.triangles, candidate: data.candidate.model.triangles });
const served = [];
const server = createServer((request, response) => {
  const pathname = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
  const [label, ...parts] = pathname.slice(1).split('/');
  const directory = packages[label];
  if (!directory) { response.writeHead(404); response.end(); return; }
  const name = parts.join('/') || 'index.html', filename = resolve(directory, name);
  if (!filename.startsWith(directory + sep) || !existsSync(filename) || !statSync(filename).isFile()) { response.writeHead(404); response.end(); return; }
  const bytes = readFileSync(filename);
  served.push({ label, path: name, bytes: bytes.length, sha256: sha(bytes), date: new Date().toISOString() });
  response.writeHead(200, { 'Content-Type': mime[extname(filename)] || 'application/octet-stream', 'Content-Length': bytes.length, 'Cache-Control': 'no-store' });
  response.end(bytes);
});
let browser;
const delta = (left, right) => Math.max(...left.map((value, index) => Math.abs(value - right[index])));
persist();
try {
  await new Promise((accept, reject) => { server.once('error', reject); server.listen(0, '127.0.0.1', accept); });
  browser = await chromium.launch({ executablePath: '/usr/bin/chromium', headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  report.browserVersion = browser.version();
  for (const viewport of [{ width: 1280, height: 900 }, { width: 375, height: 812 }]) {
    for (const label of ['baseline', 'candidate']) {
      const id = `${label}-${viewport.width}`;
      const context = await browser.newContext({ viewport, deviceScaleFactor: 1, serviceWorkers: 'block' });
      const page = await context.newPage(); page.setDefaultTimeout(180000);
      const cdp = await context.newCDPSession(page);
      await cdp.send('Network.enable'); await cdp.send('Network.setCacheDisabled', { cacheDisabled: true }); await cdp.send('Performance.enable');
      const requests = new Map(), pageErrors = [], httpErrors = [];
      const entry = requestId => { if (!requests.has(requestId)) requests.set(requestId, { requestId, data: [] }); return requests.get(requestId); };
      cdp.on('Network.requestWillBeSent', event => Object.assign(entry(event.requestId), { url: event.request.url, method: event.request.method,
        startedAt: event.timestamp, type: event.type, initiator: event.initiator.type, redirect: event.redirectResponse ?? null }));
      cdp.on('Network.responseReceived', event => Object.assign(entry(event.requestId), { responseAt: event.timestamp, response: event.response }));
      cdp.on('Network.responseReceivedExtraInfo', event => Object.assign(entry(event.requestId), { extraInfo: event }));
      cdp.on('Network.dataReceived', event => entry(event.requestId).data.push({ timestamp: event.timestamp, decodedBytes: event.dataLength, encodedBytes: event.encodedDataLength }));
      cdp.on('Network.loadingFinished', event => Object.assign(entry(event.requestId), { finishedAt: event.timestamp, totalEncodedResponseBytes: event.encodedDataLength }));
      cdp.on('Network.loadingFailed', event => Object.assign(entry(event.requestId), { failedAt: event.timestamp, failure: event.errorText, canceled: Boolean(event.canceled) }));
      page.on('pageerror', error => pageErrors.push(error.message));
      page.on('response', response => { if (response.status() >= 400) httpErrors.push({ url: response.url(), status: response.status() }); });
      const base = `http://127.0.0.1:${server.address().port}/${label}/`;
      const item = { id, label, viewport, package: recordFile(resolve(packages[label], 'package-manifest.json')), screenshots: [], sourceViews: [] };
      report.cases.push(item); persist();
      await page.goto(base, { waitUntil: 'networkidle' });
      await page.waitForSelector('html[data-review-ready="true"]');
      const snapshot = () => page.evaluate(() => window.__surfaceReview.snapshot());
      const initial = await snapshot();
      const modelPrefix = new URL('.', new URL(data[label].model.gltf, base)).href;
      check(`${id}-explicit-load`, !initial.loaded && ![...requests.values()].some(request => request.url?.startsWith(modelPrefix)),
        { ...initial, modelPrefix });
      await page.evaluate(() => { window.__qaEvents = []; for (const type of ['click', 'keydown', 'pointerdown']) document.addEventListener(type,
        event => window.__qaEvents.push({ type, trusted: event.isTrusted, target: event.target.id, key: event.key || null }), true); });
      await page.locator('#load-surface').click();
      await page.waitForSelector('html[data-surface-ready="true"]', { timeout: 300000 });
      await page.waitForLoadState('networkidle');
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      item.firstView = await snapshot();
      item.firstViewBoundary = (await cdp.send('Performance.getMetrics')).metrics.find(metric => metric.name === 'Timestamp').value;
      // 保存边界时全部实际请求；导航文档、懒加载和未完成请求都不可漏算。
      item.firstViewRequests = structuredClone([...requests.values()].filter(request => request.startedAt <= item.firstViewBoundary).map(request => {
        if (!request.url?.startsWith('data:')) return request;
        // 内联数据不是网络传输，保留其字节标识而不复制完整 base64。
        const { url, response, ...rest } = request;
        return { ...rest, url: 'data:[retained hash]', dataURLBytes: Buffer.byteLength(url), dataURLSha256: sha(Buffer.from(url)),
          response: response ? { ...response, url: 'data:[retained hash]' } : undefined };
      }));
      item.resourceTiming = (await page.evaluate(() => [...performance.getEntriesByType('navigation'), ...performance.getEntriesByType('resource')].map(value => ({
        name: value.name, entryType: value.entryType, initiatorType: value.initiatorType ?? 'navigation', encodedBodySize: value.encodedBodySize,
        decodedBodySize: value.decodedBodySize, transferSize: value.transferSize, duration: value.duration, responseEnd: value.responseEnd })))).map(value => {
          if (!value.name.startsWith('data:')) return value;
          const { name, ...rest } = value;
          return { ...rest, name: 'data:[retained hash]', dataURLBytes: Buffer.byteLength(name), dataURLSha256: sha(Buffer.from(name)) };
        });
      const rows = item.firstViewRequests.filter(request => request.url?.startsWith(base)).map(request => {
        const complete = request.finishedAt !== undefined && request.finishedAt <= item.firstViewBoundary;
        const receivedPrefix = request.response?.encodedDataLength ?? 0;
        const observedDeltas = request.data.filter(event => event.timestamp <= item.firstViewBoundary).reduce((sum, event) => sum + event.encodedBytes, 0);
        const resource = item.resourceTiming.find(value => value.name === request.url);
        const cdpObservedEncodedBytes = complete ? request.totalEncodedResponseBytes : receivedPrefix + observedDeltas;
        const headerBytes = request.extraInfo?.headersText ? Buffer.byteLength(request.extraInfo.headersText) : null;
        const contentLength = Number(request.response?.headers?.['Content-Length'] ?? NaN);
        const bodyComplete = Boolean(resource && resource.encodedBodySize === contentLength && contentLength > 0);
        const encodedBodyBytes = resource?.encodedBodySize ?? null;
        const reconstructedCompleteBytes = bodyComplete && headerBytes !== null ? resource.encodedBodySize + headerBytes : null;
        const encodedResponseBytes = complete ? request.totalEncodedResponseBytes : reconstructedCompleteBytes ?? Math.max(cdpObservedEncodedBytes, encodedBodyBytes ?? 0);
        return { requestId: request.requestId, path: new URL(request.url).pathname.slice(`/${label}/`.length) || 'index.html', type: request.type,
          complete, canceled: request.canceled ?? false, failure: request.failure ?? null, encodedResponseBytes,
          encodedBodyBytes, bodyComplete, observedHeaderBytes: headerBytes, cdpObservedEncodedBytes,
          responseOverheadBytes: (complete || reconstructedCompleteBytes !== null) && resource ? encodedResponseBytes - resource.encodedBodySize : null,
          accountingMethod: complete ? 'CDP loadingFinished total' : reconstructedCompleteBytes !== null
            ? 'Complete ResourceTiming body plus exact responseReceivedExtraInfo headersText; CDP failure retained'
            : 'Lower bound: maximum of observed CDP prefix/deltas and ResourceTiming body; overhead may be missing',
          responseBytesComplete: complete || reconstructedCompleteBytes !== null,
          fromDiskCache: request.response?.fromDiskCache ?? false, fromServiceWorker: request.response?.fromServiceWorker ?? false };
      });
      item.transfer = { rows, completeRequests: rows.filter(row => row.complete).length, incompleteRequests: rows.filter(row => !row.complete).length,
        canceledRequests: rows.filter(row => row.canceled).length,
        completeFirstViewEncodedResponseBytes: rows.reduce((sum, row) => sum + row.encodedResponseBytes, 0),
        knownCompleteBodyBytes: rows.reduce((sum, row) => sum + (row.encodedBodyBytes ?? 0), 0),
        knownResponseOverheadBytes: rows.reduce((sum, row) => sum + (row.responseOverheadBytes ?? 0), 0),
        nonHTTPRequests: item.firstViewRequests.filter(request => !request.url?.startsWith(base)),
        boundary: 'First source view fully rendered, two animation frames and network idle; before any later capture/control/evidence action',
        limitations: report.limitations[1] };
      item.transfer.responseBytesComplete = rows.every(row => row.responseBytesComplete);
      item.transfer.fourMiBResponseBudget = item.transfer.responseBytesComplete && item.transfer.completeFirstViewEncodedResponseBytes <= 4 * 1048576;
      check(`${id}-cold-ledger`, rows.some(row => row.type === 'Document') && rows.every(row => row.responseBytesComplete && row.encodedBodyBytes !== null
        && !row.fromDiskCache && !row.fromServiceWorker && row.responseOverheadBytes >= 0), item.transfer);
      check(`${id}-complete-native-surface`, item.firstView.loaded && item.firstView.meshTriangles === 66755 && item.firstView.renderer.triangles > 0
        && item.firstView.allocations.textures.length === 1 && item.firstView.allocations.textures[0].width === 4096
        && item.firstView.allocations.textures[0].generateMipmaps, item.firstView);
      for (let index = 0; index < data[label].views.length; index++) {
        const view = data[label].views[index];
        if (index) { await page.locator('#view').focus(); await page.keyboard.press('ArrowDown'); await page.keyboard.press('Enter'); }
        await page.waitForFunction(viewId => window.__surfaceReview.snapshot().selectedView === viewId && !window.__surfaceReview.snapshot().viewPending, view.id);
        const state = await snapshot();
        check(`${id}-camera-${view.rank}`, delta(state.camera.world, state.camera.expectedSourceWorld) < 1e-8, { rank: view.rank, camera: state.camera });
        item.sourceViews.push({ rank: view.rank, state });
        for (let repeat = 1; repeat <= 2; repeat++) {
          if (repeat === 2) {
            const beforeReset = await snapshot();
            await page.locator('#reset').click();
            await page.waitForFunction(previousDraws => !window.__surfaceReview.snapshot().viewPending
              && window.__surfaceReview.snapshot().draws > previousDraws, beforeReset.draws);
            const afterReset = await snapshot();
            check(`${id}-redraw-repeat-${view.rank}`, delta(afterReset.camera.world, state.camera.world) < 1e-8,
              { beforeDraws: beforeReset.draws, afterDraws: afterReset.draws, camera: afterReset.camera });
          }
          const name = `${id}-rank-${view.rank}-${repeat}.png`, path = resolve(output, name);
          await page.locator('#surface-canvas').screenshot({ path });
          item.screenshots.push({ rank: view.rank, repeat, kind: 'compositor', file: name, ...recordFile(path) });
          const bufferName = `${id}-rank-${view.rank}-${repeat}-buffer.png`, bufferPath = resolve(output, bufferName);
          const canvasImage = await page.locator('#surface-canvas').evaluate(canvas => ({ width: canvas.width, height: canvas.height, dataURL: canvas.toDataURL('image/png') }));
          writeFileSync(bufferPath, Buffer.from(canvasImage.dataURL.split(',')[1], 'base64'));
          item.screenshots.push({ rank: view.rank, repeat, kind: 'drawing-buffer', width: canvasImage.width, height: canvasImage.height, file: bufferName, ...recordFile(bufferPath) });
        }
      }
      const ready = await snapshot();
      await page.locator('#turn-left').click(); const turned = await snapshot();
      check(`${id}-turn`, turned.draws > ready.draws && delta(turned.camera.world, ready.camera.world) > 1e-4, { before: ready.camera, after: turned.camera });
      await page.locator('#reset').click(); await page.waitForFunction(() => !window.__surfaceReview.snapshot().viewPending && !window.__surfaceReview.snapshot().inspecting);
      check(`${id}-reset`, delta((await snapshot()).camera.world, ready.camera.world) < 1e-8);
      await page.locator('#surface-canvas').focus(); await page.keyboard.press('ArrowRight');
      check(`${id}-keyboard`, delta((await snapshot()).camera.world, ready.camera.world) > 1e-4);
      await page.keyboard.press('Home'); await page.waitForFunction(() => !window.__surfaceReview.snapshot().viewPending && !window.__surfaceReview.snapshot().inspecting);
      const box = await page.locator('#surface-canvas').boundingBox();
      await page.mouse.move(box.x + box.width * .5, box.y + box.height * .5); await page.mouse.down();
      await page.mouse.move(box.x + box.width * .6, box.y + box.height * .52, { steps: 5 }); await page.mouse.up();
      check(`${id}-drag`, delta((await snapshot()).camera.world, ready.camera.world) > 1e-4);
      await page.locator('#reset').click(); await page.waitForFunction(() => !window.__surfaceReview.snapshot().viewPending && !window.__surfaceReview.snapshot().inspecting);
      const beforeZoom = await snapshot(); await page.locator('#zoom-in').click();
      check(`${id}-zoom`, (await snapshot()).orbitDistance < beforeZoom.orbitDistance);
      await page.locator('#show-photo').click(); await page.waitForFunction(() => window.__surfaceReview.snapshot().mode === 'photo');
      check(`${id}-photo`, await page.locator('#source-photo').isVisible() && !await page.locator('#surface-canvas').isVisible());
      await page.locator('#show-surface').click(); check(`${id}-return`, (await snapshot()).mode === 'surface');
      const beforeLocale = await snapshot(); await page.locator('#language').click();
      check(`${id}-chinese`, await page.locator('html').getAttribute('lang') === 'zh-CN'
        && await page.locator('#reset').textContent() === '恢复拍摄视角' && (await page.locator('.guidance').textContent()).includes('方向键'));
      check(`${id}-locale-camera`, delta((await snapshot()).camera.world, beforeLocale.camera.world) === 0);
      await page.locator('#language').click(); check(`${id}-english`, await page.locator('html').getAttribute('lang') === 'en'
        && await page.locator('#reset').textContent() === 'Reset view');
      const idleBefore = await snapshot(); await page.waitForTimeout(250);
      check(`${id}-demand-render`, (await snapshot()).draws === idleBefore.draws);
      item.events = await page.evaluate(() => window.__qaEvents);
      check(`${id}-trusted-inputs`, item.events.length > 10 && item.events.every(event => event.trusted));
      item.layout = await page.evaluate(() => ({ viewport: innerWidth, document: document.documentElement.scrollWidth, body: document.body.scrollWidth }));
      check(`${id}-layout`, item.layout.document <= viewport.width && item.layout.body <= viewport.width, item.layout);
      check(`${id}-errors`, pageErrors.length === 0 && httpErrors.length === 0, { pageErrors, httpErrors });
      item.completed = true; persist(); await context.close();
    }
  }
  report.served = served; report.completed = true; report.finishedAt = new Date().toISOString(); persist();
  console.log(JSON.stringify({ output: relative(root, output), checks: report.checks.length, cases: report.cases.length,
    transfers: report.cases.map(item => ({ id: item.id, bytes: item.transfer.completeFirstViewEncodedResponseBytes, pass: item.transfer.fourMiBResponseBudget })) }));
} catch (error) { report.errors.push({ message: error.message, stack: error.stack }); persist(); throw error; }
finally { await browser?.close(); await new Promise(accept => server.close(accept)); persist(); }
