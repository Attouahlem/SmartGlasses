import * as Location from 'expo-location';

import { getGlassesStatus } from '@/lib/glasses';

export type Pos = { lat: number; lon: number };

let granted: boolean | null = null;

export async function requestLocationPermission() {
  const { status } = await Location.requestForegroundPermissionsAsync();
  granted = status === 'granted';
  return granted;
}

/** Best current position: phone GPS first, then the glasses' GPS module. */
export async function getPosition(): Promise<Pos | null> {
  if (granted === null) await requestLocationPermission();
  if (granted) {
    try {
      const last = await Location.getLastKnownPositionAsync({ maxAge: 60_000 });
      const p =
        last ??
        (await Promise.race([
          Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.Balanced }),
          new Promise<null>((r) => setTimeout(() => r(null), 8000)),
        ]));
      if (p) return { lat: p.coords.latitude, lon: p.coords.longitude };
    } catch {
      // fall through to the glasses GPS
    }
  }
  return getGlassesStatus().gps;
}

/** Short street/city name for speech, or '' when unknown. */
export async function placeName(pos: Pos): Promise<string> {
  try {
    const [a] = await Location.reverseGeocodeAsync({ latitude: pos.lat, longitude: pos.lon });
    if (!a) return '';
    return [a.street ?? a.name, a.city ?? a.subregion].filter(Boolean).join(', ');
  } catch {
    return '';
  }
}
