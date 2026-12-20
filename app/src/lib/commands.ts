import { findLabels } from '@/i18n/labels';

export type Command =
  | { kind: 'start' }
  | { kind: 'stop' }
  | { kind: 'translate' }
  | { kind: 'history' }
  | { kind: 'settings' }
  | { kind: 'search'; labels: string[]; daysAgo: number; part: DayPart }
  | { kind: 'whereWas'; labels: string[] }
  | { kind: 'battery' }
  | { kind: 'sos' }
  | { kind: 'cancel' }
  | { kind: 'help' }
  | { kind: 'scan' }
  | { kind: 'remind'; text: string }
  | { kind: 'reminders' }
  | { kind: 'ask'; topic: AskTopic }
  | { kind: 'seen'; daysAgo: number; part: DayPart }
  | { kind: 'navigate'; dest: string }
  | { kind: 'stopNav' }
  | { kind: 'savePlace'; name: string }
  | { kind: 'repeat' }
  | { kind: 'read' }
  | { kind: 'qr' }
  | { kind: 'weather' }
  | { kind: 'findPhone' }
  | { kind: 'micOn' }
  | { kind: 'micOff' }
  | { kind: 'clearHistory' }
  | { kind: 'deleteReminder'; text: string }
  | { kind: 'unknown' };

export type AskTopic = 'temp' | 'hum' | 'time' | 'date' | 'where' | 'ahead' | 'light' | 'see';
export type DayPart = 'all' | 'morning' | 'afternoon' | 'evening' | 'night';

function norm(s: string) {
  return s
    .toLowerCase()
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[ً-ٕـ]/g, '') // harakat + the hamza marks NFD splits off (أ → ا + ٔ)
    .replace(/[أإآ]/g, 'ا')
    .replace(/ة/g, 'ه')
    .replace(/ى/g, 'ي')
    .replace(/[’'?!.,،؟-]/g, ' ');
}

const ASK: [AskTopic, string[]][] = [
  ['see', ['صف ', 'وصف', 'decris', 'describe', 'ماذا امامي', 'ما امامي', 'شنو قدامي', 'واش قدامي', 'واش كاين قدامي', 'ماذا تري', 'what is in front', 'whats in front', 'what s in front', 'what do you see', 'qu y a t il devant', 'que vois tu', 'devant moi']],
  ['temp', ['حراره', 'سخون', 'temperature', 'how hot', 'how cold', 'fait il chaud', 'fait il froid']],
  ['hum', ['رطوبه', 'humidity', 'humidite']],
  ['time', ['كم الساعه', 'الساعه كم', 'ما هي الساعه', 'الساعه الان', 'شحال الساعه', 'قداش الساعه', 'الوقت', 'what time', 'time is it', 'the time', 'quelle heure', 'l heure']],
  ['date', ['التاريخ', 'اي يوم', 'ما اليوم', 'واش من نهار', 'what day', 'the date', 'quel jour', 'la date', 'on est quel']],
  ['ahead', ['كم المسافه', 'المسافه', 'بعد العائق', 'how far', 'distance', 'obstacle']],
  ['light', ['الاضاءه', 'الضوء', 'luminosite', 'lumiere', 'eclaire', 'brightness', 'light level', 'how bright', 'مظلم', 'ظلام', 'ليل ام نهار', 'is it dark', 'is it night', 'fait il nuit', 'sombre']],
];
const WHERE_AM_I = ['اين انا', 'وين راني', 'وين انا', 'فين انا', 'where am i', 'ou suis je', 'ou je suis', 'on est ou'];
const SEEN = ['ماذا رايت', 'ما رايت', 'شنو شفت', 'واش شفت', 'ماذا شاهدت', 'what did i see', 'what have i seen', 'what did i pass', 'qu ai je vu', 'qu est ce que j ai vu', 'j ai vu quoi'];

/** "today" = 0, "yesterday" = 1, "the day before" = 2. */
function daysAgoOf(t: string) {
  if (has(t, ['قبل امس', 'اول امس', 'قبل البارح', 'day before yesterday', 'avant hier'])) return 2;
  if (has(t, ['امس', 'البارح', 'yesterday', 'hier'])) return 1;
  return 0;
}

function partOf(t: string): DayPart {
  if (has(t, ['صباح', 'الصبح', 'morning', 'matin'])) return 'morning';
  if (has(t, ['الظهر', 'العصر', 'afternoon', 'apres midi'])) return 'afternoon';
  if (has(t, ['مساء', 'العشيه', 'evening', 'soir'])) return 'evening';
  if (has(t, ['ليل', 'night', 'nuit'])) return 'night';
  return 'all';
}

/** "take me to the pharmacy" → group 2 = "the pharmacy" (raw text, so names keep their spelling). */
const GO_TO =
  /(خذني|خذيني|وديني|وصلني|دلني|ديني|اذهب بي|إذهب بي|أريد الذهاب|اريد الذهاب|نحب نروح|حاب نروح|take me|navigate|guide me|go to|emm[eè]ne[- ]moi|guide[- ]moi|aller|je veux aller)\s*(?:إلى|الى|ل|لـ|على|to|à|a|au|aux|vers|jusqu'?à)?\s+(.+)/i;
/** "save this place as home" → group 2 = "home". */
const SAVE_PLACE =
  /(احفظ هذا المكان|احفظ المكان|سجل هذا المكان|save this place|save the place|enregistre ce lieu|enregistre cet endroit)\s*(?:باسم|بإسم|ك|as|comme|sous)?\s*(.+)/i;

const W = {
  micOn: ['active le micro', 'allume le micro', 'turn on the microphone', 'turn the microphone on', 'microphone on', 'شغل الميكروفون', 'شغل المايك', 'فعل الميكروفون'],
  micOff: ['desactive le micro', 'coupe le micro', 'eteins le micro', 'turn off the microphone', 'turn the microphone off', 'microphone off', 'اوقف الميكروفون', 'اطفئ الميكروفون', 'طفي المايك', 'اوقف المايك'],
  findPhone: ['ou est mon telephone', 'ou est le telephone', 'where is my phone', 'find my phone', 'اين هاتفي', 'وين هاتفي', 'وين تيليفوني', 'وين التيليفون', 'اين الهاتف'],
  clearHistory: ['efface l historique', 'supprime l historique', 'vide l historique', 'delete the history', 'clear the history', 'delete history', 'clear history', 'احذف السجل', 'امسح السجل'],
  deleteReminder: ['supprime le rappel', 'efface le rappel', 'delete the reminder', 'remove the reminder', 'احذف التذكير', 'امسح التذكير'],
  addReminder: ['ajoute un rappel', 'ajouter un rappel', 'nouveau rappel', 'add a reminder', 'new reminder', 'اضف تذكير', 'اضافه تذكير', 'تذكير جديد'],
  qr: ['qr', 'code barre', 'barcode', 'كيو ار', 'الباركود'],
  weather: ['meteo', 'weather', 'الطقس', 'الجو اليوم', 'حاله الجو'],
  read: ['lis ', 'lire', 'read', 'اقرا'],
  detected: ['detecte', 'detected', 'المكتشف', 'اكتشف'],
  remind: ['ذكرني', 'ذكريني', 'فكرني', 'نبهني', 'remind me', 'rappelle moi', 'rappelle toi', 'rappel moi'],
  reminders: ['تذكيراتي', 'التذكيرات', 'مواعيدي', 'my reminders', 'reminders', 'mes rappels', 'rappels'],
  scan: ['اين اذهب', 'وين نروح', 'وين نمشي', 'اي طريق', 'افحص الطريق', 'which way', 'where can i go', 'where should i go', 'scan', 'quel chemin', 'ou aller', 'ou je vais', 'par ou'],
  cancel: ['annule', 'cancel', 'الغاء', 'الغ', 'لا تتصل', 'انا بخير', 'ca va', 'im ok', 'i am ok'],
  sos: ['sos', 'urgence', 'au secours', 'aide moi', 'emergency', 'help me', 'النجده', 'طوارئ', 'اتصل', 'ساعدني', 'appelle'],
  help: ['aide', 'help', 'commandes', 'commands', 'مساعده', 'الاوامر'],
  where: ['ou etait', 'ou est', 'ou j ai', 'where was', 'where is', 'where did', 'اين كان', 'وين كان', 'اين', 'وين'],
  search: ['cherche', 'trouve', 'recherche', 'find', 'search', 'look for', 'ابحث', 'دور', 'قلب'],
  battery: ['batterie', 'battery', 'بطاريه', 'الشحن'],
  stop: ['arrete', 'stop', 'pause', 'silence', 'توقف', 'اوقف', 'حبس', 'سكت'],
  start: ['demarre', 'commence', 'guide', 'lance', 'start', 'begin', 'ابدا', 'ابدء', 'وجهني', 'التوجيه', 'بدا'],
  translate: ['tradui', 'translate', 'ترجم', 'الترجمه'],
  history: ['historique', 'history', 'السجل', 'التاريخ'],
  settings: ['reglage', 'parametre', 'settings', 'الاعدادات'],
};

/**
 * The whole sentence only asks for the time: "الوقت", "كم الساعة الآن", "quelle heure est-il",
 * "what's the time". Matched on the full sentence, so "where is the clock" stays an object search.
 */
const TIME_ONLY = [
  /^(?:(?:قل|قولي|قول) ?(?:لي)? |اخبرني |اعطني |اعطيني |عطيني )?(?:كم |ما |شحال |قداش )?(?:هي |هو |راهي |راه )?(?:الوقت|الساعه|(?<=(?:كم|شحال|قداش) )(?:وقت|ساعه))(?: (?:كم|الان|هي|هو|راهي|دروك|درك|ضرك|من فضلك))*$/,
  /^(?:dis moi |donne moi )?(?:(?:il|c) est )?(?:quelle |a quelle )?(?:l )?heure(?: (?:est il|il est|qu il est|est ce|maintenant|s il te plait|s il vous plait))*$/,
  /^(?:tell me |say |give me )?(?:what )?(?:is |s )?(?:the )?(?:current )?time(?: (?:is it|it is|now|please))*$/,
];
export function isTimeQuestion(raw: string) {
  const t = norm(raw).replace(/\s+/g, ' ').trim();
  return TIME_ONLY.some((re) => re.test(t));
}

const has = (t: string, words: string[]) => words.some((w) => t.includes(w));

/** Turns a recognised sentence (ar / fr / en) into a command. Order matters. */
export function parseCommand(raw: string): Command {
  const t = ` ${norm(raw)} `;
  if (isTimeQuestion(raw)) return { kind: 'ask', topic: 'time' };
  const save = raw.match(SAVE_PLACE);
  if (save?.[2]?.trim()) return { kind: 'savePlace', name: save[2].trim() };
  const go = raw.match(GO_TO);
  if (go?.[2]?.trim()) return { kind: 'navigate', dest: go[2].trim().replace(/[.؟?!]+$/, '').replace(/^لل/, 'ال') };
  if (has(t, ['اوقف الملاحه', 'وقف الملاحه', 'الغ الملاحه', 'stop navigation', 'arrete la navigation', 'arreter la navigation'])) return { kind: 'stopNav' };
  if (has(t, [' اعد ', ' كرر ', 'عاود', ' repeat', 'say again', 'repete'])) return { kind: 'repeat' };
  if (has(t, W.micOff)) return { kind: 'micOff' };
  if (has(t, W.micOn)) return { kind: 'micOn' };
  if (has(t, W.findPhone)) return { kind: 'findPhone' };
  if (has(t, W.clearHistory)) return { kind: 'clearHistory' };
  if (has(t, W.deleteReminder)) return { kind: 'deleteReminder', text: raw.replace(/^.*?(rappel|reminder|التذكير)\s*/i, '').trim() };
  // "add a reminder for my appointment tomorrow at 10" (alone: the app asks what and when)
  if (has(t, W.addReminder)) return { kind: 'remind', text: raw };
  // first: a reminder's own text may contain any other command word ("remind me to call…")
  if (has(t, W.remind)) return { kind: 'remind', text: raw };
  if (has(t, W.cancel)) return { kind: 'cancel' };
  if (has(t, W.sos)) return { kind: 'sos' };
  if (has(t, W.help)) return { kind: 'help' };
  if (has(t, SEEN)) return { kind: 'seen', daysAgo: daysAgoOf(t), part: partOf(t) };
  if (has(t, WHERE_AM_I)) return { kind: 'ask', topic: 'where' };
  if (has(t, W.scan)) return { kind: 'scan' };
  if (has(t, W.reminders)) return { kind: 'reminders' };
  if (has(t, W.qr)) return { kind: 'qr' };
  if (has(t, W.weather)) return { kind: 'weather' };
  if (has(t, W.translate)) return { kind: 'translate' };
  // "read this text", "lis ce qui est devant moi", "read the label": reading without translation
  if (has(t, W.read)) return { kind: 'read' };
  const labels = findLabels(raw);
  // "search the chairs detected yesterday", "show the objects detected this morning"
  if (has(t, W.detected) || (has(t, W.search) && (daysAgoOf(t) > 0 || partOf(t) !== 'all' || has(t, ['اليوم', 'today', 'aujourd']))))
    return { kind: 'search', labels, daysAgo: has(t, ['اليوم', 'today', 'aujourd', 'ce matin', 'ce soir', 'this morning']) ? 0 : daysAgoOf(t) || -1, part: partOf(t) };
  for (const [topic, words] of ASK) if (has(t, words)) return { kind: 'ask', topic };
  if (has(t, W.where) && labels.length) return { kind: 'whereWas', labels };
  if (has(t, W.search)) return { kind: 'search', labels, daysAgo: -1, part: 'all' };
  if (has(t, W.battery)) return { kind: 'battery' };
  if (has(t, W.stop)) return { kind: 'stop' };
  if (has(t, W.history)) return { kind: 'history' };
  if (has(t, W.settings)) return { kind: 'settings' };
  if (has(t, W.start)) return { kind: 'start' };
  if (labels.length) return { kind: 'search', labels, daysAgo: -1, part: 'all' };
  return { kind: 'unknown' };
}
