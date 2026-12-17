import { CameraView, useCameraPermissions } from 'expo-camera';
import { useIsFocused } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { ActivityIndicator, ScrollView, StyleSheet, View } from 'react-native';

import { Button, C, Label, R, S, Screen, Segmented, Txt } from '@/components/kit';
import { LANGS, type Lang } from '@/i18n/strings';
import { controls, type ReadMode } from '@/lib/controller';
import { addHistory } from '@/lib/history';
import { t, useT } from '@/lib/i18n';
import { getPosition } from '@/lib/location';
import { getSettings, updateSettings, useSettings } from '@/lib/settings';
import { sayNow } from '@/lib/speech';
import { useGlasses } from '@/lib/glasses';
import { guessLang, readText, translate } from '@/lib/translate';

type Mode = 'text' | 'qr';

export default function TranslateScreen() {
  const s = useT();
  const { translateTo } = useSettings();
  const focused = useIsFocused();
  const glasses = useGlasses();
  const [perm, requestPerm] = useCameraPermissions();
  const cam = useRef<CameraView>(null);
  const [busy, setBusy] = useState(false);
  const [original, setOriginal] = useState('');
  const [result, setResult] = useState('');
  const [error, setError] = useState('');
  const [mode, setMode] = useState<Mode>('text');
  /** Waiting for a QR code: resolved by the camera's barcode callback. */
  const qrWait = useRef<((v: string | null) => void) | null>(null);

  async function waitForCamera() {
    for (let i = 0; i < 30 && !cam.current; i++) await new Promise((r) => setTimeout(r, 100));
  }

  /** QR code: the camera scans continuously; the first code seen within 12 s is read aloud. */
  async function scanQr() {
    setMode('qr');
    setError('');
    setResult('');
    setOriginal('');
    void sayNow(t().qrScanning);
    const value = await new Promise<string | null>((resolve) => {
      qrWait.current = resolve;
      setTimeout(() => {
        if (qrWait.current === resolve) {
          qrWait.current = null;
          resolve(null);
        }
      }, 12_000);
    });
    if (!value) {
      setError(t().qrNone);
      await sayNow(t().qrNone);
      return;
    }
    setResult(value);
    await sayNow(t().qrRead(value));
    void addHistory('text', 'QR', value.slice(0, 200), await getPosition());
  }

  async function run(how: ReadMode = 'translate') {
    if (busy) return;
    if (!perm?.granted && !(await requestPerm()).granted) return;
    if (how === 'qr') return scanQr();
    setMode('text');
    await waitForCamera();
    setBusy(true);
    setError('');
    try {
      const photo = await cam.current?.takePictureAsync({ quality: 0.8, shutterSound: false });
      if (!photo) return;
      const text = await readText(photo.uri);
      setOriginal(text);
      setResult('');
      if (!text) {
        setError(t().noText);
        void sayNow(t().noText);
        return;
      }
      if (how === 'read') {
        // reading only (a label, a medicine box…): in the text's own language
        await sayNow(text, guessLang(text));
        void addHistory('text', text.slice(0, 200), '', await getPosition());
        return;
      }
      const to = getSettings().translateTo;
      const tr = await translate(text, to);
      setResult(tr);
      await sayNow(tr, to);
      void addHistory('text', text.slice(0, 200), tr.slice(0, 200), await getPosition());
    } catch (e) {
      // e.g. translation model not downloaded yet and no internet
      setError(`${t().noText} (${e instanceof Error ? e.message : String(e)})`);
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    controls.translate = { run };
    return () => {
      controls.translate = undefined;
    };
  });

  return (
    <Screen
      title={s.tabTranslate}
      subtitle={s.translateHint}
      footer={
        mode === 'qr' ? (
          <Button label={s.scanQrBtn} onPress={() => void run('qr')} />
        ) : (
          <View style={{ gap: S.s }}>
            <Button label={s.readText} onPress={() => void run('translate')} disabled={busy} />
            <Button kind="secondary" label={s.readAloudBtn} onPress={() => void run('read')} disabled={busy} />
          </View>
        )
      }>
      <Segmented<Mode>
        value={mode}
        onChange={setMode}
        options={[
          { value: 'text', label: s.textMode },
          { value: 'qr', label: s.qrMode },
        ]}
      />
      <View style={[styles.camBox, { marginTop: S.m }]}>
        {perm?.granted && focused ? (
          <CameraView
            ref={cam}
            style={StyleSheet.absoluteFill}
            facing="back"
            enableTorch={glasses.night === true}
            barcodeScannerSettings={{ barcodeTypes: ['qr'] }}
            onBarcodeScanned={
              mode === 'qr'
                ? ({ data }) => {
                    const done = qrWait.current;
                    qrWait.current = null;
                    done?.(data);
                  }
                : undefined
            }
          />
        ) : null}
        {busy && (
          <View style={[StyleSheet.absoluteFill, styles.dim]}>
            <ActivityIndicator size="large" color={C.accent} />
          </View>
        )}
      </View>

      {mode === 'text' && (
      <View style={{ gap: S.s, marginTop: S.m }}>
        <Label>{s.translateTo}</Label>
        <Segmented<Lang>
          value={translateTo}
          onChange={(v) => updateSettings({ translateTo: v })}
          options={LANGS.map((l) => ({ value: l.code, label: l.name }))}
        />
      </View>
      )}

      {(result || original || error) && (
        <ScrollView style={styles.result} contentContainerStyle={{ gap: S.s, padding: S.m }}>
          {!!error && <Txt size={16} color={C.danger}>{error}</Txt>}
          {!!result && <Txt size={24} weight="700">{result}</Txt>}
          {!!original && (
            <>
              <Label style={{ marginTop: S.s }}>{s.original}</Label>
              <Txt size={15} color={C.muted}>{original}</Txt>
            </>
          )}
        </ScrollView>
      )}
    </Screen>
  );
}

const styles = StyleSheet.create({
  camBox: { flex: 1, minHeight: 180, borderRadius: R.l, overflow: 'hidden', backgroundColor: C.surface },
  dim: { alignItems: 'center', justifyContent: 'center', backgroundColor: 'rgba(11,11,12,0.6)' },
  result: { maxHeight: 220, marginTop: S.m, backgroundColor: C.surface, borderRadius: R.l },
});
