const fs = require('fs');
const path = require('path');
const { chromium, devices } = require('playwright');

// 用浏览器读一个页面的文字：一次导航记一次请求，存下文字与 HTML
const HERE = __dirname;
const LEDGER = path.join(HERE, 'web-log.jsonl');
const BUDGET = 45;

function usedSoFar() {
  if (!fs.existsSync(LEDGER)) return { used: 0, rows: 0 };
  const rows = fs.readFileSync(LEDGER, 'utf8').split('\n').filter((line) => line.trim()).map((line) => JSON.parse(line));
  return { used: rows.reduce((sum, row) => sum + row.counted, 0), rows: rows.length };
}

(async () => {
  const [name, url, purpose] = process.argv.slice(2);
  const { used, rows } = usedSoFar();
  if (used + 1 > BUDGET) {
    console.error(`budget of ${BUDGET} requests is used up (${used}); not sent`);
    process.exit(2);
  }
  const folder = path.join(HERE, 'raw', `${String(rows + 1).padStart(2, '0')}-${name}`);
  fs.mkdirSync(folder, { recursive: false });

  const browser = await chromium.launch({
    executablePath: '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
  });
  const context = await browser.newContext({ ...devices['Pixel 9'] });
  const page = await context.newPage();
  let subRequests = 0;
  page.on('request', () => { subRequests += 1; });
  const row = {
    n: rows + 1, counted: 1, used_after: used + 1,
    time_utc: new Date().toISOString().replace(/\.\d+Z$/, 'Z'),
    method: 'GET (browser navigation, Pixel 9 profile)', url,
    saved: path.relative(HERE, folder), purpose,
  };
  try {
    const response = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
    row.status = response ? response.status() : null;
    // 等正文出现；不点任何东西，不填任何表单
    for (let i = 0; i < 20; i += 1) {
      const length = await page.evaluate(() => (document.body ? document.body.innerText.length : 0)).catch(() => 0);
      if (length > 3000) break;
      await page.waitForTimeout(1000);
    }
    row.final_url = page.url();
    row.title = await page.title();
    const text = await page.evaluate(() => (document.body ? document.body.innerText : ''));
    fs.writeFileSync(path.join(folder, 'text.txt'), text, 'utf8');
    fs.writeFileSync(path.join(folder, 'body'), await page.content(), 'utf8');
    row.text_chars = text.length;
  } catch (error) {
    row.error = String(error).slice(0, 300);
  }
  row.requests_made_by_the_page = subRequests;
  fs.appendFileSync(LEDGER, `${JSON.stringify(row)}\n`, 'utf8');
  console.log(JSON.stringify(row));
  await browser.close();
})();
