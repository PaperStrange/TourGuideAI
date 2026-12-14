// R27 测试页的范围发布：只替换 perspective.html，只新增它自己的哈希文件；其余已发布的地址与字节一律不变。
// 本工具只在独立的 Git index 中准备发布提交并写出回执，不推送。
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFile } from 'node:child_process';
import { access, mkdir, readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { promisify } from 'node:util';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const artifacts = path.join(root, 'artifacts');
const [distArg, publicationArg] = process.argv.slice(2);
if (!distArg || !publicationArg) {
  console.error('Usage: node experience/tools/perspective-release/prepare-publication.mjs <built-dist> <new-publication-dir>');
  process.exit(2);
}
const dist = path.resolve(distArg), publication = path.resolve(publicationArg);
assert(dist.startsWith(artifacts + path.sep), 'The build must be under ignored artifacts/');
assert(publication.startsWith(artifacts + path.sep), 'The publication record must be under ignored artifacts/');
const execute = promisify(execFile);
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const index = path.join(publication, 'index');
const run = async (args, env = {}) => (await execute('git', args, { cwd: root, env: { ...process.env, ...env },
  encoding: 'buffer', maxBuffer: 64 * 1024 * 1024 })).stdout;
const git = args => run(args, { GIT_INDEX_FILE: index });

await mkdir(publication);
// 构建必须来自干净的已提交源码，回执记录这个提交
assert.equal((await run(['status', '--porcelain', '--untracked-files=no'])).toString(), '', 'Commit all source changes before publishing');
const implementation = (await run(['rev-parse', 'HEAD'])).toString().trim();
const parent = (await run(['rev-parse', 'origin/gh-pages'])).toString().trim();

// 从 Vite 清单的 perspective.html 入口沿静态与动态导入收集文件闭包
const manifest = JSON.parse(await readFile(path.join(dist, '.vite/manifest.json')));
const seen = new Set();
const visit = key => {
  if (seen.has(key)) return;
  assert(manifest[key], `Missing manifest entry ${key}`);
  seen.add(key);
  for (const next of [...(manifest[key].imports ?? []), ...(manifest[key].dynamicImports ?? [])]) visit(next);
};
visit('perspective.html');
const paths = new Set(['perspective.html']);
for (const key of seen) {
  const entry = manifest[key];
  paths.add(entry.file);
  for (const extra of [...(entry.css ?? []), ...(entry.assets ?? [])]) paths.add(extra);
}
await git(['read-tree', parent]);
const live = new Set((await git(['ls-files', '-z'])).toString().split('\0').filter(Boolean));
// 只为新增的脚本附上 source map。已发布且字节相同的脚本保留原有的 map：
// map 里记录的源文件相对路径取决于构建目录，内容相同的脚本不应因此改动
for (const file of [...paths]) {
  if (!file.endsWith('.js') || live.has(file)) continue;
  try { await access(path.join(dist, `${file}.map`)); paths.add(`${file}.map`); } catch { /* 没有 source map 的文件不补 */ }
}
const files = [];
for (const file of [...paths].sort()) {
  const filename = path.resolve(dist, file);
  assert(filename.startsWith(dist + path.sep));
  const bytes = await readFile(filename);
  let action;
  if (file === 'perspective.html') {
    assert(live.has(file), 'perspective.html must already be published');
    action = 'replaced';
  } else if (live.has(file)) {
    // 已发布的同名文件必须逐字节相同，否则停止：不能改动其他页面共用的文件
    assert.deepEqual(bytes, await run(['show', `${parent}:${file}`]), `Published file would change: ${file}`);
    action = 'unchanged';
  } else {
    assert(file.startsWith('assets/'), `New files must be hashed build assets: ${file}`);
    action = 'added';
  }
  if (action !== 'unchanged') {
    const object = (await git(['hash-object', '-w', '--no-filters', filename])).toString().trim();
    await git(['update-index', '--add', '--cacheinfo', '100644', object, file]);
  }
  files.push({ path: file, action, bytes: bytes.length, sha256: sha(bytes) });
}
const tree = (await git(['write-tree'])).toString().trim();
// 与上一版相比，只允许替换 perspective.html 并新增 assets/ 下的文件
const changes = (await run(['diff', '--name-status', parent, tree])).toString().trim().split('\n').filter(Boolean);
for (const line of changes) {
  const [status, name] = line.split('\t');
  assert((status === 'M' && name === 'perspective.html') || (status === 'A' && name.startsWith('assets/')), `Unexpected change: ${line}`);
}
for (const file of files) {
  const bytes = await run(['show', `${tree}:${file.path}`]);
  assert.equal(sha(bytes), file.sha256, file.path);
}
const message = `Publish R27 test page pilot build from ${implementation.slice(0, 7)}`;
const commit = (await run(['commit-tree', tree, '-p', parent, '-m', message])).toString().trim();
const receipt = { recordedAt: new Date().toISOString(), parent, tree, commit, implementation, message,
  added: files.filter(file => file.action === 'added').length,
  replaced: files.filter(file => file.action === 'replaced').length,
  unchanged: files.filter(file => file.action === 'unchanged').length,
  preservedPublishedPaths: live.size - 1, files,
  producerSha256: sha(await readFile(new URL(import.meta.url))) };
await writeFile(path.join(publication, 'receipt.json'), JSON.stringify(receipt, null, 2) + '\n');
console.log(JSON.stringify({ commit, parent, added: receipt.added, replaced: receipt.replaced, unchanged: receipt.unchanged }));
