import { type Lang } from '@/i18n/strings';

/** The 80 COCO classes in YOLOv8 order: [english, français, العربية]. */
export const COCO: [string, string, string][] = [
  ['person', 'personne', 'شخص'],
  ['bicycle', 'vélo', 'دراجة'],
  ['car', 'voiture', 'سيارة'],
  ['motorcycle', 'moto', 'دراجة نارية'],
  ['airplane', 'avion', 'طائرة'],
  ['bus', 'bus', 'حافلة'],
  ['train', 'train', 'قطار'],
  ['truck', 'camion', 'شاحنة'],
  ['boat', 'bateau', 'قارب'],
  ['traffic light', 'feu de circulation', 'إشارة مرور'],
  ['fire hydrant', "bouche d'incendie", 'حنفية إطفاء'],
  ['stop sign', 'panneau stop', 'علامة قف'],
  ['parking meter', 'parcmètre', 'عدّاد موقف'],
  ['bench', 'banc', 'مقعد'],
  ['bird', 'oiseau', 'طائر'],
  ['cat', 'chat', 'قطة'],
  ['dog', 'chien', 'كلب'],
  ['horse', 'cheval', 'حصان'],
  ['sheep', 'mouton', 'خروف'],
  ['cow', 'vache', 'بقرة'],
  ['elephant', 'éléphant', 'فيل'],
  ['bear', 'ours', 'دب'],
  ['zebra', 'zèbre', 'حمار وحشي'],
  ['giraffe', 'girafe', 'زرافة'],
  ['backpack', 'sac à dos', 'حقيبة ظهر'],
  ['umbrella', 'parapluie', 'مظلة'],
  ['handbag', 'sac à main', 'حقيبة يد'],
  ['tie', 'cravate', 'ربطة عنق'],
  ['suitcase', 'valise', 'حقيبة سفر'],
  ['frisbee', 'frisbee', 'قرص طائر'],
  ['skis', 'skis', 'زلاجات'],
  ['snowboard', 'snowboard', 'لوح تزلج'],
  ['sports ball', 'ballon', 'كرة'],
  ['kite', 'cerf-volant', 'طائرة ورقية'],
  ['baseball bat', 'batte', 'مضرب بيسبول'],
  ['baseball glove', 'gant de baseball', 'قفاز بيسبول'],
  ['skateboard', 'skateboard', 'لوح تزلج'],
  ['surfboard', 'planche de surf', 'لوح ركوب الأمواج'],
  ['tennis racket', 'raquette', 'مضرب تنس'],
  ['bottle', 'bouteille', 'زجاجة'],
  ['wine glass', 'verre à pied', 'كأس'],
  ['cup', 'tasse', 'كوب'],
  ['fork', 'fourchette', 'شوكة'],
  ['knife', 'couteau', 'سكين'],
  ['spoon', 'cuillère', 'ملعقة'],
  ['bowl', 'bol', 'وعاء'],
  ['banana', 'banane', 'موزة'],
  ['apple', 'pomme', 'تفاحة'],
  ['sandwich', 'sandwich', 'شطيرة'],
  ['orange', 'orange', 'برتقالة'],
  ['broccoli', 'brocoli', 'بروكلي'],
  ['carrot', 'carotte', 'جزرة'],
  ['hot dog', 'hot-dog', 'نقانق'],
  ['pizza', 'pizza', 'بيتزا'],
  ['donut', 'beignet', 'دونات'],
  ['cake', 'gâteau', 'كعكة'],
  ['chair', 'chaise', 'كرسي'],
  ['couch', 'canapé', 'أريكة'],
  ['potted plant', 'plante', 'نبتة'],
  ['bed', 'lit', 'سرير'],
  ['dining table', 'table', 'طاولة'],
  ['toilet', 'toilettes', 'مرحاض'],
  ['tv', 'télévision', 'تلفاز'],
  ['laptop', 'ordinateur portable', 'حاسوب محمول'],
  ['mouse', 'souris', 'فأرة'],
  ['remote', 'télécommande', 'جهاز تحكم'],
  ['keyboard', 'clavier', 'لوحة مفاتيح'],
  ['cell phone', 'téléphone', 'هاتف'],
  ['microwave', 'micro-ondes', 'ميكروويف'],
  ['oven', 'four', 'فرن'],
  ['toaster', 'grille-pain', 'محمصة'],
  ['sink', 'évier', 'مغسلة'],
  ['refrigerator', 'réfrigérateur', 'ثلاجة'],
  ['book', 'livre', 'كتاب'],
  ['clock', 'horloge', 'ساعة'],
  ['vase', 'vase', 'مزهرية'],
  ['scissors', 'ciseaux', 'مقص'],
  ['teddy bear', 'ours en peluche', 'دبدوب'],
  ['hair drier', 'sèche-cheveux', 'مجفف شعر'],
  ['toothbrush', 'brosse à dents', 'فرشاة أسنان'],
];

/** Moving objects that are announced with "Attention". */
export const DANGER = new Set(['car', 'bus', 'truck', 'motorcycle', 'bicycle', 'train', 'stairs', 'ladder']);

/**
 * Extra classes found by the second model (YOLOv8n Open Images V7): things that help walking.
 * `id` is the class index in that model's 600-class output.
 */
export const SCENE: { id: number; names: [string, string, string] }[] = [
  { id: 164, names: ['door', 'porte', 'باب'] },
  { id: 165, names: ['door handle', 'poignée de porte', 'مقبض الباب'] },
  { id: 489, names: ['stairs', 'escalier', 'درج'] },
  { id: 587, names: ['window', 'fenêtre', 'نافذة'] },
  { id: 298, names: ['ladder', 'échelle', 'سلم'] },
];

const ALL: [string, string, string][] = [...COCO, ...SCENE.map((x) => x.names)];

const COL: Record<Lang, 0 | 1 | 2> = { en: 0, fr: 1, ar: 2 };

/** Display name of an English class key in the given language. */
export function labelName(key: string, lang: Lang): string {
  const row = ALL.find((r) => r[0] === key);
  return row ? row[COL[lang]] : key;
}

function norm(s: string) {
  return s
    .toLowerCase()
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '') // French accents
    .replace(/[ً-ْـ]/g, '') // Arabic diacritics and tatweel
    .replace(/[أإآ]/g, 'ا')
    .replace(/ة/g, 'ه')
    .replace(/ى/g, 'ي')
    .replace(/^ال/, '')
    .trim();
}

/** Finds the class keys mentioned in a phrase, in any of the three languages. */
export function findLabels(phrase: string): string[] {
  const words = norm(phrase);
  const hits: string[] = [];
  for (const row of ALL) {
    if (row.some((name) => {
      const n = norm(name);
      return n.length > 1 && (words.includes(n) || words.split(/\s+/).some((w) => norm(w) === n));
    })) {
      hits.push(row[0]);
    }
  }
  return hits;
}
