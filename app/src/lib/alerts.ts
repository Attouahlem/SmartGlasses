/**
 * Automatic alerts:
 *  - battery: spoken warning at 20 % and at 10 %; SMS to the guardian (level + map link) at 20 %;
 *  - emergency: after a fall (MPU-6050 on the glasses) or a voice "SOS", a cancellable
 *    15-second countdown, then SMS with the location + automatic phone call.
 */
import * as Battery from 'expo-battery';
import { useSyncExternalStore } from 'react';

import { callPhone, sendSms } from '../../modules/emergency';
import { onGlassesEvent, sendToGlasses } from '@/lib/glasses';
import { addHistory, mapLink } from '@/lib/history';
import { t } from '@/lib/i18n';
import { getPosition } from '@/lib/location';
import { getSettings } from '@/lib/settings';
import { sayNow } from '@/lib/speech';

const THRESHOLDS = [20, 10];
const SOS_SECONDS = 15;

// ---------- Battery ----------

let lastLevel = 100;
/** Thresholds already reported during this discharge (reset when charging above them). */
const sent = new Set<number>();

async function onBatteryLevel(level: number) {
  const pct = Math.round(level * 100);
  if (pct < 0) return;
  // Charging back above a threshold re-arms it.
  for (const th of THRESHOLDS) if (pct > th + 5) sent.delete(th);
  const crossed = THRESHOLDS.find((th) => pct <= th && lastLevel > th - 1 && !sent.has(th));
  lastLevel = pct;
  if (crossed == null) return;
  sent.add(crossed);
  // 20 %: voice + SMS to the guardian; 10 %: voice only (the guardian already knows)
  if (crossed === 10) {
    if (getSettings().batteryAlerts) sayNow(t().batteryLow(pct));
    return;
  }
  await batteryAlert(pct);
}

export async function batteryAlert(pct: number, force = false): Promise<boolean> {
  const s = getSettings();
  if (!s.batteryAlerts && !force) return false;
  sayNow(t().batteryLow(pct));
  const pos = await getPosition();
  const link = pos ? mapLink(pos.lat, pos.lon) : '?';
  await addHistory('battery', `${pct}%`, link, pos);
  if (!s.guardianPhone) {
    sayNow(t().noGuardian);
    return false;
  }
  return sendSms(s.guardianPhone, t().smsBattery(s.guardianName, pct, link));
}

export async function batteryPercent(): Promise<number> {
  return Math.round((await Battery.getBatteryLevelAsync()) * 100);
}

// ---------- Emergency (SOS) ----------

type SosState = { active: boolean; secondsLeft: number };
let sos: SosState = { active: false, secondsLeft: 0 };
const sosListeners = new Set<() => void>();
let sosTimer: ReturnType<typeof setInterval> | null = null;

function setSos(s: SosState) {
  sos = s;
  sosListeners.forEach((l) => l());
}

/** Starts the cancellable countdown (fall detected or voice command). */
export function startSos() {
  if (sos.active) return;
  setSos({ active: true, secondsLeft: SOS_SECONDS });
  sayNow(t().fallDetected(SOS_SECONDS));
  sendToGlasses({ type: 'vibrate', ms: 1000 });
  sosTimer = setInterval(() => {
    const left = sos.secondsLeft - 1;
    if (left <= 0) {
      clearInterval(sosTimer!);
      sosTimer = null;
      setSos({ active: false, secondsLeft: 0 });
      void triggerSos();
    } else {
      setSos({ active: true, secondsLeft: left });
      sendToGlasses({ type: 'beep', ms: 150 });
    }
  }, 1000);
}

export function cancelSos() {
  if (!sos.active) return;
  if (sosTimer) clearInterval(sosTimer);
  sosTimer = null;
  setSos({ active: false, secondsLeft: 0 });
  sayNow(t().sosCancelled);
}

/** Sends the SMS with the location, then calls the guardian. */
export async function triggerSos() {
  const s = getSettings();
  const pos = await getPosition();
  const link = pos ? mapLink(pos.lat, pos.lon) : '?';
  await addHistory('sos', 'SOS', link, pos);
  if (!s.guardianPhone) {
    sayNow(t().noGuardian);
    return;
  }
  await sendSms(s.guardianPhone, t().smsSos(link));
  await sayNow(t().sosCalling);
  await callPhone(s.guardianPhone);
}

export function useSos(): SosState {
  return useSyncExternalStore(
    (l) => {
      sosListeners.add(l);
      return () => sosListeners.delete(l);
    },
    () => sos,
  );
}

// ---------- Start-up ----------

let started = false;

export async function startAlerts() {
  if (started) return;
  started = true;
  onGlassesEvent((e) => {
    if (e.type === 'fall') startSos();
  });
  try {
    lastLevel = await batteryPercent();
    Battery.addBatteryLevelListener(({ batteryLevel }) => void onBatteryLevel(batteryLevel));
  } catch {
    // battery API unavailable (simulator)
  }
}
