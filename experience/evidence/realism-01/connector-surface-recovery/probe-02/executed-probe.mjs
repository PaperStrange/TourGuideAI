import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, extname, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const output = resolve(process.argv[2]);
assert(output.startsWith(resolve(root, 'artifacts/realism-01/surface-recovery') + sep) && !existsSync(output));
mkdirSync(output, { recursive: true });
const temporary = resolve(root, 'artifacts/surface-recovery-tmp');
mkdirSync(temporary, { recursive: true });
process.env.TMPDIR = temporary;
process.env.XDG_CACHE_HOME = resolve(temporary, 'cache');
process.env.XDG_CONFIG_HOME = resolve(temporary, 'config');
const packageRoot = resolve(root, 'experience/evidence/realism-01/connector-surface-review/package');
const data = JSON.parse(readFileSync(resolve(packageRoot, 'surface-data.json')));
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };
const server = createServer((request, response) => {
  const name = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
  const path = resolve(packageRoot, name === '/' ? 'index.html' : name.slice(1));
  if (!path.startsWith(packageRoot + sep) || !existsSync(path) || !statSync(path).isFile()) { response.writeHead(404); response.end(); return; }
  const bytes = readFileSync(path); response.writeHead(200, { 'Content-Type': mime[extname(path)] || 'application/octet-stream', 'Content-Length': bytes.length }); response.end(bytes);
});
await new Promise((accept, reject) => { server.once('error', reject); server.listen(0, '127.0.0.1', accept); });
const report = { startedAt: new Date().toISOString(), cases: [], completed: false };
writeFileSync(resolve(output, 'executed-probe.mjs'), readFileSync(fileURLToPath(import.meta.url)));
report.producerSha256 = createHash('sha256').update(readFileSync(fileURLToPath(import.meta.url))).digest('hex');
const persist = () => writeFileSync(resolve(output, 'result.json'), JSON.stringify(report, null, 2) + '\n');
persist();
let browser;
try {
  browser = await chromium.launch({ executablePath: '/usr/bin/chromium', headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  report.browserVersion = browser.version();
  for (const viewport of [{ width: 1280, height: 900 }, { width: 375, height: 812 }]) {
  for (const language of ['en', 'zh']) {
  for (const variant of ['baseline', 'centered']) {
    const context = await browser.newContext({ viewport, deviceScaleFactor: 1 });
    const page = await context.newPage(); page.setDefaultTimeout(180000);
    const item = { variant, viewport, language, captures: [] }; report.cases.push(item);
    await page.goto(`http://127.0.0.1:${server.address().port}/`, { waitUntil: 'networkidle' });
    await page.waitForSelector('html[data-review-ready=true]');
    if (language === 'zh') await page.locator('#language').click();
    assert.equal(await page.locator('html').getAttribute('lang'), language === 'en' ? 'en' : 'zh-CN');
    assert.equal(await page.locator('#reset').textContent(), language === 'en' ? 'Reset view' : '恢复拍摄视角');
    await page.locator('#load-surface').click(); await page.waitForSelector('html[data-surface-ready=true]');
    await page.waitForLoadState('networkidle');
    const state = () => page.evaluate(() => {
      const record = selector => { const node = document.querySelector(selector), rect = node.getBoundingClientRect(), css = getComputedStyle(node);
        return { x: rect.x, y: rect.y, width: rect.width, height: rect.height, bottom: rect.bottom, clientWidth: node.clientWidth, clientHeight: node.clientHeight,
          style: { width: css.width, height: css.height, objectFit: css.objectFit, position: css.position, boxSizing: css.boxSizing, border: css.border, borderRadius: css.borderRadius, overflow: css.overflow } }; };
      return { scrollX, scrollY, innerWidth, innerHeight, devicePixelRatio, stage: record('#stage'), canvas: record('#surface-canvas'), reset: record('#reset'), active: document.activeElement?.id,
        review: window.__surfaceReview.snapshot() };
    });
    for (let index = 0; index < data.views.length; index++) {
      if (index) { await page.locator('#view').focus(); await page.keyboard.press('ArrowDown'); await page.keyboard.press('Enter'); }
      await page.waitForFunction(id => window.__surfaceReview.snapshot().selectedView === id && !window.__surfaceReview.snapshot().viewPending, data.views[index].id);
      for (let repeat = 1; repeat <= 2; repeat++) {
        if (repeat === 2) {
          const previous = await page.evaluate(() => window.__surfaceReview.snapshot().draws);
          await page.locator('#reset').click();
          await page.waitForFunction(draws => !window.__surfaceReview.snapshot().viewPending && window.__surfaceReview.snapshot().draws > draws, previous);
        }
        const capture = { rank: data.views[index].rank, repeat, before: await state() };
        if (variant === 'centered') {
          // 截取完整可见画布；不裁掉边缘、不改变截图范围或像素比较阈值。
          await page.locator('#surface-canvas').evaluate(canvas => canvas.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' }));
          await page.evaluate(() => new Promise(accept => requestAnimationFrame(() => requestAnimationFrame(accept))));
          capture.framed = await state();
          assert(Math.floor(capture.framed.canvas.y) >= 0 && Math.ceil(capture.framed.canvas.bottom) <= viewport.height);
          assert.deepEqual(capture.framed.review.camera, capture.before.review.camera);
          assert.equal(capture.framed.review.draws, capture.before.review.draws);
        }
        const name = `${variant}-${viewport.width}-${language}-${capture.rank}-${repeat}.png`;
        const image = await page.locator('#surface-canvas').screenshot({ path: resolve(output, name) });
        capture.image = { path: name, bytes: image.length, sha256: createHash('sha256').update(image).digest('hex') };
        const canvasImage = await page.locator('#surface-canvas').evaluate(canvas => ({ width: canvas.width, height: canvas.height, dataURL: canvas.toDataURL('image/png') }));
        const buffer = Buffer.from(canvasImage.dataURL.split(',')[1], 'base64'), bufferName = name.replace('.png', '-buffer.png');
        writeFileSync(resolve(output, bufferName), buffer);
        capture.buffer = { path: bufferName, width: canvasImage.width, height: canvasImage.height, bytes: buffer.length,
          sha256: createHash('sha256').update(buffer).digest('hex') };
        capture.after = await state(); item.captures.push(capture); persist();
      }
    }
    await context.close();
  }
  }
  }
  report.completed = true; persist();
} finally { await browser?.close(); await new Promise(accept => server.close(accept)); persist(); }
