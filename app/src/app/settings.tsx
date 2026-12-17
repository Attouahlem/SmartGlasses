import { useState } from 'react';
import { View } from 'react-native';

import { Button, C, Divider, Field, S, Screen, Section, Segmented, StatusPill, ToggleRow, Txt } from '@/components/kit';
import { LANGS, type Lang } from '@/i18n/strings';
import { testBatterySms } from '@/lib/controller';
import { useGlasses } from '@/lib/glasses';
import { confirmOnScreen } from '@/lib/confirm';
import { t, useT } from '@/lib/i18n';
import { resetSettings, updateSettings, useSettings } from '@/lib/settings';
import { hasVoice, say } from '@/lib/speech';
import { emergencyAvailable } from '../../modules/emergency';

export default function SettingsScreen() {
  const s = useT();
  const settings = useSettings();
  const glasses = useGlasses();
  const [name, setName] = useState(settings.guardianName);
  const [phone, setPhone] = useState(settings.guardianPhone);
  const [host, setHost] = useState(settings.glassesHost);
  const [port, setPort] = useState(String(settings.glassesPort));
  const [msg, setMsg] = useState('');
  const [voiceMissing, setVoiceMissing] = useState(false);

  function tell(m: string) {
    setMsg(m);
    void say(m);
  }

  function save() {
    const p = Number(port);
    updateSettings({
      guardianName: name.trim(),
      guardianPhone: phone.replace(/[^\d+]/g, ''),
      glassesHost: host.trim(),
      glassesPort: Number.isInteger(p) && p > 0 && p < 65536 ? p : 8765,
    });
    tell(t().saved);
  }

  async function deleteContact() {
    if (!(await confirmOnScreen(`${t().deleteContact} ?`))) return;
    setName('');
    setPhone('');
    updateSettings({ guardianName: '', guardianPhone: '' });
    tell(t().contactDeleted);
  }

  async function clearGlasses() {
    if (!(await confirmOnScreen(`${t().clearGlassesConfig} ?`))) return;
    setHost('');
    setPort('8765');
    updateSettings({ glassesHost: '', glassesPort: 8765 });
    tell(t().glassesConfigCleared);
  }

  async function resetAll() {
    if (!(await confirmOnScreen(t().confirmReset))) return;
    resetSettings();
    setName('');
    setPhone('');
    setHost('');
    setPort('8765');
    tell(t().prefsReset);
  }

  async function setLang(l: Lang) {
    updateSettings({ lang: l });
    setVoiceMissing(!(await hasVoice(l)));
  }

  return (
    <Screen title={s.tabSettings} scroll>
      <Section title={s.language}>
        <Segmented<Lang>
          value={settings.lang}
          onChange={(l) => void setLang(l)}
          options={LANGS.map((l) => ({ value: l.code, label: l.name }))}
        />
        {voiceMissing && <Txt size={14} color="#FF9F0A">{s.noVoice}</Txt>}
      </Section>

      <Section title={s.sectionContact}>
        <Field label={s.guardianName} value={name} onChangeText={setName} autoCapitalize="words" />
        <Field label={s.guardianPhone} value={phone} onChangeText={setPhone} keyboardType="phone-pad" placeholder="+213…" />
        {!!settings.guardianPhone && <Button kind="secondary" label={s.deleteContact} onPress={() => void deleteContact()} />}
      </Section>

      <Section title={s.sectionAlerts}>
        <ToggleRow label={s.batteryAlerts} value={settings.batteryAlerts} onChange={(v) => updateSettings({ batteryAlerts: v })} />
        <Txt size={13} color={C.muted}>{s.batteryHint}</Txt>
        <Divider />
        <Button
          kind="secondary"
          label={s.testSms}
          onPress={() => void testBatterySms()}
          disabled={!emergencyAvailable || !settings.guardianPhone}
        />
      </Section>

      <Section title={s.locked}>
        <ToggleRow label={s.lockSetting} value={settings.lockEnabled} onChange={(v) => updateSettings({ lockEnabled: v })} />
        <ToggleRow label={s.handsFreeSetting} value={settings.handsFree} onChange={(v) => updateSettings({ handsFree: v })} />
        {settings.handsFree && (
          <ToggleRow label={s.wakeWordSetting} value={settings.wakeWord} onChange={(v) => updateSettings({ wakeWord: v })} />
        )}
      </Section>

      <Section title={s.sectionGlasses}>
        <StatusPill on={glasses.connected} label={glasses.connected ? s.connected : s.disconnected} />
        <Field
          label={s.glassesAddress}
          value={host}
          onChangeText={setHost}
          keyboardType="numbers-and-punctuation"
          autoCapitalize="none"
          placeholder="10.97.241.229"
        />
        <Field label={s.glassesPort} value={port} onChangeText={setPort} keyboardType="number-pad" placeholder="8765" />
        {!!settings.glassesHost && <Button kind="secondary" label={s.clearGlassesConfig} onPress={() => void clearGlasses()} />}
      </Section>

      <View style={{ gap: S.s }}>
        <Button label={s.save} onPress={save} />
        {!!msg && <Txt center size={15} color={C.ok}>{msg}</Txt>}
        <Button kind="danger" label={s.resetPrefs} onPress={() => void resetAll()} />
      </View>
    </Screen>
  );
}
