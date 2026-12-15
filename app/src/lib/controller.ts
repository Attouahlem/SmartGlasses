/**
 * Glue between voice commands and the screens.
 * Screens register their actions here; the voice handler in the root layout calls them.
 */
import { router } from 'expo-router';

import { labelName } from '@/i18n/labels';
import { batteryAlert, batteryPercent, cancelSos, startSos } from '@/lib/alerts';
import { parseCommand } from '@/lib/commands';
import { lastSeen } from '@/lib/history';
import { t } from '@/lib/i18n';
import { placeName } from '@/lib/location';
import { addReminder, getReminders, parseReminder, whenSpoken } from '@/lib/reminders';
import { scanWay } from '@/lib/scan';
import { answer, sayWhatISaw } from '@/lib/ask';
import { repeatNav, savePlace, startNav, stopNav } from '@/lib/nav';
import { getSettings } from '@/lib/settings';
import { say, sayNow } from '@/lib/speech';
import { isLocked } from '@/lib/lock';
import { listenOnce } from '@/lib/voice';

type GuideControl = { start(): Promise<void>; stop(): Promise<void> };
type TranslateControl = { run(): Promise<void> };
type HistoryControl = { search(labels: string[]): Promise<number> };

export const controls: {
  guide?: GuideControl;
  translate?: TranslateControl;
  history?: HistoryControl;
} = {};

export function whenText(ts: number): string {
  const s = t();
  const d = new Date(ts);
  const now = new Date();
  const day0 = (x: Date) => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime();
  const diff = Math.round((day0(now) - day0(d)) / 86_400_000);
  const time = d.toLocaleTimeString(getSettings().lang, { hour: '2-digit', minute: '2-digit' });
  const day = diff === 0 ? s.today : diff === 1 ? s.yesterday : d.toLocaleDateString(getSettings().lang);
  return `${day} ${time}`;
}

/** Waits for a screen to register its controls after navigation. */
async function waitFor<K extends keyof typeof controls>(key: K, ms = 3000) {
  const end = Date.now() + ms;
  while (!controls[key] && Date.now() < end) await new Promise((r) => setTimeout(r, 100));
  return controls[key];
}

/** Mic button → listen → run the command. */
export async function voiceCommand() {
  const heard = await listenOnce();
  if (!heard) {
    void sayNow(t().notUnderstood);
    return;
  }
  await runCommand(heard, false);
}

/**
 * Runs one spoken sentence. `handsFree`: heard by the always-on microphone, so speech that is
 * not a command (people talking nearby) is ignored silently.
 */
export async function runCommand(heard: string, handsFree: boolean) {
  const s = t();
  const cmd = parseCommand(heard);
  if (handsFree && cmd.kind === 'unknown') return;
  // behind the fingerprint lock only the emergency words work
  if (isLocked() && cmd.kind !== 'sos' && cmd.kind !== 'cancel') return;
  switch (cmd.kind) {
    case 'start':
      router.navigate('/');
      await (await waitFor('guide'))?.start();
      break;
    case 'stop':
      stopNav();
      await controls.guide?.stop();
      break;
    case 'navigate':
      router.navigate('/');
      await startNav(cmd.dest);
      // obstacles, cars and stairs keep being announced while walking
      await (await waitFor('guide'))?.start();
      break;
    case 'stopNav':
      stopNav();
      break;
    case 'savePlace':
      await savePlace(cmd.name);
      break;
    case 'repeat':
      await repeatNav();
      break;
    case 'translate':
      router.navigate('/translate');
      await (await waitFor('translate'))?.run();
      break;
    case 'history':
      router.navigate('/history');
      break;
    case 'settings':
      router.navigate('/settings');
      break;
    case 'search': {
      router.navigate('/history');
      const n = (await (await waitFor('history'))?.search(cmd.labels)) ?? 0;
      void say(n ? s.results(n) : s.noResults);
      break;
    }
    case 'whereWas': {
      const key = cmd.labels[0];
      const name = labelName(key, getSettings().lang);
      const e = await lastSeen(key);
      if (!e) {
        void say(s.neverSeen(name));
        break;
      }
      const place = e.lat != null && e.lon != null ? await placeName({ lat: e.lat, lon: e.lon }) : '';
      void say(s.lastSeen(name, whenText(e.ts), place));
      router.navigate('/history');
      await (await waitFor('history'))?.search([key]);
      break;
    }
    case 'battery': {
      const pct = await batteryPercent();
      void say(s.batteryIs(pct));
      break;
    }
    case 'sos':
      startSos();
      break;
    case 'cancel':
      cancelSos();
      break;
    case 'help':
      void say(s.help);
      break;
    case 'scan':
      await scanWay();
      break;
    case 'remind':
      await saveSpokenReminder(cmd.text);
      break;
    case 'ask':
      await answer(cmd.topic);
      break;
    case 'seen':
      // answered by voice only: guidance keeps running on its screen
      await sayWhatISaw(cmd.daysAgo, cmd.part);
      break;
    case 'reminders':
      readReminders();
      break;
    default:
      void say(s.notUnderstood);
  }
}

/**
 * Saves a spoken reminder. When the sentence has no time ("remind me of my medicine"),
 * asks "at what time?" and listens once more.
 */
export async function saveSpokenReminder(sentence: string) {
  const s = t();
  let r = parseReminder(sentence);
  if (!r) {
    await sayNow(s.askWhen);
    const when = await listenOnce();
    if (when) {
      const timed = parseReminder(when);
      if (timed) {
        const text = sentence.replace(/(ذكرني|ذكّرني|ذكريني|ذكّريني|فكرني|نبهني|remind me( to)?|rappelle[- ]moi( de)?)/gi, '').trim();
        r = { text: text || timed.text, at: timed.at };
      }
    }
  }
  if (!r) {
    void say(s.reminderNoTime);
    return false;
  }
  if (r.at <= Date.now()) {
    void say(s.reminderPast);
    return false;
  }
  await addReminder(r.text, r.at);
  void say(s.reminderAdded(r.text, whenSpoken(r.at)));
  return true;
}

/** Reminders screen button: listen for a whole reminder. */
export async function sayAReminder() {
  await sayNow(t().sayReminder);
  const heard = await listenOnce(10000);
  if (heard) await saveSpokenReminder(heard);
}

/** Says how many reminders there are, then each one with its time. */
export function readReminders() {
  const s = t();
  const list = getReminders().filter((r) => r.at > Date.now());
  if (!list.length) {
    void say(s.noReminders);
    return;
  }
  void say(s.remindersCount(list.length));
  for (const r of list) void say(`${r.text}، ${whenSpoken(r.at)}`);
}

/** Settings screen: sends a test SMS with the current battery level. */
export async function testBatterySms() {
  return batteryAlert(await batteryPercent(), true);
}
