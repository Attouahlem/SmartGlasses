import { DarkTheme, ThemeProvider } from 'expo-router';
import * as SplashScreen from 'expo-splash-screen';
import { useEffect } from 'react';
import { Modal, Pressable, StyleSheet, Text, View } from 'react-native';

import { AnimatedSplashOverlay } from '@/components/animated-icon';
import AppTabs from '@/components/app-tabs';
import { LockGate } from '@/components/lock-screen';
import { C } from '@/components/kit';
import { cancelSos, startAlerts, useSos } from '@/lib/alerts';
import { onGlassesEvent, startGlasses } from '@/lib/glasses';
import { t, useT } from '@/lib/i18n';
import { requestLocationPermission } from '@/lib/location';
import { startReminders } from '@/lib/reminders';
import { getSettings, subscribeSettings } from '@/lib/settings';
import { onHandsFreeHeard } from '@/lib/controller';
import { logVoiceSetup, startHandsFree, stopHandsFree } from '@/lib/voice';
import { isScanning, objectAheadRecently } from '@/lib/scan';
import { say, sayNow } from '@/lib/speech';
import { requestEmergencyPermissions } from '../../modules/emergency';

SplashScreen.preventAutoHideAsync();

let booted = false;
let lastObstacleSpeech = 0;
async function boot() {
  if (booted) return;
  booted = true;
  startGlasses();
  await requestLocationPermission();
  await requestEmergencyPermissions();
  await startAlerts();
  await startReminders().catch(() => {});
  void logVoiceSetup();
  // always-on microphone (can be turned off in settings)
  const applyHandsFree = () =>
    getSettings().handsFree ? void startHandsFree(onHandsFreeHeard) : stopHandsFree();
  subscribeSettings(applyHandsFree);
  applyHandsFree();
  onGlassesEvent((e) => {
    if (e.type === 'connection') void sayNow(e.connected ? t().glassesConnected : t().glassesLost);
    if (e.type === 'obstacle') {
      const now = Date.now();
      // Very close: top priority, it interrupts anything being said (translation, guidance…).
      if (e.distanceCm < 60) {
        if (now - lastObstacleSpeech > 4000) {
          lastObstacleSpeech = now;
          void sayNow(t().obstacleNear(e.distanceCm));
        }
        return;
      }
      // Otherwise queued, not urgent: it must not cut off object names. At most one every 8 s.
      if (now - lastObstacleSpeech > 8000 && !isScanning()) {
        lastObstacleSpeech = now;
        // nothing seen by the camera in the middle → most likely a wall
        void say(objectAheadRecently() ? t().obstacle(e.distanceCm) : t().wallAhead(e.distanceCm));
      }
    }
  });
  // with the fingerprint lock on, the lock screen speaks instead
  if (!getSettings().lockEnabled) void say(t().welcome);
}

/** Emergency countdown shown over everything; one tap anywhere cancels it. */
function SosOverlay() {
  const sos = useSos();
  const s = useT();
  return (
    <Modal visible={sos.active} animationType="fade" transparent={false} onRequestClose={cancelSos}>
      <Pressable accessibilityRole="button" accessibilityLabel={s.cancel} onPress={cancelSos} style={styles.sos}>
        <Text style={styles.sosNum}>{sos.secondsLeft}</Text>
        <Text style={styles.sosText}>SOS</Text>
        <View style={styles.sosBtn}>
          <Text style={styles.sosBtnText}>{s.cancel}</Text>
        </View>
      </Pressable>
    </Modal>
  );
}

export default function RootLayout() {
  useEffect(() => {
    void boot();
  }, []);
  return (
    <ThemeProvider value={{ ...DarkTheme, colors: { ...DarkTheme.colors, background: C.bg, card: C.surface, primary: C.accent } }}>
      <AnimatedSplashOverlay />
      <LockGate>
        <AppTabs />
      </LockGate>
      <SosOverlay />
    </ThemeProvider>
  );
}

const styles = StyleSheet.create({
  sos: { flex: 1, backgroundColor: C.danger, alignItems: 'center', justifyContent: 'center', gap: 16 },
  sosNum: { color: '#fff', fontSize: 140, fontWeight: '900' },
  sosText: { color: '#fff', fontSize: 48, fontWeight: '800' },
  sosBtn: { marginTop: 32, backgroundColor: '#fff', borderRadius: 22, paddingHorizontal: 48, paddingVertical: 24 },
  sosBtnText: { color: C.danger, fontSize: 32, fontWeight: '900' },
});
