export type Grade = 'again' | 'hard' | 'good';

export interface ReviewItem {
  id: string;
  title: string;
  href: string;
  track: string;
  box: number;
  dueAt: number;
  lastGrade?: Grade;
}

export const STORAGE_KEY = 'mde-leitner-queue-v1';
export const INTERVAL_DAYS = [0, 1, 2, 4, 7, 14] as const;
export const SITE_ORIGIN = 'https://moderndataengineer.uk';

const DAY_MS = 24 * 60 * 60 * 1000;

export function gradeCard(
  item: ReviewItem,
  grade: Grade,
  nowMs: number = Date.now(),
): ReviewItem {
  if (grade === 'again') {
    return { ...item, box: 1, dueAt: nowMs, lastGrade: grade };
  }
  if (grade === 'hard') {
    const safeBox = Math.min(5, Math.max(1, item.box));
    return { ...item, box: safeBox, dueAt: nowMs + DAY_MS, lastGrade: grade };
  }
  const nextBox = Math.min(5, Math.max(1, item.box) + 1);
  return {
    ...item,
    box: nextBox,
    dueAt: nowMs + INTERVAL_DAYS[nextBox] * DAY_MS,
    lastGrade: grade,
  };
}

export function getDueCards(
  items: ReviewItem[],
  nowMs: number = Date.now(),
): ReviewItem[] {
  return items
    .filter((item) => item.dueAt <= nowMs)
    .sort((a, b) => a.dueAt - b.dueAt);
}

export function pickInterleavedMix(
  items: ReviewItem[],
  count: number = 5,
): ReviewItem[] {
  if (count <= 0 || items.length === 0) return [];
  const buckets = new Map<string, ReviewItem[]>();
  for (const item of [...items].sort((a, b) => a.dueAt - b.dueAt)) {
    const list = buckets.get(item.track) ?? [];
    list.push(item);
    buckets.set(item.track, list);
  }
  const picked: ReviewItem[] = [];
  const keys = [...buckets.keys()];
  while (picked.length < count) {
    let added = false;
    for (const key of keys) {
      const list = buckets.get(key);
      if (list && list.length > 0) {
        picked.push(list.shift()!);
        added = true;
        if (picked.length >= count) break;
      }
    }
    if (!added) break;
  }
  return picked;
}

function isValidItem(value: unknown): value is ReviewItem {
  if (!value || typeof value !== 'object') return false;
  const v = value as Record<string, unknown>;
  return (
    typeof v.id === 'string' &&
    typeof v.title === 'string' &&
    typeof v.href === 'string' &&
    typeof v.track === 'string' &&
    typeof v.box === 'number' &&
    typeof v.dueAt === 'number'
  );
}

function resolveStorage(storage?: Storage | null): Storage | null {
  if (storage !== undefined) return storage;
  try {
    return typeof globalThis.localStorage !== 'undefined'
      ? globalThis.localStorage
      : null;
  } catch {
    return null;
  }
}

export function loadQueue(storage?: Storage | null): ReviewItem[] {
  const store = resolveStorage(storage);
  if (!store) return [];
  try {
    const raw = store.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed.filter(isValidItem);
  } catch {
    return [];
  }
}

export function saveQueue(
  items: ReviewItem[],
  storage?: Storage | null,
): boolean {
  const store = resolveStorage(storage);
  if (!store) return false;
  try {
    store.setItem(STORAGE_KEY, JSON.stringify(items));
    return true;
  } catch {
    return false;
  }
}

function escapeCsvCell(value: string): string {
  return `"${value.replaceAll('"', '""')}"`;
}

export function exportAnkiCsv(items: ReviewItem[]): string {
  const rows = ['Front,Back,Tags'];
  for (const item of items) {
    const backUrl = item.href.startsWith('http')
      ? item.href
      : `${SITE_ORIGIN}${item.href.startsWith('/') ? '' : '/'}${item.href}`;
    rows.push(
      [
        escapeCsvCell(item.title),
        escapeCsvCell(backUrl),
        escapeCsvCell(`${item.track} box-${item.box}`),
      ].join(','),
    );
  }
  return rows.join('\n');
}
