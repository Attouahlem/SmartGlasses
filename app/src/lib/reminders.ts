/**
 * Reminders ("remind me to take my medicine at 8", "every day at 8", "every monday at 9"):
 * stored in SQLite, delivered as local notifications (alarm-clock delivery for one-off reminders,
 * daily / weekly triggers for repeated ones), spoken aloud when the app is open.
 */
import * as Notifications from 'expo-notifications';
import * as SQLite from 'expo-sqlite';
import { useSyncExternalStore } from 'react';

import { sendToGlasses } from '@/lib/glasses';
import { t } from '@/lib/i18n';
import { getSettings } from '@/lib/settings';
import { sayNow } from '@/lib/speech';

export type Repeat = 'none' | 'daily' | 'weekly';

export type Reminder = {
  id: number;
  text: string;
  /** One-off: the exact time. Repeated: hour and minute are taken from it. */
  at: number;
  repeat: Repeat;
  /** Weekly: days of the week, 0 = Sunday … 6 = Saturday. */
  days: number[];
  /** Next time it rings (= at for a one-off reminder). */
  next: number;
  notifIds: string[];
};

type Row = { id: number; text: string; at: number; notif_id: string | null; repeat: string | null; days: string | null };

const CHANNEL = 'reminders';
let db: SQLite.SQLiteDatabase | null = null;
let items: Reminder[] = [];
const listeners = new Set<() => void>();

async function open() {
  if (db) return db;
  db = await SQLite.openDatabaseAsync('reminders.db');
  await db.execAsync(
    'CREATE TABLE IF NOT EXISTS reminders (id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT NOT NULL, at INTEGER NOT NULL, notif_id TEXT)',
  );
  // v2 columns (older installs are upgraded in place)
  const cols = await db.getAllAsync<{ name: string }>('PRAGMA table_info(reminders)');
  if (!cols.some((c) => c.name === 'repeat')) await db.execAsync("ALTER TABLE reminders ADD COLUMN repeat TEXT NOT NULL DEFAULT 'none'");
  if (!cols.some((c) => c.name === 'days')) await db.execAsync("ALTER TABLE reminders ADD COLUMN days TEXT NOT NULL DEFAULT ''");
  return db;
}

/** Next time a repeated reminder rings, from now. */
export function nextTime(at: number, repeat: Repeat, days: number[], now = Date.now()): number {
  if (repeat === 'none') return at;
  const base = new Date(at);
  for (let i = 0; i < 8; i++) {
    const d = new Date(now);
    d.setDate(d.getDate() + i);
    d.setHours(base.getHours(), base.getMinutes(), 0, 0);
    if (d.getTime() <= now) continue;
    if (repeat === 'daily' || days.includes(d.getDay())) return d.getTime();
  }
  return at;
}

function parseIds(v: string | null): string[] {
  if (!v) return [];
  try {
    const x = JSON.parse(v);
    return Array.isArray(x) ? x.map(String) : [String(x)];
  } catch {
    return [v]; // v1: one plain id
  }
}

function toReminder(r: Row): Reminder {
  const repeat = (r.repeat === 'daily' || r.repeat === 'weekly' ? r.repeat : 'none') as Repeat;
  const days = (r.days ?? '').split(',').filter(Boolean).map(Number);
  return { id: r.id, text: r.text, at: r.at, repeat, days, next: nextTime(r.at, repeat, days), notifIds: parseIds(r.notif_id) };
}

async function refresh() {
  const d = await open();
  // repeated reminders stay; one-off ones while still to come, or rang less than an hour ago
  const rows = await d.getAllAsync<Row>("SELECT * FROM reminders WHERE repeat != 'none' OR at > ?", Date.now() - 3_600_000);
  items = rows.map(toReminder).sort((a, b) => a.next - b.next);
  listeners.forEach((l) => l());
}

export function useReminders(): Reminder[] {
  return useSyncExternalStore(
    (l) => {
      listeners.add(l);
      return () => listeners.delete(l);
    },
    () => items,
  );
}

export function getReminders() {
  return items;
}

/** Called once at start: permissions, channel, and "speak it when it rings while the app is open". */
export async function startReminders() {
  Notifications.setNotificationHandler({
    handleNotification: async () => ({
      shouldShowBanner: true,
      shouldShowList: true,
      shouldPlaySound: true,
      shouldSetBadge: false,
    }),
  });
  await Notifications.setNotificationChannelAsync(CHANNEL, {
    name: t().notifChannel,
    // eslint-disable-next-line import/namespace -- re-exported enum the lint rule cannot follow
    importance: Notifications.AndroidImportance.MAX,
    vibrationPattern: [0, 400, 200, 400],
    sound: 'default',
  });
  await Notifications.requestPermissionsAsync().catch(() => null);
  Notifications.addNotificationReceivedListener((n) => {
    const text = n.request.content.data?.text;
    if (typeof text !== 'string') return;
    sendToGlasses({ type: 'vibrate', ms: 600 });
    void sayNow(t().reminderDue(text));
    void refresh();
  });
  // Tapped on the notification while the app was closed: read it once the app is open.
  Notifications.addNotificationResponseReceivedListener((r) => {
    const text = r.notification.request.content.data?.text;
    if (typeof text === 'string') void sayNow(t().reminderDue(text));
  });
  await refresh();
}

async function scheduleOnce(text: string, at: number): Promise<string | null> {
  const content = { title: t().reminderDue(text), body: whenSpoken(at), data: { text }, sound: 'default' };
  try {
    return await Notifications.scheduleNotificationAsync({
      content,
      trigger: { type: Notifications.SchedulableTriggerInputTypes.DATE, date: at, channelId: CHANNEL, delivery: 'alarmClock' },
    });
  } catch {
    // exact alarms not allowed on this phone: may be a few minutes late, but still rings
    try {
      return await Notifications.scheduleNotificationAsync({
        content,
        trigger: { type: Notifications.SchedulableTriggerInputTypes.DATE, date: at, channelId: CHANNEL },
      });
    } catch {
      return null;
    }
  }
}

/** Schedules the notification(s) of a reminder; returns their ids. */
async function schedule(text: string, at: number, repeat: Repeat, days: number[]): Promise<string[]> {
  const d = new Date(at);
  const hour = d.getHours();
  const minute = d.getMinutes();
  const content = { title: t().reminderDue(text), body: repeatSpoken(repeat, days), data: { text }, sound: 'default' };
  try {
    if (repeat === 'daily') {
      return [
        await Notifications.scheduleNotificationAsync({
          content,
          trigger: { type: Notifications.SchedulableTriggerInputTypes.DAILY, hour, minute, channelId: CHANNEL },
        }),
      ];
    }
    if (repeat === 'weekly') {
      const ids: string[] = [];
      for (const day of days) {
        ids.push(
          await Notifications.scheduleNotificationAsync({
            content,
            // expo weekday: 1 = Sunday … 7 = Saturday
            trigger: { type: Notifications.SchedulableTriggerInputTypes.WEEKLY, weekday: day + 1, hour, minute, channelId: CHANNEL },
          }),
        );
      }
      return ids;
    }
  } catch {
    return [];
  }
  const id = await scheduleOnce(text, at);
  return id ? [id] : [];
}

async function cancel(ids: string[]) {
  for (const id of ids) await Notifications.cancelScheduledNotificationAsync(id).catch(() => {});
}

export async function addReminder(text: string, at: number, repeat: Repeat = 'none', days: number[] = []): Promise<void> {
  const d = await open();
  const ids = await schedule(text, at, repeat, days);
  await d.runAsync(
    'INSERT INTO reminders (text, at, notif_id, repeat, days) VALUES (?, ?, ?, ?, ?)',
    text,
    at,
    JSON.stringify(ids),
    repeat,
    days.join(','),
  );
  await refresh();
}

/** Changes a reminder: its notifications are cancelled and scheduled again. */
export async function updateReminder(r: Reminder, text: string, at: number, repeat: Repeat, days: number[]) {
  await cancel(r.notifIds);
  const ids = await schedule(text, at, repeat, days);
  const d = await open();
  await d.runAsync(
    'UPDATE reminders SET text = ?, at = ?, notif_id = ?, repeat = ?, days = ? WHERE id = ?',
    text,
    at,
    JSON.stringify(ids),
    repeat,
    days.join(','),
    r.id,
  );
  await refresh();
}

export async function deleteReminder(r: Reminder) {
  await cancel(r.notifIds);
  const d = await open();
  await d.runAsync('DELETE FROM reminders WHERE id = ?', r.id);
  await refresh();
}

/** "today at 08:30" / "tomorrow at 20:00" / "12/24 at 09:00" in the app language. */
export function whenSpoken(at: number) {
  const s = t();
  const d = new Date(at);
  const now = new Date();
  const day0 = (x: Date) => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime();
  const diff = Math.round((day0(d) - day0(now)) / 86_400_000);
  const hh = String(d.getHours()).padStart(2, '0');
  const mm = String(d.getMinutes()).padStart(2, '0');
  const day = diff === 0 ? s.today : diff === 1 ? s.tomorrow : d.toLocaleDateString(getSettings().lang);
  return `${day} ${s.at} ${hh}:${mm}`;
}

/** Name of a day of the week (0 = Sunday) in the app language. */
export function weekdayName(day: number) {
  // 2023-01-01 was a Sunday
  return new Date(2023, 0, 1 + day).toLocaleDateString(getSettings().lang, { weekday: 'long' });
}

/** "" / "every day" / "every Monday, Thursday". */
export function repeatSpoken(repeat: Repeat, days: number[]) {
  const s = t();
  if (repeat === 'daily') return s.everyDay;
  if (repeat === 'weekly') return s.everyWeek(days.map(weekdayName).join('، '));
  return '';
}

/** Full spoken / shown time of a reminder: "tomorrow at 08:30 · every day". */
export function reminderWhen(r: Pick<Reminder, 'next' | 'repeat' | 'days'>) {
  const rep = repeatSpoken(r.repeat, r.days);
  return rep ? `${whenSpoken(r.next)} · ${rep}` : whenSpoken(r.next);
}

// ---------------------------------------------------------------------------------------------
// Understanding a spoken reminder (ar / fr / en)
// ---------------------------------------------------------------------------------------------

const AR_DIGITS = '٠١٢٣٤٥٦٧٨٩';

function clean(s: string) {
  return s
    .replace(/[٠-٩]/g, (c) => String(AR_DIGITS.indexOf(c)))
    .replace(/[ًٌٍَُِّْـ]/g, '')
    .replace(/[أإآ]/g, 'ا')
    .replace(/ى/g, 'ي')
    .toLowerCase();
}

const TRIGGERS =
  /(ajoute[rz]? un (?:nouveau )?rappel(?: pour| de)?|nouveau rappel(?: pour| de)?|add a (?:new )?reminder(?: to| for)?|new reminder(?: to| for)?|اضف تذكيرا?|اضافه تذكير|تذكير جديد|ذكرني|ذكريني|فكرني|نبهني|remind me|rappelle[- ]moi|rappelle[- ]toi)\s*/i;

/** The reminder's own words, without "remind me" / "add a reminder". */
export function reminderBody(sentence: string) {
  return clean(sentence).replace(TRIGGERS, ' ').replace(/\s+/g, ' ').trim();
}
/** Whole words only (also for Arabic, where \b does not work). */
const words = (alts: string) => new RegExp(String.raw`(?<![\p{L}\p{M}])(?:${alts})(?![\p{L}\p{M}])`, 'iu');
const EVENING = words(String.raw`مساء|المساء|الليل|بالليل|ليلا|العشيه|العشية|بعد الظهر|العصر|pm|p\.m\.|evening|tonight|afternoon|du soir|ce soir|de l'apres[- ]midi|de l’après[- ]midi|apres[- ]midi|après[- ]midi`);
const MORNING = words(String.raw`صباحا|الصباح|الصبح|am|a\.m\.|morning|du matin|matin`);
const TOMORROW = words(String.raw`غدا|غدوه|غدوة|بكره|بكرة|tomorrow|demain`);
const DAILY = words(String.raw`كل يوم|يوميا|كل الايام|every day|everyday|daily|each day|tous les jours|chaque jour|quotidiennement`);
/** Day names, 0 = Sunday. */
const WEEKDAYS: string[][] = [
  ['الاحد', 'احد', 'sunday', 'dimanche'],
  ['الاثنين', 'اثنين', 'التنين', 'monday', 'lundi'],
  ['الثلاثاء', 'ثلاثاء', 'الثلاثا', 'tuesday', 'mardi'],
  ['الاربعاء', 'اربعاء', 'الاربعا', 'wednesday', 'mercredi'],
  ['الخميس', 'خميس', 'thursday', 'jeudi'],
  ['الجمعه', 'الجمعة', 'جمعه', 'جمعة', 'friday', 'vendredi'],
  ['السبت', 'سبت', 'saturday', 'samedi'],
];
const WEEKLY = words(String.raw`كل|every|chaque|tous les`);

/**
 * Finds the time in a sentence. Returns the timestamp and the sentence without the time words,
 * or null when no time is understood.
 */
export function parseReminder(
  sentence: string,
  now = new Date(),
): { text: string; at: number; repeat: Repeat; days: number[] } | null {
  let s = clean(sentence).replace(TRIGGERS, ' ');
  let at: Date | null = null;
  // repetition: "every day", "every monday and thursday" (said with "every" / "chaque" / "كل")
  let repeat: Repeat = 'none';
  let days: number[] = [];
  if (DAILY.test(s)) {
    repeat = 'daily';
    s = s.replace(DAILY, ' ');
  } else if (WEEKLY.test(s)) {
    WEEKDAYS.forEach((names, day) => {
      const re = words(names.join('|') + '|' + names.map((n) => n + 's').join('|'));
      if (re.test(s)) {
        days.push(day);
        s = s.replace(re, ' ');
      }
    });
    if (days.length) {
      repeat = 'weekly';
      s = s.replace(new RegExp(WEEKLY.source, 'giu'), ' ').replace(words(String.raw`يوم|et|and|و`), ' ');
    }
  }

  // 1) relative: "in 10 minutes", "بعد ساعة", "dans 2 heures", "بعد نصف ساعة"
  const rel = s.match(
    /(بعد|in|dans)\s+(\d+|نص|نصف|half an?|une demi[- ])?\s*(دقيقه|دقيقة|دقائق|دقايق|minutes?|mins?|ساعه|ساعة|ساعات|hours?|heures?)/i,
  );
  if (rel) {
    const unit = rel[3];
    const isHour = /ساع|hour|heure/i.test(unit);
    const n = rel[2] && /\d/.test(rel[2]) ? Number(rel[2]) : rel[2] ? 0.5 : 1;
    at = new Date(now.getTime() + n * (isHour ? 60 : 1) * 60_000);
    s = s.replace(rel[0], ' ');
  } else {
    // 2) clock time: "الساعة 8", "at 8:30", "à 20h15", "8 و نص", "8h"
    // a number right after "at / الساعة / à" wins over any other number in the sentence
    const tail = String.raw`(\d{1,2})(?:\s*[:h.]\s*(\d{2})|\s*(?:و\s*(نص|نصف|ربع|ثلث)))?\s*(?:heures?|h|o'?clock)?`;
    const clock =
      s.match(new RegExp(String.raw`(?:الساعه|الساعة|على|at|à|vers)\s*` + tail, 'i')) ?? s.match(new RegExp(tail, 'i'));
    if (clock && Number(clock[1]) <= 24) {
      let h = Number(clock[1]);
      let m = clock[2] ? Number(clock[2]) : 0;
      if (clock[3]) m = /نص/.test(clock[3]) ? 30 : clock[3] === 'ربع' ? 15 : 20;
      const evening = EVENING.test(s);
      const morning = MORNING.test(s);
      if (evening && h < 12) h += 12;
      if (morning && h === 12) h = 0;
      const tomorrow = TOMORROW.test(s);
      const d = new Date(now);
      d.setSeconds(0, 0);
      d.setHours(h % 24, m);
      if (tomorrow) d.setDate(d.getDate() + 1);
      // repeated reminders keep the hour as said ("every day at 8" = 08:00); nextTime() picks the day
      else if (repeat === 'none' && d.getTime() <= now.getTime()) {
        // "at 8" said at 10:00 → 20:00 if it was not said "in the morning", else tomorrow
        if (!morning && !evening && h < 12 && h + 12 > now.getHours()) d.setHours(h + 12);
        else d.setDate(d.getDate() + 1);
      }
      at = d;
      s = s.replace(clock[0], ' ');
    }
  }
  if (!at) return null;

  const text = s
    .replace(EVENING, ' ')
    .replace(MORNING, ' ')
    .replace(TOMORROW, ' ')
    .replace(/(^|\s)(بال)/, '$1ال')
    .replace(/^\s*(ب|بان|ان|to|de|d'|that|que)\s+/i, '')
    .replace(/\s+/g, ' ')
    .trim();
  if (repeat !== 'none') at = new Date(nextTime(at.getTime(), repeat, days, now.getTime()));
  days = [...new Set(days)].sort();
  return { text: text || sentence.trim(), at: at.getTime(), repeat, days };
}
