/**
 * Indoor guidance towards a visible thing: "take me to the door", "je veux aller vers la chaise".
 * GPS cannot guide inside a building, so the camera looks for the object (YOLO) and the
 * ultrasonic sensor of the glasses says when it is reached:
 *   seen on the left / right → "turn left / right"; in the middle → "walk straight ahead";
 *   in the middle and the glasses measure < 80 cm → "you have arrived".
 */
import { useSyncExternalStore } from 'react';

import { labelName } from '@/i18n/labels';
import { sideOf, type Detection } from '@/lib/boxes';
import { sendToGlasses } from '@/lib/glasses';
import { t } from '@/lib/i18n';
import { getSettings } from '@/lib/settings';
import { say, sayNow } from '@/lib/speech';

const ARRIVE_CM = 80;
const SPEAK_EVERY_MS = 4000;
const NOT_FOUND_MS = 12_000;

type Target = { label: string; startedAt: number; lastSeen: number; lastSpoken: number; lastSide: string } | null;

let target: Target = null;
const listeners = new Set<() => void>();

function set(v: Target) {
  target = v;
  listeners.forEach((l) => l());
}

export function useTarget() {
  return useSyncExternalStore(
    (l) => {
      listeners.add(l);
      return () => listeners.delete(l);
    },
    () => target?.label ?? null,
  );
}

export function getTarget() {
  return target?.label ?? null;
}

/** Starts looking for `label` (an English class key such as "door" or "chair"). */
export function startTarget(label: string) {
  const now = Date.now();
  set({ label, startedAt: now, lastSeen: 0, lastSpoken: 0, lastSide: '' });
  void sayNow(t().targetSearching(labelName(label, getSettings().lang)));
}

export function stopTarget(speak = true) {
  if (!target) return;
  set(null);
  if (speak) void say(t().targetStopped);
}

/** Called by the guide screen after every photo. */
export function onTargetFrame(found: Detection[], distanceCm: number | null) {
  if (!target) return;
  const s = t();
  const now = Date.now();
  const name = labelName(target.label, getSettings().lang);
  const hit = found.filter((d) => d.label === target!.label).sort((a, b) => b.y2 - b.y1 - (a.y2 - a.y1))[0];
  if (!hit) {
    const since = Math.max(target.startedAt, target.lastSeen);
    if (now - since > NOT_FOUND_MS && now - target.lastSpoken > NOT_FOUND_MS) {
      target.lastSpoken = now;
      void say(s.targetNotFound(name));
    }
    return;
  }
  target.lastSeen = now;
  const side = sideOf(hit);
  if (side === 'ahead' && distanceCm != null && distanceCm < ARRIVE_CM) {
    sendToGlasses({ type: 'vibrate', ms: 600 });
    void sayNow(s.targetArrived(name));
    set(null);
    return;
  }
  // speak when the direction changes, or every few seconds
  if (side === target.lastSide && now - target.lastSpoken < SPEAK_EVERY_MS) return;
  target.lastSide = side;
  target.lastSpoken = now;
  const action = side === 'left' ? s.tgtLeft : side === 'right' ? s.tgtRight : s.tgtAhead;
  void say(s.targetSeen(name, s[side], action));
}
