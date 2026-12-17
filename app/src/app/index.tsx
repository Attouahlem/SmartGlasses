import { CameraView, useCameraPermissions } from 'expo-camera';
import { useIsFocused } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { Button, C, R, S, Screen, Stat, StatusPill, Txt, useDir } from '@/components/kit';
import { DANGER as DANGER_LABELS, labelName } from '@/i18n/labels';
import { controls, runCommand } from '@/lib/controller';
import { startSos } from '@/lib/alerts';
import { detect, loadDetector, loadSceneDetector, rangeOf, sideOf, type Detection } from '@/lib/detector';
import { getGlassesStatus, sendToGlasses, useGlasses } from '@/lib/glasses';
import { addHistory } from '@/lib/history';
import { t, useT } from '@/lib/i18n';
import { getPosition, type Pos } from '@/lib/location';
import { getSettings, useSettings } from '@/lib/settings';
import { answer, setSeenNow } from '@/lib/ask';
import { onTargetFrame, stopTarget, useTarget } from '@/lib/target';
import { sayWeather } from '@/lib/weather';
import { stopNav, useNav } from '@/lib/nav';
import { markObjectAhead, scanWay } from '@/lib/scan';
import { say, sayNow } from '@/lib/speech';

const COOLDOWN_MS = 6000;
const LOOP_PAUSE_MS = 400;

export default function GuideScreen() {
  const s = useT();
  const { lang } = useSettings();
  const glasses = useGlasses();
  const nav = useNav();
  const target = useTarget();
  const { row } = useDir();
  const focused = useIsFocused();
  const [perm, requestPerm] = useCameraPermissions();
  const cam = useRef<CameraView>(null);
  const [running, setRunning] = useState(false);
  const [dets, setDets] = useState<Detection[]>([]);
  const [scanError, setScanError] = useState('');
  const runningRef = useRef(false);
  const lastSpoken = useRef(new Map<string, number>());
  const pos = useRef<{ p: Pos | null; at: number }>({ p: null, at: 0 });

  useEffect(() => {
    void loadDetector().catch(() => {});
    void loadSceneDetector().catch(() => {});
  }, []);

  async function currentPos() {
    if (Date.now() - pos.current.at > 30_000) pos.current = { p: await getPosition(), at: Date.now() };
    return pos.current.p;
  }

  async function announce(found: Detection[]) {
    const now = Date.now();
    const l = getSettings().lang;
    const str = t();
    if (found.some((d) => sideOf(d) === 'ahead')) markObjectAhead();
    const nearest = [...found].sort((a, b) => b.y2 - b.y1 - (a.y2 - a.y1)).slice(0, 2);
    for (const d of nearest) {
      const side = sideOf(d);
      const key = `${d.label}|${side}`;
      if (now - (lastSpoken.current.get(key) ?? 0) < COOLDOWN_MS) continue;
      lastSpoken.current.set(key, now);
      const range = rangeOf(d);
      const danger = DANGER_LABELS.has(d.label);
      if (danger || range === 'veryClose') sendToGlasses({ type: 'vibrate', ms: 250 });
      void say(`${danger ? str.attention + '، ' : ''}${labelName(d.label, l)} ${str[side]}، ${str[range]}`);
      void addHistory('object', d.label, `${side}|${range}`, await currentPos());
    }
  }

  async function loop() {
    let frame = 0;
    while (runningRef.current) {
      frame++;
      try {
        const photo = await cam.current?.takePictureAsync({ quality: 0.3, skipProcessing: true, shutterSound: false });
        if (photo && runningRef.current) {
          // doors / stairs model on every other photo, to keep the loop fast
          const found = await detect(photo.uri, frame % 2 === 0);
          setDets(found);
          setSeenNow(found);
          setScanError('');
          onTargetFrame(found, getGlassesStatus().distanceCm);
          await announce(found);
        }
      } catch (e) {
        // camera busy / model problem: show it, then try again
        const msg = e instanceof Error ? e.message : String(e);
        console.warn('[guide] detection failed:', msg);
        setScanError(msg);
      }
      await new Promise((r) => setTimeout(r, LOOP_PAUSE_MS));
    }
  }

  async function start(silent = false) {
    if (runningRef.current) return;
    if (!perm?.granted && !(await requestPerm()).granted) return;
    runningRef.current = true;
    setRunning(true);
    if (!silent) void sayNow(t().guideStarted);
    void loop();
  }

  async function stop(silent = false) {
    if (!runningRef.current) return;
    runningRef.current = false;
    setRunning(false);
    setDets([]);
    stopTarget(false);
    if (!silent) void sayNow(t().guideStopped);
  }

  /** One photo + detection while guidance is off ("describe what is in front of me"). */
  async function snapshot() {
    if (runningRef.current) return;
    if (!perm?.granted && !(await requestPerm()).granted) return;
    // the camera view needs a moment to appear after the screen opens
    for (let i = 0; i < 20 && !cam.current; i++) await new Promise((r) => setTimeout(r, 100));
    try {
      const photo = await cam.current?.takePictureAsync({ quality: 0.3, skipProcessing: true, shutterSound: false });
      if (!photo) return;
      const found = await detect(photo.uri, true);
      setDets(found);
      setSeenNow(found);
    } catch (e) {
      console.warn('[guide] snapshot failed', e);
    }
  }

  useEffect(() => {
    controls.guide = { start, stop, isRunning: () => runningRef.current, snapshot };
    return () => {
      controls.guide = undefined;
    };
  });
  useEffect(() => {
    // leaving the screen (e.g. for a translation) stops the camera; the controller restarts it after
    if (!focused && runningRef.current) void stop(true);
  }, [focused]);

  const near = glasses.distanceCm != null && glasses.distanceCm < 100;

  return (
    <Screen
      title={s.tabGuide}
      subtitle={<StatusPill on={glasses.connected} label={`${s.glasses} · ${glasses.connected ? s.connected : s.disconnected}`} />}
      footer={
        <View style={{ gap: S.s }}>
          <Button
            label={running ? s.stopGuide : s.startGuide}
            kind={running ? 'danger' : 'primary'}
            onPress={() => void (running ? stop() : start())}
          />
          {nav.active ? (
            <Button kind="secondary" label={s.stopNavBtn} onPress={() => stopNav()} />
          ) : (
            <Button kind="secondary" label={s.scanBtn} onPress={() => void scanWay()} />
          )}
        </View>
      }>
      <View style={styles.camBox}>
        {perm?.granted && focused ? (
          <CameraView
            ref={cam}
            style={StyleSheet.absoluteFill}
            facing="back"
            animateShutter={false}
            // dark around the glasses (light sensor) → phone flashlight on while guiding
            enableTorch={running && glasses.night === true}
          />
        ) : null}
        {!running && (
          <View style={[StyleSheet.absoluteFill, styles.camHint]}>
            <Txt size={17} center color={C.muted} style={{ paddingHorizontal: S.l }}>{s.guideIdle}</Txt>
          </View>
        )}
        {dets.map((d, i) => {
          const danger = DANGER_LABELS.has(d.label);
          return (
            <View
              key={i}
              pointerEvents="none"
              style={[styles.box, {
                left: `${d.x1 * 100}%`, top: `${d.y1 * 100}%`,
                width: `${(d.x2 - d.x1) * 100}%`, height: `${(d.y2 - d.y1) * 100}%`,
                borderColor: danger ? C.danger : C.accent,
              }]}>
              <Text style={[styles.boxLabel, { backgroundColor: danger ? C.danger : C.accent }]}>
                {labelName(d.label, lang)}
              </Text>
            </View>
          );
        })}
        {running && (
          <View style={styles.scanBar}>
            <Txt size={15} weight="600" center color={scanError ? C.danger : C.text} numberOfLines={2}>
              {scanError
                ? scanError
                : dets.length
                  ? dets.map((d) => labelName(d.label, lang)).join(' · ')
                  : '…'}
            </Txt>
          </View>
        )}
        {running && (
          <View style={styles.liveTag}>
            <View style={styles.liveDot} />
          </View>
        )}
      </View>

      {!!target && (
        <View style={styles.navCard} accessible accessibilityLiveRegion="polite" accessibilityLabel={s.targetSearching(labelName(target, lang))}>
          <Txt size={13} weight="700" color={C.accent}>{s.navTitle}</Txt>
          <Txt size={20} weight="800">{s.targetSearching(labelName(target, lang))}</Txt>
        </View>
      )}

      <View style={[styles.quick, { flexDirection: row }]}>
        <QuickBtn label={s.qaSee} onPress={() => void runCommand('describe', false)} />
        <QuickBtn label={s.qaRead} onPress={() => void runCommand('read', false)} />
        <QuickBtn label={s.qaWhere} onPress={() => void answer('where')} />
        <QuickBtn label={s.qaWeather} onPress={() => void sayWeather()} />
        <QuickBtn label={s.qaSos} danger onPress={startSos} />
      </View>

      {nav.active && (
        <View style={styles.navCard} accessible accessibilityLiveRegion="polite" accessibilityLabel={`${s.navTitle}: ${nav.destination}. ${nav.next}`}>
          <Txt size={13} weight="700" color={C.accent}>{`${s.navTitle} · ${nav.destination}`}</Txt>
          <Txt size={20} weight="800">{nav.next || s.goStraight}</Txt>
          {nav.toEnd != null && <Txt size={14} color={C.muted}>{s.navLeft(nav.toEnd)}</Txt>}
        </View>
      )}

      <View style={[styles.stats, { flexDirection: row }]}>
        <Stat label={s.distance} value={glasses.distanceCm != null ? `${glasses.distanceCm} cm` : '—'} highlight={near} />
        <View style={styles.statSep} />
        <Stat label={s.light} value={glasses.night == null ? '—' : glasses.night ? s.night : s.day} />
        <View style={styles.statSep} />
        <Stat label={s.temperature} value={glasses.temp != null ? `${glasses.temp.toFixed(0)}°` : '—'} />
        <View style={styles.statSep} />
        <Stat label={s.humidity} value={glasses.hum != null ? `${Math.round(glasses.hum)}%` : '—'} />
      </View>
    </Screen>
  );
}

/** Small one-tap shortcut under the camera (the same actions exist by voice). */
function QuickBtn({ label, onPress, danger }: { label: string; onPress: () => void; danger?: boolean }) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={label}
      onPress={onPress}
      style={({ pressed }) => [styles.quickBtn, danger && { borderColor: C.danger }, pressed && { opacity: 0.6 }]}>
      <Txt size={13} weight="700" center color={danger ? C.danger : C.text} numberOfLines={2}>{label}</Txt>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  quick: { marginTop: S.m, gap: S.xs },
  quickBtn: { flex: 1, minHeight: 52, borderRadius: R.m, borderWidth: 1, borderColor: C.line, backgroundColor: C.surface, alignItems: 'center', justifyContent: 'center', paddingHorizontal: 4 },
  camBox: { flex: 1, borderRadius: R.l, overflow: 'hidden', backgroundColor: C.surface },
  camHint: { alignItems: 'center', justifyContent: 'center', backgroundColor: 'rgba(11,11,12,0.55)' },
  box: { position: 'absolute', borderWidth: 3, borderRadius: 8 },
  boxLabel: { position: 'absolute', top: -3, left: -3, color: C.onAccent, fontSize: 15, fontWeight: '800', paddingHorizontal: 6, paddingVertical: 2, borderRadius: 6, overflow: 'hidden' },
  scanBar: { position: 'absolute', left: 0, right: 0, bottom: 0, paddingVertical: 10, paddingHorizontal: S.m, backgroundColor: 'rgba(11,11,12,0.75)' },
  liveTag: { position: 'absolute', top: S.m, right: S.m, width: 14, height: 14, borderRadius: 7, backgroundColor: 'rgba(0,0,0,0.5)', alignItems: 'center', justifyContent: 'center' },
  liveDot: { width: 8, height: 8, borderRadius: 4, backgroundColor: C.danger },
  navCard: { marginTop: S.m, backgroundColor: C.surface, borderRadius: R.l, padding: S.m, gap: 4, borderWidth: 1.5, borderColor: C.accent },
  stats: { marginTop: S.m, backgroundColor: C.surface, borderRadius: R.l, paddingHorizontal: S.s, alignItems: 'center' },
  statSep: { width: StyleSheet.hairlineWidth, alignSelf: 'stretch', marginVertical: S.m, backgroundColor: C.line },
});
