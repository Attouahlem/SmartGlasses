import { useIsFocused } from 'expo-router';
import { useEffect, useState } from 'react';
import { FlatList, Linking, Pressable, ScrollView, StyleSheet, View } from 'react-native';

import { C, Chip, Field, R, S, Screen, Segmented, Txt, useDir } from '@/components/kit';
import { findLabels, labelName } from '@/i18n/labels';
import { controls, whenText } from '@/lib/controller';
import { clearHistory, deleteHistory, mapLink, onHistoryChange, searchHistory, type HistoryEntry } from '@/lib/history';
import { confirmOnScreen } from '@/lib/confirm';
import { say } from '@/lib/speech';
import { dayName, dayRange, inPart, partName, sayWhatISaw } from '@/lib/ask';
import type { DayPart } from '@/lib/commands';
import { t, useT } from '@/lib/i18n';
import { useSettings } from '@/lib/settings';

/** Days back: 0 = today … 6; -1 = every day; -2 = the date typed in the date field. */
type Day = number;

/** "15/12/2026", "15/12", "15-12-26" → start of that day, or null. */
function parseDate(v: string): number | null {
  const m = v.trim().replace(/[٠-٩]/g, (c) => String('٠١٢٣٤٥٦٧٨٩'.indexOf(c))).match(/^(\d{1,2})[/.-](\d{1,2})(?:[/.-](\d{2,4}))?$/);
  if (!m) return null;
  const y = m[3] ? (m[3].length === 2 ? 2000 + Number(m[3]) : Number(m[3])) : new Date().getFullYear();
  const d = new Date(y, Number(m[2]) - 1, Number(m[1]));
  return d.getDate() === Number(m[1]) ? d.getTime() : null;
}

function fetchItems(q: string, day: Day, part: DayPart, date: number | null = null) {
  const labels = findLabels(q);
  const range = day === -2 ? (date != null ? { from: date, to: date + 86_400_000 - 1 } : {}) : day < 0 ? {} : dayRange(day);
  return searchHistory({ labels, text: labels.length ? undefined : q, ...range }).then((list) =>
    list.filter((e) => inPart(e.ts, part)),
  );
}

/** Short tag shown at the start of each row, by kind. */
const KIND_COLOR: Record<HistoryEntry['kind'], string> = {
  object: C.accent,
  text: '#64D2FF',
  battery: '#FF9F0A',
  sos: C.danger,
};

export default function HistoryScreen() {
  const s = useT();
  const { lang } = useSettings();
  const { row } = useDir();
  const focused = useIsFocused();
  const [query, setQuery] = useState('');
  const [day, setDay] = useState<Day>(-1);
  const [part, setPart] = useState<DayPart>('all');
  const [items, setItems] = useState<HistoryEntry[]>([]);
  const [dateText, setDateText] = useState('');
  const date = parseDate(dateText);
  const [tick, setTick] = useState(0);

  // Re-query when the tab opens, the filters change, or a new entry is saved.
  useEffect(() => onHistoryChange(() => setTick((n) => n + 1)), []);
  useEffect(() => {
    if (!focused) return;
    let live = true;
    void fetchItems(query, day, part, date).then((res) => live && setItems(res));
    return () => {
      live = false;
    };
  }, [focused, query, day, part, date, tick]);

  async function removeOne(e: HistoryEntry) {
    if (!(await confirmOnScreen(t().confirmDeleteEntry))) return;
    await deleteHistory(e.id);
    void say(t().entryDeleted);
  }

  async function removeAll() {
    if (!(await confirmOnScreen(t().confirmClearHistory))) return;
    await clearHistory();
    void say(t().historyCleared);
  }

  useEffect(() => {
    controls.history = {
      // voice: "search the chairs detected yesterday", "objects detected this morning"
      search: async (labels, daysAgo = -1, dayPart = 'all') => {
        const q = labels.length ? labelName(labels[0], lang) : '';
        setQuery(q);
        setDay(daysAgo);
        setPart(dayPart);
        return (await fetchItems(q, daysAgo, dayPart)).length;
      },
    };
    return () => {
      controls.history = undefined;
    };
  });

  function title(e: HistoryEntry) {
    if (e.kind === 'object') return labelName(e.label, lang);
    if (e.kind === 'sos') return 'SOS';
    return e.label;
  }

  function detail(e: HistoryEntry) {
    if (e.kind === 'object') {
      const [side, rng] = e.detail.split('|') as [keyof typeof s, keyof typeof s];
      return [s[side], s[rng]].filter((x) => typeof x === 'string').join(' · ');
    }
    if (e.kind === 'text') return e.detail;
    return '';
  }

  return (
    <Screen title={s.tabHistory} subtitle={s.results(items.length)}>
      <View style={{ gap: S.s, marginBottom: S.m }}>
        <Field label={s.search} placeholder={s.search} value={query} onChangeText={setQuery} returnKeyType="search" />
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: S.s, flexDirection: row }}>
          <Chip label={s.all} active={day < 0} onPress={() => setDay(-1)} />
          {[0, 1, 2, 3, 4, 5, 6].map((d) => (
            <Chip key={d} label={dayName(d)} active={day === d} onPress={() => setDay(d)} />
          ))}
          <Chip label={s.dateChip} active={day === -2} onPress={() => setDay(-2)} />
        </ScrollView>
        {day === -2 && (
          <Field label={s.dateField} placeholder="15/12/2026" value={dateText} onChangeText={setDateText} keyboardType="numbers-and-punctuation" />
        )}
        {day === -2 && !!dateText && date == null && <Txt size={14} color={C.danger}>{s.badDate}</Txt>}
        <Segmented<DayPart>
          value={part}
          onChange={setPart}
          options={(['all', 'morning', 'afternoon', 'evening', 'night'] as DayPart[]).map((p) => ({
            value: p,
            label: p === 'all' ? s.all : partName(p),
          }))}
        />
        {day >= 0 && (
          <Pressable accessibilityRole="button" onPress={() => void sayWhatISaw(day, part)} style={styles.readBtn}>
            <Txt size={15} weight="700" center color={C.accent}>{s.readAll}</Txt>
          </Pressable>
        )}
      </View>

      <FlatList
        data={items}
        keyExtractor={(e) => String(e.id)}
        style={styles.list}
        contentContainerStyle={{ paddingBottom: 120 }}
        ListEmptyComponent={<Txt center color={C.muted} style={{ marginTop: S.xl }}>{s.noResults}</Txt>}
        ItemSeparatorComponent={() => <View style={styles.sep} />}
        ListFooterComponent={
          items.length ? (
            <Pressable accessibilityRole="button" onPress={() => void removeAll()} style={styles.clear} hitSlop={8}>
              <Txt size={15} weight="700" center color={C.danger}>{s.clearAll}</Txt>
            </Pressable>
          ) : undefined
        }
        renderItem={({ item }) => {
          const d = detail(item);
          const hasMap = item.lat != null && item.lon != null;
          return (
            <View style={[styles.item, { flexDirection: row }]}>
              <View style={[styles.bar, { backgroundColor: KIND_COLOR[item.kind] }]} />
              <View style={{ flex: 1, gap: 2 }}>
                <Txt size={18} weight="700" numberOfLines={2}>{title(item)}</Txt>
                {!!d && <Txt size={15} color={C.muted} numberOfLines={2}>{d}</Txt>}
                <Txt size={13} color={C.muted}>{whenText(item.ts)}</Txt>
              </View>
              {hasMap && (
                <Pressable
                  accessibilityRole="link"
                  accessibilityLabel={s.openMap}
                  onPress={() => void Linking.openURL(mapLink(item.lat!, item.lon!))}
                  style={styles.mapBtn}>
                  <Txt size={14} weight="700" color={C.accent}>{s.mapShort}</Txt>
                </Pressable>
              )}
              <Pressable
                accessibilityRole="button"
                accessibilityLabel={`${s.deleteWord}: ${title(item)}`}
                onPress={() => void removeOne(item)}
                style={styles.mapBtn}
                hitSlop={6}>
                <Txt size={14} weight="700" color={C.danger}>✕</Txt>
              </Pressable>
            </View>
          );
        }}
      />
    </Screen>
  );
}

const styles = StyleSheet.create({
  list: { flex: 1, backgroundColor: C.surface, borderRadius: R.l },
  item: { alignItems: 'center', gap: S.m, paddingHorizontal: S.m, paddingVertical: 14 },
  bar: { width: 4, alignSelf: 'stretch', borderRadius: 2 },
  sep: { height: StyleSheet.hairlineWidth, backgroundColor: C.line, marginHorizontal: S.m },
  mapBtn: { borderWidth: 1, borderColor: C.line, borderRadius: R.s, paddingHorizontal: 12, paddingVertical: 8 },
  clear: { paddingVertical: S.l },
  readBtn: { borderWidth: 1, borderColor: C.line, borderRadius: R.m, paddingVertical: 12 },
});
