// 复现“周边地点无法加载”：记录搜索后发往 Wikipedia/Photon 的实际请求与响应
import { chromium } from 'playwright';
const base = 'https://paperstrange.github.io/TourGuideAI/';
const place = process.argv[2] || 'Osaka Castle';
const pick = process.argv[3] || 'Osaka Castle Park';

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.EXPERIENCE_QA_CHROMIUM || undefined, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const ctx = await browser.newContext({ viewport: { width: 1366, height: 768 }, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  p.on('requestfailed', r => { if (!/paperstrange\.github\.io\/TourGuideAI/.test(r.url())) console.log('FAILED', r.failure()?.errorText, r.url().slice(0, 200)); });
  p.on('response', async r => {
    const u = r.url();
    if (/wikipedia|photon|wikidata|overpass/.test(u)) {
      let body = ''; try { body = (await r.text()).slice(0, 160).replace(/\s+/g, ' '); } catch (_) {}
      console.log(r.status(), r.request().method(), u.slice(0, 220), '\n   ', body);
    }
  });
  p.on('console', m => { if (m.type() === 'error' && /wikipedia/.test(m.text())) console.log('console.error', m.text().slice(-260)); });
  await p.goto(base, { waitUntil: 'load' });
  await p.getByPlaceholder(/landmark/).fill(place);
  await p.getByRole('button', { name: 'Find a place' }).click();
  await p.waitForTimeout(4000);
  await p.getByText(pick, { exact: true }).first().click();
  await p.waitForTimeout(12000);
  const status = await p.locator('main').innerText();
  const m = status.match(/(Nearby places could not load[^\n]*|No nearby places[^\n]*|A little of each[^\n]*)/);
  console.log('\nUI:', m ? m[0] : '(no routes message found)');
  await browser.close();
})();
