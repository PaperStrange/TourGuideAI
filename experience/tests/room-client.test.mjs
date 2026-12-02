import test from 'node:test';
import assert from 'node:assert/strict';
import { createRoomClient, MIN_RECONNECT_DELAY_MS } from '../src/home/room-client.js';

const session = { roomId: 'room-1', inviteToken: 'invite-1' };
const room = revision => ({ id: 'room-1', revision });
const json = value => new Response(JSON.stringify(value), { headers: { 'content-type': 'application/json' } });
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));
async function until(check, timeoutMs = 3000) {
  const start = Date.now();
  while (!check()) {
    if (Date.now() - start > timeoutMs) throw new Error('Timed out waiting for the expected room updates.');
    await wait(5);
  }
}
// 以给定事件序列构造一个会自行结束的 SSE 响应
function eventStream(revisions) {
  const encoder = new TextEncoder();
  const body = new ReadableStream({
    start(controller) {
      for (const revision of revisions) controller.enqueue(encoder.encode(`event: room\ndata: ${JSON.stringify(room(revision))}\n\n`));
      controller.close();
    },
  });
  return new Response(body, { headers: { 'content-type': 'text/event-stream' } });
}

test('polling follows a restarted service after a failed read, but ignores stale snapshots within one connection', async () => {
  // 40 → 连接失败 → 服务重启后从 3 开始；同一连接内的 2 是旧版本，不得覆盖 3
  const script = [() => json({ room: room(40) }), () => { throw new TypeError('connection refused'); },
    () => json({ room: room(3) }), () => json({ room: room(2) }), () => json({ room: room(4) })];
  const client = createRoomClient({ transport: 'poll', pollIntervalMs: 5, reconnectDelayMs: 1,
    fetchImpl: async () => (script.shift() ?? (() => json({ room: room(4) })))() });
  const seen = [];
  const subscription = client.subscribe(session, { onRoom: value => seen.push(value.revision) });
  try { await until(() => seen.includes(4)); } finally { subscription.close(); }
  assert.deepEqual(seen, [40, 3, 4]);
});

test('server-sent events accept the first snapshot of each new connection, even after a revision reset', async () => {
  // 第一条连接送出 40 后结束；重连后服务已从 3 重新计数，其后的 2 为旧版本
  const streams = [[40], [3, 2, 5]];
  const client = createRoomClient({ transport: 'sse', reconnectDelayMs: 1,
    fetchImpl: async () => eventStream(streams.shift() ?? []) });
  const seen = [];
  const subscription = client.subscribe(session, { onRoom: value => seen.push(value.revision) });
  try { await until(() => seen.includes(5)); } finally { subscription.close(); }
  assert.deepEqual(seen, [40, 3, 5]);
});

test('a zero reconnect delay cannot make the event stream retry in a tight loop', async () => {
  let attempts = 0;
  const client = createRoomClient({ transport: 'sse', reconnectDelayMs: 0,
    fetchImpl: async () => { attempts++; throw new TypeError('service down'); } });
  const subscription = client.subscribe(session, { onRoom() {}, onError() {} });
  // 下限内只允许首次尝试；旧实现会以 setTimeout(0) 反复重连
  await wait(MIN_RECONNECT_DELAY_MS / 2);
  const early = attempts;
  subscription.close();
  assert.equal(early, 1);
});
