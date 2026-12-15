import { LANGS, STRINGS, type Lang, type Strings } from '@/i18n/strings';
import { getSettings, useSettings } from '@/lib/settings';

/** Strings for the current UI language (re-renders when the language changes). */
export function useT(): Strings {
  return STRINGS[useSettings().lang];
}

/** Strings outside React (services). */
export function t(): Strings {
  return STRINGS[getSettings().lang];
}

export function isRtl(lang: Lang = getSettings().lang) {
  return lang === 'ar';
}

export function speechLocale(lang: Lang = getSettings().lang) {
  return LANGS.find((l) => l.code === lang)!.speech;
}
