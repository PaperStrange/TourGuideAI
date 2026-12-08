// R27-D：在同一浏览器、同一视口下，加载指定包的三维表面，并在四个拍摄位置各截取一帧画布。
// 用法（在 experience/ 下运行）：node tools/connector-surface-lossless/capture-views.mjs PACKAGE_DIR OUTPUT_DIR
// 浏览器路径取 EXPERIENCE_QA_CHROMIUM；输出只写入给定目录（应位于已忽略的 artifacts/ 下）。
import { chromium } from 'playwright';
import { readFileSync, existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { resolve, join, extname } from 'node:path';

const [packageArgument, outputArgument] = process.argv.slice(2);
if (!packageArgument || !outputArgument) {
  console.error('Usage: capture-views.mjs PACKAGE_DIR OUTPUT_DIR');
  process.exit(2);
}
const root = resolve(packageArgument);
const output = resolve(outputArgument);
mkdirSync(output, { recursive: true });
const manifest = JSON.parse(readFileSync(join(root, 'package-manifest.json'), 'utf8'));
const data = JSON.parse(readFileSync(join(root, manifest.dataPath), 'utf8'));
const origin = 'http://127.0.0.1:4192';
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.jpg': 'image/jpeg',
  '.png': 'image/png', '.webp': 'image/webp', '.gz': 'application/gzip', '.bin': 'application/octet-stream' };

const browser = await chromium.launch({ executablePath: process.env.EXPERIENCE_QA_CHROMIUM || undefined,
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const results = [];
try {
  const context = await browser.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
  await context.route('**/*', async route => {
    const url = new URL(route.request().url());
    if (url.origin !== origin) return route.abort('blockedbyclient');
    const path = decodeURIComponent(url.pathname === '/' ? '/index.html' : url.pathname).slice(1);
    const file = join(root, path);
    if (!existsSync(file)) return route.fulfill({ status: 404, body: 'missing' });
    return route.fulfill({ status: 200, contentType: mime[extname(file)] || 'application/octet-stream', body: readFileSync(file) });
  });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.goto(`${origin}/index.html?lang=en`, { waitUntil: 'domcontentloaded' });
  await page.click('#load-surface');
  await page.waitForFunction(() => document.documentElement.dataset.surfaceReady === 'true', null, { timeout: 180000 });
  for (const view of data.views) {
    // 选择拍摄位置后等待新帧绘制完成，再截取画布
    const before = Number(await page.evaluate(() => document.documentElement.dataset.surfaceFrame || 0));
    await page.selectOption('#view', view.id);
    await page.waitForFunction(previous => Number(document.documentElement.dataset.surfaceFrame || 0) > previous, before, { timeout: 60000 }).catch(() => {});
    await page.waitForTimeout(1500);
    const canvas = page.locator('#surface-canvas');
    await canvas.scrollIntoViewIfNeeded();
    const file = join(output, `view-${view.id}.png`);
    await canvas.screenshot({ path: file });
    results.push({ viewId: view.id, referenceImage: view.referenceImage, file: `view-${view.id}.png` });
  }
  // 近景：回到第三个拍摄位置（rank-70，短评 A 所指的楼），用键盘放大后再截取，检查纹理细节差异
  const closeView = data.views[2];
  await page.selectOption('#view', closeView.id);
  await page.waitForTimeout(2500);
  await page.locator('#surface-canvas').focus();
  for (let step = 0; step < 10; step++) await page.keyboard.press('+');
  await page.waitForTimeout(2000);
  await page.locator('#surface-canvas').screenshot({ path: join(output, `closeup-${closeView.id}.png`) });
  results.push({ viewId: `closeup-${closeView.id}`, referenceImage: closeView.referenceImage, file: `closeup-${closeView.id}.png` });
  writeFileSync(join(output, 'capture.json'), JSON.stringify({ package: packageArgument, modelBytes: data.model.bytes,
    certificate: data.model.opaqueCertificate.containerSha256, views: results, pageErrors: errors }, null, 2) + '\n');
  console.log(JSON.stringify({ views: results.length, pageErrors: errors.length }));
} finally {
  await browser.close();
}
