/**
 * "Which way?" — spoken scan using the glasses' front distance sensor.
 * The user is asked to look ahead, then right, then left; the glasses measure each direction
 * and the app says which ways are open.
 */
import { measureAhead, sendToGlasses } from '@/lib/glasses';
import { t } from '@/lib/i18n';
import { say, sayNow } from '@/lib/speech';

/** Closer than this = that direction is blocked. */
const BLOCKED_CM = 120;
/** The sensor tops out around 4 m: at or past this, nothing was in range. */
const OPEN_CM = 390;
/** Time to turn the head after the instruction is spoken. */
const TURN_MS = 900;

let scanning = false;
let aheadObjectAt = 0;

/** Guide screen: the camera sees something in the middle of the picture right now. */
export function markObjectAhead() {
  aheadObjectAt = Date.now();
}

/** True when the camera recently saw an object straight ahead (so an obstacle is that object, not a wall). */
export function objectAheadRecently(ms = 3000) {
  return Date.now() - aheadObjectAt < ms;
}

export function isScanning() {
  return scanning;
}

type Dir = 'ahead' | 'right' | 'left';

async function step(text: string, first = false) {
  await (first ? sayNow(text) : say(text));
  sendToGlasses({ type: 'vibrate', ms: 120 });
  await new Promise((r) => setTimeout(r, TURN_MS));
  return measureAhead(1200);
}

export async function scanWay(): Promise<void> {
  if (scanning) return;
  scanning = true;
  const s = t();
  try {
    const ahead = await step(s.scanStart, true);
    if (ahead === undefined) {
      await sayNow(s.scanNoGlasses);
      return;
    }
    const right = await step(s.scanRight);
    const left = await step(s.scanLeft);
    void say(s.scanBack);

    const dist: Record<Dir, number | null | undefined> = { ahead, right, left };
    const open = (d: Dir) => {
      const cm = dist[d];
      return cm == null || cm >= BLOCKED_CM;
    };
    const describe = (d: Dir) => {
      const cm = dist[d];
      return cm == null || cm >= OPEN_CM ? s.wayOpen : open(d) ? s.wayOpen : s.wayBlocked(cm);
    };

    const parts = [
      `${s.sideAhead}: ${describe('ahead')}`,
      `${s.sideRight}: ${describe('right')}`,
      `${s.sideLeft}: ${describe('left')}`,
    ];
    // Prefer straight on, then the side with the most room.
    const word: Record<Dir, string> = { ahead: s.dirAheadWord, right: s.dirRightWord, left: s.dirLeftWord };
    const room = (d: Dir) => dist[d] ?? 1000;
    const choices = (['ahead', 'right', 'left'] as Dir[]).filter(open);
    choices.sort((a, b) => (a === 'ahead' ? -1 : b === 'ahead' ? 1 : room(b) - room(a)));
    const advice = choices.length ? s.goWay(word[choices[0]]) : s.noWay;

    await say(`${parts.join('. ')}. ${advice}`);
  } finally {
    scanning = false;
  }
}
