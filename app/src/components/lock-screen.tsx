/**
 * Fingerprint lock shown when the app opens (and again when it comes back after a while).
 * Falls back to the phone's own PIN / pattern. Android's own secure prompt does the check:
 * the app never sees nor stores the fingerprint or the phone code.
 * Two buttons: "Unlock" (asks again) and "Cancel" (leaves without opening the protected screens). Everything is spoken, and the whole screen is
 * one big button, so a blind user does not need to find anything.
 *
 * The glasses, fall detection, SOS and reminders keep working while this is shown:
 * the lock only hides the screens.
 */
import * as LocalAuthentication from 'expo-local-authentication';
import { useCallback, useEffect, useRef, useState } from 'react';
import { AppState, BackHandler, Pressable, StyleSheet, View } from 'react-native';

import { C, S, Txt } from '@/components/kit';
import { t, useT } from '@/lib/i18n';
import { setLocked } from '@/lib/lock';
import { useSettings } from '@/lib/settings';
import { sayNow } from '@/lib/speech';

/** Locks again only if the app was in the background longer than this. */
const RELOCK_AFTER_MS = 60_000;

export function LockGate({ children }: { children: React.ReactNode }) {
  const { lockEnabled } = useSettings();
  const s = useT();
  const [unlocked, setUnlocked] = useState(false);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState('');
  const leftAt = useRef(0);

  const unlock = useCallback(async () => {
    if (busy) return;
    setBusy(true);
    try {
      const enrolled = await LocalAuthentication.getEnrolledLevelAsync();
      if (enrolled === LocalAuthentication.SecurityLevel.NONE) {
        // nothing to check against: do not lock the user out of their own app
        setMessage(t().noBiometric);
        void sayNow(t().noBiometric);
        setUnlocked(true);
        return;
      }
      void sayNow(t().unlockPrompt);
      const res = await LocalAuthentication.authenticateAsync({
        promptMessage: t().unlockPrompt,
        cancelLabel: t().cancel,
        disableDeviceFallback: false, // phone code if the finger is not recognised
      });
      if (res.success) {
        setUnlocked(true);
        setMessage('');
        void sayNow(t().welcome);
      } else {
        setMessage(t().unlockFailed);
        void sayNow(t().unlockFailed);
      }
    } catch {
      setUnlocked(true); // never trap the user because of an error here
    } finally {
      setBusy(false);
    }
  }, [busy]);

  // Ask right away when the app opens.
  useEffect(() => {
    if (!lockEnabled || unlocked) return;
    const id = setTimeout(() => void unlock(), 300);
    return () => clearTimeout(id);
    // eslint-disable-next-line react-hooks/exhaustive-deps -- only on start / when the lock is turned on
  }, [lockEnabled]);

  // Lock again after a minute in the background.
  useEffect(() => {
    const sub = AppState.addEventListener('change', (st) => {
      if (st === 'background') leftAt.current = Date.now();
      if (st === 'active' && leftAt.current && Date.now() - leftAt.current > RELOCK_AFTER_MS) {
        leftAt.current = 0;
        setUnlocked(false);
        void unlock();
      }
    });
    return () => sub.remove();
  }, [unlock]);

  setLocked(lockEnabled && !unlocked);
  if (!lockEnabled || unlocked) return <>{children}</>;

  return (
    <View style={styles.root}>
      <Pressable
        style={styles.top}
        accessibilityRole="button"
        accessibilityLabel={`${s.locked}. ${s.unlockBtn}`}
        onPress={() => void unlock()}>
        <View style={styles.ring}>
          <View style={styles.print} />
        </View>
        <Txt size={30} weight="800" center>{s.locked}</Txt>
        <Txt size={18} center color={C.muted} style={{ paddingHorizontal: S.xl }}>{message || s.unlockPrompt}</Txt>
        <View style={styles.btn}>
          <Txt size={20} weight="800" center color={C.onAccent}>{s.unlockBtn}</Txt>
        </View>
      </Pressable>
      <Pressable
        accessibilityRole="button"
        accessibilityLabel={s.cancel}
        onPress={() => {
          void sayNow(t().cancelled);
          BackHandler.exitApp();
        }}
        style={styles.cancel}>
        <Txt size={18} weight="700" center color={C.muted}>{s.cancel}</Txt>
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: C.bg },
  top: { flex: 1, alignItems: 'center', justifyContent: 'center', gap: S.l },
  cancel: { marginHorizontal: S.xl, marginBottom: S.xl, paddingVertical: 18, borderRadius: 22, borderWidth: 1.5, borderColor: C.line },
  ring: { width: 120, height: 120, borderRadius: 60, borderWidth: 3, borderColor: C.accent, alignItems: 'center', justifyContent: 'center' },
  print: { width: 54, height: 70, borderRadius: 27, borderWidth: 6, borderColor: C.accent },
  btn: { marginTop: S.l, backgroundColor: C.accent, borderRadius: 22, paddingHorizontal: 40, paddingVertical: 20, minWidth: 240 },
});
