export const SERVICE_SELECTION_KEY = 'tourguideai:room-service:v1';

function canonicalURL(url) {
  if (!['https:', 'http:'].includes(url.protocol) || url.username || url.password || url.search || url.hash) {
    throw new TypeError('Use a service URL without credentials, query parameters or a fragment.');
  }
  return url.href.replace(/\/+$/, '');
}

export function normalizeServiceURL(value) {
  if (typeof value !== 'string' || !value.trim() || /[\u0000-\u0020\\?#]/.test(value.trim())) {
    throw new TypeError('Enter an absolute HTTPS or local HTTP service URL.');
  }
  const url = new URL(value.trim());
  if (url.protocol !== 'https:' && !(url.protocol === 'http:' && ['localhost', '127.0.0.1', '[::1]'].includes(url.hostname))) {
    throw new TypeError('HTTP is available only for localhost, 127.0.0.1 or [::1].');
  }
  return canonicalURL(url);
}

// 构建时默认地址：与页面同源时沿用页面自身协议；跨源地址必须满足手动输入的 HTTPS/本机规则。
// 地址无法使用（含 file: 页面）时返回 null，页面显示“服务不可用”，而不是在模块加载时崩溃。
export function defaultServiceURL(configured, pageURL) {
  try {
    const page = new URL(pageURL);
    const url = new URL(configured || page.origin, page);
    return url.origin === page.origin ? canonicalURL(url) : normalizeServiceURL(url.href);
  } catch {
    return null;
  }
}

export function parseServiceSelection(serialized) {
  if (serialized === null) return null;
  const value = JSON.parse(serialized);
  if (!value || !['sse', 'poll'].includes(value.transport)) throw new TypeError('Unknown update method.');
  return { endpoint: normalizeServiceURL(value.endpoint), transport: value.transport };
}

export function roomCredentialKey(endpoint, roomId) {
  if (typeof roomId !== 'string' || !roomId) throw new TypeError('A room ID is required.');
  return `tourguideai:room-session:v2:${encodeURIComponent(canonicalURL(new URL(endpoint)))}:${encodeURIComponent(roomId)}`;
}
