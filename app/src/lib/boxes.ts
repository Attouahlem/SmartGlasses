/** Pure box helpers (no native imports) so screens and services can use them
 * without loading the TFLite module at startup. */
export type Detection = {
  /** English COCO key, e.g. "chair". */
  label: string;
  score: number;
  /** Normalised box (0..1). */
  x1: number;
  y1: number;
  x2: number;
  y2: number;
};

export type Side = 'left' | 'ahead' | 'right';
export type Range = 'veryClose' | 'close' | 'fewMeters' | 'far';

export function sideOf(d: Detection): Side {
  const cx = (d.x1 + d.x2) / 2;
  return cx < 0.33 ? 'left' : cx > 0.66 ? 'right' : 'ahead';
}

/** Rough distance from the box height (taller box = closer object). */
export function rangeOf(d: Detection): Range {
  const h = d.y2 - d.y1;
  return h > 0.6 ? 'veryClose' : h > 0.35 ? 'close' : h > 0.15 ? 'fewMeters' : 'far';
}
