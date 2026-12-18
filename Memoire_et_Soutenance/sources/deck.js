// VISION Smart Glasses — soutenance (pptxgenjs). Shapes named "A<n>_..." get an entrance animation (post-processing).
const path = require('path');
const pptxgen = require('pptxgenjs');
const React = require('react');
const ReactDOMServer = require('react-dom/server');
const sharp = require('sharp');
const fa = require('react-icons/fa');
const { applyTheme } = require(process.env.SKILL_DIR + '/scripts/apply_theme.js');

const S = path.resolve(__dirname, '..');
const ARCH_AR = Number(process.env.ARCH_AR || 1.6);
const IMG = (f) => path.join(S, 'memoire', 'img', f);
const ASSET = (f) => path.join(__dirname, 'assets', f);

const THEME = {
  name: 'VISION',
  headFontFace: 'Calibri',
  bodyFontFace: 'Calibri',
  colors: {
    dk1: '1B1B1F', lt1: 'FFFFFF', dk2: '14213D', lt2: 'EEF1F6',
    accent1: 'FCA311', accent2: '2A9D8F', accent3: '5B6C8F', accent4: 'E76F51',
    accent5: '8AB4F8', accent6: '6C757D', hlink: '2A9D8F', folHlink: '5B6C8F',
  },
};
const HEX = { navy: '14213D', amber: 'FCA311', teal: '2A9D8F', slate: '5B6C8F', coral: 'E76F51', light: 'EEF1F6', grey: '6C757D' };

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE'; // 13.333 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = 'VISION Smart Glasses — Soutenance';
pres.author = 'BENIZZA Imane';
const C = pres.SchemeColor;
const W = 13.333;

// ------------------------------------------------------------------ layouts
pres.defineSlideMaster({
  title: 'DARK',
  background: { color: C.text2 },
  objects: [],
});
pres.defineSlideMaster({
  title: 'CONTENT',
  background: { color: C.background1 },
  margin: [0.5, 0.6, 0.5, 0.6],
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.35, w: 12.1, h: 0.85, fontSize: 32, bold: true,
      color: C.text2, valign: 'middle', margin: 0 }, text: '' } },
    { text: { text: 'VISION Smart Glasses', options: { x: 0.6, y: 7.0, w: 5, h: 0.3, fontSize: 10, color: C.accent6, margin: 0 } } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent6, align: 'right' },
});

// ------------------------------------------------------------------ helpers
async function icon(Comp, color = '#FFFFFF', size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color, size: String(size) }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return 'image/png;base64,' + buf.toString('base64');
}
let objN = 0;
const nm = (g, s) => `A${g}_${s}_${++objN}`;

async function iconCircle(slide, Comp, x, y, d, fill, g, iconColor = '#FFFFFF') {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName: nm(g, 'circle') });
  const pad = d * 0.25;
  slide.addImage({ data: await icon(Comp, iconColor), x: x + pad, y: y + pad, w: d - 2 * pad, h: d - 2 * pad, objectName: nm(g, 'icon') });
}

function card(slide, x, y, w, h, g, fill = C.background2) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { color: fill },
    objectName: nm(g, 'card') });
}

function txt(slide, text, opts, g) {
  slide.addText(text, Object.assign({ isTextBox: true, margin: 0, fontSize: 16, color: C.text1, valign: 'top' }, opts,
    g !== undefined ? { objectName: nm(g, 'txt') } : {}));
}

function content(title, section) {
  const s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: section });
  s.addText(title, { placeholder: 'title' });
  return s;
}

const CHART_FONT = { catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt',
  legendFontFace: '+mn-lt', titleFontFace: '+mn-lt' };

(async () => {
  // ================================================================== 1. Titre
  pres.addSection({ title: 'Introduction' });
  let s = pres.addSlide({ masterName: 'DARK', sectionTitle: 'Introduction' });
  txt(s, 'Mémoire de Master 2 — Intelligence Artificielle et Internet des Objets (IA4IoT)',
    { x: 0.8, y: 0.7, w: 8, h: 0.4, fontSize: 14, color: C.accent1 }, 1);
  txt(s, 'VISION Smart Glasses', { x: 0.8, y: 1.3, w: 8, h: 1.1, fontSize: 48, bold: true, color: C.background1, fontFace: THEME.headFontFace }, 1);
  txt(s, 'Système de navigation intelligent pour les personnes non-voyantes',
    { x: 0.8, y: 2.45, w: 7.6, h: 1.0, fontSize: 24, color: C.background2 }, 2);
  txt(s, [
    { text: 'Présenté par : ', options: { bold: true, color: C.accent1 } }, { text: 'BENIZZA Imane', options: { breakLine: true } },
    { text: 'Encadré par : ', options: { bold: true, color: C.accent1 } }, { text: 'Mme Kaid Slimane, M. Khelifa Noureddine', options: { breakLine: true } },
    { text: 'Année universitaire 2025-2026' },
  ], { x: 0.8, y: 3.9, w: 7.6, h: 1.2, fontSize: 16, color: C.background1, paraSpaceAfter: 6 }, 3);
  await iconCircle(s, fa.FaGlasses, 9.6, 1.0, 2.6, HEX.amber, 2, '#14213D');
  card(s, 0.8, 5.65, 11.73, 1.25, 4, C.background1);
  s.addImage({ path: ASSET('image1.jpeg'), x: 1.4, y: 5.75, w: 1.05, h: 1.05, objectName: nm(4, 'logo') });
  s.addImage({ path: ASSET('image2.jpeg'), x: 6.15, y: 5.75, w: 1.05, h: 1.05, objectName: nm(4, 'logo') });
  s.addImage({ path: ASSET('image3.png'), x: 10.0, y: 5.78, w: 1.97, h: 1.0, objectName: nm(4, 'logo') });
  s.addNotes("Bonjour à toutes et à tous. Je vous présente mon projet de fin d'études de Master 2 en Intelligence Artificielle et "
    + "Internet des Objets : VISION Smart Glasses, un système de navigation intelligent pour les personnes non-voyantes. "
    + "Ce travail a été réalisé à l'Université Abdelhamid Ibn Badis de Mostaganem, sous l'encadrement de Mme Kaid Slimane et de "
    + "M. Khelifa Noureddine, avec un stage à l'Union des aveugles de Mostaganem et dans le cadre de l'incubateur de l'université.");

  // ================================================================== 2. Plan
  s = content('Plan de la présentation', 'Introduction');
  const plan = ['Contexte et problématique', "Organisme d'accueil et solutions existantes", 'La solution proposée',
    'Conception UML', 'Réalisation et intelligence artificielle', 'Étude économique', 'Conclusion et perspectives'];
  for (let i = 0; i < plan.length; i++) {
    const col = i < 4 ? 0 : 1, row = i < 4 ? i : i - 4;
    const x = 0.9 + col * 6.2, y = 1.7 + row * 1.25;
    s.addShape(pres.shapes.OVAL, { x, y, w: 0.8, h: 0.8, fill: { color: i % 2 ? C.accent2 : C.accent1 }, line: { color: i % 2 ? C.accent2 : C.accent1 }, objectName: nm(i + 1, 'num') });
    txt(s, String(i + 1), { x, y, w: 0.8, h: 0.8, fontSize: 24, bold: true, color: C.background1, align: 'center', valign: 'middle' }, i + 1);
    txt(s, plan[i], { x: x + 1.05, y, w: 4.9, h: 0.8, fontSize: 20, color: C.text2, valign: 'middle' }, i + 1);
  }
  s.addNotes("Ma présentation suit sept parties. Je commence par le contexte et la problématique, puis je présente l'organisme "
    + "d'accueil et les solutions existantes. Ensuite, je décris la solution proposée, sa conception avec UML, puis sa réalisation, "
    + "y compris la partie intelligence artificielle. Je termine par l'étude économique du projet startup, la conclusion et les perspectives.");

  // ================================================================== 3. Contexte
  pres.addSection({ title: 'Contexte' });
  s = content('Contexte et problématique', 'Contexte');
  card(s, 0.6, 1.5, 4.6, 3.6, 1, C.text2);
  txt(s, '2,2 milliards', { x: 0.9, y: 1.9, w: 4.0, h: 1.2, fontSize: 54, bold: true, color: C.accent1 }, 1);
  txt(s, 'de personnes ont une déficience visuelle dans le monde (OMS)', { x: 0.9, y: 3.2, w: 4.0, h: 1.2, fontSize: 18, color: C.background1 }, 1);
  const pb = [
    [fa.FaWalking, 'Mobilité', 'Obstacles en hauteur, rues encombrées, véhicules silencieux'],
    [fa.FaBookReader, "Accès à l'information", 'Étiquettes, documents et panneaux illisibles'],
    [fa.FaExclamationTriangle, 'Urgences', "Chute ou danger : besoin d'alerter un proche rapidement"],
    [fa.FaCoins, 'Coût et langue', 'Aides importées chères et rarement en arabe'],
  ];
  for (let i = 0; i < pb.length; i++) {
    const y = 1.5 + i * 0.92;
    await iconCircle(s, pb[i][0], 5.7, y, 0.7, i === 2 ? HEX.coral : HEX.teal, i + 2);
    txt(s, pb[i][1], { x: 6.6, y: y - 0.02, w: 6.0, h: 0.36, fontSize: 18, bold: true, color: C.text2 }, i + 2);
    txt(s, pb[i][2], { x: 6.6, y: y + 0.34, w: 6.0, h: 0.4, fontSize: 15, color: C.accent6 }, i + 2);
  }
  card(s, 0.6, 5.45, 12.1, 1.3, 6, C.background2);
  txt(s, [{ text: 'Problématique : ', options: { bold: true, color: C.accent4 } },
    { text: "comment aider une personne non-voyante à se déplacer, comprendre son environnement et rester en sécurité, "
      + 'avec une solution accessible, autonome et adaptée à la langue arabe ?' }],
  { x: 0.9, y: 5.6, w: 11.5, h: 1.0, fontSize: 18, italic: true, color: C.text2, valign: 'middle' }, 6);
  s.addNotes("Selon l'Organisation mondiale de la santé, au moins 2,2 milliards de personnes ont une déficience visuelle. "
    + "Pour une personne aveugle, la vie quotidienne pose plusieurs difficultés : se déplacer sans heurter les obstacles, surtout "
    + "ceux en hauteur que la canne ne détecte pas ; accéder aux informations écrites ; réagir en cas d'urgence ; et enfin, les aides "
    + "technologiques sont souvent coûteuses et peu adaptées à la langue arabe. D'où notre problématique : comment aider une "
    + "personne non-voyante à se déplacer, comprendre son environnement et rester en sécurité, avec une solution accessible, "
    + "autonome et adaptée à notre contexte ?");

  // ================================================================== 4. Organisme
  s = content("Organisme d'accueil : l'Union des aveugles de Mostaganem", 'Contexte');
  card(s, 0.6, 1.5, 3.9, 5.2, 1, C.background2);
  s.addImage({ path: ASSET('img_248.png'), x: 0.95, y: 1.85, w: 3.2, h: 3.85, objectName: nm(1, 'logo') });
  txt(s, 'Stage de fin d’études', { x: 0.9, y: 5.95, w: 3.3, h: 0.5, fontSize: 16, bold: true, color: C.text2, align: 'center' }, 1);
  const facts = [
    [fa.FaLandmark, 'Association à caractère social, fondée en 1971', 'Plus de 50 ans au service des personnes non-voyantes de la wilaya'],
    [fa.FaHandsHelping, 'Missions', 'Accompagnement social, éducation et formation, sensibilisation, soutien matériel et moral'],
    [fa.FaUsers, 'Notre démarche', 'Observation, échanges avec les bénéficiaires et les responsables, analyse des besoins réels'],
  ];
  for (let i = 0; i < facts.length; i++) {
    const y = 1.5 + i * 1.78;
    card(s, 4.9, y, 7.8, 1.55, i + 2);
    await iconCircle(s, facts[i][0], 5.15, y + 0.4, 0.75, i === 2 ? HEX.amber : HEX.teal, i + 2, i === 2 ? '#14213D' : '#FFFFFF');
    txt(s, facts[i][1], { x: 6.2, y: y + 0.22, w: 6.3, h: 0.45, fontSize: 18, bold: true, color: C.text2 }, i + 2);
    txt(s, facts[i][2], { x: 6.2, y: y + 0.7, w: 6.3, h: 0.75, fontSize: 15, color: C.text1 }, i + 2);
  }
  s.addNotes("Le stage s'est déroulé à l'Union des aveugles de la wilaya de Mostaganem, une association à caractère social fondée "
    + "en 1971. Elle accompagne les personnes non-voyantes et malvoyantes : accompagnement social, éducation, sensibilisation et "
    + "soutien matériel. Pendant le stage, j'ai observé le fonctionnement de l'association et échangé avec les bénéficiaires et les "
    + "responsables. Ces échanges nous ont permis d'identifier les besoins réels qui ont guidé la conception de notre système.");

  // ================================================================== 5. Existant
  s = content('Solutions existantes et leurs limites', 'Contexte');
  const rows = [
    ['Solution', 'Fonction principale', 'Limite principale'],
    ['WeWALK', 'Canne avec ultrason et GPS', "N'identifie pas le type d'obstacle"],
    ['Sunu Band', 'Bracelet sonar (vibrations)', 'Portée et compréhension limitées'],
    ['Seeing AI', 'Lecture et reconnaissance (smartphone)', 'Difficile à utiliser en marchant'],
    ['Be My Eyes / Aira', 'Assistance humaine à distance', 'Dépend d’un humain et d’internet'],
    ['OrCam / Envision', 'Lunettes IA de lecture', 'Coût très élevé, dépendance au cloud'],
  ].map((r, i) => r.map((v) => ({ text: v, options: i === 0
    ? { bold: true, color: 'FFFFFF', fill: { color: HEX.navy } }
    : { color: '1B1B1F', fill: { color: i % 2 ? 'FFFFFF' : HEX.light } } })));
  s.addTable(rows, { x: 0.6, y: 1.55, w: 7.9, colW: [1.9, 3.0, 3.0], fontSize: 15, rowH: 0.85, valign: 'middle',
    border: { type: 'solid', pt: 0.5, color: 'CCD3DD' }, margin: [0.05, 0.1, 0.05, 0.1], objectName: nm(1, 'table') });
  card(s, 8.9, 1.55, 3.8, 5.1, 2, C.text2);
  await iconCircle(s, fa.FaStar, 10.35, 2.0, 0.9, HEX.amber, 2, '#14213D');
  txt(s, 'Notre positionnement', { x: 9.15, y: 3.1, w: 3.3, h: 0.5, fontSize: 20, bold: true, color: C.accent1, align: 'center' }, 2);
  txt(s, [
    { text: 'Tout-en-un : obstacles, objets, lecture, guidage, SOS', options: { bullet: true, breakLine: true } },
    { text: 'IA sur le téléphone, sans internet', options: { bullet: true, breakLine: true } },
    { text: 'Arabe, français et anglais', options: { bullet: true, breakLine: true } },
    { text: 'Prix accessible : 67 000 DA', options: { bullet: true } },
  ], { x: 9.15, y: 3.75, w: 3.35, h: 2.7, fontSize: 16, color: C.background1, paraSpaceAfter: 10 }, 3);
  s.addNotes("Plusieurs solutions existent déjà. La canne WeWALK et le bracelet Sunu détectent les obstacles, mais ne savent pas "
    + "ce qu'est l'obstacle. Seeing AI lit les textes et reconnaît les objets, mais elle est difficile à utiliser en marchant. "
    + "Be My Eyes et Aira dépendent d'une personne à distance et d'internet. OrCam et Envision sont très chères. "
    + "Chaque solution couvre donc une partie seulement des besoins. Notre positionnement : une solution tout-en-un, qui fonctionne "
    + "sans internet pour l'essentiel, en arabe, en français et en anglais, et à un prix accessible.");

  // ================================================================== 6. Solution
  pres.addSection({ title: 'Solution' });
  s = content('La solution proposée : VISION Smart Glasses', 'Solution');
  card(s, 0.6, 1.5, 7.3, 4.4, 1, C.background2);
  { const ar = ARCH_AR; let w = 6.9, h = w / ar; if (h > 4.0) { h = 4.0; w = h * ar; }
    s.addImage({ path: ASSET('architecture_crop.png'), x: 0.6 + (7.3 - w) / 2, y: 1.7 + (4.0 - h) / 2, w, h, objectName: nm(1, 'archi') }); }
  txt(s, 'Architecture générale du système', { x: 0.6, y: 6.0, w: 7.3, h: 0.35, fontSize: 12, italic: true, color: C.accent6, align: 'center' }, 1);
  const parts = [
    [fa.FaGlasses, 'Lunettes (Raspberry Pi 4)', 'Capteurs + alerte immédiate par vibration, même sans téléphone'],
    [fa.FaMobileAlt, 'Application Android', 'IA sur le téléphone + commandes vocales en 3 langues'],
    [fa.FaWifi, 'Communication', 'WebSocket JSON sur Wi-Fi, mesures envoyées chaque seconde'],
  ];
  for (let i = 0; i < parts.length; i++) {
    const y = 1.5 + i * 1.5;
    await iconCircle(s, parts[i][0], 8.3, y + 0.1, 0.8, [HEX.navy, HEX.teal, HEX.amber][i], i + 2, i === 2 ? '#14213D' : '#FFFFFF');
    txt(s, parts[i][1], { x: 9.3, y, w: 3.4, h: 0.45, fontSize: 18, bold: true, color: C.text2 }, i + 2);
    txt(s, parts[i][2], { x: 9.3, y: y + 0.45, w: 3.4, h: 0.85, fontSize: 15, color: C.text1 }, i + 2);
  }
  s.addNotes("Notre solution, VISION Smart Glasses, comporte deux parties qui travaillent ensemble. D'abord, des lunettes équipées "
    + "d'un Raspberry Pi 4 et de capteurs : elles détectent les obstacles et avertissent immédiatement par vibration, même si le "
    + "téléphone n'est pas disponible. Ensuite, une application Android qui exécute l'intelligence artificielle directement sur le "
    + "téléphone et se pilote entièrement à la voix, en arabe, en français et en anglais. Les deux parties communiquent par "
    + "WebSocket sur le Wi-Fi : les lunettes envoient leurs mesures chaque seconde.");

  // ================================================================== 7. Fonctionnalités
  s = content('Les fonctionnalités principales', 'Solution');
  const feats = [
    [fa.FaEye, 'Guidage intelligent', 'Objets reconnus avec position et distance, alertes d’obstacles prioritaires', HEX.navy],
    [fa.FaRoute, 'Orientation', 'Vers une porte ou un objet (caméra) ou vers un lieu (itinéraire GPS)', HEX.teal],
    [fa.FaLanguage, 'Lecture et traduction', 'Textes, étiquettes et codes QR lus à voix haute (AR / FR / EN)', HEX.slate],
    [fa.FaMicrophone, 'Commande vocale', 'Mot de réveil «\u00A0Vision\u00A0», micro géré intelligemment', HEX.amber],
    [fa.FaBell, 'Rappels et historique', 'Rappels répétés, recherche des objets vus avec carte', HEX.teal],
    [fa.FaAmbulance, 'Sécurité', 'Chute détectée, SOS : SMS de position puis appel, alerte batterie', HEX.coral],
  ];
  for (let i = 0; i < feats.length; i++) {
    const col = i % 3, row = Math.floor(i / 3);
    const x = 0.6 + col * 4.1, y = 1.5 + row * 2.6;
    card(s, x, y, 3.9, 2.35, i + 1);
    await iconCircle(s, feats[i][0], x + 0.3, y + 0.3, 0.8, feats[i][3], i + 1, feats[i][3] === HEX.amber ? '#14213D' : '#FFFFFF');
    txt(s, feats[i][1], { x: x + 1.25, y: y + 0.38, w: 2.5, h: 0.7, fontSize: 18, bold: true, color: C.text2, valign: 'middle' }, i + 1);
    txt(s, feats[i][2], { x: x + 0.3, y: y + 1.25, w: 3.35, h: 0.95, fontSize: 15, color: C.text1 }, i + 1);
  }
  s.addNotes("Voici les six fonctionnalités principales. Le guidage intelligent reconnaît les objets, indique leur position, gauche, "
    + "devant ou droite, et leur distance, et les alertes d'obstacles très proches sont toujours prioritaires. L'orientation guide "
    + "l'utilisateur vers une porte grâce à la caméra, ou vers un lieu grâce au GPS. La lecture et la traduction lisent les textes et "
    + "les codes QR. Toute l'application se commande à la voix avec le mot de réveil «\u00A0Vision\u00A0». Les rappels et l'historique aident "
    + "au quotidien. Enfin, la sécurité : en cas de chute, une procédure SOS envoie la position par SMS puis appelle un proche.");

  // ================================================================== 8. Matériel
  s = content('Les composants électroniques des lunettes', 'Solution');
  const hw = [
    [fa.FaBroadcastTower, 'HC-SR04', 'Distance des obstacles (2 cm – 4 m)', 'GPIO 24 / 25'],
    [fa.FaSun, 'LDR', 'Détection jour / nuit', 'GPIO 5'],
    [fa.FaThermometerHalf, 'DHT21', 'Température et humidité', 'GPIO 4'],
    [fa.FaSatelliteDish, 'GPS ATGM332D', 'Position de secours', 'UART'],
    [fa.FaUserInjured, 'MPU-6050', 'Détection de chute', 'I2C'],
    [fa.FaBell, 'Vibreur, LED, buzzer', 'Alertes tactiles et sonores', 'GPIO 23 / 17 / 27 / 22'],
  ];
  card(s, 4.95, 3.0, 3.45, 1.75, 1, C.text2);
  await iconCircle(s, fa.FaMicrochip, 5.25, 3.35, 1.05, HEX.amber, 1, '#14213D');
  txt(s, 'Raspberry Pi 4', { x: 6.4, y: 3.35, w: 1.9, h: 0.55, fontSize: 18, bold: true, color: C.background1 }, 1);
  txt(s, 'Python 3.13 · WebSocket :8765', { x: 6.4, y: 3.9, w: 1.9, h: 0.6, fontSize: 12, color: C.background2 }, 1);
  const pos = [[0.6, 1.5], [4.95, 1.5], [9.3, 1.5], [0.6, 5.0], [4.95, 5.0], [9.3, 5.0]];
  // the centre top slot is drawn above the Pi; keep 6 cards around it
  const slots = [[0.6, 1.5], [9.3, 1.5], [0.6, 3.25], [9.3, 3.25], [0.6, 5.0], [9.3, 5.0]];
  for (let i = 0; i < hw.length; i++) {
    const [x, y] = slots[i];
    card(s, x, y, 3.45, 1.5, i + 2);
    await iconCircle(s, hw[i][0], x + 0.2, y + 0.35, 0.8, i === 4 ? HEX.coral : HEX.teal, i + 2);
    txt(s, hw[i][1], { x: x + 1.15, y: y + 0.15, w: 2.2, h: 0.4, fontSize: 16, bold: true, color: C.text2 }, i + 2);
    txt(s, hw[i][2], { x: x + 1.15, y: y + 0.55, w: 2.2, h: 0.5, fontSize: 13, color: C.text1 }, i + 2);
    txt(s, hw[i][3], { x: x + 1.15, y: y + 1.05, w: 2.2, h: 0.3, fontSize: 11, color: C.accent6 }, i + 2);
  }
  card(s, 4.95, 1.5, 3.45, 1.2, 8, C.background2);
  txt(s, 'Le Pi alerte seul en dessous de 1 m (vibration) et de 50 cm (bip)', { x: 5.15, y: 1.6, w: 3.05, h: 1.0, fontSize: 14, color: C.text2, valign: 'middle', align: 'center' }, 8);
  card(s, 4.95, 5.0, 3.45, 1.5, 8, C.background2);
  txt(s, 'Diviseur de tension 1 kΩ / 2 kΩ sur Echo : 5 V → 3,3 V pour protéger le GPIO', { x: 5.15, y: 5.1, w: 3.05, h: 1.3, fontSize: 14, color: C.text2, valign: 'middle', align: 'center' }, 8);
  s.addNotes("Les lunettes reposent sur un Raspberry Pi 4 programmé en Python. Autour de lui, six groupes de composants : le capteur "
    + "à ultrasons HC-SR04 mesure la distance des obstacles ; la photorésistance LDR détecte le jour et la nuit ; le DHT21 mesure la "
    + "température et l'humidité ; le module GPS donne une position de secours ; l'accéléromètre MPU-6050 détecte les chutes ; enfin, "
    + "le vibreur, les LED et le buzzer produisent les alertes. Le Raspberry Pi réagit seul : il vibre sous un mètre et bipe sous "
    + "cinquante centimètres. Nous avons ajouté un diviseur de tension pour protéger l'entrée du Raspberry Pi, qui accepte 3,3 volts.");

  // ================================================================== 9. UML cas d'utilisation
  pres.addSection({ title: 'Conception' });
  s = content("Conception UML : cas d'utilisation", 'Conception');
  card(s, 0.6, 1.5, 6.9, 5.35, 1, C.background2);
  s.addImage({ path: IMG('uc_global.png'), x: 0.8, y: 1.62, w: 6.5, h: 5.13, objectName: nm(1, 'uc') });
  const actors = [
    [fa.FaUserAlt, 'Utilisateur non-voyant', 'Acteur principal : voix ou boutons adaptés', HEX.navy],
    [fa.FaGlasses, 'Lunettes (Raspberry Pi)', 'Mesures, chute, vibrations', HEX.teal],
    [fa.FaPhoneAlt, "Contact d'urgence", 'Reçoit SMS et appel SOS', HEX.coral],
    [fa.FaCloud, 'Services externes', 'OpenStreetMap, OSRM, Open-Meteo', HEX.slate],
  ];
  for (let i = 0; i < actors.length; i++) {
    const y = 1.5 + i * 1.12;
    await iconCircle(s, actors[i][0], 7.9, y + 0.05, 0.7, actors[i][3], i + 2);
    txt(s, actors[i][1], { x: 8.8, y, w: 3.9, h: 0.4, fontSize: 17, bold: true, color: C.text2 }, i + 2);
    txt(s, actors[i][2], { x: 8.8, y: y + 0.4, w: 3.9, h: 0.45, fontSize: 14, color: C.text1 }, i + 2);
  }
  card(s, 7.9, 6.0, 4.8, 0.85, 6, C.text2);
  txt(s, '9 cas décrits : scénarios nominal, alternatifs et d’erreur', { x: 8.1, y: 6.05, w: 4.4, h: 0.75, fontSize: 15, bold: true, color: C.background1, valign: 'middle' }, 6);
  s.addNotes("Pour la conception, nous avons utilisé le langage UML. Le diagramme de cas d'utilisation montre quatre acteurs : "
    + "l'utilisateur non-voyant, acteur principal, les lunettes, le contact d'urgence et les services externes comme OpenStreetMap. "
    + "Les principaux cas sont : s'authentifier, donner une commande vocale, démarrer le guidage, se diriger vers une destination, "
    + "lire ou traduire un texte, gérer les rappels, consulter l'historique, déclencher un SOS et configurer les paramètres. "
    + "Chacun est décrit dans le mémoire avec son scénario nominal, ses scénarios alternatifs et ses scénarios d'erreur.");

  // ================================================================== 10. Classes
  s = content('Diagramme de classes de conception', 'Conception');
  card(s, 0.6, 1.5, 6.6, 5.35, 1, C.background2);
  s.addImage({ path: IMG('class.png'), x: 0.95, y: 1.6, w: 5.9, h: 5.06, objectName: nm(1, 'class') });
  const cls = [
    ['Controller', 'Chef d’orchestre : commandes, mot de réveil, retour à l’activité précédente'],
    ['VoiceManager', 'Un seul micro : écoute, synthèse vocale avec priorité'],
    ['GlassesClient', 'WebSocket, reconnexion, chien de garde de 6 s'],
    ['Detector', 'Modèles TFLite, décodage YOLO, position et distance'],
    ['Reminder / History', 'Stockage SQLite, notifications'],
  ];
  for (let i = 0; i < cls.length; i++) {
    const y = 1.5 + i * 1.07;
    card(s, 7.6, y, 5.1, 0.92, i + 2);
    txt(s, cls[i][0], { x: 7.85, y: y + 0.1, w: 4.7, h: 0.35, fontSize: 16, bold: true, color: C.accent2 }, i + 2);
    txt(s, cls[i][1], { x: 7.85, y: y + 0.45, w: 4.7, h: 0.4, fontSize: 13, color: C.text1 }, i + 2);
  }
  s.addNotes("Voici le diagramme de classes de conception. Au centre se trouve le Controller, le chef d'orchestre : il reçoit les "
    + "phrases reconnues, vérifie le mot de réveil, exécute les commandes et ramène l'utilisateur à son activité précédente, par "
    + "exemple au guidage après une traduction. Le VoiceManager garantit qu'un seul module utilise le micro à la fois. Le "
    + "GlassesClient gère la connexion avec les lunettes et détecte une coupure après six secondes de silence. Le Detector exécute "
    + "les modèles d'intelligence artificielle. Enfin, les rappels et l'historique sont stockés localement dans SQLite.");

  // ================================================================== 11. Technologies
  pres.addSection({ title: 'Réalisation' });
  s = content('Architecture technique et outils', 'Réalisation');
  card(s, 0.6, 1.5, 7.2, 4.85, 1, C.background2);
  s.addImage({ path: IMG('deployment.png'), x: 0.8, y: 1.75, w: 6.8, h: 4.2, objectName: nm(1, 'deploy') });
  txt(s, 'Diagramme de déploiement', { x: 0.6, y: 6.45, w: 7.2, h: 0.35, fontSize: 12, italic: true, color: C.accent6, align: 'center' }, 1);
  const chips = [['React Native', HEX.navy], ['Expo', HEX.navy], ['TypeScript', HEX.navy], ['Kotlin', HEX.slate],
    ['Python', HEX.teal], ['YOLOv8n', HEX.amber], ['TensorFlow Lite', HEX.amber], ['ML Kit', HEX.amber],
    ['SQLite', HEX.slate], ['WebSocket', HEX.teal], ['OpenStreetMap', HEX.teal], ['Git / GitHub', HEX.slate]];
  for (let i = 0; i < chips.length; i++) {
    const col = i % 2, row = Math.floor(i / 2);
    const x = 8.2 + col * 2.3, y = 1.5 + row * 0.82;
    const dark = chips[i][1] !== HEX.amber;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 2.15, h: 0.62, rectRadius: 0.3, fill: { color: chips[i][1] }, line: { color: chips[i][1] }, objectName: nm(2 + Math.floor(i / 4), 'chip') });
    txt(s, chips[i][0], { x, y, w: 2.15, h: 0.62, fontSize: 15, bold: true, color: dark ? 'FFFFFF' : HEX.navy, align: 'center', valign: 'middle' }, 2 + Math.floor(i / 4));
  }
  s.addNotes("Côté réalisation, l'application est développée avec React Native et Expo, en TypeScript, avec un module natif en "
    + "Kotlin pour envoyer les SMS et passer les appels d'urgence. Les lunettes sont programmées en Python. L'intelligence "
    + "artificielle utilise YOLOv8n au format TensorFlow Lite, et Google ML Kit pour la lecture et la traduction hors ligne. "
    + "Les données sont stockées dans SQLite, la communication se fait par WebSocket, et la navigation utilise OpenStreetMap. "
    + "Le diagramme de déploiement montre les trois nœuds : le smartphone, le Raspberry Pi et les serveurs internet.");

  // ================================================================== 12. IA résultats
  s = content('Intelligence artificielle : entraînement et résultats', 'Réalisation');
  const cats = ['Précision', 'Rappel', 'F1-score', 'mAP@50', 'mAP@50-95'];
  s.addChart(pres.charts.BAR, [
    { name: 'YOLOv8n de départ', labels: cats, values: [0.552, 0.347, 0.426, 0.371, 0.250] },
    { name: 'YOLOv8n affiné (1er essai)', labels: cats, values: [0.501, 0.318, 0.389, 0.331, 0.204] },
  ], Object.assign({
    x: 0.6, y: 1.5, w: 7.6, h: 5.25, barDir: 'col', barGrouping: 'clustered',
    chartColors: [HEX.navy, HEX.amber], showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.00',
    dataLabelFontSize: 11, dataLabelColor: '1B1B1F', catAxisLabelColor: '1B1B1F', valAxisLabelColor: '6C757D',
    catAxisLabelFontSize: 13, valAxisLabelFontSize: 11, valAxisMaxVal: 0.7, valAxisMinVal: 0,
    valGridLine: { color: 'D9DEE7', size: 0.5 }, catGridLine: { style: 'none' },
    showLegend: true, legendPos: 'b', legendFontSize: 13, legendColor: '1B1B1F',
    showTitle: true, title: 'Validation : 1 000 images COCO, 320 px', titleFontSize: 14, titleColor: '14213D',
    objectName: nm(1, 'chart'),
  }, CHART_FONT));
  const st = [
    ['32 classes', 'utiles à une personne aveugle · 8 000 images · GPU T4', HEX.teal],
    ['F1 : 0,43 → 0,39', 'le premier affinage a dégradé le modèle (taux d’apprentissage trop élevé)', HEX.coral],
    ['Modèle de départ conservé', 'protocole corrigé : SGD, lr 0,001, 15 000 images, choix automatique', HEX.navy],
  ];
  for (let i = 0; i < st.length; i++) {
    const y = 1.5 + i * 1.78;
    card(s, 8.6, y, 4.1, 1.6, i + 2);
    txt(s, st[i][0], { x: 8.85, y: y + 0.15, w: 3.65, h: 0.55, fontSize: 22, bold: true, color: st[i][2] }, i + 2);
    txt(s, st[i][1], { x: 8.85, y: y + 0.72, w: 3.65, h: 0.8, fontSize: 14, color: C.text1 }, i + 2);
  }
  s.addNotes("Pour la détection d'objets, nous avons choisi YOLOv8n, la version la plus légère, adaptée au téléphone, avec une "
    + "entrée de 320 pixels. Nous l'avons affiné sur Google Colab avec 8 000 images de COCO contenant 32 classes utiles à une "
    + "personne aveugle. Le graphique compare la précision, le rappel, le F1-score et le mAP avant et après l'affinage. Résultat "
    + "honnête : le premier affinage a dégradé le modèle, le F1-score passe de 0,43 à 0,39, à cause d'un taux d'apprentissage trop "
    + "élevé qui a effacé une partie des connaissances du modèle. Nous avons donc conservé le modèle de départ dans l'application et "
    + "préparé un protocole corrigé : optimiseur SGD, taux plus faible, 15 000 images et choix automatique du meilleur modèle.");

  // ================================================================== 13. Scénario
  s = content('Scénario d’utilisation : «\u00A0Vision, je veux aller vers la porte\u00A0»', 'Réalisation');
  const steps = [
    [fa.FaMicrophone, '1. Écoute', 'Le mot de réveil «\u00A0Vision\u00A0» ouvre l’écoute de la commande'],
    [fa.FaBrain, '2. Compréhension', 'La phrase est analysée en arabe, français ou anglais'],
    [fa.FaCamera, '3. Perception', 'Caméra + YOLOv8n + distance mesurée par ultrason'],
    [fa.FaVolumeUp, '4. Guidage', '«\u00A0La porte à droite, tournez à droite\u00A0» + vibration'],
    [fa.FaCheckCircle, '5. Arrivée', 'Porte devant à moins de 80 cm : «\u00A0Vous êtes arrivé\u00A0»'],
  ];
  for (let i = 0; i < steps.length; i++) {
    const x = 0.6 + i * 2.5;
    await iconCircle(s, steps[i][0], x + 0.55, 1.75, 1.15, i === 4 ? HEX.teal : (i % 2 ? HEX.amber : HEX.navy), i + 1, i % 2 && i !== 4 ? '#14213D' : '#FFFFFF');
    if (i < steps.length - 1) {
      s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 1.9, y: 2.15, w: 0.5, h: 0.35, fill: { color: 'C9D1DE' }, line: { color: 'C9D1DE' }, objectName: nm(i + 1, 'arrow') });
    }
    txt(s, steps[i][1], { x, y: 3.15, w: 2.25, h: 0.45, fontSize: 18, bold: true, color: C.text2, align: 'center' }, i + 1);
    txt(s, steps[i][2], { x: x + 0.05, y: 3.65, w: 2.15, h: 1.3, fontSize: 14, color: C.text1, align: 'center' }, i + 1);
  }
  card(s, 0.6, 5.35, 12.1, 1.35, 6, C.text2);
  txt(s, [{ text: 'Priorité à la sécurité : ', options: { bold: true, color: C.accent1 } },
    { text: 'un obstacle à moins de 60 cm interrompt toute autre annonce. Après une lecture ou une traduction, le guidage reprend automatiquement.' }],
  { x: 0.9, y: 5.45, w: 11.5, h: 1.15, fontSize: 17, color: C.background1, valign: 'middle' }, 6);
  s.addNotes("Voici un exemple concret d'utilisation. L'utilisateur dit : «\u00A0Vision, je veux aller vers la porte\u00A0». Le mot de réveil "
    + "ouvre l'écoute, la phrase est analysée, puis l'application cherche une porte avec la caméra et le modèle YOLOv8n, et mesure "
    + "la distance avec le capteur à ultrasons. Elle guide la personne à la voix, par exemple «\u00A0la porte à droite, tournez à droite\u00A0», "
    + "avec une vibration. Quand la porte est devant et à moins de 80 centimètres, elle annonce «\u00A0vous êtes arrivé\u00A0». Pendant tout "
    + "ce temps, la sécurité reste prioritaire : un obstacle à moins de 60 centimètres interrompt toute autre annonce.");

  // ================================================================== 14. Économie
  pres.addSection({ title: 'Étude économique' });
  s = content('Étude économique du projet startup', 'Étude économique');
  const yrs = ['Année 1', 'Année 2', 'Année 3', 'Année 4', 'Année 5'];
  s.addChart(pres.charts.BAR, [
    { name: "Chiffre d'affaires", labels: yrs, values: [33.78, 109.10, 156.20, 216.08, 275.23] },
    { name: 'Résultat net', labels: yrs, values: [-1.66, 8.92, 17.49, 33.23, 45.91] },
  ], Object.assign({
    x: 0.6, y: 1.5, w: 7.6, h: 5.25, barDir: 'col', barGrouping: 'clustered',
    chartColors: [HEX.navy, HEX.teal], showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.0',
    dataLabelFontSize: 11, dataLabelColor: '1B1B1F', catAxisLabelColor: '1B1B1F', valAxisLabelColor: '6C757D',
    catAxisLabelFontSize: 13, valAxisLabelFontSize: 11,
    valGridLine: { color: 'D9DEE7', size: 0.5 }, catGridLine: { style: 'none' },
    showLegend: true, legendPos: 'b', legendFontSize: 13, legendColor: '1B1B1F',
    showTitle: true, title: 'Prévisions sur 5 ans (millions de DA)', titleFontSize: 14, titleColor: '14213D',
    objectName: nm(1, 'chart'),
  }, CHART_FONT));
  const eco = [
    ['67 000 DA', 'prix de vente d’une paire (coût des composants ≈ 57 500 DA)', HEX.navy],
    ['Rentable dès l’année 2', '500 paires vendues la 1re année, 3 000 la 5e', HEX.teal],
    ['≈ 10 M DA', 'besoin de financement (Algerian Startup Fund, ANADE)', HEX.coral],
  ];
  for (let i = 0; i < eco.length; i++) {
    const y = 1.5 + i * 1.78;
    card(s, 8.6, y, 4.1, 1.6, i + 2);
    txt(s, eco[i][0], { x: 8.85, y: y + 0.15, w: 3.65, h: 0.55, fontSize: 22, bold: true, color: eco[i][2] }, i + 2);
    txt(s, eco[i][1], { x: 8.85, y: y + 0.72, w: 3.65, h: 0.8, fontSize: 14, color: C.text1 }, i + 2);
  }
  s.addNotes("Le projet est aussi pensé comme une startup. Nous avons établi un Business Model Canvas et un business plan sur cinq ans, "
    + "selon le canevas de l'Algerian Startup Fund. Le prix de vente prévu est de 67 000 dinars par paire, pour un coût des "
    + "composants d'environ 57 500 dinars la première année. Avec 500 paires vendues la première année et 3 000 la cinquième, "
    + "le chiffre d'affaires passe de 34 à 275 millions de dinars. Le projet est déficitaire la première année puis rentable dès la "
    + "deuxième. La trésorerie étant négative au début, un financement d'environ 10 millions de dinars est nécessaire.");

  // ================================================================== 15. Conclusion
  pres.addSection({ title: 'Conclusion' });
  s = pres.addSlide({ masterName: 'DARK', sectionTitle: 'Conclusion' });
  txt(s, 'Conclusion et perspectives', { x: 0.8, y: 0.5, w: 11.7, h: 0.9, fontSize: 36, bold: true, color: C.background1 }, 1);
  txt(s, 'Ce que nous avons réalisé', { x: 0.8, y: 1.6, w: 5.6, h: 0.5, fontSize: 20, bold: true, color: C.accent1 }, 2);
  const done = ['Des lunettes connectées qui détectent les obstacles et les chutes',
    'Une application 100 % vocale en arabe, français et anglais',
    'Une IA de détection d’objets exécutée sur le téléphone',
    'Une conception UML complète et une étude économique'];
  for (let i = 0; i < done.length; i++) {
    const y = 2.25 + i * 1.0;
    await iconCircle(s, fa.FaCheck, 0.8, y, 0.55, HEX.teal, i + 3);
    txt(s, done[i], { x: 1.55, y: y - 0.05, w: 4.9, h: 0.75, fontSize: 16, color: C.background1, valign: 'middle' }, i + 3);
  }
  txt(s, 'Perspectives', { x: 7.0, y: 1.6, w: 5.6, h: 0.5, fontSize: 20, bold: true, color: C.accent1 }, 7);
  const next = ['Reconnaissance des billets de banque', 'Estimation de la profondeur par la caméra',
    'Modèle entraîné sur des scènes algériennes', 'Lunettes plus légères et version iOS'];
  for (let i = 0; i < next.length; i++) {
    const y = 2.25 + i * 1.0;
    await iconCircle(s, fa.FaArrowRight, 7.0, y, 0.55, HEX.amber, i + 8, '#14213D');
    txt(s, next[i], { x: 7.75, y: y - 0.05, w: 4.9, h: 0.75, fontSize: 16, color: C.background1, valign: 'middle' }, i + 8);
  }
  s.addNotes("Pour conclure, nous avons réalisé un système complet : des lunettes connectées qui détectent les obstacles et les "
    + "chutes, une application entièrement vocale en trois langues, une intelligence artificielle de détection d'objets qui "
    + "fonctionne sur le téléphone, ainsi qu'une conception UML complète et une étude économique. Comme perspectives, nous "
    + "prévoyons la reconnaissance des billets de banque, l'estimation de la profondeur par la caméra, un modèle entraîné sur des "
    + "scènes algériennes, et des lunettes plus légères avec une version iOS.");

  // ================================================================== 16. Merci
  s = pres.addSlide({ masterName: 'DARK', sectionTitle: 'Conclusion' });
  await iconCircle(s, fa.FaGlasses, 5.67, 1.2, 2.0, HEX.amber, 1, '#14213D');
  txt(s, 'Merci pour votre attention', { x: 1.5, y: 3.55, w: 10.33, h: 1.0, fontSize: 44, bold: true, color: C.background1, align: 'center' }, 2);
  txt(s, 'Questions ?', { x: 1.5, y: 4.6, w: 10.33, h: 0.7, fontSize: 28, color: C.accent1, align: 'center' }, 3);
  txt(s, 'github.com/Attouahlem/SmartGlasses', { x: 1.5, y: 6.4, w: 10.33, h: 0.4, fontSize: 14, color: C.background2, align: 'center' }, 3);
  s.addNotes("Je vous remercie pour votre attention. Je suis maintenant à votre disposition pour répondre à vos questions, et je "
    + "peux aussi faire une démonstration de l'application et des lunettes si vous le souhaitez.");

  const out = path.join(__dirname, 'VISION_Smart_Glasses_soutenance.pptx');
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log('written', out);
})().catch((e) => { console.error(e); process.exit(1); });
