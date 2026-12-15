/**
 * Design system for low-vision users: one dark theme, one strong accent (yellow on black,
 * the highest-contrast pair), large type, big touch targets, no decoration.
 */
import * as Haptics from 'expo-haptics';
import { useIsFocused } from 'expo-router';
import { type ReactNode, useEffect } from 'react';
import {
  Pressable,
  ScrollView,
  StyleSheet,
  Switch,
  Text,
  TextInput,
  View,
  type TextInputProps,
  type TextStyle,
  type ViewStyle,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { isRtl, useT } from '@/lib/i18n';
import { useSettings } from '@/lib/settings';
import { voiceCommand } from '@/lib/controller';
import { say } from '@/lib/speech';
import { useHandsFree, useListening } from '@/lib/voice';

export const C = {
  bg: '#0B0B0C',
  surface: '#161618',
  surface2: '#1F1F22',
  line: '#2C2C30',
  text: '#F4F4F1',
  muted: '#9C9CA3',
  accent: '#FFD400',
  onAccent: '#0B0B0C',
  danger: '#FF453A',
  ok: '#32D74B',
} as const;

// kept for older imports
export const ACCENT = C.accent;
export const DANGER = C.danger;
export const OK = C.ok;

export const R = { s: 10, m: 16, l: 22 } as const;
export const S = { xs: 4, s: 8, m: 16, l: 24, xl: 32 } as const;

export function useDir() {
  const rtl = isRtl(useSettings().lang);
  return {
    rtl,
    textAlign: (rtl ? 'right' : 'left') as 'right' | 'left',
    row: (rtl ? 'row-reverse' : 'row') as 'row' | 'row-reverse',
  };
}

type TxtProps = {
  children: ReactNode;
  size?: number;
  weight?: '400' | '500' | '600' | '700' | '800';
  color?: string;
  center?: boolean;
  style?: TextStyle;
  numberOfLines?: number;
};

export function Txt({ children, size = 17, weight = '500', color = C.text, center, style, numberOfLines }: TxtProps) {
  const { textAlign } = useDir();
  return (
    <Text
      numberOfLines={numberOfLines}
      style={[{ color, fontSize: size, fontWeight: weight, lineHeight: Math.round(size * 1.35), textAlign: center ? 'center' : textAlign }, style]}>
      {children}
    </Text>
  );
}

/** Small uppercase-like label above a value or a section. */
export function Label({ children, style }: { children: ReactNode; style?: TextStyle }) {
  return (
    <Txt size={13} weight="600" color={C.muted} style={{ letterSpacing: 0.4, ...style }}>
      {children}
    </Txt>
  );
}

/** Microphone: tap anywhere on it to give a voice command. Lives in the header, never over content. */
function VoiceButton() {
  const listening = useListening();
  const handsFree = useHandsFree();
  const s = useT();
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={listening ? s.listening : s.tapToSpeak}
      onPress={() => void voiceCommand()}
      hitSlop={8}
      style={({ pressed }) => [styles.voice, handsFree && styles.voiceAlways, listening && styles.voiceOn, pressed && { opacity: 0.8 }]}>
      <View style={[styles.micHead, listening && { backgroundColor: C.onAccent }]} />
      <View style={[styles.micStem, listening && { backgroundColor: C.onAccent }]} />
    </Pressable>
  );
}

/** Page frame: title row (with the voice button) + content. */
export function Screen({
  title,
  subtitle,
  children,
  scroll,
  footer,
}: {
  title: string;
  subtitle?: ReactNode;
  children: ReactNode;
  scroll?: boolean;
  footer?: ReactNode;
}) {
  const { row } = useDir();
  const focused = useIsFocused();
  // A blind user hears where they are each time a tab opens.
  useEffect(() => {
    if (focused) void say(title);
  }, [focused, title]);
  const header = (
    <View style={[styles.header, { flexDirection: row }]}>
      <View style={{ flex: 1, gap: 2 }}>
        <Txt size={30} weight="800" style={{ letterSpacing: -0.5 }}>{title}</Txt>
        {typeof subtitle === 'string' ? <Txt size={15} color={C.muted}>{subtitle}</Txt> : subtitle}
      </View>
      <VoiceButton />
    </View>
  );
  return (
    <SafeAreaView style={styles.screen} edges={['top']}>
      {header}
      {scroll ? (
        <ScrollView contentContainerStyle={styles.scrollBody} keyboardShouldPersistTaps="handled">
          {children}
        </ScrollView>
      ) : (
        <View style={styles.body}>{children}</View>
      )}
      {footer ? <View style={styles.footer}>{footer}</View> : null}
    </SafeAreaView>
  );
}

/** Coloured dot + short text, e.g. "Glasses · connected". */
export function StatusPill({ on, label }: { on: boolean; label: string }) {
  const { row } = useDir();
  return (
    <View style={[styles.pill, { flexDirection: row }]} accessible accessibilityLiveRegion="polite" accessibilityLabel={label}>
      <View style={[styles.dot, { backgroundColor: on ? C.ok : C.danger }]} />
      <Txt size={15} weight="600" color={on ? C.text : C.muted}>{label}</Txt>
    </View>
  );
}

export function Button({
  label,
  onPress,
  kind = 'primary',
  disabled,
  style,
}: {
  label: string;
  onPress: () => void;
  kind?: 'primary' | 'danger' | 'secondary';
  disabled?: boolean;
  style?: ViewStyle;
}) {
  const bg = kind === 'primary' ? C.accent : kind === 'danger' ? C.danger : 'transparent';
  const fg = kind === 'primary' ? C.onAccent : C.text;
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={label}
      accessibilityState={{ disabled }}
      disabled={disabled}
      onPress={() => {
        void Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium);
        onPress();
      }}
      style={({ pressed }) => [
        styles.button,
        { backgroundColor: bg, opacity: disabled ? 0.35 : pressed ? 0.85 : 1 },
        kind === 'secondary' && styles.buttonSecondary,
        style,
      ]}>
      <Text style={[styles.buttonText, { color: fg }]}>{label}</Text>
    </Pressable>
  );
}

/** Backwards-compatible name. */
export function BigButton({ label, onPress, color, disabled, style }: {
  label: string; onPress: () => void; color?: string; disabled?: boolean; style?: ViewStyle;
}) {
  return <Button label={label} onPress={onPress} disabled={disabled} style={style} kind={color === C.danger ? 'danger' : 'primary'} />;
}

/** Group of rows on a surface, with an optional title above it. */
export function Section({ title, children, style }: { title?: string; children: ReactNode; style?: ViewStyle }) {
  return (
    <View style={{ gap: S.s }}>
      {title ? <Label style={{ paddingHorizontal: S.xs }}>{title}</Label> : null}
      <View style={[styles.section, style]}>{children}</View>
    </View>
  );
}

export const Card = Section;

export function Divider() {
  return <View style={styles.divider} />;
}

export function Field({ label, ...props }: TextInputProps & { label: string }) {
  const { textAlign } = useDir();
  return (
    <View style={{ gap: 6 }}>
      <Label>{label}</Label>
      <TextInput
        placeholderTextColor="#5E5E64"
        selectionColor={C.accent}
        {...props}
        style={[styles.input, { textAlign }]}
      />
    </View>
  );
}

export function ToggleRow({ label, value, onChange }: { label: string; value: boolean; onChange: (v: boolean) => void }) {
  const { row } = useDir();
  return (
    <View style={[styles.toggleRow, { flexDirection: row }]}>
      <Txt size={17} style={{ flex: 1 }}>{label}</Txt>
      <Switch
        value={value}
        onValueChange={onChange}
        trackColor={{ false: C.line, true: C.accent }}
        thumbColor={value ? C.onAccent : '#D0D0D4'}
      />
    </View>
  );
}

/** Segmented control: one choice among a few options. */
export function Segmented<T extends string>({ options, value, onChange }: {
  options: { value: T; label: string }[];
  value: T;
  onChange: (v: T) => void;
}) {
  const { row } = useDir();
  return (
    <View style={[styles.segment, { flexDirection: row }]} accessibilityRole="radiogroup">
      {options.map((o) => {
        const active = o.value === value;
        return (
          <Pressable
            key={o.value}
            accessibilityRole="radio"
            accessibilityState={{ selected: active }}
            accessibilityLabel={o.label}
            onPress={() => {
              void Haptics.selectionAsync();
              onChange(o.value);
              void say(o.label);
            }}
            style={[styles.segmentItem, active && styles.segmentActive]}>
            <Text style={[styles.segmentText, active && { color: C.onAccent }]} numberOfLines={1}>{o.label}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

/** Kept for older imports: a single selectable chip. */
export function Chip({ label, active, onPress }: { label: string; active?: boolean; onPress: () => void }) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{ selected: active }}
      onPress={() => {
        void Haptics.selectionAsync();
        onPress();
        void say(label);
      }}
      style={[styles.chip, active && styles.segmentActive]}>
      <Text style={[styles.segmentText, active && { color: C.onAccent }]}>{label}</Text>
    </Pressable>
  );
}

/** Value + label cell used in the sensor strip. */
export function Stat({ label, value, highlight }: { label: string; value: string; highlight?: boolean }) {
  return (
    <View style={styles.stat} accessible accessibilityLabel={`${label}: ${value}`}>
      <Txt size={22} weight="700" center color={highlight ? C.accent : C.text} numberOfLines={1}>{value}</Txt>
      <Txt size={12} weight="600" center color={C.muted} numberOfLines={1}>{label}</Txt>
    </View>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: C.bg },
  header: { alignItems: 'center', gap: S.m, paddingHorizontal: S.l, paddingTop: S.s, paddingBottom: S.m },
  body: { flex: 1, paddingHorizontal: S.m },
  scrollBody: { paddingHorizontal: S.m, paddingBottom: 140, gap: S.l },
  footer: { paddingHorizontal: S.m, paddingTop: S.s, paddingBottom: 96 },

  voice: {
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: C.surface2,
    borderWidth: 1,
    borderColor: C.line,
    alignItems: 'center',
    justifyContent: 'center',
  },
  voiceOn: { backgroundColor: C.accent, borderColor: C.accent },
  voiceAlways: { borderColor: C.accent, borderWidth: 2.5 },
  micHead: { width: 14, height: 20, borderRadius: 7, backgroundColor: C.text },
  micStem: { width: 2.5, height: 7, backgroundColor: C.text, marginTop: 2 },

  pill: { alignItems: 'center', gap: 8 },
  dot: { width: 10, height: 10, borderRadius: 5 },

  button: { minHeight: 68, borderRadius: R.l, alignItems: 'center', justifyContent: 'center', paddingHorizontal: S.l },
  buttonSecondary: { borderWidth: 1.5, borderColor: C.line, minHeight: 58 },
  buttonText: { fontSize: 20, fontWeight: '800', letterSpacing: 0.2 },

  section: { backgroundColor: C.surface, borderRadius: R.l, padding: S.m, gap: S.m },
  divider: { height: StyleSheet.hairlineWidth, backgroundColor: C.line },

  input: {
    backgroundColor: C.bg,
    borderWidth: 1,
    borderColor: C.line,
    borderRadius: R.m,
    paddingHorizontal: 14,
    paddingVertical: 13,
    fontSize: 18,
    color: C.text,
  },
  toggleRow: { alignItems: 'center', gap: S.m, minHeight: 44 },

  segment: { backgroundColor: C.surface, borderRadius: R.m, padding: 4, gap: 4 },
  segmentItem: { flex: 1, minHeight: 46, borderRadius: R.s + 2, alignItems: 'center', justifyContent: 'center', paddingHorizontal: 6 },
  segmentActive: { backgroundColor: C.accent },
  segmentText: { color: C.text, fontSize: 16, fontWeight: '700' },
  chip: { minHeight: 44, borderRadius: R.s + 2, alignItems: 'center', justifyContent: 'center', paddingHorizontal: 16, backgroundColor: C.surface },

  stat: { flex: 1, gap: 2, paddingVertical: S.s },
});
