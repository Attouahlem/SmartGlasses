/**
 * Confirmation before an important deletion: the question is spoken, then the user answers
 * "yes" / "no" by voice. On the screens the same question is also shown as a dialog.
 */
import { Alert } from 'react-native';

import { t } from '@/lib/i18n';
import { isSpeaking, sayNow } from '@/lib/speech';
import { listenOnce } from '@/lib/voice';

const YES = /(^|\s)(oui|ouais|yes|yeah|yep|ok|okay|d'accord|نعم|اي|ايه|إيه|اه|أجل|موافق|واه)(\s|$)/i;

async function speechDone() {
  const end = Date.now() + 15_000;
  while (isSpeaking() && Date.now() < end) await new Promise((r) => setTimeout(r, 150));
}

/** Voice: asks, listens once, true only for a clear "yes". */
export async function confirmByVoice(question: string): Promise<boolean> {
  await sayNow(question);
  await speechDone();
  const answer = await listenOnce(5000);
  const ok = !!answer && YES.test(` ${answer.trim()} `);
  if (!ok) void sayNow(t().cancelled);
  return ok;
}

/** Screen: the question is spoken and shown with Yes / No buttons. */
export function confirmOnScreen(question: string): Promise<boolean> {
  const s = t();
  void sayNow(question);
  return new Promise((resolve) => {
    Alert.alert(question, undefined, [
      { text: s.no, style: 'cancel', onPress: () => resolve(false) },
      { text: s.yes, style: 'destructive', onPress: () => resolve(true) },
    ], { cancelable: true, onDismiss: () => resolve(false) });
  });
}
