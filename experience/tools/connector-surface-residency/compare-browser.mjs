import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { createServer } from 'node:http';
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, extname, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const output = resolve(process.argv[2]);
const workspace = resolve(root, 'artifacts/realism-01/surface-release/memory');
assert(output.startsWith(workspace + sep) && !existsSync(output));
mkdirSync(output, { recursive: true });
const temporary = resolve(root, 'artifacts/surface-residency-tmp');
mkdirSync(temporary, { recursive: true });
process.env.TMPDIR = temporary;
process.env.XDG_CACHE_HOME = resolve(temporary, 'cache');
process.env.XDG_CONFIG_HOME = resolve(temporary, 'config');
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
let packageRoot = resolve(root, 'experience/evidence/realism-01/connector-surface-review/package');
const originalPackage = packageRoot;
const candidatePackage = resolve(process.argv[3]);
const verifyMips = process.argv[4] === '--verify-mips';
const data = JSON.parse(readFileSync(resolve(packageRoot, 'surface-data.json')));
const driver = readFileSync(fileURLToPath(import.meta.url));
writeFileSync(resolve(output, 'executed-driver.mjs'), driver);
const report = {
  startedAt: new Date().toISOString(), completed: false,
  source: { package: relative(root, packageRoot), manifestSha256: sha(readFileSync(resolve(packageRoot, 'package-manifest.json'))),
    driverSha256: sha(driver), date: '2026-12-02', location: 'Kyoto, Shijo–Karasuma captured surface west of route start',
    rights: 'Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0; Three.js MIT',
    method: 'Sequential fresh Chromium contexts; original package compared with explicit native RGB mip transfer through public ExternalTexture.' },
  runs: [],
  limitations: [
    'SwiftShader cloud browser, not physical GPU or device fluency acceptance.',
    'GL object counts and requested storage formats are observations; driver padding, compositor and backing storage are unknown.',
    'Screenshots are retained and numerically compared without visual or human acceptance.',
    'Instrumentation adds overhead; elapsed time is not a performance benchmark.',
    'Candidate is an experiment, not a production runtime change.'
  ]
};
const persist = () => writeFileSync(resolve(output, 'result.json'), JSON.stringify(report, null, 2) + '\n');
persist();
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };
const server = createServer((request, response) => {
  const pathname = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
  const filename = resolve(packageRoot, pathname === '/' ? 'index.html' : pathname.slice(1));
  if (!filename.startsWith(packageRoot + sep) || !existsSync(filename) || !statSync(filename).isFile()) {
    response.writeHead(404); response.end(); return;
  }
  const bytes = readFileSync(filename);
  response.writeHead(200, { 'Content-Type': mime[extname(filename)] || 'application/octet-stream', 'Content-Length': bytes.length });
  response.end(bytes);
});
await new Promise((accept, reject) => { server.once('error', reject); server.listen(0, '127.0.0.1', accept); });
let browser;
try {
  browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || '/usr/bin/chromium', headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  report.browserVersion = browser.version();
  for (const variant of ['baseline', 'native-rgb']) {
    packageRoot = variant === 'baseline' ? originalPackage : candidatePackage;
    const preserve = true;
    const run = { variant, preserveDrawingBuffer: preserve, pageErrors: [], consoleWarnings: [], httpErrors: [], checks: [], captures: [], states: [] };
    report.runs.push(run); persist();
    const check = (id, pass, details) => { run.checks.push({ id, pass, details }); persist(); assert(pass, id); };
    const context = await browser.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
    await context.addInitScript(({ preserve }) => {
      const original = HTMLCanvasElement.prototype.getContext;
      let inspected = null;
      const ledger = { created: {}, deleted: {}, live: {}, storage: [], requests: [] };
      const identities = new Map();
      const longTasks = [];
      new PerformanceObserver(list => longTasks.push(...list.getEntries().map(item => ({ startTime: item.startTime, duration: item.duration, name: item.name })))).observe({ type: 'longtask', buffered: true });
      const storageBytes = new Map(), bindings = new Map();
      let activeUnit = 33984, peakLogicalBytes = 0;
      const allocationEvents = [];
      let defaultBytesPerPixel = 0;
      const allocation = gl => {
        const textureBytes = [...storageBytes.values()].reduce((sum, bytes) => sum + bytes, 0);
        const defaultAttachmentBytes = gl.drawingBufferWidth * gl.drawingBufferHeight * defaultBytesPerPixel;
        const total = textureBytes + defaultAttachmentBytes;
        peakLogicalBytes = Math.max(peakLogicalBytes, total);
        return { textureBytes, defaultAttachmentBytes, total, peakLogicalBytes, drawingBuffer: [gl.drawingBufferWidth, gl.drawingBufferHeight], physicalAllocationKnown: false };
      };
      const counts = () => ({ ...ledger, live: Object.fromEntries([...identities].map(([kind, objects]) => [kind, objects.size])),
        logical: allocation(inspected), allocationEvents, longTasks });
      HTMLCanvasElement.prototype.getContext = function(type, attributes) {
        const selected = this.id === 'surface-canvas' && type === 'webgl2';
        const requested = selected ? { ...attributes, preserveDrawingBuffer: preserve } : attributes;
        const gl = original.call(this, type, requested);
        if (!selected || !gl || gl === inspected) return gl;
        inspected = gl;
        ledger.requests.push({ type, original: attributes, requested });
        const colorBytes = (gl.getParameter(gl.RED_BITS) + gl.getParameter(gl.GREEN_BITS) + gl.getParameter(gl.BLUE_BITS) + gl.getParameter(gl.ALPHA_BITS)) / 8;
        const depthBytes = (gl.getParameter(gl.DEPTH_BITS) + gl.getParameter(gl.STENCIL_BITS)) / 8;
        const samples = gl.getParameter(gl.SAMPLES);
        defaultBytesPerPixel = (colorBytes + depthBytes) * Math.max(1, samples) + (samples > 1 ? colorBytes : 0);
        // 仅观察公共 GL 调用，不替换 Three 的私有缓存或纹理对象。
        for (const kind of ['Texture', 'Buffer', 'Framebuffer', 'Renderbuffer', 'Program', 'Shader', 'VertexArray']) {
          const objects = new Set(); identities.set(kind, objects); ledger.created[kind] = 0; ledger.deleted[kind] = 0;
          const create = gl[`create${kind}`].bind(gl), remove = gl[`delete${kind}`].bind(gl);
          gl[`create${kind}`] = (...args) => { const value = create(...args); if (value) { objects.add(value); ledger.created[kind]++; } return value; };
          gl[`delete${kind}`] = value => {
            if (objects.delete(value)) ledger.deleted[kind]++;
            if (kind === 'Texture') storageBytes.delete(value);
            const result = remove(value);
            if (kind === 'Texture') allocationEvents.push({ event: 'deleteTexture', ...allocation(gl) });
            return result;
          };
        }
        const setUnit = gl.activeTexture.bind(gl), bind = gl.bindTexture.bind(gl);
        gl.activeTexture = value => { activeUnit = value; return setUnit(value); };
        gl.bindTexture = (target, texture) => { bindings.set(`${activeUnit}:${target}`, texture); return bind(target, texture); };
        const pixelBytes = format => {
          if ([gl.RGB, gl.RGB8, gl.SRGB8].includes(format)) return 3;
          if ([gl.RGBA, gl.RGBA8, gl.SRGB8_ALPHA8].includes(format)) return 4;
          throw new Error(`Unaccounted diagnostic texture format ${format}`);
        };
        for (const name of ['texStorage2D', 'texStorage3D', 'renderbufferStorage', 'renderbufferStorageMultisample']) {
          const invoke = gl[name].bind(gl);
          gl[name] = (...args) => {
            ledger.storage.push({ method: name, arguments: args });
            const result = invoke(...args);
            if (name === 'texStorage2D') {
              let pixels = 0;
              for (let level = 0; level < args[1]; level++) pixels += Math.max(1, args[3] >> level) * Math.max(1, args[4] >> level);
              storageBytes.set(bindings.get(`${activeUnit}:${args[0]}`), pixels * pixelBytes(args[2]));
              allocationEvents.push({ event: name, arguments: args, ...allocation(gl) });
            }
            return result;
          };
        }
        for (const name of ['texImage2D', 'texImage3D']) {
          const invoke = gl[name].bind(gl);
          gl[name] = (...args) => {
            const result = invoke(...args);
            const cube = args[0] >= gl.TEXTURE_CUBE_MAP_POSITIVE_X && args[0] <= gl.TEXTURE_CUBE_MAP_NEGATIVE_Z;
            const texture = bindings.get(`${activeUnit}:${cube ? gl.TEXTURE_CUBE_MAP : args[0]}`);
            const bytes = args[3] * args[4] * (name === 'texImage3D' ? args[5] : 1) * pixelBytes(args[2]);
            storageBytes.set(texture, (storageBytes.get(texture) || 0) + bytes);
            allocationEvents.push({ event: name, ...allocation(gl) });
            return result;
          };
        }
        window.__allocationLedger = () => ({ ...counts(), glError: gl.getError(), actualContextAttributes: gl.getContextAttributes() });
        return gl;
      };
    }, { preserve });
    const page = await context.newPage();
    page.setDefaultTimeout(180000);
    page.on('pageerror', error => { run.pageErrors.push(error.message); persist(); });
    page.on('console', message => { if (['warning', 'error'].includes(message.type())) { run.consoleWarnings.push({ type: message.type(), text: message.text() }); persist(); } });
    page.on('response', response => { if (response.status() >= 400) { run.httpErrors.push({ url: response.url(), status: response.status() }); persist(); } });
    await page.goto(`http://127.0.0.1:${server.address().port}/${variant === 'native-rgb' && verifyMips ? '?verifyMips=true' : ''}`, { waitUntil: 'networkidle' });
    await page.waitForSelector('html[data-review-ready="true"]');
    await page.locator('#load-surface').click();
    await page.waitForFunction(() => document.documentElement.dataset.surfaceReady === 'true' || document.querySelector('#loading').textContent.includes('could not be loaded'), { timeout: 180000 });
    assert.equal(await page.locator('html').getAttribute('data-surface-ready'), 'true', JSON.stringify(run.pageErrors));
    await page.waitForLoadState('networkidle');
    const snapshot = () => page.evaluate(() => ({ review: window.__surfaceReview.snapshot(), ledger: window.__allocationLedger() }));
    const initial = await snapshot(); run.states.push({ stage: 'initial', ...initial }); persist();
    check('requested-context', initial.ledger.actualContextAttributes.preserveDrawingBuffer === preserve, initial.ledger.requests);
    check('full-resolution-mips-and-msaa', initial.review.allocations.textures.length === 1 && initial.review.allocations.textures[0].width === 4096
      && (initial.review.allocations.textures[0].generateMipmaps || initial.review.allocations.textures[0].explicitNativeMips)
      && initial.review.allocations.samples === 4, initial.review.allocations);
    const select = async index => {
      await page.locator('#view').focus(); await page.keyboard.press('Home');
      for (let step = 0; step < index; step++) await page.keyboard.press('ArrowDown');
      await page.keyboard.press('Enter');
      await page.waitForFunction(id => !window.__surfaceReview.snapshot().viewPending && window.__surfaceReview.snapshot().selectedView === id, data.views[index].id);
    };
    for (let index = 0; index < data.views.length; index++) {
      await select(index);
      await page.locator('#surface-canvas').evaluate(element => element.scrollIntoView({ block: 'center' }));
      await page.evaluate(() => new Promise(accept => requestAnimationFrame(() => requestAnimationFrame(accept))));
      const capture = `${variant}-view-${data.views[index].rank}.png`;
      const bytes = await page.locator('#surface-canvas').screenshot({ path: resolve(output, capture) });
      const state = await snapshot();
      run.captures.push({ path: capture, rank: data.views[index].rank, bytes: bytes.length, sha256: sha(bytes), state }); persist();
      check(`geometry-and-camera-${index}`, state.review.meshTriangles === 66755 && state.review.renderer.calls === 1
        && state.review.camera.world.every((value, item) => Math.abs(value - state.review.camera.expectedSourceWorld[item]) < 1e-8), state.review.camera);
    }
    await page.locator('#turn-left').click();
    const turned = await snapshot();
    check('native-turn', turned.review.inspecting && turned.review.draws > run.captures.at(-1).state.review.draws, { draws: turned.review.draws });
    await page.locator('#reset').click();
    await page.waitForFunction(() => !window.__surfaceReview.snapshot().viewPending && !window.__surfaceReview.snapshot().inspecting);
    await page.locator('#language').click();
    check('chinese-controls', await page.locator('html').getAttribute('lang') === 'zh-CN' && await page.locator('#reset').textContent() === '恢复拍摄视角', null);
    await page.locator('#language').click();
    check('english-controls', await page.locator('#reset').textContent() === 'Reset view', null);
    for (let cycle = 0; cycle < 12; cycle++) {
      await page.locator('#show-photo').click();
      await page.waitForFunction(() => window.__surfaceReview.snapshot().mode === 'photo' && !window.__surfaceReview.snapshot().viewPending);
      await select(cycle % data.views.length);
      await page.locator('#show-surface').click();
    }
    const final = await snapshot(); run.states.push({ stage: 'after-twelve-photo-surface-cycles', ...final }); persist();
    check('gl-object-plateau', JSON.stringify(initial.ledger.live) === JSON.stringify(final.ledger.live), { initial: initial.ledger.live, final: final.ledger.live });
    check('no-additional-storage', JSON.stringify(initial.ledger.storage) === JSON.stringify(final.ledger.storage), final.ledger.storage);
    check('logical-allocation-unchanged', initial.review.allocations.estimatedTextureAndAttachmentBytes === final.review.allocations.estimatedTextureAndAttachmentBytes,
      { initial: initial.review.allocations.estimatedTextureAndAttachmentBytes, final: final.review.allocations.estimatedTextureAndAttachmentBytes });
    check('no-gl-page-http-errors', initial.ledger.glError === 0 && final.ledger.glError === 0 && run.pageErrors.length === 0 && run.httpErrors.length === 0,
      { gl: final.ledger.glError, page: run.pageErrors, http: run.httpErrors });
    await context.close();
  }
  report.completed = true; report.finishedAt = new Date().toISOString(); persist();
  console.log(JSON.stringify({ output: relative(root, output), completed: true, runs: report.runs.length, checks: report.runs.map(run => run.checks.length) }));
} finally {
  await browser?.close(); await new Promise(accept => server.close(accept)); persist();
}
