/**
 * Listens for one spoken sentence in the current UI language.
 *
 * Phones differ a lot (Xiaomi / POCO ship several recognition services, and the Arabic pack is
 * often not installed), so listening tries, in order:
 *   1. the phone's default service,
 *   2. the other services found on the phone ("com.google.android.as", "com.google.android.tts", …).
 * When the language pack is missing, the phone is asked to download it.
 * A failure is always spoken, never silent.
 */
import * as Haptics from 'expo-haptics';
import { ExpoSpeechRecognitionModule } from 'expo-speech-recognition';
import { useSyncExternalStore } from 'react';

import { speechLocale, t } from '@/lib/i18n';
import { isSpeaking, sayNow, setMuted } from '@/lib/speech';

let listening = false;
const listeners = new Set<() => void>();
/** Service that worked last time: tried first next time. */
let goodService: string | undefined;
const packRequested = new Set<string>();

function setListening(v: boolean) {
  listening = v;
  listeners.forEach((l) => l());
}

export function useListening() {
  return useSyncExternalStore(
    (l) => {
      listeners.add(l);
      return () => listeners.delete(l);
    },
    () => listening,
  );
}

export async function requestMicPermission() {
  const r = await ExpoSpeechRecognitionModule.requestPermissionsAsync();
  return r.granted;
}

type Attempt = { text: string | null; error?: string };

/** One recognition attempt with one service (undefined = phone default). */
function attempt(service: string | undefined, maxMs: number): Promise<Attempt> {
  return new Promise((resolve) => {
    let best = '';
    let done = false;
    let error: string | undefined;
    const subs: { remove(): void }[] = [];
    const finish = () => {
      if (done) return;
      done = true;
      clearTimeout(timer);
      subs.forEach((s) => s.remove());
      try {
        ExpoSpeechRecognitionModule.stop();
      } catch {}
      resolve({ text: best.trim() || null, error: best.trim() ? undefined : error });
    };
    const timer = setTimeout(finish, maxMs);
    subs.push(
      ExpoSpeechRecognitionModule.addListener('result', (e) => {
        best = e.results[0]?.transcript ?? best;
        if (e.isFinal) finish();
      }),
      ExpoSpeechRecognitionModule.addListener('error', (e) => {
        error = e.error;
        console.warn('[voice] error', service ?? 'default', e.error, e.message);
        finish();
      }),
      ExpoSpeechRecognitionModule.addListener('end', finish),
    );
    try {
      ExpoSpeechRecognitionModule.start({
        lang: speechLocale(),
        interimResults: true,
        maxAlternatives: 1,
        continuous: false,
        ...(service ? { androidRecognitionServicePackage: service } : {}),
      });
    } catch (e) {
      error = 'client';
      console.warn('[voice] start failed', service, e);
      finish();
    }
  });
}

/** Errors that mean "this service cannot do it": try the next one. */
const TRY_NEXT = new Set(['language-not-supported', 'service-not-allowed', 'client', 'network', 'busy', 'audio-capture']);

function servicesToTry(): (string | undefined)[] {
  let all: string[] = [];
  try {
    all = ExpoSpeechRecognitionModule.getSpeechRecognitionServices();
  } catch {}
  // Only Google's services understand Arabic / French; other apps registering a service are skipped.
  const known = ['com.google.android.googlequicksearchbox', 'com.google.android.as', 'com.google.android.tts'];
  const extra = known.filter((p) => all.includes(p));
  const order: (string | undefined)[] = [goodService, undefined, ...extra];
  return order.filter((v, i) => order.indexOf(v) === i);
}

/** Returns the recognised sentence, or null if nothing was understood (the reason is spoken). */
export async function listenOnce(maxMs = 8000): Promise<string | null> {
  if (listening) return null;
  if (!(await requestMicPermission())) {
    void sayNow(t().micDenied);
    return null;
  }
  pauseHandsFreeSession();
  setMuted(true);
  setListening(true);
  void Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium); // "microphone open" for blind users
  await new Promise((r) => setTimeout(r, 250)); // let the always-on session close

  let last: Attempt = { text: null };
  try {
    for (const service of servicesToTry()) {
      last = await attempt(service, maxMs);
      if (last.text) {
        goodService = service;
        return last.text;
      }
      if (last.error === 'language-not-supported') void requestLanguagePack();
      if (!last.error || !TRY_NEXT.has(last.error)) break; // silence / no speech: do not retry
      await new Promise((r) => setTimeout(r, 250)); // let the previous service close
    }
    return null;
  } finally {
    setListening(false);
    setMuted(false);
    void Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
    if (!last.text) {
      const s = t();
      const why =
        last.error === 'language-not-supported'
          ? s.micNoLanguage
          : last.error === 'network'
            ? s.micNoNetwork
            : last.error === 'not-allowed'
              ? s.micDenied
              : last.error && TRY_NEXT.has(last.error)
                ? s.micUnavailable
                : null;
      if (why) void sayNow(why);
    }
  }
}

/** Asks the phone (Android 13+) to download the offline speech pack for the app language. */
async function requestLanguagePack() {
  const locale = speechLocale();
  if (packRequested.has(locale)) return;
  packRequested.add(locale);
  try {
    const r = await ExpoSpeechRecognitionModule.androidTriggerOfflineModelDownload({ locale });
    console.warn('[voice] language pack', locale, r.status);
  } catch (e) {
    console.warn('[voice] language pack request failed', e);
  }
}

/** Logged once at start, to diagnose a phone from `adb logcat`. */
export async function logVoiceSetup() {
  try {
    const def = ExpoSpeechRecognitionModule.getDefaultRecognitionService().packageName;
    const all = ExpoSpeechRecognitionModule.getSpeechRecognitionServices();
    const loc = await ExpoSpeechRecognitionModule.getSupportedLocales({}).catch(() => null);
    console.warn('[voice] default:', def, 'services:', all.join(','), 'installed:', loc?.installedLocales?.join(',') ?? '?');
  } catch (e) {
    console.warn('[voice] setup check failed', e);
  }
}

// ---------------------------------------------------------------------------------------------
// Hands-free: always listening, no button. Commands are acted on directly ("start guidance",
// "stop", "what time is it"…). The microphone pauses while the app talks, so it never hears
// its own voice, and while a button-press listen is running.
// ---------------------------------------------------------------------------------------------

let handsFree = false;
let handsFreeHandler: ((text: string) => Promise<void>) | null = null;
let session: { stop(): void } | null = null;
let busyRunning = false;
let tick: ReturnType<typeof setInterval> | null = null;
let failures = 0;
let retryAt = 0;
const hfListeners = new Set<() => void>();

export function useHandsFree() {
  return useSyncExternalStore(
    (l) => {
      hfListeners.add(l);
      return () => hfListeners.delete(l);
    },
    () => handsFree,
  );
}

function startSession() {
  const subs: { remove(): void }[] = [];
  let ended = false;
  const end = () => {
    if (ended) return;
    ended = true;
    subs.forEach((s) => s.remove());
    session = null;
  };
  subs.push(
    ExpoSpeechRecognitionModule.addListener('result', (e) => {
      if (!e.isFinal || isSpeaking()) return; // ignore what was heard while the app talked
      const text = e.results[0]?.transcript?.trim();
      if (!text || !handsFreeHandler || busyRunning) return;
      failures = 0;
      busyRunning = true;
      void handsFreeHandler(text).finally(() => {
        busyRunning = false;
      });
    }),
    ExpoSpeechRecognitionModule.addListener('error', (e) => {
      if (e.error !== 'no-speech' && e.error !== 'speech-timeout' && e.error !== 'aborted') {
        console.warn('[voice] hands-free error', e.error, e.message);
        failures++;
        // back off when the service keeps failing (no language pack, no network…)
        retryAt = Date.now() + Math.min(60_000, 2000 * failures);
        if (e.error === 'language-not-supported') void requestLanguagePack();
      }
      end();
    }),
    ExpoSpeechRecognitionModule.addListener('end', end),
  );
  session = {
    stop() {
      try {
        ExpoSpeechRecognitionModule.abort();
      } catch {}
      end();
    },
  };
  try {
    ExpoSpeechRecognitionModule.start({
      lang: speechLocale(),
      interimResults: false,
      maxAlternatives: 1,
      continuous: true,
      ...(goodService ? { androidRecognitionServicePackage: goodService } : {}),
    });
  } catch (e) {
    console.warn('[voice] hands-free start failed', e);
    session?.stop();
  }
}

/** Every 300 ms: keep exactly one session open when allowed, close it while the app talks. */
function supervise() {
  if (!handsFree) return;
  const mayListen = !listening && !busyRunning && !isSpeaking() && Date.now() > retryAt;
  if (session && !mayListen && (isSpeaking() || listening)) session.stop();
  else if (!session && mayListen) startSession();
}

export async function startHandsFree(handler: (text: string) => Promise<void>) {
  handsFreeHandler = handler;
  if (handsFree) return;
  if (!(await requestMicPermission())) return;
  handsFree = true;
  hfListeners.forEach((l) => l());
  tick ??= setInterval(supervise, 300);
}

export function stopHandsFree() {
  handsFree = false;
  hfListeners.forEach((l) => l());
  if (tick) clearInterval(tick);
  tick = null;
  session?.stop();
}

/** A button-press listen must not fight the always-on session. */
function pauseHandsFreeSession() {
  session?.stop();
}
