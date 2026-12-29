import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import {
  INTERVAL_DAYS,
  exportAnkiCsv,
  getDueCards,
  gradeCard,
  loadQueue,
  pickInterleavedMix,
  saveQueue,
  type ReviewItem,
} from './leitner.ts';

const DAY_MS = 24 * 60 * 60 * 1000;

function makeItem(overrides: Partial<ReviewItem> = {}): ReviewItem {
  return {
    id: 'spark-skew-salting',
    title: 'Spark Skew Salting',
    href: '/learn/pyspark/',
    track: 'pyspark',
    box: 1,
    dueAt: 0,
    ...overrides,
  };
}

describe('leitner spaced-repetition engine', () => {
  it('promotes box on good and caps at box 5', () => {
    const now = 1_700_000_000_000;
    const promoted = gradeCard(makeItem({ box: 1 }), 'good', now);
    assert.equal(promoted.box, 2);
    assert.equal(promoted.lastGrade, 'good');
    assert.equal(promoted.dueAt, now + INTERVAL_DAYS[2] * DAY_MS);

    const capped = gradeCard(makeItem({ box: 5 }), 'good', now);
    assert.equal(capped.box, 5);
    assert.equal(capped.dueAt, now + INTERVAL_DAYS[5] * DAY_MS);
  });

  it('keeps box on hard with at least +1 day schedule', () => {
    const now = 1_700_000_000_000;
    const hard = gradeCard(makeItem({ box: 3 }), 'hard', now);
    assert.equal(hard.box, 3);
    assert.equal(hard.lastGrade, 'hard');
    assert.equal(hard.dueAt, now + 1 * DAY_MS);
  });

  it('resets box to 1 and makes due immediately on again', () => {
    const now = 1_700_000_000_000;
    const reset = gradeCard(makeItem({ box: 4 }), 'again', now);
    assert.equal(reset.box, 1);
    assert.equal(reset.lastGrade, 'again');
    assert.equal(reset.dueAt, now);
  });

  it('returns only due cards sorted oldest-due first', () => {
    const now = 10_000;
    const items = [
      makeItem({ id: 'future', dueAt: 20_000 }),
      makeItem({ id: 'late', dueAt: 5_000 }),
      makeItem({ id: 'oldest', dueAt: 1_000 }),
      makeItem({ id: 'now', dueAt: 10_000 }),
    ];
    const due = getDueCards(items, now);
    assert.deepEqual(
      due.map((i) => i.id),
      ['oldest', 'late', 'now'],
    );
  });

  it('interleaves mix across distinct tracks before repeating', () => {
    const items = [
      makeItem({ id: 'p1', track: 'pyspark', dueAt: 1 }),
      makeItem({ id: 'p2', track: 'pyspark', dueAt: 2 }),
      makeItem({ id: 'p3', track: 'pyspark', dueAt: 3 }),
      makeItem({ id: 's1', track: 'sql', dueAt: 4 }),
      makeItem({ id: 'd1', track: 'databricks', dueAt: 5 }),
      makeItem({ id: 'o1', track: 'dataops', dueAt: 6 }),
    ];
    const mix = pickInterleavedMix(items, 5);
    assert.equal(mix.length, 5);
    const firstFourTracks = new Set(mix.slice(0, 4).map((i) => i.track));
    assert.equal(firstFourTracks.size, 4);
  });

  it('returns empty array safely when localStorage is corrupted or throws', () => {
    const badStorage = {
      getItem: () => '{not valid json',
      setItem: () => {},
    } as unknown as Storage;
    assert.deepEqual(loadQueue(badStorage), []);

    const throwingStorage = {
      getItem: () => {
        throw new Error('SecurityError');
      },
      setItem: () => {
        throw new Error('QuotaExceededError');
      },
    } as unknown as Storage;
    assert.deepEqual(loadQueue(throwingStorage), []);
    assert.equal(saveQueue([makeItem()], throwingStorage), false);
    assert.deepEqual(loadQueue(null), []);
  });

  it('round-trips valid queue through storage', () => {
    const map = new Map<string, string>();
    const storage = {
      getItem: (k: string) => map.get(k) ?? null,
      setItem: (k: string, v: string) => {
        map.set(k, v);
      },
    } as unknown as Storage;
    const items = [makeItem({ id: 'a' }), makeItem({ id: 'b', box: 3 })];
    assert.equal(saveQueue(items, storage), true);
    assert.deepEqual(loadQueue(storage), items);
  });

  it('exports RFC 4180 escaped Anki CSV', () => {
    const csv = exportAnkiCsv([
      makeItem({
        id: 'quote-id',
        title: 'Delta "MERGE", Partition Pruning',
        href: '/learn/databricks/',
        track: 'databricks',
        box: 2,
      }),
    ]);
    const lines = csv.split('\n');
    assert.equal(lines[0], 'Front,Back,Tags');
    assert.equal(
      lines[1],
      '"Delta ""MERGE"", Partition Pruning","https://moderndataengineer.uk/learn/databricks/","databricks box-2"',
    );
  });
});
