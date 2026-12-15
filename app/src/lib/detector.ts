/**
 * YOLOv8n (TFLite, 320×320, float32) object detector running on the phone.
 * Pipeline: camera photo → resize to 320×320 (expo-image-manipulator) → JPEG decode (jpeg-js)
 * → Float32 RGB tensor → model → [1, 84, N] output → boxes + NMS.
 */
import { Asset } from 'expo-asset';
import { ImageManipulator, SaveFormat } from 'expo-image-manipulator';
import { decode as decodeJpeg } from 'jpeg-js';
import { loadTensorflowModel, type TensorflowModel } from 'react-native-fast-tflite';

import { COCO, SCENE } from '@/i18n/labels';

export const MODEL_SIZE = 320;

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

let model: TensorflowModel | null = null;
let loading: Promise<TensorflowModel> | null = null;
let sceneModel: TensorflowModel | null = null;
let sceneLoading: Promise<TensorflowModel> | null = null;

/**
 * In a release build a bundled asset is only an Android resource name ("assets_models_…"),
 * which the TFLite loader cannot open. expo-asset copies it to a real file first.
 */
async function loadModel(mod: number): Promise<TensorflowModel> {
  const asset = Asset.fromModule(mod);
  await asset.downloadAsync();
  const uri = asset.localUri ?? asset.uri;
  return loadTensorflowModel({ url: uri.startsWith('file://') || uri.startsWith('http') ? uri : `file://${uri}` }, []);
}

export function loadDetector(): Promise<TensorflowModel> {
  // eslint-disable-next-line @typescript-eslint/no-require-imports -- bundled model asset
  loading ??= loadModel(require('@/../assets/models/yolov8n.tflite')).then((m) => {
    model = m;
    return m;
  });
  loading.catch(() => {
    loading = null;
  });
  return loading;
}

/** Second model (Open Images V7, 600 classes): doors, stairs, windows… */
export function loadSceneDetector(): Promise<TensorflowModel> {
  // eslint-disable-next-line @typescript-eslint/no-require-imports -- bundled model asset
  sceneLoading ??= loadModel(require('@/../assets/models/scene.tflite')).then((m) => {
    sceneModel = m;
    return m;
  });
  sceneLoading.catch(() => {
    sceneLoading = null;
  });
  return sceneLoading;
}

function base64ToBytes(b64: string): Uint8Array {
  const bin = globalThis.atob(b64);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

/** Turns a photo URI into the model's input tensor (RGB, 0..1). */
async function toTensor(uri: string): Promise<ArrayBuffer> {
  const ctx = ImageManipulator.manipulate(uri);
  ctx.resize({ width: MODEL_SIZE, height: MODEL_SIZE });
  const img = await ctx.renderAsync();
  const saved = await img.saveAsync({ format: SaveFormat.JPEG, compress: 0.9, base64: true });
  const { data } = decodeJpeg(base64ToBytes(saved.base64!), { useTArray: true, formatAsRGBA: true });
  const input = new Float32Array(MODEL_SIZE * MODEL_SIZE * 3);
  for (let p = 0, k = 0; p < data.length; p += 4) {
    input[k++] = data[p] / 255;
    input[k++] = data[p + 1] / 255;
    input[k++] = data[p + 2] / 255;
  }
  return input.buffer;
}

function iou(a: Detection, b: Detection) {
  const ix = Math.max(0, Math.min(a.x2, b.x2) - Math.max(a.x1, b.x1));
  const iy = Math.max(0, Math.min(a.y2, b.y2) - Math.max(a.y1, b.y1));
  const inter = ix * iy;
  const union = (a.x2 - a.x1) * (a.y2 - a.y1) + (b.x2 - b.x1) * (b.y2 - b.y1) - inter;
  return union > 0 ? inter / union : 0;
}

/**
 * Reads a YOLOv8 output [1, 4 + classes, N]. Only class indexes in `wanted` are kept
 * (all when undefined); `names(c)` gives the label key of class c.
 */
function parse(out: ArrayBuffer, classes: number, conf: number, names: (c: number) => string | undefined, wanted?: number[]) {
  const o = new Float32Array(out);
  const n = o.length / (4 + classes);
  const list = wanted ?? Array.from({ length: classes }, (_, i) => i);
  const cands: Detection[] = [];
  for (let j = 0; j < n; j++) {
    let best = 0;
    let cls = -1;
    for (const c of list) {
      const sc = o[(4 + c) * n + j];
      if (sc > best) {
        best = sc;
        cls = c;
      }
    }
    if (best < conf || cls < 0) continue;
    const label = names(cls);
    if (!label) continue;
    let cx = o[j], cy = o[n + j], w = o[2 * n + j], h = o[3 * n + j];
    if (cx > 1.5 || cy > 1.5) {
      // some exports give pixels instead of normalised values
      cx /= MODEL_SIZE; cy /= MODEL_SIZE; w /= MODEL_SIZE; h /= MODEL_SIZE;
    }
    const clamp = (v: number) => Math.min(1, Math.max(0, v));
    cands.push({ label, score: best, x1: clamp(cx - w / 2), y1: clamp(cy - h / 2), x2: clamp(cx + w / 2), y2: clamp(cy + h / 2) });
  }
  return cands;
}

function nms(cands: Detection[], iouThr: number) {
  cands.sort((a, b) => b.score - a.score);
  const kept: Detection[] = [];
  for (const d of cands) {
    if (kept.every((k) => k.label !== d.label || iou(k, d) < iouThr)) kept.push(d);
  }
  return kept;
}

const SCENE_IDS = SCENE.map((x) => x.id);
const SCENE_NAME = new Map(SCENE.map((x) => [x.id, x.names[0]]));

/**
 * Finds objects in a photo. With `withScene`, also runs the second model for doors and stairs
 * (same 320×320 input, so the photo is prepared only once).
 */
export async function detect(photoUri: string, withScene = false, conf = 0.45, iouThr = 0.5): Promise<Detection[]> {
  const m = model ?? (await loadDetector());
  const input = await toTensor(photoUri);
  const [out] = await m.run([input]);
  let found = parse(out as ArrayBuffer, COCO.length, conf, (c) => COCO[c]?.[0]);
  if (withScene) {
    try {
      const sm = sceneModel ?? (await loadSceneDetector());
      const [sout] = await sm.run([input]);
      // the scene model is less sure of itself: lower threshold
      found = found.concat(parse(sout as ArrayBuffer, 600, 0.3, (c) => SCENE_NAME.get(c), SCENE_IDS));
    } catch (e) {
      console.warn('[detector] scene model failed:', e);
    }
  }
  return nms(found, iouThr);
}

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
