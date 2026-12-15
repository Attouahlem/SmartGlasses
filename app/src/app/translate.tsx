import { CameraView, useCameraPermissions } from 'expo-camera';
import { useIsFocused } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { ActivityIndicator, ScrollView, StyleSheet, View } from 'react-native';

import { Button, C, Label, R, S, Screen, Segmented, Txt } from '@/components/kit';
import { LANGS, type Lang } from '@/i18n/strings';
import { controls } from '@/lib/controller';
import { addHistory } from '@/lib/history';
import { t, useT } from '@/lib/i18n';
import { getPosition } from '@/lib/location';
import { getSettings, updateSettings, useSettings } from '@/lib/settings';
import { sayNow } from '@/lib/speech';
import { useGlasses } from '@/lib/glasses';
import { readText, translate } from '@/lib/translate';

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

  async function run() {
    if (busy) return;
    if (!perm?.granted && !(await requestPerm()).granted) return;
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
      const to = getSettings().translateTo;
      const tr = await translate(text, to);
      setResult(tr);
      void sayNow(tr, to);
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
      footer={<Button label={s.readText} onPress={() => void run()} disabled={busy} />}>
      <View style={styles.camBox}>
        {perm?.granted && focused ? <CameraView ref={cam} style={StyleSheet.absoluteFill} facing="back" enableTorch={glasses.night === true} /> : null}
        {busy && (
          <View style={[StyleSheet.absoluteFill, styles.dim]}>
            <ActivityIndicator size="large" color={C.accent} />
          </View>
        )}
      </View>

      <View style={{ gap: S.s, marginTop: S.m }}>
        <Label>{s.translateTo}</Label>
        <Segmented<Lang>
          value={translateTo}
          onChange={(v) => updateSettings({ translateTo: v })}
          options={LANGS.map((l) => ({ value: l.code, label: l.name }))}
        />
      </View>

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
