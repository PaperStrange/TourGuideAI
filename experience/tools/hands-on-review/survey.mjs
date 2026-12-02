// 首轮巡览：逐页打开公开站点，记录加载耗时、传输字节、控制台错误与可见按钮，并截图
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const base = 'https://paperstrange.github.io/TourGuideAI/';
const pages = process.argv.slice(2).length ? process.argv.slice(2) : [
  '', 'previews/kyoto-source-review/', 'previews/realism-01/', 'previews/shijo-east-c13/',
  'travel.html', 'perspective.html', 'walk.html', 'journey.html', 'comparison.html',
];
// 输出写入已忽略的工作区目录，不进入版本库
const outDir = fileURLToPath(new URL('../../../artifacts/realism-01/hands-on-review/', import.meta.url));
fs.mkdirSync(outDir, { recursive: true });

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.EXPERIENCE_QA_CHROMIUM || undefined, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const results = [];
  for (const p of pages) {
    const ctx = await browser.newContext({ viewport: { width: 1366, height: 768 }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    const errors = [];
    let bytes = 0, requests = 0, failed = 0;
    page.on('console', m => { if (m.type() === 'error') errors.push(m.text().slice(0, 200)); });
    page.on('pageerror', e => errors.push('pageerror: ' + String(e).slice(0, 200)));
    page.on('requestfailed', () => failed++);
    page.on('response', async r => { requests++; try { const b = await r.body(); bytes += b.length; } catch (_) {} });
    const t0 = Date.now();
    let status = 'ok';
    try {
      await page.goto(base + p, { waitUntil: 'load', timeout: 60000 });
      await page.waitForTimeout(4000);
    } catch (e) { status = 'error: ' + e.message.slice(0, 120); }
    const loadMs = Date.now() - t0;
    const info = await page.evaluate(() => ({
      title: document.title,
      lang: document.documentElement.lang,
      buttons: [...document.querySelectorAll('button, a[role=button], [role=tab]')]
        .filter(b => b.offsetParent !== null).map(b => (b.innerText || b.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ')).filter(Boolean).slice(0, 40),
      links: [...document.querySelectorAll('a[href]')].filter(a => a.offsetParent !== null).length,
      text: document.body.innerText.replace(/\s+/g, ' ').slice(0, 600),
      canvases: document.querySelectorAll('canvas').length,
    })).catch(e => ({ error: String(e) }));
    const name = (p || 'home').replace(/[\/.]+/g, '_').replace(/_+$/, '');
    await page.screenshot({ path: path.join(outDir, name + '.png') }).catch(() => {});
    results.push({ page: p, status, loadMs, bytes, requests, failed, errors: errors.slice(0, 8), ...info });
    await ctx.close();
  }
  await browser.close();
  fs.writeFileSync(path.join(outDir, 'survey.json'), JSON.stringify(results, null, 2));
  for (const r of results) {
    console.log(`\n=== /${r.page} [${r.status}] ${r.loadMs} ms, ${(r.bytes / 1e6).toFixed(2)} MB, ${r.requests} req, ${r.failed} failed, canvases=${r.canvases}`);
    console.log('title:', r.title, '| lang:', r.lang, '| links:', r.links);
    console.log('buttons:', JSON.stringify(r.buttons));
    console.log('text:', r.text);
    if (r.errors.length) console.log('errors:', r.errors);
  }
})();
