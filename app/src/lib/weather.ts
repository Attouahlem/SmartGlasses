/**
 * "What is the weather?": current outdoor temperature and sky at the user's position
 * (Open-Meteo, free, no account or key).
 */
import { t } from '@/lib/i18n';
import { getPosition } from '@/lib/location';
import { say } from '@/lib/speech';

/** WMO weather code → spoken description. */
function describe(code: number) {
  const s = t();
  if (code <= 1) return s.wClear;
  if (code <= 3) return s.wCloudy;
  if (code <= 48) return s.wFog;
  if (code >= 95) return s.wStorm;
  if ((code >= 71 && code <= 77) || code === 85 || code === 86) return s.wSnow;
  return s.wRain;
}

export async function sayWeather() {
  const pos = await getPosition();
  if (!pos) return say(t().weatherNone);
  try {
    const url =
      `https://api.open-meteo.com/v1/forecast?latitude=${pos.lat.toFixed(3)}&longitude=${pos.lon.toFixed(3)}` +
      '&current=temperature_2m,weather_code';
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 8000);
    const res = await fetch(url, { signal: ctrl.signal });
    clearTimeout(timer);
    const j = await res.json();
    const temp = j?.current?.temperature_2m;
    const code = j?.current?.weather_code;
    if (typeof temp !== 'number' || typeof code !== 'number') return say(t().weatherNone);
    return say(t().weatherIs(Math.round(temp), describe(code)));
  } catch {
    return say(t().weatherNone);
  }
}
