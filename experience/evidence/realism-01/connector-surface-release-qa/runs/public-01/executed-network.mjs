import { createHash } from 'node:crypto';

const sha = value => createHash('sha256').update(value).digest('hex');
const redact = value => {
  if (!value?.startsWith('data:')) return { value };
  return { value: 'data:[hash retained]', bytes: Buffer.byteLength(value), sha256: sha(value) };
};

export async function observeNetwork(context, page) {
  const cdp = await context.newCDPSession(page);
  await cdp.send('Network.enable');
  await cdp.send('Network.setCacheDisabled', { cacheDisabled: true });
  await cdp.send('Performance.enable');
  const requests = new Map();
  const row = id => { if (!requests.has(id)) requests.set(id, { requestId: id, data: [] }); return requests.get(id); };
  cdp.on('Network.requestWillBeSent', event => {
    const previous = row(event.requestId);
    const redirects = previous.redirects ?? [];
    if (event.redirectResponse) redirects.push({ ...previous, redirects: undefined, redirectAt: event.timestamp, redirectResponse: event.redirectResponse });
    Object.assign(previous, { url: event.request.url, startedAt: event.timestamp, method: event.request.method, type: event.type,
      initiator: event.initiator.type, redirects, ...(event.redirectResponse ? { data: [] } : {}) });
  });
  cdp.on('Network.responseReceived', event => Object.assign(row(event.requestId), { responseAt: event.timestamp, response: {
    url: event.response.url, status: event.response.status, encodedDataLength: event.response.encodedDataLength,
    headers: event.response.headers, mimeType: event.response.mimeType, protocol: event.response.protocol,
    fromDiskCache: event.response.fromDiskCache, fromServiceWorker: event.response.fromServiceWorker,
    securityState: event.response.securityState, securityDetails: event.response.securityDetails ?? null } }));
  cdp.on('Network.responseReceivedExtraInfo', event => Object.assign(row(event.requestId), { extraInfo: {
    statusCode: event.statusCode, headers: event.headers, headersText: event.headersText ?? null } }));
  cdp.on('Network.dataReceived', event => row(event.requestId).data.push({ timestamp: event.timestamp, decodedBytes: event.dataLength, encodedBytes: event.encodedDataLength }));
  cdp.on('Network.loadingFinished', event => Object.assign(row(event.requestId), { finishedAt: event.timestamp, finalEncodedResponseBytes: event.encodedDataLength }));
  cdp.on('Network.loadingFailed', event => Object.assign(row(event.requestId), { failedAt: event.timestamp, failure: event.errorText, canceled: Boolean(event.canceled) }));
  return { cdp, requests, async capture(base) {
    const boundary = (await cdp.send('Performance.getMetrics')).metrics.find(metric => metric.name === 'Timestamp').value;
    const raw = structuredClone([...requests.values()].filter(item => item.startedAt <= boundary).map(item => {
      const url = redact(item.url);
      return { ...item, url: url.value, ...(url.sha256 ? { dataURLBytes: url.bytes, dataURLSha256: url.sha256 } : {}),
        response: item.response ? { ...item.response, url: redact(item.response.url).value } : undefined };
    }));
    const timing = (await page.evaluate(() => [...performance.getEntriesByType('navigation'), ...performance.getEntriesByType('resource')].map(item => ({
      name: item.name, entryType: item.entryType, initiatorType: item.initiatorType ?? 'navigation',
      encodedBodySize: item.encodedBodySize, decodedBodySize: item.decodedBodySize, transferSize: item.transferSize,
      duration: item.duration, responseEnd: item.responseEnd })))).map(item => {
      const name = redact(item.name); return { ...item, name: name.value, ...(name.sha256 ? { dataURLBytes: name.bytes, dataURLSha256: name.sha256 } : {}) };
    });
    const issues = [];
    const rows = raw.filter(item => /^https?:/.test(item.url)).map(item => {
      const completed = item.finishedAt !== undefined && item.finishedAt <= boundary;
      const prefix = item.response?.encodedDataLength ?? 0;
      const deltas = item.data.filter(value => value.timestamp <= boundary).reduce((sum, value) => sum + value.encodedBytes, 0);
      const observedBytes = completed ? item.finalEncodedResponseBytes : prefix + deltas;
      const resources = timing.filter(value => value.name === item.url);
      const duplicateURL = raw.filter(value => value.url === item.url).length > 1 || resources.length > 1;
      if (duplicateURL) issues.push({ requestId: item.requestId, issue: 'Repeated HTTP URL needs request-specific ResourceTiming association' });
      if (item.redirects?.length) issues.push({ requestId: item.requestId, issue: 'Redirect chain retained; preceding response bytes not fully attributed' });
      const resource = duplicateURL ? undefined : resources[0];
      const headers = Object.fromEntries(Object.entries(item.response?.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      const headerBytes = item.extraInfo?.headersText ? Buffer.byteLength(item.extraInfo.headersText) : null;
      const contentLength = Number(headers['content-length'] ?? NaN);
      const bodyComplete = Boolean(resource && resource.encodedBodySize === contentLength && contentLength > 0);
      const bodyBytes = resource?.encodedBodySize ?? null;
      const reconstructedBytes = bodyComplete && headerBytes !== null ? bodyBytes + headerBytes : null;
      const responseBytes = completed ? observedBytes : reconstructedBytes ?? Math.max(observedBytes, bodyBytes ?? 0);
      const nonnegativeOverhead = bodyBytes === null || responseBytes >= bodyBytes;
      if (!nonnegativeOverhead) issues.push({ requestId: item.requestId, issue: 'Observed response total is smaller than the ResourceTiming body' });
      const responseBytesComplete = (completed || reconstructedBytes !== null) && !duplicateURL && !item.redirects?.length && nonnegativeOverhead;
      return { requestId: item.requestId, url: item.url,
        path: item.url.startsWith(base) ? new URL(item.url).pathname.slice(new URL(base).pathname.length) || 'index.html' : null,
        type: item.type, completed, canceled: item.canceled ?? false, failure: item.failure ?? null,
        responseBytes, bodyBytes, decodedBodyBytes: resource?.decodedBodySize ?? null, contentEncoding: headers['content-encoding'] ?? null,
        responseBytesComplete, observedBytes, bodyComplete, headerBytes,
        responseOverheadBytes: responseBytesComplete && resource ? responseBytes - bodyBytes : null,
        method: completed ? 'CDP loadingFinished total' : reconstructedBytes !== null
          ? 'Complete ResourceTiming body plus exact responseReceivedExtraInfo headersText; CDP failure retained'
          : 'Lower bound: maximum observed CDP prefix/deltas or ResourceTiming body; unknown remaining overhead',
        fromDiskCache: item.response?.fromDiskCache ?? false, fromServiceWorker: item.response?.fromServiceWorker ?? false };
    });
    const responseBytes = rows.reduce((sum, item) => sum + item.responseBytes, 0);
    const complete = rows.every(item => item.responseBytesComplete);
    return { boundary, raw, timing, rows, responseBytes, knownBodyBytes: rows.reduce((sum, item) => sum + (item.bodyBytes ?? 0), 0),
      knownResponseOverheadBytes: rows.reduce((sum, item) => sum + (item.responseOverheadBytes ?? 0), 0),
      responseBytesComplete: complete, issues, canceledRequests: rows.filter(item => item.canceled).length,
      fourMiBResponseBudget: responseBytes > 4 * 1048576 ? 'fail' : complete ? 'pass' : 'unverified',
      nonHTTPRequests: raw.filter(item => !/^https?:/.test(item.url)),
      limits: 'Complete initial source view, two animation frames and network idle before subsequent interactions. All observed HTTP requests included. Request headers, DNS/TCP/TLS and unknown transport costs excluded.' };
  } };
}
