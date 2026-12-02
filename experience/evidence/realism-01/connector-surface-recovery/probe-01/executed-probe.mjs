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
const persist = () => writeFileSync(resolve(output, 'result.json'), JSON.stringify(report, null, 2) + '\n');
persist();
let browser;
try {
  browser = await chromium.launch({ executablePath: '/usr/bin/chromium', headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  report.browserVersion = browser.version();
  for (const variant of ['baseline', 'absolute', 'square-edge']) {
    const context = await browser.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
    const page = await context.newPage(); page.setDefaultTimeout(180000);
    const item = { variant, captures: [] }; report.cases.push(item);
    await page.goto(`http://127.0.0.1:${server.address().port}/`, { waitUntil: 'networkidle' });
    if (variant === 'absolute') await page.addStyleTag({ content: '.stage canvas,.stage img{position:absolute;inset:0;width:100%;height:100%}' });
    if (variant === 'square-edge') await page.addStyleTag({ content: '.stage{border-radius:0;border:0;outline:1px solid #c7d5cb}' });
    await page.waitForSelector('html[data-review-ready=true]');
    await page.locator('#load-surface').click(); await page.waitForSelector('html[data-surface-ready=true]');
    await page.waitForLoadState('networkidle');
    const state = () => page.evaluate(() => {
      const record = selector => { const node = document.querySelector(selector), rect = node.getBoundingClientRect(), css = getComputedStyle(node);
        return { x: rect.x, y: rect.y, width: rect.width, height: rect.height, bottom: rect.bottom, clientWidth: node.clientWidth, clientHeight: node.clientHeight,
          style: { width: css.width, height: css.height, objectFit: css.objectFit, position: css.position, boxSizing: css.boxSizing, border: css.border, borderRadius: css.borderRadius, overflow: css.overflow } }; };
      return { scrollX, scrollY, devicePixelRatio, stage: record('#stage'), canvas: record('#surface-canvas'), reset: record('#reset'), active: document.activeElement?.id,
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
        const name = `${variant}-${capture.rank}-${repeat}.png`;
        const image = await page.locator('#surface-canvas').screenshot({ path: resolve(output, name) });
        capture.image = { path: name, bytes: image.length, sha256: createHash('sha256').update(image).digest('hex') };
        capture.after = await state(); item.captures.push(capture); persist();
      }
    }
    await context.close();
  }
  report.completed = true; persist();
} finally { await browser?.close(); await new Promise(accept => server.close(accept)); persist(); }
