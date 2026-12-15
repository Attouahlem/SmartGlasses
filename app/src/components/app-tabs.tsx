import { NativeTabs } from 'expo-router/native-tabs';

import { C } from '@/components/kit';
import { useT } from '@/lib/i18n';

export default function AppTabs() {
  const s = useT();

  return (
    <NativeTabs
      backgroundColor={C.surface}
      indicatorColor={C.accent}
      iconColor={{ default: C.muted, selected: C.onAccent }}
      labelStyle={{ default: { color: C.muted }, selected: { color: C.text } }}>
      <NativeTabs.Trigger name="index">
        <NativeTabs.Trigger.Label>{s.tabGuide}</NativeTabs.Trigger.Label>
        <NativeTabs.Trigger.Icon src={require('@/assets/images/tabIcons/guide.png')} renderingMode="template" />
      </NativeTabs.Trigger>

      <NativeTabs.Trigger name="translate">
        <NativeTabs.Trigger.Label>{s.tabTranslate}</NativeTabs.Trigger.Label>
        <NativeTabs.Trigger.Icon src={require('@/assets/images/tabIcons/translate.png')} renderingMode="template" />
      </NativeTabs.Trigger>

      <NativeTabs.Trigger name="history">
        <NativeTabs.Trigger.Label>{s.tabHistory}</NativeTabs.Trigger.Label>
        <NativeTabs.Trigger.Icon src={require('@/assets/images/tabIcons/history.png')} renderingMode="template" />
      </NativeTabs.Trigger>

      <NativeTabs.Trigger name="reminders">
        <NativeTabs.Trigger.Label>{s.tabReminders}</NativeTabs.Trigger.Label>
        <NativeTabs.Trigger.Icon src={require('@/assets/images/tabIcons/reminders.png')} renderingMode="template" />
      </NativeTabs.Trigger>

      <NativeTabs.Trigger name="settings">
        <NativeTabs.Trigger.Label>{s.tabSettings}</NativeTabs.Trigger.Label>
        <NativeTabs.Trigger.Icon src={require('@/assets/images/tabIcons/settings.png')} renderingMode="template" />
      </NativeTabs.Trigger>
    </NativeTabs>
  );
}
