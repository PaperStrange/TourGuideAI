import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { createServer } from 'node:http';
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, extname, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';
import { observeNetwork } from './network.mjs';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const [expectedArgument, targetArgument, outputArgument] = process.argv.slice(2);
assert(expectedArgument && targetArgument && outputArgument, 'EXPECTED_PACKAGE TARGET OUTPUT required');
const expected = resolve(expectedArgument), output = resolve(outputArgument), remote = targetArgument.startsWith('https://');
assert(output.startsWith(resolve(root, 'artifacts/realism-01/surface-release/qa') + sep) && !existsSync(output));
mkdirSync(output, { recursive: true });
const temporary = resolve(root, 'artifacts/surface-release-qa-tmp');
mkdirSync(temporary, { recursive: true });
process.env.TMPDIR = temporary; process.env.XDG_CACHE_HOME = resolve(temporary, 'cache'); process.env.XDG_CONFIG_HOME = resolve(temporary, 'config');
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const file = path => { const bytes = readFileSync(path); return { path: relative(root, path), bytes: bytes.length, sha256: sha(bytes) }; };
const manifestBytes = readFileSync(resolve(expected, 'package-manifest.json')), manifest = JSON.parse(manifestBytes);
assert(manifest.dataPath && manifest.runtimePath && manifest.historyArchive?.indexPath && manifest.historyArchive?.manifestPath);
const data = JSON.parse(readFileSync(resolve(expected, manifest.dataPath)));
const report = { schemaVersion: 1, startedAt: new Date().toISOString(), completed: false, target: targetArgument, remote,
  packageManifestSha256: sha(manifestBytes), producer: file(fileURLToPath(import.meta.url)), networkProducer: file(resolve(dirname(fileURLToPath(import.meta.url)), 'network.mjs')),
  source: 'Kyoto captured-surface release; exact retained package and live browser', rights: 'Irvin Chen / Panoramax Taiwan CC BY-SA 4.0; Three.js MIT; project QA',
  location: 'Kyoto Shijo–Karasuma source; cloud Chromium software test',
  method: 'Strict TLS for hosted run; exact package/link bytes, cold request ledger, native controls, four camera Reset comparisons and failure recovery',
  checks: [], cases: [], recoveries: [], errors: [], verifiedFiles: [],
  limitations: ['SwiftShader and emulated mobile viewport/touch are not physical-device or human acceptance.',
    'No visual interpretation of retained images. Full-buffer and compositor comparisons are separate.',
    'Observed response bytes exclude request headers, DNS/TCP/TLS and unknown driver/compositor storage.'] };
for (const name of ['browser.mjs', 'network.mjs']) writeFileSync(resolve(output, `executed-${name}`), readFileSync(resolve(dirname(fileURLToPath(import.meta.url)), name)));
const persist = () => writeFileSync(resolve(output, 'result.json'), JSON.stringify(report, null, 2) + '\n');
const check = (id, pass, details) => { report.checks.push({ id, pass, details }); persist(); assert(pass, id); };
const delta = (left, right) => Math.max(...left.map((value, index) => Math.abs(value - right[index])));
const mime = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
  '.gltf': 'model/gltf+json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.gz': 'application/octet-stream' };
let server, browser;
if (!remote) {
  const target = resolve(targetArgument);
  server = createServer((request, response) => {
    const pathname = decodeURIComponent(new URL(request.url, 'http://localhost').pathname), name = pathname === '/' ? 'index.html' : pathname.slice(1);
    const path = resolve(target, name);
    if (!path.startsWith(target + sep) || !existsSync(path) || !statSync(path).isFile()) { response.writeHead(404); response.end(); return; }
    const bytes = readFileSync(path);
    response.writeHead(200, { 'Content-Type': mime[extname(path)] ?? 'application/octet-stream', 'Content-Length': bytes.length, 'Cache-Control': 'no-store' }); response.end(bytes);
  });
}
persist();
try {
  if (server) await new Promise((accept, reject) => { server.once('error', reject); server.listen(0, '127.0.0.1', accept); });
  const base = remote ? (targetArgument.endsWith('/') ? targetArgument : targetArgument + '/') : `http://127.0.0.1:${server.address().port}/`;
  report.base = base;
  const proxy = remote && (process.env.HTTPS_PROXY || process.env.HTTP_PROXY) ? new URL(process.env.HTTPS_PROXY || process.env.HTTP_PROXY) : null;
  browser = await chromium.launch({ executablePath: '/usr/bin/chromium', headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
    ...(proxy ? { proxy: { server: proxy.origin, bypass: 'localhost,127.0.0.1',
      ...(proxy.username ? { username: decodeURIComponent(proxy.username), password: decodeURIComponent(proxy.password) } : {}) } } : {}) });
  report.browserVersion = browser.version(); report.tlsVerificationDisabled = false;
  const integrity = await browser.newContext();
  const actualManifest = await integrity.request.get(new URL('package-manifest.json', base).href);
  check('exact-package-manifest', actualManifest.status() === 200 && sha(await actualManifest.body()) === sha(manifestBytes));
  for (const record of manifest.files) {
    assert(!record.path.startsWith('/') && resolve(expected, record.path).startsWith(expected + sep));
    const response = await integrity.request.get(new URL(record.path, base).href);
    const bytes = await response.body();
    assert.equal(response.status(), 200, record.path); assert.equal(bytes.length, record.bytes, record.path); assert.equal(sha(bytes), record.sha256, record.path);
    report.verifiedFiles.push({ path: record.path, bytes: bytes.length, sha256: sha(bytes), status: response.status() });
  }
  check('all-served-package-bytes', report.verifiedFiles.length === manifest.files.length, { files: manifest.files.length });
  const previousRoot = resolve(root, 'experience/evidence/realism-01/connector-surface-review/package');
  const previousBytes = readFileSync(resolve(previousRoot, 'package-manifest.json')), previous = JSON.parse(previousBytes);
  const current = new Map(manifest.files.map(record => [record.path, record]));
  for (const old of previous.files.filter(record => record.path !== 'index.html')) assert.equal(current.get(old.path)?.sha256, old.sha256, old.path);
  check('historical-urls-and-entry-archives', current.get(manifest.historyArchive.indexPath)?.sha256 === previous.files.find(record => record.path === 'index.html').sha256
    && current.get(manifest.historyArchive.manifestPath)?.sha256 === sha(previousBytes), { preservedHistoricalFiles: previous.files.length - 1, archive: manifest.historyArchive });
  await integrity.close();

  async function framedCapture(page, item, name, rank, repeat) {
    const before = await page.evaluate(() => ({ state: window.__surfaceReview.snapshot(), rect: document.querySelector('#surface-canvas').getBoundingClientRect().toJSON() }));
    await page.locator('#surface-canvas').evaluate(canvas => canvas.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' }));
    await page.evaluate(() => new Promise(accept => requestAnimationFrame(() => requestAnimationFrame(accept))));
    const framed = await page.evaluate(() => ({ state: window.__surfaceReview.snapshot(), rect: document.querySelector('#surface-canvas').getBoundingClientRect().toJSON(), viewport: { width: innerWidth, height: innerHeight } }));
    check(`${name}-full-canvas-framing`, Math.floor(framed.rect.x) >= 0 && Math.floor(framed.rect.y) >= 0
      && Math.ceil(framed.rect.right) <= framed.viewport.width && Math.ceil(framed.rect.bottom) <= framed.viewport.height
      && delta(before.state.camera.world, framed.state.camera.world) === 0 && before.state.draws === framed.state.draws, { before, framed });
    const screenshot = `${name}.png`, path = resolve(output, screenshot);
    await page.locator('#surface-canvas').screenshot({ path });
    const after = await page.locator('#surface-canvas').evaluate(canvas => canvas.getBoundingClientRect().toJSON());
    check(`${name}-capture-keeps-framing`, ['x', 'y', 'width', 'height'].every(key => after[key] === framed.rect[key]), { framed: framed.rect, after });
    item.screenshots.push({ file: screenshot, kind: 'compositor', language: item.captureLanguage, rank, repeat, framing: { before: before.rect, framed: framed.rect, after }, ...file(path) });
    const drawing = await page.locator('#surface-canvas').evaluate(canvas => ({ width: canvas.width, height: canvas.height, dataURL: canvas.toDataURL('image/png') }));
    const bufferName = `${name}-buffer.png`, bufferPath = resolve(output, bufferName);
    writeFileSync(bufferPath, Buffer.from(drawing.dataURL.split(',')[1], 'base64'));
    item.screenshots.push({ file: bufferName, kind: 'drawing-buffer', language: item.captureLanguage, rank, repeat, width: drawing.width, height: drawing.height, ...file(bufferPath) });
  }
  async function recoveryCapture(page, item, name, rank, phase) {
    const drawing = await page.locator('#surface-canvas').evaluate(canvas => ({ width: canvas.width, height: canvas.height, dataURL: canvas.toDataURL('image/png') }));
    const nameWithExtension = `${name}.png`, path = resolve(output, nameWithExtension);
    writeFileSync(path, Buffer.from(drawing.dataURL.split(',')[1], 'base64'));
    (item.recoveryImages ??= []).push({ file: nameWithExtension, rank, phase, width: drawing.width, height: drawing.height, ...file(path) });
  }

  for (const viewport of [{ width: 1280, height: 900 }, { width: 375, height: 812 }]) {
    const id = String(viewport.width), context = await browser.newContext({ viewport, deviceScaleFactor: 1, hasTouch: viewport.width === 375, serviceWorkers: 'block' });
    const page = await context.newPage(); page.setDefaultTimeout(180000);
    const network = await observeNetwork(context, page), pageErrors = [], httpErrors = [];
    page.on('pageerror', error => pageErrors.push(error.message));
    page.on('response', response => { if (response.status() >= 400) httpErrors.push({ url: response.url(), status: response.status() }); });
    const item = { id, viewport, screenshots: [], views: [], links: [] }; report.cases.push(item);
    await page.goto(base, { waitUntil: 'networkidle' }); await page.waitForSelector('html[data-review-ready="true"]');
    const snapshot = () => page.evaluate(() => window.__surfaceReview.snapshot());
    const initial = await snapshot(), modelURL = new URL(data.model.gltf, base).href;
    check(`${id}-explicit-load`, !initial.loaded && ![...network.requests.values()].some(request => request.url === modelURL), initial);
    await page.evaluate(() => { window.__releaseEvents = []; for (const type of ['click', 'keydown', 'pointerdown', 'touchstart', 'touchmove', 'touchend']) document.addEventListener(type,
      event => window.__releaseEvents.push({ type, trusted: event.isTrusted, target: event.target.id, key: event.key ?? null }), true); });
    await page.locator('#load-surface').click(); await page.waitForSelector('html[data-surface-ready="true"]', { timeout: 300000 });
    await page.waitForLoadState('networkidle'); await page.evaluate(() => new Promise(accept => requestAnimationFrame(() => requestAnimationFrame(accept))));
    item.firstView = await snapshot(); item.transfer = await network.capture(base); persist();
    check(`${id}-cold-ledger`, item.transfer.rows.some(row => row.type === 'Document')
      && item.transfer.rows.every(row => !row.fromDiskCache && !row.fromServiceWorker && row.bodyBytes !== null), item.transfer);
    check(`${id}-native-full-surface`, item.firstView.loaded && item.firstView.meshTriangles === 66755 && item.firstView.renderer.triangles > 0
      && item.firstView.allocations.textures.length === 1 && item.firstView.allocations.textures[0].width === 4096
      && (item.firstView.allocations.textures[0].generateMipmaps || (item.firstView.allocations.textures[0].explicitMipLevels === 13
        && item.firstView.allocations.textures[0].nativeMipPixelsPreserved === true)), item.firstView);
    item.logicalAllocation = { bytes: item.firstView.allocations.estimatedTextureAndAttachmentBytes,
      within96MiB: item.firstView.allocations.estimatedTextureAndAttachmentBytes <= 96 * 1048576,
      physicalAllocationKnown: item.firstView.allocations.physicalAllocationKnown };
    check(`${id}-allocation-boundary`, Number.isFinite(item.logicalAllocation.bytes) && item.logicalAllocation.bytes > 0
      && item.logicalAllocation.physicalAllocationKnown === false, item.logicalAllocation);
    const comparisonURLs = data.heldout.flatMap(value => value.comparison ? Object.values(value.comparison).map(path => new URL(path, base).href) : []);
    check(`${id}-comparison-images-deferred`, comparisonURLs.length === 4
      && item.transfer.rows.every(row => !comparisonURLs.includes(row.url)), { comparisonURLs });
    for (const captureLanguage of ['en', 'zh']) {
      if (captureLanguage === 'zh') await page.locator('#language').click();
      await page.locator('#view').focus(); await page.keyboard.press('Home'); await page.keyboard.press('Enter');
      for (let index = 0; index < data.views.length; index++) {
      const view = data.views[index];
      if (index) { await page.locator('#view').focus(); await page.keyboard.press('ArrowDown'); await page.keyboard.press('Enter'); }
      await page.waitForFunction(viewId => !window.__surfaceReview.snapshot().viewPending && window.__surfaceReview.snapshot().selectedView === viewId, view.id);
      const state = await snapshot(); item.views.push({ language: captureLanguage, rank: view.rank, state });
      check(`${id}-${captureLanguage}-source-camera-${view.rank}`, delta(state.camera.world, state.camera.expectedSourceWorld) < 1e-8);
      item.captureLanguage = captureLanguage;
      await framedCapture(page, item, `${id}-${captureLanguage}-rank-${view.rank}-1`, view.rank, 1);
      const beforeReset = await snapshot(); await page.locator('#reset').click();
      await page.waitForFunction(draws => !window.__surfaceReview.snapshot().viewPending && window.__surfaceReview.snapshot().draws > draws, beforeReset.draws);
      check(`${id}-${captureLanguage}-reset-camera-${view.rank}`, delta((await snapshot()).camera.world, state.camera.world) < 1e-8);
      await framedCapture(page, item, `${id}-${captureLanguage}-rank-${view.rank}-2`, view.rank, 2);
      }
    }
    await page.locator('#language').click();
    const ready = await snapshot(); await page.locator('#turn-left').click();
    check(`${id}-turn`, delta((await snapshot()).camera.world, ready.camera.world) > 1e-4 && (await snapshot()).draws > ready.draws);
    await page.locator('#reset').click(); await page.waitForFunction(() => !window.__surfaceReview.snapshot().viewPending);
    const beforeKeyboard = await snapshot(); await page.locator('#surface-canvas').focus(); await page.keyboard.press('ArrowRight');
    check(`${id}-keyboard-turn`, delta((await snapshot()).camera.world, ready.camera.world) > 1e-4 && (await snapshot()).draws > beforeKeyboard.draws);
    await page.keyboard.press('Home'); await page.waitForFunction(() => !window.__surfaceReview.snapshot().viewPending);
    check(`${id}-home`, delta((await snapshot()).camera.world, ready.camera.world) < 1e-8);
    const beforeKeyZoom = await snapshot();
    await page.keyboard.press('+'); check(`${id}-keyboard-zoom`, (await snapshot()).orbitDistance < ready.orbitDistance && (await snapshot()).draws > beforeKeyZoom.draws);
    await page.keyboard.press('-');
    await page.locator('#reset').click(); await page.waitForFunction(() => !window.__surfaceReview.snapshot().viewPending);
    await page.locator('#surface-canvas').evaluate(canvas => canvas.scrollIntoView({ block: 'center' }));
    const box = await page.locator('#surface-canvas').boundingBox();
    const beforeDrag = await snapshot();
    await page.mouse.move(box.x + box.width * .5, box.y + box.height * .5); await page.mouse.down();
    await page.mouse.move(box.x + box.width * .6, box.y + box.height * .52, { steps: 5 }); await page.mouse.up();
    check(`${id}-drag`, delta((await snapshot()).camera.world, ready.camera.world) > 1e-4 && (await snapshot()).draws > beforeDrag.draws);
    if (viewport.width === 375) {
      const beforeTouch = await snapshot(), point = { x: box.x + box.width * .5, y: box.y + box.height * .5, radiusX: 4, radiusY: 4, force: 1, id: 1 };
      await network.cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [point] });
      await network.cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ ...point, x: point.x + 35 }] });
      await network.cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
      check(`${id}-touch-drag`, delta((await snapshot()).camera.world, beforeTouch.camera.world) > 1e-4 && (await snapshot()).draws > beforeTouch.draws);
    }
    await page.locator('#show-photo').click(); await page.waitForFunction(() => window.__surfaceReview.snapshot().mode === 'photo');
    check(`${id}-photo`, await page.locator('#source-photo').isVisible() && !await page.locator('#surface-canvas').isVisible());
    await page.locator('#show-surface').click(); check(`${id}-surface-return`, (await snapshot()).mode === 'surface');
    const beforeLocale = await snapshot(); await page.locator('#language').click();
    check(`${id}-chinese`, await page.locator('html').getAttribute('lang') === 'zh-CN'
      && await page.locator('#reset').textContent() === '恢复拍摄视角' && (await page.locator('.guidance').textContent()).includes('方向键'));
    check(`${id}-locale-camera`, delta((await snapshot()).camera.world, beforeLocale.camera.world) === 0);
    await page.locator('#turn-right').click(); check(`${id}-chinese-turn`, delta((await snapshot()).camera.world, beforeLocale.camera.world) > 1e-4 && (await snapshot()).draws > beforeLocale.draws);
    await page.locator('#language').click(); check(`${id}-english`, await page.locator('html').getAttribute('lang') === 'en' && await page.locator('#reset').textContent() === 'Reset view');
    const english = await page.locator('body').innerText();
    check(`${id}-english-copy`, !/[\u4e00-\u9fff]/.test(english.replace('中文', '')), { cjkCharacters: english.replace('中文', '').match(/[\u4e00-\u9fff]/g) ?? [] });
    const idleBefore = await snapshot(); await page.waitForTimeout(250); check(`${id}-idle`, (await snapshot()).draws === idleBefore.draws);
    await page.locator('#comparison-details summary').click();
    await page.waitForFunction(() => [...document.querySelectorAll('#heldout-results img')].length === 4
      && [...document.querySelectorAll('#heldout-results img')].every(image => image.complete && image.naturalWidth > 0));
    item.comparisonImages = await page.locator('#heldout-results img').evaluateAll(images => images.map(image => ({ source: image.src, width: image.naturalWidth, height: image.naturalHeight })));
    check(`${id}-comparison-images-open`, item.comparisonImages.every(image => comparisonURLs.includes(image.source)), item.comparisonImages);
    await page.locator('#evidence summary').click();
    const links = await page.locator('a[href]').evaluateAll(anchors => anchors.map(anchor => ({ href: anchor.href, text: anchor.textContent })));
    for (const link of links) {
      const response = await context.request.get(link.href), bytes = await response.body();
      assert.equal(response.status(), 200, link.href);
      if (link.href.startsWith(base)) {
        const name = new URL(link.href).pathname.slice(new URL(base).pathname.length) || 'index.html';
        assert.equal(sha(bytes), current.get(name)?.sha256, link.href);
      }
      item.links.push({ ...link, status: response.status(), bytes: bytes.length, sha256: sha(bytes) });
    }
    check(`${id}-direct-links`, item.links.length > 0 && item.links.every(link => link.status === 200));
    item.events = await page.evaluate(() => window.__releaseEvents); check(`${id}-trusted-inputs`, item.events.length > 10 && item.events.every(event => event.trusted));
    item.layout = await page.evaluate(() => ({ width: innerWidth, document: document.documentElement.scrollWidth, body: document.body.scrollWidth }));
    check(`${id}-layout`, item.layout.document <= viewport.width && item.layout.body <= viewport.width, item.layout);
    check(`${id}-errors`, pageErrors.length === 0 && httpErrors.length === 0, { pageErrors, httpErrors });
    item.completed = true; persist(); await context.close();
  }

  for (const language of ['en', 'zh']) {
    const context = await browser.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1, serviceWorkers: 'block' });
    const page = await context.newPage(); page.setDefaultTimeout(180000);
    const item = { language, pageErrors: [], screenshots: [] }; report.recoveries.push(item);
    page.on('pageerror', error => item.pageErrors.push(error.message));
    const modelURL = new URL(data.model.gltf, base).href;
    let aborted = 0;
    await page.route(modelURL, async route => { aborted += 1; await route.abort('failed'); }, { times: 1 });
    let initialPhotoAborted = 0;
    await page.route(new URL(data.views[0].referenceImage, base).href, async route => { initialPhotoAborted += 1; await route.abort('failed'); }, { times: 1 });
    await page.goto(`${base}?lang=${language}`, { waitUntil: 'networkidle' }); await page.waitForSelector('html[data-review-ready="true"]');
    check(`recovery-${language}-direct-locale`, await page.locator('html').getAttribute('lang') === (language === 'zh' ? 'zh-CN' : 'en'));
    item.initialPhotoFailed = await page.evaluate(() => ({ state: window.__surfaceReview.snapshot(), retryVisible: !document.querySelector('#retry-photo').hidden,
      retryEnabled: !document.querySelector('#retry-photo').disabled, viewEnabled: !document.querySelector('#view').disabled }));
    check(`recovery-${language}-initial-photo-retry`, initialPhotoAborted === 1 && item.initialPhotoFailed.state.photoError
      && item.initialPhotoFailed.retryVisible && item.initialPhotoFailed.retryEnabled && item.initialPhotoFailed.viewEnabled, item.initialPhotoFailed);
    await page.locator('#retry-photo').click();
    await page.waitForFunction(() => !window.__surfaceReview.snapshot().photoError && document.querySelector('#source-photo').complete
      && document.querySelector('#source-photo').naturalWidth > 0);
    item.initialPhotoRecovered = await page.evaluate(() => ({ state: window.__surfaceReview.snapshot(), retryHidden: document.querySelector('#retry-photo').hidden,
      loadingHidden: document.querySelector('#loading').hidden }));
    check(`recovery-${language}-initial-photo-return`, item.initialPhotoRecovered.retryHidden && item.initialPhotoRecovered.loadingHidden, item.initialPhotoRecovered);
    await page.locator('#load-surface').click();
    await page.waitForFunction(() => !document.querySelector('#load-surface').disabled && !document.querySelector('#load-surface').hidden,
      null, { timeout: 30000 });
    item.failed = await page.evaluate(() => ({ state: window.__surfaceReview.snapshot(), message: document.querySelector('#loading').textContent,
      loadLabel: document.querySelector('#load-surface').textContent, photoVisible: !document.querySelector('#source-photo').hidden }));
    check(`recovery-${language}-retry-available`, aborted === 1 && !item.failed.state.loaded && item.failed.photoVisible && item.failed.message.length > 0, item.failed);
    await page.locator('#load-surface').click(); await page.waitForSelector('html[data-surface-ready="true"]', { timeout: 300000 });
    item.recovered = await page.evaluate(() => window.__surfaceReview.snapshot());
    check(`recovery-${language}-network-retry`, item.recovered.loaded && item.recovered.meshTriangles === 66755 && item.recovered.renderer.triangles > 0);
    await recoveryCapture(page, item, `recovery-${language}-network-retry`, data.views[0].rank, 'network-retry');
    const nextPhoto = new URL(data.views[1].referenceImage, base).href;
    let photoAborted = 0;
    await page.route(nextPhoto, async route => { photoAborted += 1; await route.abort('failed'); }, { times: 1 });
    const photoFailureObserved = page.waitForEvent('requestfailed', request => request.url() === nextPhoto);
    await page.locator('#view').focus(); await page.keyboard.press('ArrowDown'); await page.keyboard.press('Enter');
    await photoFailureObserved;
    await page.waitForFunction(() => !window.__surfaceReview.snapshot().viewPending);
    item.photoFailed = await page.evaluate(() => ({ state: window.__surfaceReview.snapshot(), message: document.querySelector('#loading').textContent,
      loadingVisible: !document.querySelector('#loading').hidden, selected: document.querySelector('#view').value }));
    check(`recovery-${language}-photo-keeps-camera`, photoAborted === 1 && item.photoFailed.state.selectedView === data.views[0].id
      && item.photoFailed.selected === data.views[0].id && item.photoFailed.loadingVisible
      && delta(item.photoFailed.state.camera.world, item.recovered.camera.world) < 1e-8, item.photoFailed);
    await page.locator('#retry-photo').click();
    await page.waitForFunction(view => !window.__surfaceReview.snapshot().viewPending && window.__surfaceReview.snapshot().selectedView === view,
      data.views[1].id, { timeout: 20000 }).catch(async error => {
      item.photoRecoveryDiagnostic = await page.evaluate(() => ({ state: window.__surfaceReview.snapshot(),
        selected: document.querySelector('#view').value, photoURL: document.querySelector('#source-photo').src,
        photoComplete: document.querySelector('#source-photo').complete, photoWidth: document.querySelector('#source-photo').naturalWidth,
        retryVisible: !document.querySelector('#retry-photo').hidden, message: document.querySelector('#loading').textContent }));
      persist(); throw error;
    });
    item.photoRecovered = await page.evaluate(() => ({ state: window.__surfaceReview.snapshot(), loadingVisible: !document.querySelector('#loading').hidden }));
    check(`recovery-${language}-photo-retry`, !item.photoRecovered.loadingVisible
      && delta(item.photoRecovered.state.camera.world, item.photoRecovered.state.camera.expectedSourceWorld) < 1e-8, item.photoRecovered);
    await recoveryCapture(page, item, `recovery-${language}-before-context-loss`, data.views[1].rank, 'before-context-loss');
    await page.evaluate(() => {
      const canvas = document.querySelector('#surface-canvas'), gl = canvas.getContext('webgl2');
      window.__releaseLoss = { lost: 0, restored: 0 };
      canvas.addEventListener('webglcontextlost', () => window.__releaseLoss.lost += 1);
      canvas.addEventListener('webglcontextrestored', () => window.__releaseLoss.restored += 1);
      window.__releaseLoseExtension = gl.getExtension('WEBGL_lose_context');
      if (!window.__releaseLoseExtension) throw new Error('WEBGL_lose_context unavailable');
      window.__releaseLoseExtension.loseContext();
    });
    await page.waitForFunction(() => window.__releaseLoss.lost === 1);
    item.contextLost = await page.evaluate(() => ({ state: window.__surfaceReview.snapshot(), loss: window.__releaseLoss,
      actualLost: document.querySelector('#surface-canvas').getContext('webgl2').isContextLost(), message: document.querySelector('#loading').textContent }));
    check(`recovery-${language}-context-loss-observed`, item.contextLost.actualLost, item.contextLost);
    await page.evaluate(() => window.__releaseLoseExtension.restoreContext());
    await page.waitForFunction(draws => window.__releaseLoss.restored === 1 && !document.querySelector('#surface-canvas').getContext('webgl2').isContextLost()
      && window.__surfaceReview.snapshot().draws > draws, item.photoRecovered.state.draws, { timeout: 60000 });
    item.contextRestored = await page.evaluate(() => ({ state: window.__surfaceReview.snapshot(), loss: window.__releaseLoss }));
    check(`recovery-${language}-context-restored`, item.contextRestored.state.renderer.triangles > 0 && item.contextRestored.state.loaded, item.contextRestored);
    await recoveryCapture(page, item, `recovery-${language}-context-restored`, data.views[1].rank, 'context-restored');
    await page.locator('#turn-left').click();
    check(`recovery-${language}-controls-return`, await page.evaluate(draws => window.__surfaceReview.snapshot().inspecting
      && window.__surfaceReview.snapshot().draws > draws, item.contextRestored.state.draws));
    check(`recovery-${language}-page-errors`, item.pageErrors.length === 0, item.pageErrors);
    item.completed = true; persist(); await context.close();
  }
  if (data.model.compression) {
    const context = await browser.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1, serviceWorkers: 'block' });
    await context.addInitScript(() => Object.defineProperty(window, 'DecompressionStream', { value: undefined, configurable: true }));
    const page = await context.newPage(); page.setDefaultTimeout(180000);
    const requests = [], pageErrors = [];
    page.on('request', request => requests.push(request.url())); page.on('pageerror', error => pageErrors.push(error.message));
    await page.goto(base, { waitUntil: 'networkidle' }); await page.waitForSelector('html[data-review-ready="true"]');
    await page.locator('#load-surface').click(); await page.waitForSelector('html[data-surface-ready="true"]', { timeout: 300000 });
    report.fallback = { featureDisabledByTest: 'DecompressionStream', requests, pageErrors, state: await page.evaluate(() => window.__surfaceReview.snapshot()) };
    check('unsupported-decompression-fallback', requests.includes(new URL(data.model.fallbackGltf, base).href)
      && !requests.includes(new URL(data.model.gltf, base).href) && report.fallback.state.meshTriangles === 66755
      && report.fallback.state.renderer.triangles > 0 && pageErrors.length === 0, report.fallback);
    await recoveryCapture(page, report.fallback, 'fallback-native-buffer', data.views[0].rank, 'unsupported-decompression-fallback');
    await context.close();
  }
  report.completed = true; report.finishedAt = new Date().toISOString(); persist();
  console.log(JSON.stringify({ output: relative(root, output), checks: report.checks.length, verifiedFiles: report.verifiedFiles.length,
    coldTransfers: report.cases.map(item => ({ id: item.id, bytes: item.transfer.responseBytes, budget: item.transfer.fourMiBResponseBudget })) }));
} catch (error) { report.errors.push({ message: error.message, stack: error.stack }); persist(); throw error; }
finally { await browser?.close(); if (server) await new Promise(accept => server.close(accept)); persist(); }
