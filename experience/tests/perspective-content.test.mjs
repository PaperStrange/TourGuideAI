import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { MOMENTS, PERSPECTIVE_CHAPTER } from '../src/content/perspectives.js';
import { text } from '../src/perspective/copy.js';

// R27 内容契约：页面上的短评必须与用户批准的定稿逐字一致（D11、D16、D17）
const drafts = {
  first: readFileSync(new URL('../sprints/realism-01/research/remark-drafts-20261202.md', import.meta.url), 'utf8'),
  continuation: readFileSync(new URL('../sprints/realism-01/research/remark-drafts-continuation-20261203.md', import.meta.url), 'utf8'),
};
// 取标题行之后的第一条引用块作为定稿正文
function approved(source, heading) {
  const lines = source.split('\n');
  const start = lines.findIndex(line => line.trim() === heading);
  assert.ok(start >= 0, `Missing approved heading ${heading}`);
  const quote = lines.slice(start + 1).find(line => line.startsWith('> '));
  assert.ok(quote, `Missing approved text under ${heading}`);
  return quote.slice(2).trim();
}
// 只统一引号的排版样式（直引号与弯引号），任何文字差异仍会失败
const typography = value => value.replace(/[‘’]/g, "'").replace(/[“”]/g, '"');
const byId = id => MOMENTS.find(moment => moment.id === id);
const finals = [
  ['mitsui-rhythm', approved(drafts.first, '**EN (final)**'), approved(drafts.first, '**ZH (final)**')],
  ['arrive', approved(drafts.continuation, '**`arrive` · EN (final)**'), approved(drafts.continuation, '**`arrive` · ZH (final)**')],
  ['daiya-rhythm', approved(drafts.continuation, '**`daiya-rhythm` · EN (final)**'), approved(drafts.continuation, '**`daiya-rhythm` · ZH (final)**')],
];

test('the chapter opens on the Mitsui corner and every remark is the approved final text', () => {
  assert.equal(MOMENTS[0].id, 'mitsui-rhythm');
  assert.deepEqual(MOMENTS.map(moment => moment.id).sort(), ['arrive', 'daiya-rhythm', 'mitsui-rhythm']);
  for (const [id, en, zh] of finals) {
    assert.equal(typography(byId(id).remark.en), typography(en), `${id} EN`);
    assert.equal(typography(byId(id).remark.zh), typography(zh), `${id} ZH`);
  }
});

test('English copy has no CJK text and Chinese copy writes 乌丸, per lessons L07 and decision D12', () => {
  const cjk = /[぀-ヿ㐀-鿿]/;
  for (const moment of MOMENTS) {
    for (const field of ['title', 'invitation', 'remark', 'fact', 'imageAlt']) {
      assert.ok(!cjk.test(moment[field].en), `${moment.id}.${field}.en contains CJK text`);
      assert.ok(!moment[field].zh.includes('烏丸'), `${moment.id}.${field}.zh should write 乌丸`);
    }
  }
  assert.ok(!cjk.test(PERSPECTIVE_CHAPTER.intro.en));
});

test('every moment cites its licensed Panoramax photograph and has a map pin', () => {
  for (const moment of MOMENTS) {
    assert.ok(moment.sources.some(source => /^Panoramax · .*CC BY-SA 4\.0$/.test(source.label)
      && source.url.startsWith('https://api.panoramax.xyz/')), `${moment.id} lacks its Panoramax source`);
    assert.ok(Number.isFinite(moment.mapPin?.x) && Number.isFinite(moment.mapPin?.y), `${moment.id} lacks a map pin`);
  }
});

test('author labels name the AI guide in both languages and no studio wording remains', () => {
  assert.deepEqual(PERSPECTIVE_CHAPTER.author, { en: 'Written by an AI guide', zh: '由 AI 导览撰写' });
  assert.equal(text('en', 'sampleAuthor'), 'Written by an AI guide');
  assert.equal(text('zh', 'sampleAuthor'), '由 AI 导览撰写');
  assert.equal(text('en', 'reveal'), 'Read the guide’s note');
  assert.equal(text('zh', 'reveal'), '读读导览的话');
  for (const locale of ['en', 'zh']) {
    for (const key of ['sampleAuthor', 'sampleContext', 'reveal']) {
      assert.ok(!/studio|team|工作室|团队/i.test(text(locale, key)), `${locale}.${key} still mentions the studio`);
    }
  }
});

// 走查 W-A D1 / W-B D1：页面只显示三维模型或插画，任何文字都不能说画面就是照片
test('no moment text claims that the view on the page is a photograph', () => {
  for (const moment of MOMENTS) {
    for (const field of ['invitation', 'remark', 'fact', 'imageAlt']) {
      assert.ok(!/photograph shows|photo shows|in the photograph|in the photo\b/i.test(moment[field].en), `${moment.id}.${field} EN`);
      assert.ok(!/照片中|照片里|照片上可以/.test(moment[field].zh), `${moment.id}.${field} ZH`);
    }
  }
  const first = MOMENTS[0].fact;
  assert.match(first.en, /the view on this page is not that photograph/);
  assert.match(first.zh, /本页的画面并不是那张照片/);
});
