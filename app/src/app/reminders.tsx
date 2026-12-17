import { useState } from 'react';
import { FlatList, Pressable, ScrollView, StyleSheet, View } from 'react-native';

import { Button, C, Chip, Field, Label, R, S, Screen, Segmented, Txt, useDir } from '@/components/kit';
import { readReminders, sayAReminder } from '@/lib/controller';
import { confirmOnScreen } from '@/lib/confirm';
import { t, useT } from '@/lib/i18n';
import {
  addReminder,
  deleteReminder,
  nextTime,
  reminderWhen,
  updateReminder,
  useReminders,
  weekdayName,
  type Reminder,
  type Repeat,
} from '@/lib/reminders';
import { say, sayNow } from '@/lib/speech';

/** "8", "8:30", "20.15", "8h30" → [hours, minutes] */
function parseHHMM(v: string): [number, number] | null {
  const m = v.trim().replace(/[٠-٩]/g, (c) => String('٠١٢٣٤٥٦٧٨٩'.indexOf(c))).match(/^(\d{1,2})(?:\s*[:h.]\s*(\d{1,2}))?$/i);
  if (!m) return null;
  const h = Number(m[1]);
  const min = m[2] ? Number(m[2]) : 0;
  return h < 24 && min < 60 ? [h, min] : null;
}

/** Current time (outside the component, for the purity lint rule). */
const nowMs = () => Date.now();

const hhmm = (at: number) => {
  const d = new Date(at);
  return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
};

/** Day chips: 0 = today, 1 = tomorrow … 6. */
function dayLabel(n: number) {
  const s = t();
  if (n === 0) return s.today;
  if (n === 1) return s.tomorrow;
  return weekdayName(new Date(Date.now() + n * 86_400_000).getDay());
}

export default function RemindersScreen() {
  const s = useT();
  const { row } = useDir();
  const list = useReminders();
  const [text, setText] = useState('');
  const [time, setTime] = useState('');
  const [dayOffset, setDayOffset] = useState(0);
  const [repeat, setRepeat] = useState<Repeat>('none');
  const [days, setDays] = useState<number[]>([]);
  const [editing, setEditing] = useState<Reminder | null>(null);
  const [msg, setMsg] = useState('');

  function tell(m: string) {
    setMsg(m);
    void sayNow(m);
  }

  function reset() {
    setText('');
    setTime('');
    setDayOffset(0);
    setRepeat('none');
    setDays([]);
    setEditing(null);
  }

  function edit(r: Reminder) {
    setEditing(r);
    setText(r.text);
    setTime(hhmm(r.at));
    setRepeat(r.repeat);
    setDays(r.days);
    const d0 = new Date();
    d0.setHours(0, 0, 0, 0);
    setDayOffset(Math.max(0, Math.min(6, Math.floor((r.next - d0.getTime()) / 86_400_000))));
    void sayNow(`${s.editWord}: ${r.text}`);
  }

  async function save() {
    const str = t();
    if (!text.trim()) return tell(str.reminderNoText);
    const hm = parseHHMM(time);
    if (!hm) return tell(str.reminderNoTime);
    if (repeat === 'weekly' && !days.length) return tell(str.reminderNoDays);
    const d = new Date();
    d.setSeconds(0, 0);
    d.setHours(hm[0], hm[1]);
    d.setDate(d.getDate() + (repeat === 'none' ? dayOffset : 0));
    if (repeat === 'none' && d.getTime() <= nowMs()) return tell(str.reminderPast);
    const when = reminderWhen({ next: nextTime(d.getTime(), repeat, days, nowMs()), repeat, days });
    if (editing) {
      await updateReminder(editing, text.trim(), d.getTime(), repeat, days);
      tell(str.reminderUpdated(text.trim(), when));
    } else {
      await addReminder(text.trim(), d.getTime(), repeat, days);
      tell(str.reminderAdded(text.trim(), when));
    }
    reset();
  }

  async function remove(r: Reminder) {
    if (!(await confirmOnScreen(t().confirmDeleteReminder(r.text)))) return;
    await deleteReminder(r);
    if (editing?.id === r.id) reset();
    void say(t().reminderDeleted);
  }

  const toggleDay = (d: number) => setDays((xs) => (xs.includes(d) ? xs.filter((x) => x !== d) : [...xs, d].sort()));

  return (
    <Screen title={s.tabReminders} subtitle={s.remindersCount(list.length)}>
      <View style={styles.form}>
        {!editing && <Button label={s.sayReminderBtn} onPress={() => void sayAReminder()} />}
        <Field label={s.reminderText} value={text} onChangeText={setText} />
        <Field label={s.reminderTime} value={time} onChangeText={setTime} keyboardType="numbers-and-punctuation" placeholder="08:30" />
        <Label>{s.reminderRepeat}</Label>
        <Segmented<Repeat>
          value={repeat}
          onChange={setRepeat}
          options={[
            { value: 'none', label: s.repeatOnce },
            { value: 'daily', label: s.repeatDaily },
            { value: 'weekly', label: s.repeatWeekly },
          ]}
        />
        {repeat !== 'daily' && (
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: S.s, flexDirection: row }}>
            {repeat === 'none'
              ? [0, 1, 2, 3, 4, 5, 6].map((n) => <Chip key={n} label={dayLabel(n)} active={dayOffset === n} onPress={() => setDayOffset(n)} />)
              : [1, 2, 3, 4, 5, 6, 0].map((d) => <Chip key={d} label={weekdayName(d)} active={days.includes(d)} onPress={() => toggleDay(d)} />)}
          </ScrollView>
        )}
        <View style={{ flexDirection: row, gap: S.s }}>
          <View style={{ flex: 1 }}>
            <Button kind="secondary" label={editing ? s.saveChanges : s.addReminder} onPress={() => void save()} />
          </View>
          {editing && (
            <View style={{ flex: 1 }}>
              <Button kind="secondary" label={s.cancelEdit} onPress={reset} />
            </View>
          )}
        </View>
        {!!msg && (
          <View accessibilityLiveRegion="polite">
            <Txt size={15} color={C.muted} center>{msg}</Txt>
          </View>
        )}
      </View>

      <FlatList
        data={list}
        keyExtractor={(r) => String(r.id)}
        style={styles.list}
        contentContainerStyle={{ paddingBottom: 120 }}
        ListEmptyComponent={<Txt center color={C.muted} style={{ marginTop: S.l }}>{s.noReminders}</Txt>}
        ItemSeparatorComponent={() => <View style={styles.sep} />}
        renderItem={({ item }) => (
          <View style={[styles.item, { flexDirection: row }]}>
            <View style={[styles.bar, { backgroundColor: item.repeat === 'none' ? C.accent : '#64D2FF' }]} />
            <View style={{ flex: 1, gap: 2 }} accessible accessibilityLabel={`${item.text}، ${reminderWhen(item)}`}>
              <Txt size={18} weight="700" color={C.text}>{item.text}</Txt>
              <Txt size={14} color={C.muted}>{reminderWhen(item)}</Txt>
            </View>
            <Pressable accessibilityRole="button" accessibilityLabel={`${s.editWord}: ${item.text}`} onPress={() => edit(item)} style={styles.btn} hitSlop={6}>
              <Txt size={14} weight="700" color={C.accent}>{s.editWord}</Txt>
            </Pressable>
            <Pressable accessibilityRole="button" accessibilityLabel={`${s.deleteWord}: ${item.text}`} onPress={() => void remove(item)} style={styles.btn} hitSlop={6}>
              <Txt size={14} weight="700" color={C.danger}>{s.deleteWord}</Txt>
            </Pressable>
          </View>
        )}
        ListFooterComponent={
          list.length ? (
            <Pressable accessibilityRole="button" onPress={readReminders} style={{ paddingVertical: S.l }}>
              <Txt size={15} weight="700" center color={C.accent}>{s.readAll}</Txt>
            </Pressable>
          ) : undefined
        }
      />
    </Screen>
  );
}

const styles = StyleSheet.create({
  form: { gap: S.s, marginBottom: S.m },
  list: { flex: 1, backgroundColor: C.surface, borderRadius: R.l },
  item: { alignItems: 'center', gap: S.s, paddingHorizontal: S.m, paddingVertical: 14 },
  bar: { width: 4, alignSelf: 'stretch', borderRadius: 2 },
  sep: { height: StyleSheet.hairlineWidth, backgroundColor: C.line, marginHorizontal: S.m },
  btn: { borderWidth: 1, borderColor: C.line, borderRadius: R.s, paddingHorizontal: 10, paddingVertical: 8 },
});
