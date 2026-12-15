/**
 * Spoken walking navigation: "take me to the pharmacy".
 *
 * 1. Destination: a place the user saved ("home"), else a search near the user
 *    (OpenStreetMap Nominatim), else the phone's geocoder.
 * 2. Walking route: OpenStreetMap foot router (routing.openstreetmap.de, OSRM API).
 * 3. Phone GPS is followed; each turn is announced at ~40 m and again "now", and the glasses
 *    vibrate once for left, twice for right. Leaving the route recalculates it.
 *
 * Runs at the same time as the camera guidance (obstacles, cars, stairs).
 * Needs internet to find the place and the route; the turns then work from GPS alone.
 */
import { activateKeepAwakeAsync, deactivateKeepAwake } from 'expo-keep-awake';
import * as Location from 'expo-location';
import Storage from 'expo-sqlite/kv-store';
import { useSyncExternalStore } from 'react';

import { sendToGlasses } from '@/lib/glasses';
import { t } from '@/lib/i18n';
import { getPosition, type Pos } from '@/lib/location';
import { getSettings } from '@/lib/settings';
import { say, sayNow } from '@/lib/speech';

const UA = 'SmartGlassesAssist/1.0 (accessibility navigation)';
const ROUTER = 'https://routing.openstreetmap.de/routed-foot/route/v1/driving';
const ANNOUNCE_M = 40; // first warning before a turn
const NOW_M = 12; // "turn now" / step reached
const ARRIVE_M = 15;
const OFF_ROUTE_M = 35;
const KEEP_AWAKE_TAG = 'nav';

type Maneuver = { type: string; modifier?: string; exit?: number };
type Step = { at: Pos; maneuver: Maneuver; name: string; distance: number };

export type NavState = {
  active: boolean;
  destination: string;
  /** Spoken text of the next instruction. */
  next: string;
  /** Metres to the next turn / to the destination. */
  toNext: number | null;
  toEnd: number | null;
};

let state: NavState = { active: false, destination: '', next: '', toNext: null, toEnd: null };
const listeners = new Set<() => void>();
let watch: Location.LocationSubscription | null = null;
let steps: Step[] = [];
let path: Pos[] = [];
let stepIdx = 0;
let warned = new Set<number>();
let dest: Pos | null = null;
let offCount = 0;
let recalculating = false;

function set(patch: Partial<NavState>) {
  state = { ...state, ...patch };
  listeners.forEach((l) => l());
}

export function useNav(): NavState {
  return useSyncExternalStore(
    (l) => {
      listeners.add(l);
      return () => listeners.delete(l);
    },
    () => state,
  );
}

// ---------------------------------------------------------------- geometry

const R = 6_371_000;
const rad = (d: number) => (d * Math.PI) / 180;

export function distM(a: Pos, b: Pos) {
  const dLat = rad(b.lat - a.lat);
  const dLon = rad(b.lon - a.lon);
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(rad(a.lat)) * Math.cos(rad(b.lat)) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}

function bearing(a: Pos, b: Pos) {
  const y = Math.sin(rad(b.lon - a.lon)) * Math.cos(rad(b.lat));
  const x = Math.cos(rad(a.lat)) * Math.sin(rad(b.lat)) - Math.sin(rad(a.lat)) * Math.cos(rad(b.lat)) * Math.cos(rad(b.lon - a.lon));
  return ((Math.atan2(y, x) * 180) / Math.PI + 360) % 360;
}

/** Distance from p to the segment a-b (flat approximation, fine for a few hundred metres). */
function distToSegment(p: Pos, a: Pos, b: Pos) {
  const kx = Math.cos(rad(p.lat)) * 111_320;
  const ky = 110_540;
  const ax = (a.lon - p.lon) * kx, ay = (a.lat - p.lat) * ky;
  const bx = (b.lon - p.lon) * kx, by = (b.lat - p.lat) * ky;
  const dx = bx - ax, dy = by - ay;
  const len = dx * dx + dy * dy;
  const tt = len ? Math.max(0, Math.min(1, -(ax * dx + ay * dy) / len)) : 0;
  return Math.hypot(ax + tt * dx, ay + tt * dy);
}

function distToPath(p: Pos) {
  let best = Infinity;
  for (let i = 1; i < path.length; i++) best = Math.min(best, distToSegment(p, path[i - 1], path[i]));
  return best;
}

// ---------------------------------------------------------------- saved places

const PLACES_KEY = 'places.v1';
type Places = Record<string, Pos>;

function places(): Places {
  try {
    return JSON.parse(Storage.getItemSync(PLACES_KEY) ?? '{}');
  } catch {
    return {};
  }
}

const normName = (s: string) =>
  s.toLowerCase().replace(/[أإآ]/g, 'ا').replace(/ة/g, 'ه').replace(/^(ال|l'|la |le |the )/, '').trim();

/** "Save this place as home". */
export async function savePlace(name: string) {
  const pos = await getPosition();
  const s = t();
  if (!pos) return say(s.placeUnknown);
  const all = places();
  all[normName(name)] = pos;
  Storage.setItemSync(PLACES_KEY, JSON.stringify(all));
  return say(s.placeSaved(name));
}

// ---------------------------------------------------------------- finding the place and the route

async function findPlace(query: string, near: Pos): Promise<Pos | null> {
  const saved = places()[normName(query)];
  if (saved) return saved;
  // Search around the user first (about ±5 km), so "pharmacy" means the nearest one.
  const box = [near.lon - 0.05, near.lat + 0.05, near.lon + 0.05, near.lat - 0.05].join(',');
  const lang = getSettings().lang;
  for (const bounded of [1, 0]) {
    try {
      const url =
        `https://nominatim.openstreetmap.org/search?format=json&limit=5&accept-language=${lang}` +
        `&viewbox=${box}&bounded=${bounded}&q=${encodeURIComponent(query)}`;
      const res = await fetch(url, { headers: { 'User-Agent': UA } });
      const list: { lat: string; lon: string }[] = await res.json();
      if (list.length) {
        const cands = list.map((r) => ({ lat: Number(r.lat), lon: Number(r.lon) }));
        cands.sort((a, b) => distM(near, a) - distM(near, b));
        return cands[0];
      }
    } catch {
      break; // no internet: try the phone's own geocoder
    }
  }
  try {
    const [g] = await Location.geocodeAsync(query);
    if (g) return { lat: g.latitude, lon: g.longitude };
  } catch {}
  return null;
}

async function fetchRoute(from: Pos, to: Pos) {
  const url = `${ROUTER}/${from.lon},${from.lat};${to.lon},${to.lat}?steps=true&overview=full&geometries=geojson`;
  const res = await fetch(url, { headers: { 'User-Agent': UA } });
  const json = await res.json();
  const route = json.routes?.[0];
  if (!route) return null;
  const st: Step[] = route.legs[0].steps.map((s: any) => ({
    at: { lat: s.maneuver.location[1], lon: s.maneuver.location[0] },
    maneuver: { type: s.maneuver.type, modifier: s.maneuver.modifier, exit: s.maneuver.exit },
    name: s.name ?? '',
    distance: s.distance,
  }));
  const geo: Pos[] = route.geometry.coordinates.map((c: number[]) => ({ lat: c[1], lon: c[0] }));
  return { steps: st, path: geo, distance: route.distance as number };
}

// ---------------------------------------------------------------- speech

/** "turn left", "keep straight", "take the 2nd exit"… */
function action(m: Maneuver) {
  const s = t();
  if (m.type === 'arrive') return s.navArrive;
  if (m.type === 'roundabout' || m.type === 'rotary') return s.navRoundabout(m.exit ?? 1);
  switch (m.modifier) {
    case 'left':
      return s.turnLeft;
    case 'right':
      return s.turnRight;
    case 'slight left':
      return s.slightLeft;
    case 'slight right':
      return s.slightRight;
    case 'sharp left':
      return s.sharpLeft;
    case 'sharp right':
      return s.sharpRight;
    case 'uturn':
      return s.uturn;
    default:
      return s.goStraight;
  }
}

/** One pulse = left, two = right: the user feels the turn on the glasses. */
function buzz(m: Maneuver) {
  const left = m.modifier?.includes('left');
  const right = m.modifier?.includes('right');
  if (left) sendToGlasses({ type: 'vibrate', ms: 500 });
  if (right) {
    sendToGlasses({ type: 'vibrate', ms: 200 });
    setTimeout(() => sendToGlasses({ type: 'vibrate', ms: 200 }), 400);
  }
}

const roundM = (m: number) => (m < 100 ? Math.round(m / 5) * 5 : Math.round(m / 10) * 10);

/** Where the route starts compared with the way the phone points. */
async function startDirection(from: Pos, to: Pos) {
  const s = t();
  try {
    const h = await Promise.race([Location.getHeadingAsync(), new Promise<null>((r) => setTimeout(() => r(null), 2000))]);
    if (!h || h.trueHeading < 0) return '';
    const diff = ((bearing(from, to) - h.trueHeading + 540) % 360) - 180; // -180..180
    if (Math.abs(diff) < 35) return s.routeAhead;
    if (Math.abs(diff) > 145) return s.routeBehind;
    return diff > 0 ? s.routeRight : s.routeLeft;
  } catch {
    return '';
  }
}

// ---------------------------------------------------------------- following

function nextText(i: number, metres: number) {
  const st = steps[i];
  return st ? t().inMeters(roundM(metres), action(st.maneuver)) : '';
}

function onPosition(p: Pos) {
  if (!state.active || !dest) return;
  const s = t();
  const toEnd = distM(p, dest);
  if (toEnd < ARRIVE_M) {
    sendToGlasses({ type: 'vibrate', ms: 800 });
    void sayNow(s.navArrived);
    stopNav(false);
    return;
  }

  // reached the current step's point → move on
  while (stepIdx < steps.length - 1 && distM(p, steps[stepIdx].at) < NOW_M) {
    if (!warned.has(stepIdx * 10 + 2)) {
      warned.add(stepIdx * 10 + 2);
      const m = steps[stepIdx].maneuver;
      if (m.type !== 'depart') {
        buzz(m);
        void sayNow(s.nowDo(action(m)));
      }
    }
    stepIdx++;
  }
  const st = steps[stepIdx];
  const toNext = st ? distM(p, st.at) : toEnd;
  if (st && toNext < ANNOUNCE_M && !warned.has(stepIdx * 10 + 1) && st.maneuver.type !== 'arrive') {
    warned.add(stepIdx * 10 + 1);
    void say(nextText(stepIdx, toNext));
  }
  set({ next: nextText(stepIdx, toNext), toNext: Math.round(toNext), toEnd: Math.round(toEnd) });

  // off the route for a while → new route from here
  if (path.length > 1 && distToPath(p) > OFF_ROUTE_M) {
    offCount++;
    if (offCount >= 3 && !recalculating) void recalc(p);
  } else offCount = 0;
}

async function recalc(from: Pos) {
  if (!dest) return;
  recalculating = true;
  offCount = 0;
  void sayNow(t().navRecalc);
  try {
    const r = await fetchRoute(from, dest);
    if (r) {
      steps = r.steps;
      path = r.path;
      stepIdx = 0;
      warned = new Set();
    }
  } catch {
    // keep the old route; try again on the next positions
  } finally {
    recalculating = false;
  }
}

export async function startNav(query: string) {
  const s = t();
  stopNav(false);
  const from = await getPosition();
  if (!from) return say(s.placeUnknown);
  void sayNow(s.navSearching(query));
  const to = await findPlace(query, from);
  if (!to) return say(s.navNotFound(query));
  let r: Awaited<ReturnType<typeof fetchRoute>> = null;
  try {
    r = await fetchRoute(from, to);
  } catch {
    return say(s.navNeedNet);
  }
  if (!r) return say(s.navNoRoute);

  steps = r.steps;
  path = r.path;
  stepIdx = 0;
  warned = new Set();
  dest = to;
  offCount = 0;
  set({ active: true, destination: query, toEnd: Math.round(r.distance), toNext: null, next: '' });
  void activateKeepAwakeAsync(KEEP_AWAKE_TAG).catch(() => {});

  const firstTarget = path[Math.min(3, path.length - 1)] ?? to;
  const dir = await startDirection(from, firstTarget);
  void say(`${s.navGoing(query, roundM(r.distance))} ${dir}`);

  watch = await Location.watchPositionAsync(
    { accuracy: Location.Accuracy.BestForNavigation, distanceInterval: 3, timeInterval: 2000 },
    (loc) => onPosition({ lat: loc.coords.latitude, lon: loc.coords.longitude }),
  );
}

export function stopNav(speak = true) {
  watch?.remove();
  watch = null;
  dest = null;
  steps = [];
  path = [];
  if (state.active) {
    set({ active: false, destination: '', next: '', toNext: null, toEnd: null });
    deactivateKeepAwake(KEEP_AWAKE_TAG);
    if (speak) void sayNow(t().navStopped);
  }
}

/** "Repeat": says the next instruction again. */
export function repeatNav() {
  const s = t();
  if (!state.active) return say(s.navNone);
  return say(`${state.next || s.goStraight}. ${s.navLeft(roundM(state.toEnd ?? 0))}`);
}
