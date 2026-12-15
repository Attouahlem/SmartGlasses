/**
 * Reminders ("remind me to take my medicine at 8"): stored in SQLite, delivered as local
 * notifications at the exact minute (alarm-clock delivery), spoken aloud when the app is open.
 */
import * as Notifications from 'expo-notifications';
import * as SQLite from 'expo-sqlite';
import { useSyncExternalStore } from 'react';

import { sendToGlasses } from '@/lib/glasses';
import { t } from '@/lib/i18n';
import { getSettings } from '@/lib/settings';
import { sayNow } from '@/lib/speech';

export type Reminder = { id: number; text: string; at: number; notifId: string | null };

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
  return db;
}

async function refresh() {
  const d = await open();
  // keep reminders that are still to come, or rang less than an hour ago
  const rows = await d.getAllAsync<{ id: number; text: string; at: number; notif_id: string | null }>(
    'SELECT * FROM reminders WHERE at > ? ORDER BY at',
    Date.now() - 3_600_000,
  );
  items = rows.map((r) => ({ id: r.id, text: r.text, at: r.at, notifId: r.notif_id }));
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

async function schedule(text: string, at: number): Promise<string | null> {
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

export async function addReminder(text: string, at: number): Promise<Reminder> {
  const d = await open();
  const notifId = await schedule(text, at);
  const res = await d.runAsync('INSERT INTO reminders (text, at, notif_id) VALUES (?, ?, ?)', text, at, notifId);
  await refresh();
  return { id: res.lastInsertRowId, text, at, notifId };
}

export async function deleteReminder(r: Reminder) {
  if (r.notifId) await Notifications.cancelScheduledNotificationAsync(r.notifId).catch(() => {});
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

const TRIGGERS = /(ذكرني|ذكريني|فكرني|نبهني|remind me|rappelle[- ]moi|rappelle[- ]toi)\s*/i;
/** Whole words only (also for Arabic, where \b does not work). */
const words = (alts: string) => new RegExp(String.raw`(?<![\p{L}\p{M}])(?:${alts})(?![\p{L}\p{M}])`, 'iu');
const EVENING = words(String.raw`مساء|المساء|الليل|بالليل|ليلا|العشيه|العشية|بعد الظهر|العصر|pm|p\.m\.|evening|tonight|afternoon|du soir|ce soir|de l'apres[- ]midi|de l’après[- ]midi|apres[- ]midi|après[- ]midi`);
const MORNING = words(String.raw`صباحا|الصباح|الصبح|am|a\.m\.|morning|du matin|matin`);
const TOMORROW = words(String.raw`غدا|غدوه|غدوة|بكره|بكرة|tomorrow|demain`);

/**
 * Finds the time in a sentence. Returns the timestamp and the sentence without the time words,
 * or null when no time is understood.
 */
export function parseReminder(sentence: string, now = new Date()): { text: string; at: number } | null {
  let s = clean(sentence).replace(TRIGGERS, ' ');
  let at: Date | null = null;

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
      else if (d.getTime() <= now.getTime()) {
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
  return { text: text || sentence.trim(), at: at.getTime() };
}
