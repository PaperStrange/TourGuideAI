const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');
const { chromium, devices } = require('playwright');

const here = __dirname;
const picturePath = path.join(here, 'stretch-choice.png');
const resultPath = path.join(here, 'phone-check.json');
const proof = JSON.parse(fs.readFileSync(path.join(here, 'layout-proof.json'), 'utf8'));

// 临时文件只写进 TMPDIR 指向的项目临时目录，不碰系统临时目录
const scratch = process.env.TMPDIR;
if (!scratch || scratch === '/tmp' || scratch.startsWith('/tmp/')) {
  throw new Error('set TMPDIR to the project scratch folder before running');
}
const shotFolder = path.join(scratch, 'step2-phone-shots');
fs.mkdirSync(shotFolder, { recursive: true });

const pictureUrl = pathToFileURL(picturePath).href;
const profile = devices['Pixel 9'];

function round(value, places) {
  const factor = 10 ** places;
  return Math.round(value * factor) / factor;
}

// 模拟私有页面把图片放进网页的两种放法：贴边，或左右各留 16 像素
function wrapperPage(sidePadding) {
  return [
    '<!doctype html><html><head><meta charset="utf-8">',
    '<meta name="viewport" content="width=device-width, initial-scale=1">',
    `<style>html,body{margin:0;background:#fff}body{padding:0 ${sidePadding}px}img{display:block;width:100%;height:auto}</style>`,
    `</head><body><img src="${pictureUrl}" alt="stretch choice"></body></html>`,
  ].join('\n');
}

async function settle(page) {
  await page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))));
}

async function measure(page) {
  return page.evaluate(() => {
    const image = document.images[0];
    const box = image.getBoundingClientRect();
    return {
      viewport_css: [window.innerWidth, window.innerHeight],
      device_pixel_ratio: window.devicePixelRatio,
      visual_viewport: {
        width: window.visualViewport.width,
        height: window.visualViewport.height,
        scale: window.visualViewport.scale,
      },
      image_natural_px: [image.naturalWidth, image.naturalHeight],
      image_shown_css: [box.width, box.height],
      page_scroll_css: [document.documentElement.scrollWidth, document.documentElement.scrollHeight],
    };
  });
}

async function run() {
  const browser = await chromium.launch({
    executablePath: '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
  });
  const context = await browser.newContext({ ...profile });
  const cases = [
    { name: 'picture opened by itself', url: pictureUrl, shots: true },
    { name: 'picture in a page, edge to edge', html: wrapperPage(0), shots: true },
    { name: 'picture in a page with 16 px kept free at each side', html: wrapperPage(16), shots: false },
  ];
  const results = [];
  const scratchFiles = [];
  for (const [index, entry] of cases.entries()) {
    const page = await context.newPage();
    let url = entry.url;
    if (entry.html) {
      const file = path.join(shotFolder, `wrapper-${index}.html`);
      fs.writeFileSync(file, entry.html);
      scratchFiles.push(file);
      url = pathToFileURL(file).href;
    }
    await page.goto(url);
    await page.waitForFunction(
      () => document.images.length > 0 && document.images[0].complete && document.images[0].naturalWidth > 0,
    );
    await settle(page);
    const seen = await measure(page);
    // 图片上的一个像素，在屏幕上占多少个物理像素
    const perPicturePixel =
      (seen.image_shown_css[0] / seen.image_natural_px[0]) * seen.device_pixel_ratio * seen.visual_viewport.scale;
    const row = {
      case: entry.name,
      ...seen,
      screen_pixels_per_picture_pixel: round(perPicturePixel, 4),
      smallest_text_on_screen_px: round(proof.smallest_text_px * perPicturePixel, 2),
      smallest_text_on_screen_css_px: round((proof.smallest_text_px * perPicturePixel) / seen.device_pixel_ratio, 2),
      // 可见区域用 visualViewport 量：单独打开图片时浏览器会整体缩小页面，布局宽度不等于屏幕宽度
      picture_fills_the_width: Math.abs(seen.image_shown_css[0] - seen.visual_viewport.width) < 0.5,
      sideways_scroll_needed: seen.page_scroll_css[0] > seen.visual_viewport.width + 0.5,
      screens_to_scroll: round(seen.image_shown_css[1] / seen.visual_viewport.height, 2),
      shots: [],
    };
    if (entry.shots) {
      const furthest = Math.max(0, seen.page_scroll_css[1] - seen.visual_viewport.height);
      for (const [number, share] of [0, 0.5, 1].entries()) {
        await page.evaluate((y) => window.scrollTo(0, y), Math.round(furthest * share));
        await settle(page);
        const place = await page.evaluate(() => {
          const box = document.images[0].getBoundingClientRect();
          return { scroll_y_css: window.scrollY, image_top_in_view_css: box.top, image_left_in_view_css: box.left };
        });
        const file = path.join(shotFolder, `case${index}-shot${number}.png`);
        await page.screenshot({ path: file });
        scratchFiles.push(file);
        row.shots.push({ file, ...place });
      }
    }
    results.push(row);
    await page.close();
  }
  const browserVersion = browser.version();
  await browser.close();

  const report = {
    what: 'How the picture is laid out in a phone-sized browser. Numbers only: nobody looked at a screenshot.',
    limits: [
      'This is a desktop browser build told to behave like the phone, not the phone itself.',
      'It renders in software, so it says nothing about speed on the real phone.',
      'It does not show how a chat app, a gallery or a file viewer would show the picture.',
    ],
    picture: { file: path.basename(picturePath), width_px: proof.picture.width_px, height_px: proof.picture.height_px, sha256: proof.picture.sha256 },
    device_profile: {
      name: 'Pixel 9',
      viewport_css: [profile.viewport.width, profile.viewport.height],
      device_scale_factor: profile.deviceScaleFactor,
      is_mobile: profile.isMobile,
      has_touch: profile.hasTouch,
    },
    browser_version: browserVersion,
    cases: results,
    scratch_files: scratchFiles,
    pixel_comparison: 'not run yet: run compare_phone_shots.py',
  };
  fs.writeFileSync(resultPath, `${JSON.stringify(report, null, 1)}\n`);
  for (const row of results) {
    console.log(
      `${row.case}: shown ${row.image_shown_css.join(' x ')} css px, scale ${row.visual_viewport.scale}, ` +
        `${row.screen_pixels_per_picture_pixel} screen px per picture px, smallest text ${row.smallest_text_on_screen_px} px, ` +
        `fills width ${row.picture_fills_the_width}, sideways scroll ${row.sideways_scroll_needed}, screens ${row.screens_to_scroll}`,
    );
  }
}

run().catch((error) => {
  console.error(error);
  process.exit(1);
});
