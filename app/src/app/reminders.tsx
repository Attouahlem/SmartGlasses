import { useState } from 'react';
import { FlatList, Pressable, StyleSheet, View } from 'react-native';

import { Button, C, Field, R, S, Screen, Segmented, Txt, useDir } from '@/components/kit';
import { readReminders, sayAReminder } from '@/lib/controller';
import { t, useT } from '@/lib/i18n';
import { addReminder, deleteReminder, useReminders, whenSpoken, type Reminder } from '@/lib/reminders';
import { say, sayNow } from '@/lib/speech';

type Day = 'today' | 'tomorrow';

/** "8", "8:30", "20.15", "8h30" → [hours, minutes] */
function parseHHMM(v: string): [number, number] | null {
  const m = v.trim().replace(/[٠-٩]/g, (c) => String('٠١٢٣٤٥٦٧٨٩'.indexOf(c))).match(/^(\d{1,2})(?:\s*[:h.]\s*(\d{1,2}))?$/i);
  if (!m) return null;
  const h = Number(m[1]);
  const min = m[2] ? Number(m[2]) : 0;
  return h < 24 && min < 60 ? [h, min] : null;
}

export default function RemindersScreen() {
  const s = useT();
  const { row } = useDir();
  const list = useReminders();
  const [text, setText] = useState('');
  const [time, setTime] = useState('');
  const [day, setDay] = useState<Day>('today');
  const [msg, setMsg] = useState('');

  function tell(m: string) {
    setMsg(m);
    void sayNow(m);
  }

  async function add() {
    const str = t();
    if (!text.trim()) return tell(str.reminderNoText);
    const hm = parseHHMM(time);
    if (!hm) return tell(str.reminderNoTime);
    const d = new Date();
    d.setSeconds(0, 0);
    d.setHours(hm[0], hm[1]);
    if (day === 'tomorrow') d.setDate(d.getDate() + 1);
    if (d.getTime() <= Date.now()) return tell(str.reminderPast);
    await addReminder(text.trim(), d.getTime());
    tell(str.reminderAdded(text.trim(), whenSpoken(d.getTime())));
    setText('');
    setTime('');
  }

  async function remove(r: Reminder) {
    await deleteReminder(r);
    void say(t().reminderDeleted);
  }

  return (
    <Screen title={s.tabReminders} subtitle={s.remindersCount(list.length)}>
      <View style={styles.form}>
        <Button label={s.sayReminderBtn} onPress={() => void sayAReminder()} />
        <Field label={s.reminderText} value={text} onChangeText={setText} />
        <View style={[{ flexDirection: row, gap: S.s, alignItems: 'flex-end' }]}>
          <View style={{ flex: 1 }}>
            <Field label={s.reminderTime} value={time} onChangeText={setTime} keyboardType="numbers-and-punctuation" placeholder="08:30" />
          </View>
          <View style={{ flex: 1.3 }}>
            <Segmented<Day>
              value={day}
              onChange={setDay}
              options={[
                { value: 'today', label: s.today },
                { value: 'tomorrow', label: s.tomorrow },
              ]}
            />
          </View>
        </View>
        <Button kind="secondary" label={s.addReminder} onPress={() => void add()} />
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
        renderItem={({ item }) => {
          return (
            <View style={[styles.item, { flexDirection: row }]} accessible accessibilityLabel={`${item.text}، ${whenSpoken(item.at)}`}>
              <View style={[styles.bar, { backgroundColor: C.accent }]} />
              <View style={{ flex: 1, gap: 2 }}>
                <Txt size={18} weight="700" color={C.text}>{item.text}</Txt>
                <Txt size={14} color={C.muted}>{whenSpoken(item.at)}</Txt>
              </View>
              <Pressable
                accessibilityRole="button"
                accessibilityLabel={`${s.deleteWord}: ${item.text}`}
                onPress={() => void remove(item)}
                style={styles.del}
                hitSlop={8}>
                <Txt size={14} weight="700" color={C.danger}>{s.deleteWord}</Txt>
              </Pressable>
            </View>
          );
        }}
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
  item: { alignItems: 'center', gap: S.m, paddingHorizontal: S.m, paddingVertical: 14 },
  bar: { width: 4, alignSelf: 'stretch', borderRadius: 2 },
  sep: { height: StyleSheet.hairlineWidth, backgroundColor: C.line, marginHorizontal: S.m },
  del: { borderWidth: 1, borderColor: C.line, borderRadius: R.s, paddingHorizontal: 12, paddingVertical: 8 },
});
