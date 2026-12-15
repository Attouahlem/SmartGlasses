/**
 * Reads the text in a photo (ML Kit OCR, on-device) and translates it (ML Kit Translate, on-device
 * after a one-time model download of ~30 MB per language).
 * Note: ML Kit OCR reads Latin script (French, English...), not Arabic script.
 */
import TextRecognition from '@react-native-ml-kit/text-recognition';
import TranslateText, { TranslateLanguage } from '@react-native-ml-kit/translate-text';

import { type Lang } from '@/i18n/strings';

const ML: Record<Lang, TranslateLanguage> = {
  ar: TranslateLanguage.ARABIC,
  fr: TranslateLanguage.FRENCH,
  en: TranslateLanguage.ENGLISH,
};

export async function readText(photoUri: string): Promise<string> {
  const r = await TextRecognition.recognize(photoUri);
  return r.blocks
    .map((b) => b.text.replace(/\s*\n\s*/g, ' '))
    .join('\n')
    .trim();
}

const FR_HINTS = /\b(le|la|les|des|du|une|est|et|pour|avec|sortie|entrée|rue|fermé|ouvert|à|vous|nous)\b|[éèêàçùœ]/i;

/** OCR text is Latin script: French or English (simple guess). */
export function guessLang(text: string): Lang {
  return FR_HINTS.test(text) ? 'fr' : 'en';
}

export async function translate(text: string, to: Lang, from: Lang = guessLang(text)): Promise<string> {
  if (!text.trim() || from === to) return text;
  const res = await TranslateText.translate({
    text,
    sourceLanguage: ML[from],
    targetLanguage: ML[to],
    downloadModelIfNeeded: true,
  });
  return typeof res === 'string' ? res : String((res as { text?: string }).text ?? res);
}
