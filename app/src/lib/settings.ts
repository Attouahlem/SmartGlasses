import Storage from 'expo-sqlite/kv-store';
import { getLocales } from 'expo-localization';
import { useSyncExternalStore } from 'react';

import { type Lang } from '@/i18n/strings';

export type Settings = {
  lang: Lang;
  /** Language that read text is translated into. */
  translateTo: Lang;
  guardianName: string;
  guardianPhone: string;
  /** IP address of the Raspberry Pi on the phone's hotspot, e.g. 192.168.43.50 */
  glassesHost: string;
  /** WebSocket port of glasses.py on the Pi. */
  glassesPort: number;
  batteryAlerts: boolean;
  /** Ask for the fingerprint (or the phone's screen-lock code) when the app opens. */
  lockEnabled: boolean;
  /** Always listening for voice commands, no button needed. */
  handsFree: boolean;
  /** With the always-on microphone: only act after the wake word "Vision" (urgent words always work). */
  wakeWord: boolean;
};

const KEY = 'settings.v1';

function defaultLang(): Lang {
  const code = getLocales()[0]?.languageCode;
  return code === 'ar' || code === 'fr' ? code : 'en';
}

const defaults: Settings = {
  lang: defaultLang(),
  translateTo: 'ar',
  guardianName: '',
  guardianPhone: '',
  glassesHost: '',
  glassesPort: 8765,
  batteryAlerts: true,
  lockEnabled: true,
  handsFree: true,
  wakeWord: true,
};

let state: Settings = (() => {
  try {
    const raw = Storage.getItemSync(KEY);
    return raw ? { ...defaults, ...JSON.parse(raw) } : defaults;
  } catch {
    return defaults;
  }
})();

const listeners = new Set<() => void>();

export function getSettings(): Settings {
  return state;
}

export function updateSettings(patch: Partial<Settings>) {
  state = { ...state, ...patch };
  Storage.setItemSync(KEY, JSON.stringify(state));
  listeners.forEach((l) => l());
}

export function subscribeSettings(l: () => void) {
  listeners.add(l);
  return () => listeners.delete(l);
}

export function useSettings(): Settings {
  return useSyncExternalStore(subscribeSettings, getSettings);
}

/** Back to the defaults, keeping the language (the user would not understand the app otherwise). */
export function resetSettings() {
  updateSettings({ ...defaults, lang: state.lang });
}
