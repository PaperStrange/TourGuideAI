// 第二轮：按普通用户路径实际操作各体验，记录每一步耗时、可见文字变化与截图
import { chromium, devices } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const base = 'https://paperstrange.github.io/TourGuideAI/';
// 输出写入已忽略的工作区目录，不进入版本库
const outDir = fileURLToPath(new URL('../../../artifacts/realism-01/hands-on-review/interact/', import.meta.url));
fs.mkdirSync(outDir, { recursive: true });
const log = [];
const note = (s) => { log.push(s); console.log(s); };

async function session(browser, name, url, ctxOpts, steps) {
  const ctx = await browser.newContext(ctxOpts);
  const page = await ctx.newPage();
  const errors = [], notFound = [];
  let bytes = 0;
  page.on('pageerror', e => errors.push(String(e).slice(0, 160)));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text().slice(0, 160)); });
  page.on('response', async r => { if (r.status() >= 400) notFound.push(r.status() + ' ' + r.url()); try { bytes += (await r.body()).length; } catch (_) {} });
  note(`\n##### ${name}`);
  const t0 = Date.now();
  await page.goto(base + url, { waitUntil: 'load', timeout: 60000 });
  note(`loaded in ${Date.now() - t0} ms`);
  let i = 0;
  for (const [label, fn] of steps) {
    const s = Date.now();
    try { const r = await fn(page); note(`[${++i}] ${label}: ${Date.now() - s} ms${r ? ' · ' + r : ''}`); }
    catch (e) { note(`[${++i}] ${label}: FAILED ${e.message.split('\n')[0].slice(0, 160)}`); }
    await page.screenshot({ path: path.join(outDir, `${name}-${String(i).padStart(2, '0')}.png`) }).catch(() => {});
  }
  note(`total bytes ${(bytes / 1e6).toFixed(2)} MB · errors ${errors.length} ${JSON.stringify(errors.slice(0, 4))} · 4xx ${JSON.stringify(notFound.slice(0, 4))}`);
  await ctx.close();
}

const visibleText = (page, sel) => page.locator(sel).first().innerText().then(t => t.replace(/\s+/g, ' ').slice(0, 220));
const desktop = { viewport: { width: 1366, height: 768 }, deviceScaleFactor: 1 };

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.EXPERIENCE_QA_CHROMIUM || undefined, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });

  await session(browser, 'kyoto-surface', 'previews/kyoto-source-review/', desktop, [
    ['click Load the 3D surface and wait for ready', async p => {
      await p.getByRole('button', { name: /Load the 3D surface/ }).click();
      await p.waitForFunction(() => !/Loading|下载|Preparing/i.test(document.querySelector('main')?.innerText.slice(0, 4000) || '') , null, { timeout: 120000 }).catch(() => {});
      await p.waitForTimeout(3000);
      return await visibleText(p, 'main');
    }],
    ['scroll canvas into view', async p => { await p.locator('canvas').first().scrollIntoViewIfNeeded(); await p.waitForTimeout(1500); }],
    ['drag to rotate', async p => {
      const b = await p.locator('canvas').first().boundingBox();
      await p.mouse.move(b.x + b.width / 2, b.y + b.height / 2); await p.mouse.down();
      await p.mouse.move(b.x + b.width / 2 + 200, b.y + b.height / 2, { steps: 15 }); await p.mouse.up();
      await p.waitForTimeout(1500);
    }],
    ['arrow keys + zoom in', async p => { await p.locator('canvas').first().focus().catch(() => {}); for (let k = 0; k < 4; k++) await p.keyboard.press('ArrowRight'); await p.keyboard.press('+'); await p.keyboard.press('+'); await p.waitForTimeout(1500); }],
    ['select Position 70', async p => { await p.locator('select').first().selectOption({ label: 'Position 70' }); await p.waitForTimeout(3000); }],
    ['switch to 中文', async p => { await p.getByRole('button', { name: '中文' }).click(); await p.waitForTimeout(1500); return await visibleText(p, 'h1'); }],
  ]);

  await session(browser, 'kyoto-surface-phone', 'previews/kyoto-source-review/', { ...devices['iPhone 13'] }, [
    ['tap Load the 3D surface', async p => { await p.getByRole('button', { name: /Load the 3D surface/ }).tap(); await p.waitForTimeout(25000); await p.locator('canvas').first().scrollIntoViewIfNeeded(); }],
  ]);

  await session(browser, 'six-sight-walk', 'previews/shijo-east-c13/', desktop, [
    ['click Enter the six-sight walk', async p => {
      const [np] = await Promise.all([p.context().waitForEvent('page', { timeout: 5000 }).catch(() => null), p.getByText(/Enter the six-sight walk/).click()]);
      const tgt = np || p; await tgt.waitForLoadState('load'); await tgt.waitForTimeout(15000);
      if (np) { await p.goto(np.url()); await p.waitForTimeout(15000); }
      return p.url() + ' · ' + (await visibleText(p, 'body'));
    }],
    ['list controls', async p => (await p.locator('button').allInnerTexts()).map(t => t.trim()).filter(Boolean).slice(0, 30).join(' | ')],
    ['hold W / ArrowUp to walk 3 s', async p => { await p.locator('canvas').first().click({ position: { x: 300, y: 300 } }).catch(() => {}); await p.keyboard.down('ArrowUp'); await p.waitForTimeout(3000); await p.keyboard.up('ArrowUp'); await p.waitForTimeout(1500); }],
    ['choose next sight in route panel', async p => { const b = p.getByRole('button', { name: /Nishiki|錦/ }).first(); await b.click(); await p.waitForTimeout(8000); return await visibleText(p, 'body'); }],
    ['night mode', async p => { await p.getByRole('button', { name: /Night|夜/ }).first().click(); await p.waitForTimeout(4000); }],
  ]);

  await session(browser, 'home', '', desktop, [
    ['scroll to street preview', async p => { await p.locator('canvas').first().scrollIntoViewIfNeeded(); await p.waitForTimeout(3000); }],
    ['click pavement to walk', async p => { const b = await p.locator('canvas').first().boundingBox(); await p.mouse.click(b.x + b.width * 0.5, b.y + b.height * 0.85); await p.waitForTimeout(4000); }],
    ['Look closer', async p => { await p.getByRole('button', { name: /Look closer/ }).click(); await p.waitForTimeout(3000); return await visibleText(p, 'body'); }],
    ['Keep this place', async p => { await p.getByRole('button', { name: /Keep this place/ }).click(); await p.waitForTimeout(2000); const d = p.locator('dialog[open], [role=dialog]'); return (await d.count()) ? await d.first().innerText() : 'no dialog'; }],
    ['search "Osaka"', async p => { await p.keyboard.press('Escape'); await p.getByPlaceholder(/landmark/).fill('Osaka Castle'); await p.getByRole('button', { name: 'Find a place' }).click(); await p.waitForTimeout(5000); return await visibleText(p, 'main'); }],
    ['Plan together', async p => { await p.getByRole('button', { name: 'Plan together' }).click(); await p.waitForTimeout(3000); return await visibleText(p, 'main'); }],
  ]);

  await session(browser, 'perspective', 'perspective.html', desktop, [
    ['Begin this little journey', async p => { await p.getByText(/Begin this little journey/).click(); await p.waitForTimeout(12000); return p.url() + ' · ' + (await visibleText(p, 'body')); }],
  ]);

  await browser.close();
  fs.writeFileSync(path.join(outDir, 'log.txt'), log.join('\n'));
})();
