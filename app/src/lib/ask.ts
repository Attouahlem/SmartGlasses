/**
 * Spoken questions: "what is the temperature?", "what time is it?", "where am I?",
 * "what is in front of me?", "what did I see yesterday morning?"…
 */
import { labelName } from '@/i18n/labels';
import type { AskTopic, DayPart } from '@/lib/commands';
import { sideOf, type Detection, type Side } from '@/lib/boxes';
import { getGlassesStatus } from '@/lib/glasses';
import { searchHistory } from '@/lib/history';
import { t } from '@/lib/i18n';
import { getPosition, placeName } from '@/lib/location';
import { getSettings } from '@/lib/settings';
import { say } from '@/lib/speech';

type Seen = { label: string; side: Side };
let seenNow: { items: Seen[]; at: number } = { items: [], at: 0 };

/** Guide screen: what the camera sees right now (for "what is in front of me?" / "describe"). */
export function setSeenNow(found: Detection[]) {
  seenNow = { items: found.map((d) => ({ label: d.label, side: sideOf(d) })), at: Date.now() };
}

/** True when the camera looked less than 5 s ago. */
export function seenIsFresh() {
  return Date.now() - seenNow.at < 5000;
}

export async function answer(topic: AskTopic): Promise<void> {
  const s = t();
  const g = getGlassesStatus();
  const lang = getSettings().lang;
  switch (topic) {
    case 'temp':
      return say(g.connected && g.temp != null ? s.tempIs(Math.round(g.temp)) : s.noSensorData);
    case 'hum':
      return say(g.connected && g.hum != null ? s.humIs(Math.round(g.hum)) : s.noSensorData);
    case 'ahead':
      if (!g.connected || g.distanceCm == null) return say(s.noSensorData);
      return say(g.distanceCm >= 390 ? s.aheadClear : s.aheadIs(g.distanceCm));
    case 'light':
      if (!g.connected || g.night == null) return say(s.noSensorData);
      return say(g.night ? s.itIsNight : s.itIsDay);
    case 'time': {
      const d = new Date();
      return say(s.timeIs(d.getHours(), d.getMinutes()));
    }
    case 'date': {
      const d = new Date().toLocaleDateString(lang, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
      return say(s.dateIs(d));
    }
    case 'where': {
      const pos = await getPosition();
      const place = pos ? await placeName(pos) : '';
      return say(place ? s.youAreAt(place) : s.placeUnknown);
    }
    case 'see': {
      // "a chair ahead, a person on the right" + the measured distance when the glasses are on
      if (!seenIsFresh() || !seenNow.items.length) return say(s.iSeeNothing);
      const parts = [...new Map(seenNow.items.map((x) => [`${x.label}|${x.side}`, x])).values()].map(
        (x) => `${labelName(x.label, lang)} ${s[x.side]}`,
      );
      const dist = g.connected && g.distanceCm != null && g.distanceCm < 390 ? ` ${s.aheadIs(g.distanceCm)}` : '';
      return say(s.iSee(parts.join('، ')) + dist);
    }
  }
}

/** Hours [from, to) of each part of the day. Night wraps past midnight. */
const PARTS: Record<Exclude<DayPart, 'all'>, [number, number]> = {
  morning: [5, 12],
  afternoon: [12, 17],
  evening: [17, 21],
  night: [21, 5],
};

export function inPart(ts: number, part: DayPart) {
  if (part === 'all') return true;
  const h = new Date(ts).getHours();
  const [a, b] = PARTS[part];
  return a < b ? h >= a && h < b : h >= a || h < b;
}

export function dayRange(daysAgo: number) {
  const d = new Date();
  const start = new Date(d.getFullYear(), d.getMonth(), d.getDate() - daysAgo).getTime();
  return { from: start, to: start + 86_400_000 - 1 };
}

/** Name of a day: today / yesterday / "Monday". */
export function dayName(daysAgo: number) {
  const s = t();
  if (daysAgo === 0) return s.today;
  if (daysAgo === 1) return s.yesterday;
  return new Date(Date.now() - daysAgo * 86_400_000).toLocaleDateString(getSettings().lang, { weekday: 'long' });
}

export function partName(part: DayPart) {
  const s = t();
  return { all: s.allDay, morning: s.morning, afternoon: s.afternoon, evening: s.evening, night: s.partNight }[part];
}

/** "Yesterday morning, you saw: chair 3 times, person twice." */
export async function sayWhatISaw(daysAgo: number, part: DayPart) {
  const s = t();
  const lang = getSettings().lang;
  const items = (await searchHistory(dayRange(daysAgo))).filter((e) => e.kind === 'object' && inPart(e.ts, part));
  const when = part === 'all' ? dayName(daysAgo) : `${dayName(daysAgo)} ${partName(part)}`;
  if (!items.length) return say(s.seenNone(when));
  const counts = new Map<string, number>();
  for (const e of items) counts.set(e.label, (counts.get(e.label) ?? 0) + 1);
  const list = [...counts.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8)
    .map(([label, n]) => s.times(labelName(label, lang), n))
    .join('، ');
  return say(s.seenSummary(when, list));
}
