import { MOMENTS, PERSPECTIVE_CHAPTER } from '../content/perspectives.js';
import { normalizePerspectiveView } from '../runtime/view-state.js';

export const STORAGE_KEY = 'tourguideai:perspective:v1';
export const MAX_NOTE_LENGTH = 500;
const ids = new Set(MOMENTS.map(moment => moment.id));
const object = value => value && typeof value === 'object' && !Array.isArray(value);
export const validMomentId = id => ids.has(id);

export function normalizeView(value) {
  if (!object(value)) return null;
  if (value.kind === 'walk') {
    const pose = normalizePerspectiveView(value.pose);
    return pose ? { kind: 'walk', pose } : null;
  }
  if (value.kind === 'story' && ['scale', 'x', 'y'].every(key => typeof value[key] === 'number' && Number.isFinite(value[key]))) {
    return { kind: 'story', scale: Math.max(1, Math.min(2, value.scale)),
      x: Math.max(0, Math.min(1, value.x)), y: Math.max(0, Math.min(1, value.y)) };
  }
  return null;
}

export function normalizeMoment(value) {
  if (!object(value) || !ids.has(value.momentId) || typeof value.note !== 'string' || value.note.length > MAX_NOTE_LENGTH) return null;
  const view = normalizeView(value.view);
  return view ? { momentId: value.momentId, note: value.note, view } : null;
}

export function createRecord({ mode = 'walk', locale = 'en' } = {}) {
  return { version: 1, chapter: PERSPECTIVE_CHAPTER.id, mode: mode === 'story' ? 'story' : 'walk',
    locale: locale === 'zh' ? 'zh' : 'en', index: 0, revealedIds: [], moments: [],
    trial: { assignment: mode === 'story' ? 'story' : 'walk', source: 'random', crossover: false },
    reflections: { walk: null, story: null }, continuation: null };
}

// 每种形式各有一份感受（走查 W-B D2，发布检查 G9）：第二种形式不会带出第一种形式的分数与理由
export function normalizeReflection(value) {
  if (!object(value) || !Number.isInteger(value.score) || value.score < 1 || value.score > 5) return null;
  return { score: value.score, note: typeof value.note === 'string' ? value.note.slice(0, MAX_NOTE_LENGTH) : '' };
}

// “继续看看”提议的记录（决定 D14）：是否启用、提出时间、回答与回答时间；旧记录没有此字段时为 null
const isoTime = value => typeof value === 'string' && value.length <= 40 && !Number.isNaN(Date.parse(value)) ? value : null;
export function normalizeContinuation(value) {
  if (!object(value)) return null;
  const response = ['continue', 'finish'].includes(value.response) ? value.response : null;
  return { enabled: value.enabled !== false, offeredAt: isoTime(value.offeredAt),
    response, respondedAt: response ? isoTime(value.respondedAt) : null };
}

export function normalizeRecord(raw) {
  if (!object(raw) || raw.version !== 1 || raw.chapter !== PERSPECTIVE_CHAPTER.id) return null;
  const record = createRecord(raw);
  record.index = Number.isInteger(raw.index) ? Math.max(0, Math.min(MOMENTS.length - 1, raw.index)) : 0;
  record.revealedIds = Array.isArray(raw.revealedIds) ? [...new Set(raw.revealedIds.filter(id => ids.has(id)))] : [];
  const moments = new Map();
  for (const input of Array.isArray(raw.moments) ? raw.moments.slice(0, 20) : []) {
    const moment = normalizeMoment(input);
    if (moment) moments.set(moment.momentId, moment);
  }
  record.moments = [...moments.values()].slice(0, MOMENTS.length);
  if (object(raw.trial)) record.trial = {
    assignment: raw.trial.assignment === 'story' ? 'story' : 'walk',
    source: ['random', 'link', 'choice'].includes(raw.trial.source) ? raw.trial.source : 'choice',
    crossover: raw.trial.crossover === true,
  };
  record.continuation = normalizeContinuation(raw.continuation);
  if (object(raw.reflections)) {
    for (const mode of ['walk', 'story']) record.reflections[mode] = normalizeReflection(raw.reflections[mode]);
  } else if (object(raw.feedback)) {
    // 旧记录只有一份 feedback：按保存时的形式放回对应位置
    record.reflections[raw.feedback.mode === 'story' ? 'story' : 'walk'] = normalizeReflection(raw.feedback);
  }
  return record;
}

export function readRecord(storage) {
  try { return normalizeRecord(JSON.parse(storage.getItem(STORAGE_KEY))); } catch { return null; }
}
export function writeRecord(storage, record) {
  const normalized = normalizeRecord(record);
  if (!normalized) return false;
  try { storage.setItem(STORAGE_KEY, JSON.stringify(normalized)); return true; } catch { return false; }
}
export function saveMoment(record, input) {
  const normalized = normalizeRecord(record), moment = normalizeMoment(input);
  if (!normalized || !moment) throw new Error('Invalid personal moment');
  normalized.moments = normalized.moments.filter(item => item.momentId !== moment.momentId);
  normalized.moments.push(moment);
  return normalized;
}
export function removeMoment(record, id) {
  const normalized = normalizeRecord(record);
  if (!normalized) throw new Error('Invalid perspective record');
  normalized.moments = normalized.moments.filter(item => item.momentId !== id);
  return normalized;
}

export function feedbackReport(record) {
  const value = normalizeRecord(record);
  if (!value || (!value.reflections.walk && !value.reflections.story)) return null;
  return { version: 2, experiment: 'borrow-eyes-r27', chapter: value.chapter,
    locale: value.locale, trial: value.trial, continuation: value.continuation, viewedMoments: value.revealedIds,
    savedMomentCount: value.moments.length, reflections: value.reflections,
    notice: 'One local self-report. Not a controlled study result. Personal saved notes and camera positions are excluded.' };
}
