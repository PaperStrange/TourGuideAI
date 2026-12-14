// 按修订后的主持脚本（D24）把测试页完整走一遍：三种参与者配置、两种形式，只在本地构建上运行，不发布。
// 这是脚本化的走查，用来确认流程与三个必修问题；它不代表真人的感受或偏好。
import { chromium, devices } from 'playwright';
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { text } from '../../src/perspective/copy.js';
import { MOMENTS } from '../../src/content/perspectives.js';

const [origin, outArg] = process.argv.slice(2);
if (!origin || !outArg) {
  console.error('Usage: node tools/session-walkthrough/walkthrough.mjs <origin> <output-dir>');
  process.exit(2);
}
const output = resolve(outArg);
mkdirSync(output, { recursive: true });
const arrivalTimeout = Number(process.env.WALKTHROUGH_ARRIVAL_TIMEOUT || 300000);
const key = 'tourguideai:perspective:v1';
const sha = value => createHash('sha256').update(value).digest('hex');
const report = { origin, startedAt: null, finishedAt: null, browser: null, profiles: [], checks: [], screenshots: [], downloads: [] };
const save = () => writeFileSync(join(output, 'walkthrough.json'), JSON.stringify(report, null, 2) + '\n');
function check(profile, id, pass, detail = {}) {
  report.checks.push({ profile, id, pass: Boolean(pass), detail });
  console.log(`${pass ? 'PASS' : 'FAIL'} ${profile} ${id}`);
  save();
}

// 三种参与者配置，对应协议的轮换顺序与两种回答
const profiles = [
  { id: 'p-sim1', label: 'EN desktop, walk first, continues', locale: 'en', first: 'walk', second: 'story', offer: 'continue',
    context: { viewport: { width: 1440, height: 900 } } },
  { id: 'p-sim2', label: 'EN laptop, story first, finishes here', locale: 'en', first: 'story', second: 'walk', offer: 'finish',
    context: { viewport: { width: 1280, height: 800 } } },
  { id: 'p-sim3', label: 'ZH phone (Pixel 7), walk first, continues', locale: 'zh', first: 'walk', second: 'story', offer: 'continue',
    context: { ...devices['Pixel 7'] } },
];

async function press(page, selector) {
  const target = page.locator(selector);
  if (page.__touch) await target.tap(); else await target.click();
}
async function shot(page, profile, name) {
  const path = join(output, `${profile.id}-${name}.png`);
  await page.screenshot({ path });
  report.screenshots.push({ profile: profile.id, name, file: `${profile.id}-${name}.png`, bytes: readFileSync(path).length, sha256: sha(readFileSync(path)) });
  save();
}
async function stored(page) { return page.evaluate(storageKey => JSON.parse(localStorage.getItem(storageKey) || 'null'), key); }
async function noOverflow(page) { return page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1); }
// 记录状态提示（#status）出现过的文字，用于确认到达观察点时有提示
async function watchStatus(page) {
  await page.evaluate(() => {
    window.__walkthroughStatus = [];
    const status = document.querySelector('#status');
    new MutationObserver(() => { if (status.textContent) window.__walkthroughStatus.push(status.textContent); })
      .observe(status, { childList: true, characterData: true, subtree: true });
  });
}
async function waitArrival(page) {
  const start = Date.now();
  while (Date.now() - start < arrivalTimeout) {
    if (await page.locator('#reveal').isHidden() || await page.locator('#reveal').isEnabled()) return Date.now() - start;
    await page.waitForTimeout(2000);
  }
  throw Error('Arrival at the viewpoint exceeded the walkthrough allowance');
}
async function buttonTexts(page) {
  return page.evaluate(() => [...document.querySelectorAll('button, a')].map(node => node.textContent.replace(/[→↗]/g, '').trim()).filter(Boolean));
}

// 打开一种形式直到短评与“关于这个地方”，返回观察记录
async function openFirstMoment(page, profile, arm, label) {
  const ct = (name, vars) => text(profile.locale, name, vars);
  const timing = { start: Date.now() };
  await page.locator('#begin').waitFor();
  check(profile.id, `${label}-landing-names-the-ai-guide`, await page.locator('.author-label').first().innerText() === ct('sampleAuthor')
    && !/studio|工作室|团队/i.test(await page.locator('body').innerText()));
  check(profile.id, `${label}-landing-preselects-${arm}`, await page.locator(`#mode-${arm}`).getAttribute('aria-pressed') === 'true'
    && await page.locator('#begin span').first().innerText() === ct('begin'));
  await watchStatus(page);
  await press(page, '#begin');
  await page.locator('#note').waitFor();
  // 未接受提议前只显示序号“01”，不显示总数
  check(profile.id, `${label}-starts-with-one-moment`, await page.locator('#moment-number').innerText() === '01'
    && await page.locator('.moment-tabs li:not([hidden])').count() === 1);
  const alreadyRevealed = await page.locator('#reveal').isHidden();
  if (arm === 'walk' && !alreadyRevealed) {
    const locked = { disabled: await page.locator('#reveal').isDisabled(), hint: await page.locator('#reveal-hint').isVisible() ? await page.locator('#reveal-hint').innerText() : null };
    check(profile.id, `${label}-mf3-locked-note-has-a-visible-reason`, locked.disabled
      && ['revealLoading', 'revealOnTheWay', 'revealAway'].some(name => ct(name) === locked.hint), locked);
    await shot(page, profile, `${label}-locked-note`);
    timing.arrivalMs = await waitArrival(page);
    const log = await page.evaluate(() => window.__walkthroughStatus);
    check(profile.id, `${label}-mf3-arrival-is-announced-and-hint-clears`, log.includes(ct('revealReady'))
      && await page.locator('#reveal-hint').isHidden(), { log, arrivalMs: timing.arrivalMs });
    if (!page.__touch) {
      // 鼠标滚轮停在三维画面上：页面应当滚动，街景不缩放
      await page.evaluate(() => window.scrollTo(0, 0));
      const box = await page.locator('#live-stage canvas').boundingBox();
      await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
      const before = await page.evaluate(() => JSON.stringify([...document.querySelectorAll('#live-stage canvas')].map(node => node.getAttribute('aria-label'))));
      await page.mouse.wheel(0, 400); await page.waitForTimeout(800);
      const scrolled = { scrollY: await page.evaluate(() => scrollY), log: await page.evaluate(() => window.__walkthroughStatus) };
      check(profile.id, `${label}-scroll-over-the-3d-view-moves-the-page`, scrolled.scrollY > 0 && scrolled.log.includes(ct('zoomHint')), { ...scrolled, before });
      await page.evaluate(() => window.scrollTo(0, 0));
    }
  } else if (arm === 'story') {
    check(profile.id, `${label}-story-note-is-available-at-once-and-labelled-illustration`, (alreadyRevealed || await page.locator('#reveal').isEnabled())
      && await page.locator('#reveal-hint').isHidden() && await page.locator('#scene-badge').innerText() === ct('illustrated'));
  }
  if (alreadyRevealed) check(profile.id, `${label}-observed-note-already-open-from-the-first-version`, true, { note: 'Protocol step 5: record it, do not explain it.' });
  else await press(page, '#reveal');
  await page.locator('#remark summary').click();
  const fact = await page.locator('#moment-fact').innerText();
  check(profile.id, `${label}-mf1-about-this-place-makes-no-photograph-claim`,
    !/photograph shows|照片中可以看到/.test(fact) && fact === MOMENTS[0].fact[profile.locale], { fact });
  check(profile.id, `${label}-remark-is-the-approved-text`, await page.locator('#moment-remark').innerText() === MOMENTS[0].remark[profile.locale]);
  await shot(page, profile, `${label}-note-and-sources`);
  check(profile.id, `${label}-no-horizontal-overflow`, await noOverflow(page));
  return timing;
}

async function saveReflection(page, profile, arm, label, score) {
  const ct = (name, vars) => text(profile.locale, name, vars);
  const form = { visible: await page.locator('#reflection').isVisible(), score: await page.locator('#feedback-score').inputValue(),
    note: await page.locator('#feedback-note').inputValue(), arm: await page.locator('#reflection-arm').innerText() };
  check(profile.id, `${label}-mf2-reflection-starts-empty-and-names-its-version`, form.visible && form.score === '' && form.note === ''
    && form.arm === ct('reflectionFor', { mode: ct(arm === 'story' ? 'modeStory' : 'modeWalk') }), form);
  await page.locator('#feedback-score').selectOption(String(score));
  await page.locator('#feedback-note').fill(`AUTOMATED WALKTHROUGH FIXTURE · ${profile.id} · ${arm} · not a human answer`);
  await press(page, '#save-feedback');
  await shot(page, profile, `${label}-reflection`);
}

async function runProfile(browser, profile) {
  const ct = (name, vars) => text(profile.locale, name, vars);
  // 协议的主持人清单：每位参与者用全新的隐私窗口，这里用全新的浏览器上下文
  const context = await browser.newContext({ ...profile.context, acceptDownloads: true });
  const page = await context.newPage();
  page.__touch = Boolean(profile.context.hasTouch);
  const consoleErrors = [], failedRequests = [];
  page.on('console', message => { if (message.type() === 'error') consoleErrors.push(message.text()); });
  page.on('response', response => { if (response.status() >= 400) failedRequests.push(`${response.status()} ${new URL(response.url()).pathname}`); });
  const summary = { id: profile.id, label: profile.label, arms: {} };
  report.profiles.push(summary);

  // 第一种形式：自由浏览、提议、结束后打开感受
  await page.goto(`${origin}/perspective.html?lang=${profile.locale}&mode=${profile.first}`);
  const firstTiming = await openFirstMoment(page, profile, profile.first, 'first');
  const glossary = await buttonTexts(page);
  // 协议按钮对照表里的名字必须与页面上的按钮文字一致（G8）
  const expected = ['frameView', 'saveNote', 'stop', 'reset', 'continueWalk'];
  if (profile.first === 'walk') expected.push('walkHere', 'lookHere', 'resetView');
  const glossaryMissing = expected.filter(name => !glossary.includes(ct(name)));
  check(profile.id, 'glossary-button-names-match-the-page', glossaryMissing.length === 0, { glossaryMissing });
  await press(page, '#next');
  await page.locator('#continue-offer').waitFor({ state: 'visible' });
  check(profile.id, 'offer-wording-matches-the-glossary', await page.locator('#continue-offer-title').innerText() === ct('offerTitle')
    && await page.locator('#offer-continue').innerText() === ct('offerContinue') && await page.locator('#offer-finish').innerText() === ct('offerFinish'));
  await shot(page, profile, 'first-offer');
  if (profile.offer === 'continue') {
    await press(page, '#offer-continue');
    check(profile.id, 'continue-opens-three-moments', await page.locator('#moment-number').innerText() === '02 / 03'
      && await page.locator('.moment-tabs li:not([hidden])').count() === 3);
    for (const index of [1, 2]) {
      if (index === 2) await press(page, '#next');
      if (profile.first === 'walk') await waitArrival(page);
      await press(page, '#reveal');
      check(profile.id, `moment-${index + 1}-remark-is-the-approved-text`, await page.locator('#moment-remark').innerText() === MOMENTS[index].remark[profile.locale]);
    }
    check(profile.id, 'last-moment-offers-finish-this-little-walk', (await page.locator('#next span').first().innerText()) === ct('finishWalk'));
    await press(page, '#next');
  } else {
    await press(page, '#offer-finish');
  }
  firstTiming.totalMs = Date.now() - firstTiming.start;
  summary.arms.first = { arm: profile.first, offer: profile.offer, arrivalMs: firstTiming.arrivalMs ?? null, totalMs: firstTiming.totalMs };
  await page.locator('#reflection').waitFor({ state: 'visible' });
  await saveReflection(page, profile, profile.first, 'first', 3);

  // 第二种形式：continue=0，同一浏览器；感受必须从空白开始
  await page.goto(`${origin}/perspective.html?lang=${profile.locale}&mode=${profile.second}&continue=0`);
  const secondTiming = await openFirstMoment(page, profile, profile.second, 'second');
  check(profile.id, 'second-version-ends-without-an-offer', (await page.locator('#next span').first().innerText()) === ct('finishWalk'));
  await press(page, '#next');
  await page.locator('#reflection').waitFor({ state: 'visible' });
  check(profile.id, 'second-version-shows-no-offer', await page.locator('#continue-offer').isHidden());
  secondTiming.totalMs = Date.now() - secondTiming.start;
  summary.arms.second = { arm: profile.second, arrivalMs: secondTiming.arrivalMs ?? null, totalMs: secondTiming.totalMs };
  await saveReflection(page, profile, profile.second, 'second', 4);

  // 结束：下载反馈文件，两种形式的感受各自保留
  const downloadEvent = page.waitForEvent('download');
  await press(page, '#export-feedback');
  const download = await downloadEvent, file = `${profile.id}-feedback-fixture.json`;
  await download.saveAs(join(output, file));
  const feedback = JSON.parse(readFileSync(join(output, file)));
  report.downloads.push({ profile: profile.id, file, sha256: sha(readFileSync(join(output, file))) });
  check(profile.id, 'mf2-feedback-file-keeps-both-versions-separately', feedback.version === 2
    && feedback.reflections[profile.first]?.score === 3 && feedback.reflections[profile.second]?.score === 4
    && feedback.continuation?.response === profile.offer && feedback.trial.assignment === profile.first, feedback);
  // 下一位参与者前：“重新开始”清除本设备上的记录
  await press(page, '#reset-button');
  await press(page, '#confirm-reset');
  const after = await stored(page);
  check(profile.id, 'begin-again-clears-reflections-and-the-offer-answer', after.reflections.walk === null && after.reflections.story === null
    && after.continuation === null && after.moments.length === 0, after);
  summary.consoleErrors = consoleErrors;
  summary.failedRequests = [...new Set(failedRequests)];
  save();
  await context.close();
}

const browser = await chromium.launch({ executablePath: process.env.EXPERIENCE_QA_CHROMIUM || undefined, headless: true, args: ['--no-sandbox'] });
report.browser = browser.version();
report.startedAt = new Date().toISOString();
try {
  for (const profile of profiles) {
    try { await runProfile(browser, profile); }
    catch (error) { check(profile.id, 'profile-completed', false, { message: error.message }); }
  }
} finally {
  await browser.close();
  report.finishedAt = new Date().toISOString();
  save();
}
const failed = report.checks.filter(item => !item.pass);
console.log(`${report.checks.length - failed.length}/${report.checks.length} checks passed`);
process.exit(failed.length ? 1 : 0);
