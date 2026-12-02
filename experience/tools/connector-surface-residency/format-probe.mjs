import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const output = resolve(process.argv[2]);
assert(output.startsWith(resolve(root, 'artifacts/realism-01/surface-release/memory') + sep) && !existsSync(output));
mkdirSync(output, { recursive: true });
const temporary = resolve(root, 'artifacts/surface-residency-tmp');
mkdirSync(temporary, { recursive: true });
process.env.TMPDIR = temporary;
process.env.XDG_CACHE_HOME = resolve(temporary, 'cache');
process.env.XDG_CONFIG_HOME = resolve(temporary, 'config');
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const producer = readFileSync(fileURLToPath(import.meta.url));
writeFileSync(resolve(output, 'executed-driver.mjs'), producer);
const report = { startedAt: new Date().toISOString(), completed: false, producerSha256: sha(producer),
  method: 'Public WebGL2 format capability probe with an explicitly synthetic 8 by 8 RGBA test pattern. No scene appearance or physical memory claim.',
  console: [], trials: [], limitations: ['One Chromium/SwiftShader implementation.', 'Synthetic pattern checks API validity, not Kyoto imagery or appearance.',
    'ExternalTexture is a public Three API, but this first probe stops before Three integration if native RGB mip generation is invalid.'] };
const persist = () => writeFileSync(resolve(output, 'result.json'), JSON.stringify(report, null, 2) + '\n');
persist();
let browser;
try {
  browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || '/usr/bin/chromium', headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  report.browserVersion = browser.version();
  const page = await browser.newPage();
  page.on('console', item => { report.console.push({ type: item.type(), text: item.text() }); persist(); });
  report.trials = await page.evaluate(() => {
    const results = [];
    for (const kind of ['SRGB8_ALPHA8', 'SRGB8', 'RGB8']) {
      const canvas = document.createElement('canvas'); canvas.width = 8; canvas.height = 8;
      const gl = canvas.getContext('webgl2');
      if (!gl) throw new Error('WebGL2 unavailable');
      const image = new ImageData(8, 8);
      for (let index = 0; index < 64; index++) {
        image.data[index * 4] = index * 4; image.data[index * 4 + 1] = 255 - index * 4;
        image.data[index * 4 + 2] = index % 2 ? 32 : 224; image.data[index * 4 + 3] = 255;
      }
      const texture = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, texture);
      gl.texStorage2D(gl.TEXTURE_2D, 4, gl[kind], 8, 8);
      const storageError = gl.getError();
      gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, kind === 'SRGB8_ALPHA8' ? gl.RGBA : gl.RGB, gl.UNSIGNED_BYTE, image);
      const uploadError = gl.getError();
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.generateMipmap(gl.TEXTURE_2D);
      const mipmapError = gl.getError();
      const framebuffer = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, framebuffer);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture, 0);
      const framebufferStatus = gl.checkFramebufferStatus(gl.FRAMEBUFFER);
      const framebufferError = gl.getError();
      results.push({ kind, format: gl[kind], storageError, uploadError, mipmapError, framebufferStatus, framebufferError,
        completeFramebuffer: framebufferStatus === gl.FRAMEBUFFER_COMPLETE, nativeMipsQualified: storageError === 0 && uploadError === 0 && mipmapError === 0,
        context: gl.getContextAttributes(), version: gl.getParameter(gl.VERSION), shadingLanguage: gl.getParameter(gl.SHADING_LANGUAGE_VERSION) });
      gl.deleteFramebuffer(framebuffer); gl.deleteTexture(texture);
      gl.getExtension('WEBGL_lose_context')?.loseContext();
    }
    return results;
  });
  report.completed = true; report.finishedAt = new Date().toISOString(); persist();
  console.log(JSON.stringify({ output: relative(root, output), trials: report.trials.map(({ kind, storageError, uploadError, mipmapError, completeFramebuffer }) => ({ kind, storageError, uploadError, mipmapError, completeFramebuffer })) }));
} finally { await browser?.close(); persist(); }
