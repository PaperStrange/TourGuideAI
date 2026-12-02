// 第三轮：核对 perspective 两种变体的完整流程，以及搜索结果点开后的体验
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
// 输出写入已忽略的工作区目录，不进入版本库
const out = fileURLToPath(new URL('../../../artifacts/realism-01/hands-on-review/interact/', import.meta.url));
fs.mkdirSync(out, { recursive: true });
const base = 'https://paperstrange.github.io/TourGuideAI/';

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.EXPERIENCE_QA_CHROMIUM || undefined, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const ctx = await browser.newContext({ viewport: { width: 1366, height: 768 }, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  const txt = async () => (await p.locator('main, body').first().innerText()).replace(/\s+/g, ' ');

  await p.goto(base + 'perspective.html', { waitUntil: 'load' });
  await p.getByRole('button', { name: 'Map & story' }).first().click().catch(e => console.log('map&story click', e.message.split('\n')[0]));
  await p.getByText(/Begin this little journey/).click();
  await p.waitForTimeout(6000);
  await p.screenshot({ path: path.join(out, 'perspective-story-01.png') });
  await p.getByRole('button', { name: /studio.s thought/i }).first().click().catch(e => console.log('thought', e.message.split('\n')[0]));
  await p.waitForTimeout(1500);
  await p.screenshot({ path: path.join(out, 'perspective-story-02.png') });
  console.log('STORY:', (await txt()).slice(0, 1500));

  await p.goto(base + 'perspective.html?lang=en', { waitUntil: 'load' });
  await p.getByRole('button', { name: 'Walk & look' }).first().click().catch(() => {});
  await p.getByText(/Begin this little journey/).click();
  await p.waitForTimeout(10000);
  await p.getByRole('button', { name: /studio.s thought/i }).first().click().catch(e => console.log('thought3d', e.message.split('\n')[0]));
  await p.waitForTimeout(2000);
  await p.screenshot({ path: path.join(out, 'perspective-walk-02.png') });
  console.log('\nWALK:', (await txt()).slice(0, 1200));

  await p.goto(base, { waitUntil: 'load' });
  await p.getByPlaceholder(/landmark/).fill('Osaka Castle');
  await p.getByRole('button', { name: 'Find a place' }).click();
  await p.waitForTimeout(4000);
  await p.getByText('Osaka Castle Park').first().click();
  await p.waitForTimeout(8000);
  await p.screenshot({ path: path.join(out, 'search-result.png') });
  console.log('\nSEARCH RESULT:', p.url(), (await txt()).slice(0, 900));
  await browser.close();
})();
