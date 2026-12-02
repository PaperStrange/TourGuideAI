// 针对预发布审查发现 4–6 的聚焦检查：在本地包上制造竞态与失败，确认查看器的处理方式。
// 用法：node experience/tools/connector-surface-release-qa/race-checks.mjs PACKAGE_DIR OUTPUT_JSON
// 浏览器路径取 EXPERIENCE_QA_CHROMIUM，未设置时使用 Playwright 自带浏览器。
import { chromium } from 'playwright';
import { readFileSync, existsSync, writeFileSync, mkdirSync } from 'node:fs';
import { resolve, join, extname, dirname } from 'node:path';

const [packageArgument, outputArgument] = process.argv.slice(2);
if (!packageArgument || !outputArgument) {
  console.error('Usage: race-checks.mjs PACKAGE_DIR OUTPUT_JSON');
  process.exit(2);
}
const root = resolve(packageArgument);
const manifest = JSON.parse(readFileSync(join(root, 'package-manifest.json'), 'utf8'));
const data = JSON.parse(readFileSync(join(root, manifest.dataPath), 'utf8'));
const origin = 'http://127.0.0.1:4191';
const entry = `${origin}/index.html?lang=en`;
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.jpg': 'image/jpeg',
  '.png': 'image/png', '.webp': 'image/webp', '.gz': 'application/gzip', '.bin': 'application/octet-stream', '.glb': 'model/gltf-binary' };
const wait = ms => new Promise(done => setTimeout(done, ms));
const checks = [];
function check(id, pass, evidence) { checks.push({ id, pass: Boolean(pass), evidence }); console.log(`${pass ? 'PASS' : 'FAIL'} ${id}`); }

// 以包目录作为站点根目录；overrides 可对指定路径延迟或返回失败
async function open(browser, overrides = {}) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
  const errors = [];
  await context.route('**/*', async route => {
    const url = new URL(route.request().url());
    if (url.origin !== origin) return route.abort('blockedbyclient');
    const path = decodeURIComponent(url.pathname === '/' ? '/index.html' : url.pathname).slice(1);
    const rule = Object.entries(overrides).find(([suffix]) => path.endsWith(suffix))?.[1];
    if (rule?.delay) await wait(rule.delay);
    const file = join(root, path);
    if (rule?.status || !existsSync(file)) return route.fulfill({ status: rule?.status ?? 404, body: 'race-check fixture' });
    return route.fulfill({ status: 200, contentType: mime[extname(file)] || 'application/octet-stream', body: readFileSync(file) });
  });
  const page = await context.newPage();
  page.on('pageerror', error => errors.push(error.message));
  await page.goto(entry, { waitUntil: 'domcontentloaded' });
  return { context, page, errors };
}

const browser = await chromium.launch({ executablePath: process.env.EXPERIENCE_QA_CHROMIUM || undefined,
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const [first, second, third] = data.views;
// 每个场景独立记录失败，旧版本查看器超时也不会中断其余场景
async function scenario(id, run) {
  try { await run(); } catch (error) { check(id, false, { error: error.message.split('\n')[0] }); }
  finally { for (const context of browser.contexts()) await context.close(); }
}
try {
  // 发现 6：启动数据不可用时应显示明确的失败状态
  await scenario('missing-surface-data-shows-a-visible-message', async () => {
    const { page } = await open(browser, { [manifest.dataPath.split('/').pop()]: { status: 404 } });
    await page.waitForTimeout(2000);
    const status = await page.evaluate(() => ({ hidden: document.querySelector('#loading')?.hidden, text: document.querySelector('#loading')?.textContent || '' }));
    check('missing-surface-data-shows-a-visible-message', status.hidden === false && /could not be loaded/.test(status.text), status);
  });
  // 发现 5：被取代且失败的旧照片请求，不得在新照片上显示错误
  await scenario('superseded-failed-photo-does-not-flag-the-newer-photo', async () => {
    const { page, errors } = await open(browser, { [second.referenceImage]: { delay: 1500, status: 404 } });
    await page.waitForFunction(() => document.querySelector('#view')?.options.length > 0);
    await page.selectOption('#view', second.id);
    await page.selectOption('#view', third.id);
    await page.waitForTimeout(3000);
    const state = await page.evaluate(() => ({ view: document.querySelector('#view').value, loadingHidden: document.querySelector('#loading').hidden,
      retryHidden: document.querySelector('#retry-photo').hidden, photo: document.querySelector('#source-photo').getAttribute('src') }));
    check('superseded-failed-photo-does-not-flag-the-newer-photo', state.view === third.id && state.loadingHidden && state.retryHidden
      && state.photo === third.referenceImage && errors.length === 0, { ...state, errors });
  });
  // 发现 4：表面加载期间切换到一个会失败的位置，已加载的表面与控制仍然可用
  await scenario('view-change-during-load-keeps-surface-and-controls', async () => {
    const { page, errors } = await open(browser, { [second.referenceImage]: { delay: 2500, status: 404 } });
    await page.waitForFunction(() => document.querySelector('#view')?.options.length > 0);
    await page.click('#load-surface');
    await page.selectOption('#view', second.id);
    await page.waitForFunction(() => document.documentElement.dataset.surfaceReady === 'true', null, { timeout: 120000 });
    await page.waitForTimeout(3000);
    const before = Number(await page.evaluate(() => document.documentElement.dataset.surfaceFrame || 0));
    await page.click('#turn-left');
    await page.waitForTimeout(500);
    const after = Number(await page.evaluate(() => document.documentElement.dataset.surfaceFrame || 0));
    const state = await page.evaluate(() => ({ controlsHidden: document.querySelector('#controls').hidden, view: document.querySelector('#view').value }));
    check('view-change-during-load-keeps-surface-and-controls', after > before && !state.controlsHidden
      && state.view === first.id && errors.length === 0, { before, after, ...state, errors });
  });
} finally {
  await browser.close();
}
mkdirSync(dirname(resolve(outputArgument)), { recursive: true });
writeFileSync(resolve(outputArgument), JSON.stringify({ schemaVersion: 1, package: manifest.dataPath, checks,
  limitations: ['Software-rendered Chromium; behaviour only, not device performance.'] }, null, 2) + '\n');
process.exitCode = checks.every(item => item.pass) ? 0 : 1;
