/**
 * History (SQLite): every announced object and every alert, with time and place,
 * so the user can search "where was the chair?" or "what did I see yesterday?".
 */
import * as SQLite from 'expo-sqlite';

export type HistoryKind = 'object' | 'text' | 'battery' | 'sos';

export type HistoryEntry = {
  id: number;
  kind: HistoryKind;
  /** English class key for objects, or the read text for 'text'. */
  label: string;
  detail: string;
  ts: number;
  lat: number | null;
  lon: number | null;
};

let dbPromise: Promise<SQLite.SQLiteDatabase> | null = null;
const listeners = new Set<() => void>();

function db() {
  dbPromise ??= (async () => {
    const d = await SQLite.openDatabaseAsync('history.db');
    await d.execAsync(`
      PRAGMA journal_mode = WAL;
      CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kind TEXT NOT NULL,
        label TEXT NOT NULL,
        detail TEXT NOT NULL DEFAULT '',
        ts INTEGER NOT NULL,
        lat REAL,
        lon REAL
      );
      CREATE INDEX IF NOT EXISTS history_ts ON history(ts);
      CREATE INDEX IF NOT EXISTS history_label ON history(label);
    `);
    return d;
  })();
  return dbPromise;
}

export async function addHistory(
  kind: HistoryKind,
  label: string,
  detail = '',
  pos: { lat: number; lon: number } | null = null,
) {
  await (await db()).runAsync(
    'INSERT INTO history (kind, label, detail, ts, lat, lon) VALUES (?, ?, ?, ?, ?, ?)',
    kind,
    label,
    detail,
    Date.now(),
    pos?.lat ?? null,
    pos?.lon ?? null,
  );
  listeners.forEach((l) => l());
}

export type HistoryFilter = {
  /** English class keys to match (from findLabels). Empty = any. */
  labels?: string[];
  /** Free text matched against read text / details. */
  text?: string;
  from?: number;
  to?: number;
};

export async function searchHistory(f: HistoryFilter = {}, limit = 300): Promise<HistoryEntry[]> {
  const where: string[] = [];
  const args: (string | number)[] = [];
  const ors: string[] = [];
  if (f.labels?.length) {
    ors.push(`label IN (${f.labels.map(() => '?').join(',')})`);
    args.push(...f.labels);
  }
  if (f.text?.trim()) {
    ors.push('(label LIKE ? OR detail LIKE ?)');
    args.push(`%${f.text.trim()}%`, `%${f.text.trim()}%`);
  }
  if (ors.length) where.push(`(${ors.join(' OR ')})`);
  if (f.from != null) {
    where.push('ts >= ?');
    args.push(f.from);
  }
  if (f.to != null) {
    where.push('ts <= ?');
    args.push(f.to);
  }
  const sql = `SELECT * FROM history ${where.length ? 'WHERE ' + where.join(' AND ') : ''} ORDER BY ts DESC LIMIT ${limit}`;
  return (await db()).getAllAsync<HistoryEntry>(sql, ...args);
}

/** Most recent sighting of an object (for "where was …?"). */
export async function lastSeen(label: string): Promise<HistoryEntry | null> {
  return (await db()).getFirstAsync<HistoryEntry>(
    'SELECT * FROM history WHERE kind = ? AND label = ? ORDER BY ts DESC LIMIT 1',
    'object',
    label,
  );
}

export async function deleteHistory(id: number) {
  await (await db()).runAsync('DELETE FROM history WHERE id = ?', id);
  listeners.forEach((l) => l());
}

export async function clearHistory() {
  await (await db()).runAsync('DELETE FROM history');
  listeners.forEach((l) => l());
}

export function onHistoryChange(l: () => void) {
  listeners.add(l);
  return () => {
    listeners.delete(l);
  };
}

export function mapLink(lat: number, lon: number) {
  return `https://maps.google.com/?q=${lat.toFixed(6)},${lon.toFixed(6)}`;
}
