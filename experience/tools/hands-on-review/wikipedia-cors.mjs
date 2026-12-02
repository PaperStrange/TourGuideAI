// 同一请求改用普通桌面浏览器 UA，判断是否为 headless UA 被拒
import { chromium } from 'playwright';
const SIMPLE = 'https://en.wikipedia.org/w/api.php?action=query&meta=siteinfo&format=json&origin=*';
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.EXPERIENCE_QA_CHROMIUM || undefined });
  for (const ua of [undefined, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36']) {
    const p = await (await browser.newContext(ua ? { userAgent: ua } : {})).newPage();
    await p.goto('https://paperstrange.github.io/TourGuideAI/journey.html', { waitUntil: 'load' });
    const r = await p.evaluate(async u => { try { const r = await fetch(u); return r.status + ' ' + (await r.text()).slice(0, 60); } catch (e) { return 'THROWN ' + e.message; } }, SIMPLE);
    const direct = await p.goto(SIMPLE).then(x => x.status() + ' ' + JSON.stringify(x.headers()['access-control-allow-origin'] || null)).catch(e => 'nav error ' + e.message.slice(0, 80));
    console.log(ua ? 'desktop UA ' : 'headless UA', '| fetch:', r, '| direct navigation:', direct);
  }
  await browser.close();
})();
