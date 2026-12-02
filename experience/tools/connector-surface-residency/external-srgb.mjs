import { ExternalTexture, SRGBColorSpace, RGBFormat, UnsignedByteType,
  LinearMipmapLinearFilter, LinearFilter, RepeatWrapping, MirroredRepeatWrapping, ClampToEdgeWrapping } from 'three';

function requireNoError(gl, stage) {
  const error = gl.getError();
  if (error !== gl.NO_ERROR) throw new Error(`${stage}: WebGL error ${error}`);
}

function glWrap(gl, value) {
  if (value === RepeatWrapping) return gl.REPEAT;
  if (value === MirroredRepeatWrapping) return gl.MIRRORED_REPEAT;
  if (value === ClampToEdgeWrapping) return gl.CLAMP_TO_EDGE;
  throw new Error('Unsupported original texture wrapping');
}

async function waitForGPU(gl) {
  const sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
  if (!sync) throw new Error('Unable to create GPU completion fence');
  const deadline = performance.now() + 30000;
  gl.flush();
  try {
    while (performance.now() < deadline) {
      await new Promise(accept => requestAnimationFrame(accept));
      if (gl.isContextLost()) throw new Error('Context lost during native mip transfer');
      const status = gl.clientWaitSync(sync, 0, 0);
      if (status === gl.ALREADY_SIGNALED || status === gl.CONDITION_SATISFIED) return;
      if (status === gl.WAIT_FAILED) throw new Error('GPU completion fence failed');
    }
    throw new Error('GPU completion fence timed out');
  } finally { gl.deleteSync(sync); }
}

export async function createOpaqueSRGBTexture(renderer, source, { retainBaseForVerification = false, verifiedOpaqueSource = null } = {}) {
  const gl = renderer.getContext();
  const width = source.image.width, height = source.image.height;
  if (width !== 4096 || height !== 4096 || source.flipY || source.premultiplyAlpha) throw new Error('This trial requires the original unflipped opaque 4096 atlas');
  if (gl.drawingBufferWidth !== 1 || gl.drawingBufferHeight !== 1) throw new Error('Native mip transfer requires a 1 by 1 pre-render drawing buffer');
  if (source.colorSpace !== SRGBColorSpace) throw new Error('Original sRGB source is required');
  if (verifiedOpaqueSource && (verifiedOpaqueSource.image !== source.image || verifiedOpaqueSource.width !== width
      || verifiedOpaqueSource.height !== height || verifiedOpaqueSource.opaque !== true
      || !/^[a-f0-9]{64}$/.test(verifiedOpaqueSource.containerSha256)
      || verifiedOpaqueSource.decodedRGBASha256 !== '3cac945570f25f9cee5850d7fa57d69cc055f0b1eaf95eaa8abc71258cdae08c')) {
    throw new Error('Opaque-source certificate does not identify this verified atlas');
  }
  const readBase = retainBaseForVerification || !verifiedOpaqueSource;
  const startedAt = performance.now();
  const levels = Math.floor(Math.log2(Math.max(width, height))) + 1;
  const mipmaps = [];
  const records = [];
  let working = null, framebuffer = null, resident = null;
  const report = { width, height, levels, stages: [], mipmaps: records, alphaPixelsChecked: 0,
    rgbaWorkingBytes: 89478484, rgbResidentBytes: 67108863,
    physicalAllocationKnown: false, retainedRGBBytes: 0, largestRGBAReadbackBytes: 0,
    baseOpacityVerification: readBase ? 'Every base alpha read from the native RGBA texture' : 'Caller-verified container hash and retained complete decoded-RGBA opacity certificate',
    opaqueCertificate: verifiedOpaqueSource ? { containerSha256: verifiedOpaqueSource.containerSha256,
      decodedRGBASha256: verifiedOpaqueSource.decodedRGBASha256, width, height, opaque: true } : null,
    method: 'Native SRGB8_ALPHA8 mip generation, exact RGBA readback and RGB packing, deletion, then public ExternalTexture with explicit SRGB8 mip uploads.' };
  const recordStage = (name, start) => report.stages.push({ name, milliseconds: performance.now() - start });
  const unpack = () => {
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  };
  const uploadResident = () => {
    const value = gl.createTexture();
    if (!value) throw new Error('Unable to create resident texture');
    gl.bindTexture(gl.TEXTURE_2D, value); unpack();
    gl.texStorage2D(gl.TEXTURE_2D, levels, gl.SRGB8, width, height);
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGB, gl.UNSIGNED_BYTE, source.image);
    for (const item of mipmaps.filter(item => item.level > 0)) {
      gl.texSubImage2D(gl.TEXTURE_2D, item.level, 0, 0, item.width, item.height, gl.RGB, gl.UNSIGNED_BYTE, item.rgb);
    }
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, glWrap(gl, source.wrapS));
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, glWrap(gl, source.wrapT));
    requireNoError(gl, 'explicit SRGB8 mip upload');
    return value;
  };
  try {
    requireNoError(gl, 'before native mip transfer');
    let stage = performance.now();
    working = gl.createTexture(); framebuffer = gl.createFramebuffer();
    if (!working || !framebuffer) throw new Error('Unable to create native mip work resources');
    gl.bindTexture(gl.TEXTURE_2D, working); unpack();
    gl.texStorage2D(gl.TEXTURE_2D, levels, gl.SRGB8_ALPHA8, width, height);
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, source.image);
    gl.generateMipmap(gl.TEXTURE_2D); await waitForGPU(gl);
    requireNoError(gl, 'native RGBA mip generation'); recordStage('native-mip-generation', stage);
    stage = performance.now();
    gl.bindFramebuffer(gl.FRAMEBUFFER, framebuffer);
    if (!readBase) records.push({ level: 0, width, height, rgbBytes: width * height * 3, retained: false, opacityFromCertificate: true });
    for (let level = readBase ? 0 : 1; level < levels; level++) {
      const mipWidth = Math.max(1, width >> level), mipHeight = Math.max(1, height >> level);
      const retain = level > 0 || retainBaseForVerification;
      const rgb = retain ? new Uint8Array(mipWidth * mipHeight * 3) : null;
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, working, level);
      if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw new Error(`Native mip ${level} is not readable`);
      for (let row = 0; row < mipHeight; row += 128) {
        const rows = Math.min(128, mipHeight - row);
        const rgba = new Uint8Array(mipWidth * rows * 4);
        report.largestRGBAReadbackBytes = Math.max(report.largestRGBAReadbackBytes, rgba.byteLength);
        gl.readPixels(0, row, mipWidth, rows, gl.RGBA, gl.UNSIGNED_BYTE, rgba);
        requireNoError(gl, `native mip ${level} readback`);
        for (let index = 0; index < mipWidth * rows; index++) {
          if (rgba[index * 4 + 3] !== 255) throw new Error('RGB residency requires every source and mip alpha to be opaque');
          if (rgb) {
            const target = (row * mipWidth + index) * 3;
            rgb[target] = rgba[index * 4]; rgb[target + 1] = rgba[index * 4 + 1]; rgb[target + 2] = rgba[index * 4 + 2];
          }
        }
        report.alphaPixelsChecked += mipWidth * rows;
        // 分块读取后处理输入，避免整张基础纹理占用一个长任务。
        await new Promise(accept => requestAnimationFrame(accept));
      }
      if (rgb) mipmaps.push({ level, width: mipWidth, height: mipHeight, rgb });
      records.push({ level, width: mipWidth, height: mipHeight, rgbBytes: mipWidth * mipHeight * 3, retained: retain });
    }
    gl.finish(); recordStage('readback-and-exact-rgb-pack', stage);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.bindTexture(gl.TEXTURE_2D, null);
    gl.deleteFramebuffer(framebuffer); framebuffer = null; gl.deleteTexture(working); working = null; gl.finish();
    requireNoError(gl, 'release RGBA work resources');
    stage = performance.now(); resident = uploadResident(); await waitForGPU(gl); recordStage('resident-rgb-upload', stage);
    renderer.resetState();
    const texture = new ExternalTexture(resident);
    texture.copy(source); texture.sourceTexture = resident;
    texture.colorSpace = SRGBColorSpace; texture.format = RGBFormat; texture.type = UnsignedByteType;
    texture.internalFormat = 'SRGB8'; texture.generateMipmaps = false;
    texture.minFilter = LinearMipmapLinearFilter; texture.magFilter = LinearFilter;
    report.retainedRGBBytes = mipmaps.reduce((sum, item) => sum + item.rgb.byteLength, 0);
    report.totalMilliseconds = performance.now() - startedAt;
    let disposed = false;
    texture.addEventListener('dispose', () => {
      disposed = true; if (resident && !gl.isContextLost() && gl.isTexture(resident)) gl.deleteTexture(resident);
      resident = null; texture.sourceTexture = null;
    });
    return { texture, report, mipmaps, contextLost() {
      resident = null; texture.sourceTexture = null;
    }, restore() {
      if (disposed || gl.isContextLost()) throw new Error('Cannot restore disposed texture or lost context');
      if (resident && gl.isTexture(resident)) gl.deleteTexture(resident);
      gl.finish();
      resident = uploadResident(); texture.sourceTexture = resident; renderer.resetState();
    }, dispose() { texture.dispose(); } };
  } catch (error) {
    if (framebuffer) gl.deleteFramebuffer(framebuffer);
    if (working) gl.deleteTexture(working);
    if (resident) gl.deleteTexture(resident);
    renderer.resetState(); throw error;
  }
}

export function verifyResidentMipmaps(renderer, entry) {
  const gl = renderer.getContext();
  if (entry.mipmaps.length !== entry.report.levels || entry.mipmaps[0].level !== 0) throw new Error('Verification requires every retained native mip, including base');
  const startedAt = performance.now();
  const shaders = [];
  const compile = (kind, source) => {
    const shader = gl.createShader(kind); shaders.push(shader); gl.shaderSource(shader, source); gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
    return shader;
  };
  const program = gl.createProgram();
  gl.attachShader(program, compile(gl.VERTEX_SHADER, `#version 300 es
    void main() { vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2)); gl_Position=vec4(p*2.0-1.0,0.0,1.0); }`));
  gl.attachShader(program, compile(gl.FRAGMENT_SHADER, `#version 300 es
    precision highp float; precision highp int; uniform sampler2D atlas; uniform int level; uniform int row; out vec4 color;
    void main() { color=texelFetch(atlas,ivec2(gl_FragCoord.xy)+ivec2(0,row),level); }`));
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program));
  const target = gl.createTexture(), framebuffer = gl.createFramebuffer(), vao = gl.createVertexArray();
  const rows = [];
  try {
    gl.bindTexture(gl.TEXTURE_2D, target); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.SRGB8_ALPHA8, 4096, 128);
    gl.bindFramebuffer(gl.FRAMEBUFFER, framebuffer); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, target, 0);
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw new Error('Verification framebuffer unavailable');
    gl.disable(gl.DITHER); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.disable(gl.SCISSOR_TEST); gl.disable(gl.CULL_FACE);
    gl.colorMask(true, true, true, true); gl.bindVertexArray(vao); gl.useProgram(program);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, entry.texture.sourceTexture);
    gl.uniform1i(gl.getUniformLocation(program, 'atlas'), 0);
    for (const mip of entry.mipmaps) {
      let differentChannels = 0, maximumDifference = 0, nonOpaque = 0;
      gl.uniform1i(gl.getUniformLocation(program, 'level'), mip.level);
      for (let row = 0; row < mip.height; row += 128) {
        const height = Math.min(128, mip.height - row);
        gl.viewport(0, 0, mip.width, height); gl.uniform1i(gl.getUniformLocation(program, 'row'), row);
        gl.drawArrays(gl.TRIANGLES, 0, 3);
        const observed = new Uint8Array(mip.width * height * 4);
        gl.readPixels(0, 0, mip.width, height, gl.RGBA, gl.UNSIGNED_BYTE, observed);
        requireNoError(gl, `resident mip ${mip.level} verification`);
        for (let index = 0; index < mip.width * height; index++) {
          if (observed[index * 4 + 3] !== 255) nonOpaque++;
          for (let channel = 0; channel < 3; channel++) {
            const difference = Math.abs(observed[index * 4 + channel] - mip.rgb[(row * mip.width + index) * 3 + channel]);
            if (difference) differentChannels++;
            maximumDifference = Math.max(maximumDifference, difference);
          }
        }
      }
      rows.push({ level: mip.level, width: mip.width, height: mip.height, comparedRGBBytes: mip.rgb.byteLength,
        differentChannels, maximumDifference, nonOpaque, exact: differentChannels === 0 && nonOpaque === 0 });
    }
    return { rows, exact: rows.every(row => row.exact), milliseconds: performance.now() - startedAt,
      method: 'Every SRGB8 texel is fetched at integer coordinates and exact mip level, written to a 4096 by 128 SRGB8_ALPHA8 target, read and compared against native generated bytes.',
      extraVerificationTextureBytes: 4096 * 128 * 4, comparisonShaderChangesProductionMaterial: false };
  } finally {
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(framebuffer); gl.deleteTexture(target);
    gl.deleteVertexArray(vao); gl.deleteProgram(program); for (const shader of shaders) gl.deleteShader(shader);
    renderer.resetState();
  }
}
