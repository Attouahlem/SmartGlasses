/**
 * Glue between voice commands and the screens.
 * Screens register their actions here; the voice handler in the root layout calls them.
 */
import { router } from 'expo-router';
import { Vibration } from 'react-native';

import { findLabels, labelName } from '@/i18n/labels';
import { batteryAlert, batteryPercent, cancelSos, startSos } from '@/lib/alerts';
import { isTimeQuestion, parseCommand, type DayPart } from '@/lib/commands';
import { clearHistory, lastSeen } from '@/lib/history';
import { t } from '@/lib/i18n';
import { placeName } from '@/lib/location';
import { addReminder, deleteReminder, getReminders, parseReminder, reminderBody, reminderWhen } from '@/lib/reminders';
import { scanWay } from '@/lib/scan';
import { answer, sayWhatISaw, seenIsFresh } from '@/lib/ask';
import { confirmByVoice } from '@/lib/confirm';
import { sendToGlasses } from '@/lib/glasses';
import { startTarget, stopTarget } from '@/lib/target';
import { sayWeather } from '@/lib/weather';
import { repeatNav, savePlace, startNav, stopNav } from '@/lib/nav';
import { getSettings, updateSettings } from '@/lib/settings';
import { isSpeaking, say, sayNow } from '@/lib/speech';
import { isLocked } from '@/lib/lock';
import { listenOnce } from '@/lib/voice';

type GuideControl = {
  start(silent?: boolean): Promise<void>;
  stop(silent?: boolean): Promise<void>;
  isRunning(): boolean;
  /** One photo + detection, for "describe what is in front of me" when guidance is off. */
  snapshot(): Promise<void>;
};
export type ReadMode = 'translate' | 'read' | 'qr';
type TranslateControl = { run(mode?: ReadMode): Promise<void> };
type HistoryControl = { search(labels: string[], daysAgo?: number, part?: DayPart): Promise<number> };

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

async function speechDone(maxMs = 20_000) {
  const end = Date.now() + maxMs;
  while (isSpeaking() && Date.now() < end) await new Promise((r) => setTimeout(r, 150));
}

/**
 * Runs a short task on another screen (translation, reading, QR code), then comes back:
 * if guidance was running it starts again, silently, once the result has been read aloud.
 * Obstacle alerts from the glasses are never held back meanwhile (they do not go through here).
 */
async function withReturn(task: () => Promise<void>) {
  const wasGuiding = controls.guide?.isRunning() ?? false;
  await task();
  if (!wasGuiding) return;
  await speechDone();
  router.navigate('/');
  await (await waitFor('guide'))?.start(true);
}

const WAKE = /^\s*(vision|فيجن|فيزيون|فيجون|فيزن)[\s,.،!]*/i;
const URGENT = new Set(['sos', 'cancel', 'stop', 'micOn']);

/**
 * Always-on microphone. With the wake word on, a sentence is acted on only when it starts with
 * "Vision" ("Vision, what is the temperature?"); "Vision" alone → "I am listening" and one more
 * listen. Emergency words, "stop" and asking for the time ("الوقت") always work.
 */
export async function onHandsFreeHeard(heard: string) {
  if (!getSettings().wakeWord) return runCommand(heard, true);
  const m = heard.match(WAKE);
  if (!m) {
    if (URGENT.has(parseCommand(heard).kind) || isTimeQuestion(heard)) await runCommand(heard, true);
    return;
  }
  const rest = heard.slice(m[0].length).trim();
  if (rest) return runCommand(rest, false);
  await sayNow(t().iListen);
  await speechDone();
  const next = await listenOnce(8000);
  if (next) await runCommand(next, false);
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
      stopTarget(false);
      await controls.guide?.stop();
      break;
    case 'navigate': {
      router.navigate('/');
      // a thing the camera can see ("the door", "la chaise") → indoor search with the camera
      const thing = findLabels(cmd.dest)[0];
      if (thing) {
        await (await waitFor('guide'))?.start(true);
        startTarget(thing);
        break;
      }
      // a room inside a building: GPS is useless there, look for a door instead
      if (/(sortie|exit|مخرج|cuisine|chambre|salon|salle|toilettes|kitchen|bedroom|bathroom|living room|room|مطبخ|المطبخ|غرف|الحمام|الصالون)/i.test(cmd.dest)) {
        await sayNow(s.indoorRoom);
        await (await waitFor('guide'))?.start(true);
        startTarget('door');
        break;
      }
      await startNav(cmd.dest);
      // obstacles, cars and stairs keep being announced while walking
      await (await waitFor('guide'))?.start();
      break;
    }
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
    case 'read':
    case 'qr': {
      const mode = cmd.kind;
      await withReturn(async () => {
        router.navigate('/translate');
        await (await waitFor('translate'))?.run(mode);
      });
      break;
    }
    case 'weather':
      await sayWeather();
      break;
    case 'findPhone':
      // loud and long, so the phone can be found by ear
      Vibration.vibrate([0, 600, 300, 600, 300, 600]);
      sendToGlasses({ type: 'beep', ms: 300 });
      for (let i = 0; i < 3; i++) await sayNow(s.phoneHere);
      break;
    case 'micOn':
      updateSettings({ handsFree: true });
      void say(s.micOn);
      break;
    case 'micOff':
      updateSettings({ handsFree: false });
      void say(s.micOff);
      break;
    case 'clearHistory':
      if (await confirmByVoice(s.confirmClearHistory)) {
        await clearHistory();
        void say(s.historyCleared);
      }
      break;
    case 'deleteReminder': {
      let name = cmd.text;
      if (!name) {
        await sayNow(s.whichReminder);
        await speechDone();
        name = (await listenOnce(6000)) ?? '';
      }
      const key = reminderBody(name);
      const r = key ? getReminders().find((x) => reminderBody(x.text).includes(key) || key.includes(reminderBody(x.text))) : undefined;
      if (!r) {
        void say(s.reminderNotFound);
        break;
      }
      if (await confirmByVoice(s.confirmDeleteReminder(r.text))) {
        await deleteReminder(r);
        void say(s.reminderDeleted);
      }
      break;
    }
    case 'history':
      router.navigate('/history');
      break;
    case 'settings':
      router.navigate('/settings');
      break;
    case 'search': {
      router.navigate('/history');
      const n = (await (await waitFor('history'))?.search(cmd.labels, cmd.daysAgo, cmd.part)) ?? 0;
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
      void say(s.helpMore);
      break;
    case 'scan':
      await scanWay();
      break;
    case 'remind':
      await saveSpokenReminder(cmd.text);
      break;
    case 'ask':
      // "describe what is in front of me" with guidance off: take one photo first
      if (cmd.topic === 'see' && !seenIsFresh()) {
        router.navigate('/');
        await (await waitFor('guide'))?.snapshot();
      }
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
  let body = reminderBody(sentence);
  // "add a reminder" alone: ask what it is about
  if (!body) {
    await sayNow(s.sayReminder);
    await speechDone();
    const what = await listenOnce(10000);
    if (!what) return false;
    sentence = what;
    body = reminderBody(what);
  }
  let r = parseReminder(sentence);
  if (!r) {
    await sayNow(s.askWhen);
    await speechDone();
    const when = await listenOnce();
    if (when) {
      const timed = parseReminder(when);
      if (timed) r = { ...timed, text: body || timed.text };
    }
  }
  if (!r) {
    void say(s.reminderNoTime);
    return false;
  }
  if (r.repeat === 'none' && r.at <= Date.now()) {
    void say(s.reminderPast);
    return false;
  }
  await addReminder(r.text, r.at, r.repeat, r.days);
  void say(s.reminderAdded(r.text, reminderWhen({ next: r.at, repeat: r.repeat, days: r.days })));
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
  const list = getReminders().filter((r) => r.next > Date.now());
  if (!list.length) {
    void say(s.noReminders);
    return;
  }
  void say(s.remindersCount(list.length));
  for (const r of list) void say(`${r.text}، ${reminderWhen(r)}`);
}

/** Settings screen: sends a test SMS with the current battery level. */
export async function testBatterySms() {
  return batteryAlert(await batteryPercent(), true);
}
