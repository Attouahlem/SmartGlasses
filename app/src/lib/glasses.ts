/**
 * Link to the Raspberry Pi on the glasses.
 * The Pi joins the phone's Wi-Fi hotspot and runs a WebSocket server on port 8765.
 *
 * Pi → phone messages (JSON):
 *   { type: 'status', distance_cm, night, temp, hum, gps: {lat, lon, fix}, undervoltage }   (≈ 1 / second)
 *   { type: 'obstacle', distance_cm }                                                     (obstacle < 1 m)
 *   { type: 'fall' }                                                                      (MPU-6050 fall)
 *   { type: 'measure', id, cm }                    (answer to a scan step; cm 400 / null = open space)
 * Phone → Pi messages:
 *   { type: 'vibrate', ms }   { type: 'beep', ms }   { type: 'led', mode: 'auto' | 'on' | 'off' }
 *   { type: 'measure', id, ms }   (median distance in front over ms)
 */
import { useSyncExternalStore } from 'react';

import { getSettings, subscribeSettings } from '@/lib/settings';

export const GLASSES_PORT = 8765;

export type GlassesStatus = {
  connected: boolean;
  distanceCm: number | null;
  night: boolean | null;
  temp: number | null;
  hum: number | null;
  gps: { lat: number; lon: number } | null;
  undervoltage: boolean;
  lastUpdate: number;
};

type Event = { type: 'obstacle'; distanceCm: number } | { type: 'fall' } | { type: 'connection'; connected: boolean };

let status: GlassesStatus = {
  connected: false,
  distanceCm: null,
  night: null,
  temp: null,
  hum: null,
  gps: null,
  undervoltage: false,
  lastUpdate: 0,
};

const statusListeners = new Set<() => void>();
const eventListeners = new Set<(e: Event) => void>();

let ws: WebSocket | null = null;
let host = '';
let port = GLASSES_PORT;
let watchdog: ReturnType<typeof setInterval> | null = null;
/** No status for this long on an open socket = the Pi is gone (Wi-Fi lost without a clean close). */
const SILENCE_MS = 6000;
let retryTimer: ReturnType<typeof setTimeout> | null = null;
let started = false;
const pending = new Map<number, (cm: number | null) => void>();
let nextId = 1;

function setStatus(patch: Partial<GlassesStatus>) {
  status = { ...status, ...patch };
  statusListeners.forEach((l) => l());
}

function emit(e: Event) {
  eventListeners.forEach((l) => l(e));
}

function onMessage(raw: string) {
  let m: any;
  try {
    m = JSON.parse(raw);
  } catch {
    return;
  }
  if (m.type === 'status') {
    setStatus({
      distanceCm: typeof m.distance_cm === 'number' ? Math.round(m.distance_cm) : null,
      night: typeof m.night === 'boolean' ? m.night : null,
      temp: typeof m.temp === 'number' ? m.temp : null,
      hum: typeof m.hum === 'number' ? m.hum : null,
      gps: m.gps?.fix ? { lat: m.gps.lat, lon: m.gps.lon } : null,
      undervoltage: !!m.undervoltage,
      lastUpdate: Date.now(),
    });
  } else if (m.type === 'obstacle' && typeof m.distance_cm === 'number') {
    emit({ type: 'obstacle', distanceCm: Math.round(m.distance_cm) });
  } else if (m.type === 'fall') {
    emit({ type: 'fall' });
  } else if (m.type === 'measure') {
    const done = pending.get(m.id);
    pending.delete(m.id);
    done?.(typeof m.cm === 'number' ? m.cm : null);
  }
}

function scheduleRetry() {
  if (retryTimer || !host) return;
  retryTimer = setTimeout(() => {
    retryTimer = null;
    connect();
  }, 3000);
}

function connect() {
  ws?.close();
  ws = null;
  if (!host) return;
  const sock = new WebSocket(`ws://${host}:${port}`);
  ws = sock;
  sock.onopen = () => {
    if (ws !== sock) return;
    setStatus({ connected: true, lastUpdate: Date.now() });
    emit({ type: 'connection', connected: true });
  };
  sock.onmessage = (e) => ws === sock && onMessage(String(e.data));
  sock.onerror = () => {};
  sock.onclose = () => {
    if (ws !== sock) return;
    ws = null;
    if (status.connected) emit({ type: 'connection', connected: false });
    setStatus({ connected: false });
    scheduleRetry();
  };
}

/** Starts the link and reconnects whenever the address in settings changes. */
export function startGlasses() {
  if (started) return;
  started = true;
  const apply = () => {
    const h = getSettings().glassesHost.trim();
    const p = getSettings().glassesPort || GLASSES_PORT;
    if (h === host && p === port) return;
    host = h;
    port = p;
    if (retryTimer) clearTimeout(retryTimer);
    retryTimer = null;
    connect();
  };
  subscribeSettings(apply);
  apply();
  // connection monitoring: a socket that stays open but silent is closed, which announces the loss
  watchdog ??= setInterval(() => {
    if (!status.connected || Date.now() - status.lastUpdate < SILENCE_MS) return;
    const dead = ws;
    ws = null; // its onclose is ignored from now on
    try {
      dead?.close();
    } catch {}
    emit({ type: 'connection', connected: false });
    setStatus({ connected: false });
    scheduleRetry();
  }, 2000);
}

export function sendToGlasses(msg: { type: 'vibrate' | 'beep'; ms: number } | { type: 'led'; mode: 'auto' | 'on' | 'off' }) {
  if (ws?.readyState === WebSocket.OPEN) ws.send(JSON.stringify(msg));
}

/**
 * Asks the glasses for the median distance in front over `ms` (used by the scan).
 * Resolves to centimetres, `null` for open space, or `undefined` if the glasses are not connected.
 */
export function measureAhead(ms = 1200): Promise<number | null | undefined> {
  if (ws?.readyState !== WebSocket.OPEN) return Promise.resolve(undefined);
  const id = nextId++;
  return new Promise((resolve) => {
    const timer = setTimeout(() => {
      pending.delete(id);
      resolve(undefined);
    }, ms + 3000);
    pending.set(id, (cm) => {
      clearTimeout(timer);
      resolve(cm);
    });
    ws!.send(JSON.stringify({ type: 'measure', id, ms }));
  });
}

export function onGlassesEvent(l: (e: Event) => void) {
  eventListeners.add(l);
  return () => {
    eventListeners.delete(l);
  };
}

export function getGlassesStatus() {
  return status;
}

export function useGlasses(): GlassesStatus {
  return useSyncExternalStore(
    (l) => {
      statusListeners.add(l);
      return () => statusListeners.delete(l);
    },
    () => status,
  );
}
