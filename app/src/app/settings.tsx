import { useState } from 'react';
import { View } from 'react-native';

import { Button, C, Divider, Field, S, Screen, Section, Segmented, StatusPill, ToggleRow, Txt } from '@/components/kit';
import { LANGS, type Lang } from '@/i18n/strings';
import { testBatterySms } from '@/lib/controller';
import { GLASSES_PORT, useGlasses } from '@/lib/glasses';
import { t, useT } from '@/lib/i18n';
import { updateSettings, useSettings } from '@/lib/settings';
import { hasVoice, say } from '@/lib/speech';
import { emergencyAvailable } from '../../modules/emergency';

export default function SettingsScreen() {
  const s = useT();
  const settings = useSettings();
  const glasses = useGlasses();
  const [name, setName] = useState(settings.guardianName);
  const [phone, setPhone] = useState(settings.guardianPhone);
  const [host, setHost] = useState(settings.glassesHost);
  const [msg, setMsg] = useState('');
  const [voiceMissing, setVoiceMissing] = useState(false);

  function save() {
    updateSettings({ guardianName: name.trim(), guardianPhone: phone.replace(/[^\d+]/g, ''), glassesHost: host.trim() });
    setMsg(t().saved);
    void say(t().saved);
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
      </Section>

      <Section title={s.sectionAlerts}>
        <ToggleRow label={s.batteryAlerts} value={settings.batteryAlerts} onChange={(v) => updateSettings({ batteryAlerts: v })} />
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
      </Section>

      <Section title={s.sectionGlasses}>
        <StatusPill on={glasses.connected} label={glasses.connected ? s.connected : s.disconnected} />
        <Field
          label={`${s.glassesAddress} · port ${GLASSES_PORT}`}
          value={host}
          onChangeText={setHost}
          keyboardType="numbers-and-punctuation"
          autoCapitalize="none"
          placeholder="10.97.241.229"
        />
      </Section>

      <View style={{ gap: S.s }}>
        <Button label={s.save} onPress={save} />
        {!!msg && <Txt center size={15} color={C.ok}>{msg}</Txt>}
      </View>
    </Screen>
  );
}
