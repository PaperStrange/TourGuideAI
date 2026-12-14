// 发布后的线上核对：按回执逐个下载已发布文件并核对 SHA-256，再检查参与者链接都能打开。
// 通过 curl 下载，沿用容器的 HTTPS 代理与证书设置。
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFile } from 'node:child_process';
import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { promisify } from 'node:util';

const [receiptArg, origin, outArg] = process.argv.slice(2);
if (!receiptArg || !origin || !outArg) {
  console.error('Usage: node experience/tools/perspective-release/verify-hosted.mjs <receipt.json> <public-origin> <output.json>');
  process.exit(2);
}
const execute = promisify(execFile);
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const receipt = JSON.parse(await readFile(path.resolve(receiptArg)));
const base = origin.replace(/\/+$/, '');
// 加查询参数避开缓存中的旧副本
const fetchBytes = async url => (await execute('curl', ['-sS', '--fail', '--max-time', '60', '-H', 'Cache-Control: no-cache', url],
  { encoding: 'buffer', maxBuffer: 64 * 1024 * 1024 })).stdout;
const result = { checkedAt: new Date().toISOString(), origin: base, commit: receipt.commit, files: [], links: [] };
for (const file of receipt.files) {
  try {
    const bytes = await fetchBytes(`${base}/${file.path}?v=${receipt.commit.slice(0, 7)}`);
    result.files.push({ path: file.path, pass: bytes.length === file.bytes && sha(bytes) === file.sha256, bytes: bytes.length });
  } catch (error) { result.files.push({ path: file.path, pass: false, error: error.message.split('\n')[0] }); }
}
// 协议里的参与者链接：两种形式 × 两种语言，第二种形式带 continue=0
for (const lang of ['en', 'zh']) for (const mode of ['walk', 'story']) for (const second of [false, true]) {
  const url = `${base}/perspective.html?lang=${lang}&mode=${mode}${second ? '&continue=0' : ''}`;
  try {
    const html = (await fetchBytes(url)).toString();
    const page = receipt.files.find(file => file.path === 'perspective.html');
    result.links.push({ url, pass: sha(Buffer.from(html)) === page.sha256 });
  } catch (error) { result.links.push({ url, pass: false, error: error.message.split('\n')[0] }); }
}
result.passedFiles = result.files.filter(item => item.pass).length;
result.passedLinks = result.links.filter(item => item.pass).length;
await writeFile(path.resolve(outArg), JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify({ files: `${result.passedFiles}/${result.files.length}`, links: `${result.passedLinks}/${result.links.length}` }));
assert.equal(result.passedFiles, result.files.length, 'Some published files do not match the receipt');
assert.equal(result.passedLinks, result.links.length, 'Some participant links do not serve the published page');
