import * as Speech from 'expo-speech';

import { speechLocale } from '@/lib/i18n';
import { type Lang } from '@/i18n/strings';
import { getSettings } from '@/lib/settings';

/** Spoken messages are queued so they never cut each other off. */
let queue: Promise<void> = Promise.resolve();
let muted = false;
let speaking = 0;
let lastSpokeAt = 0;

/**
 * The phone's real voice for each language. Phones name their voices differently
 * ("ar-XA", "ar", "ar-SA"…); asking for a code the engine does not know makes it fall back to
 * English, so the matching installed voice is picked by its identifier.
 */
const voiceFor: Partial<Record<Lang, { id: string; language: string } | null>> = {};
let voicesLoaded: Promise<void> | null = null;

function loadVoices() {
  voicesLoaded ??= Speech.getAvailableVoicesAsync()
    .then((voices) => {
      for (const lang of ['ar', 'fr', 'en'] as Lang[]) {
        const wanted = speechLocale(lang).toLowerCase(); // e.g. "ar-sa"
        const same = voices.filter((v) => v.language?.toLowerCase().replace('_', '-').startsWith(lang));
        // prefer the exact region, then a local (not network) voice, then the best quality
        same.sort((a, b) => {
          const exact = (v: Speech.Voice) => (v.language.toLowerCase().replace('_', '-') === wanted ? 1 : 0);
          const local = (v: Speech.Voice) => (/network/i.test(v.identifier) ? 0 : 1);
          const q = (v: Speech.Voice) => (v.quality === Speech.VoiceQuality.Enhanced ? 1 : 0);
          return exact(b) - exact(a) || local(b) - local(a) || q(b) - q(a);
        });
        voiceFor[lang] = same[0] ? { id: same[0].identifier, language: same[0].language } : null;
      }
    })
    .catch(() => {});
  return voicesLoaded;
}

/**
 * Upper bound for one sentence. If the TTS engine never reports "done"
 * (engine missing, voice not downloaded…), the app must not freeze waiting for it.
 */
function maxDuration(text: string) {
  return 2500 + text.length * 110;
}

/** True while the app is talking (or just finished): the always-on microphone waits. */
export function isSpeaking() {
  return speaking > 0 || Date.now() - lastSpokeAt < 600;
}

export function say(text: string, lang?: Lang): Promise<void> {
  const l = lang ?? getSettings().lang;
  queue = queue.then(async () => {
    if (muted || !text.trim()) return;
    await loadVoices();
    const v = voiceFor[l];
    await new Promise<void>((resolve) => {
      let done = false;
      speaking++;
      const finish = () => {
        if (done) return;
        done = true;
        speaking = Math.max(0, speaking - 1);
        lastSpokeAt = Date.now();
        clearTimeout(guard);
        resolve();
      };
      const guard = setTimeout(finish, maxDuration(text));
      try {
        Speech.speak(text, {
          language: v?.language ?? speechLocale(l),
          ...(v ? { voice: v.id } : {}),
          rate: 0.95,
          onDone: finish,
          onStopped: finish,
          onError: finish,
        });
      } catch {
        finish();
      }
    });
  });
  return queue;
}

/** Urgent message: drops anything queued and speaks now. */
export function sayNow(text: string, lang?: Lang): Promise<void> {
  void Speech.stop();
  queue = Promise.resolve();
  return say(text, lang);
}

export function stopSpeaking() {
  void Speech.stop();
  queue = Promise.resolve();
}

/** While the microphone listens (button press), nothing is spoken (so it is not picked up). */
export function setMuted(m: boolean) {
  muted = m;
  if (m) stopSpeaking();
}

/** Whether the phone has a voice for this language (Arabic voices may need a download). */
export async function hasVoice(lang: Lang): Promise<boolean> {
  await loadVoices();
  return voiceFor[lang] !== null;
}
