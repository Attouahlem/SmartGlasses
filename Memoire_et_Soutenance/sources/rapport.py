# -*- coding: utf-8 -*-
"""Rebuild the internship report following the faculty template. Usage: python rapport.py in.docx out.docx"""
import copy
import os
import re
import sys

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.text.paragraph import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'memoire'))
import content_fr as CF  # noqa: E402
import memoire_text as MT  # noqa: E402

IMG = os.path.join(HERE, '..', 'memoire', 'img')
BMC = os.path.join(HERE, '..', 'bp', 'BMC_corrige.png')

src, out = sys.argv[1], sys.argv[2]
doc = Document(src)
body = doc.element.body
E = list(body.iterchildren())
ORIG = {i: copy.deepcopy(e) for i, e in enumerate(E)}
NAVY = RGBColor(0x1F, 0x38, 0x64)
GREY = RGBColor(0x55, 0x55, 0x55)
BODY = 'Normal (Web)'


def font(style, size=12, bold=None, color=None, italic=None, name='Times New Roman'):
    style.font.name = name
    style.font.size = Pt(size)
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts')
        rpr.insert(0, rf)
    for k in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(k), name)
    for k in ('w:asciiTheme', 'w:hAnsiTheme', 'w:cstheme', 'w:eastAsiaTheme'):
        if rf.get(qn(k)) is not None:
            del rf.attrib[qn(k)]
    if bold is not None:
        style.font.bold = bold
    style.font.italic = italic
    style.font.color.rgb = color or RGBColor(0, 0, 0)


st = doc.styles
font(st['Heading 1'], 16, True, NAVY)
st['Heading 1'].paragraph_format.page_break_before = True
st['Heading 1'].paragraph_format.space_before = Pt(0)
st['Heading 1'].paragraph_format.space_after = Pt(18)
font(st['Heading 2'], 13, True, NAVY)
st['Heading 2'].paragraph_format.space_before = Pt(14)
st['Heading 2'].paragraph_format.space_after = Pt(6)
if 'Heading 3' in [s.name for s in st]:
    h3 = st['Heading 3']
else:
    h3 = st.add_style('Heading 3', WD_STYLE_TYPE.PARAGRAPH)
    h3.base_style = st['Normal']
font(h3, 12, True, RGBColor(0x26, 0x26, 0x26))
h3.paragraph_format.space_before = Pt(10)
h3.paragraph_format.space_after = Pt(4)
for s in ('Heading 1', 'Heading 2', 'Heading 3'):
    st[s].paragraph_format.keep_with_next = True
cap = st.add_style('Legende SG', WD_STYLE_TYPE.PARAGRAPH)
cap.base_style = st['Normal']
font(cap, 10, italic=True, color=GREY)
cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.paragraph_format.space_after = Pt(10)
cs = st.add_style('Cellule SG', WD_STYLE_TYPE.PARAGRAPH)
cs.base_style = st['Normal']
font(cs, 10)
cs.paragraph_format.space_after = Pt(1)
cs.paragraph_format.space_before = Pt(0)
cs.paragraph_format.line_spacing = 1.0
font(st[BODY], 12)

BULLET_NUMPR = copy.deepcopy(E[118].find(qn('w:pPr')).find(qn('w:numPr')))


def add_runs(p, text, bold=False, italic=False, size=None):
    for part in re.split(r'(\*\*[^*]+\*\*)', text):
        if not part:
            continue
        b = bold
        if part.startswith('**') and part.endswith('**'):
            part, b = part[2:-2], True
        r = p.add_run(part)
        r.bold = b or None
        r.italic = italic or None
        if size:
            r.font.size = Pt(size)
    return p


def para(text='', style=BODY, align=WD_ALIGN_PARAGRAPH.JUSTIFY, **kw):
    p = doc.add_paragraph(style=style)
    if align is not None:
        p.alignment = align
    if text:
        add_runs(p, text, **kw)
    return p


def heading(level, text):
    p = doc.add_paragraph(style=f'Heading {level}')
    p.add_run(text)
    return p


def bullet(text):
    p = para(text)
    p._p.get_or_add_pPr().append(copy.deepcopy(BULLET_NUMPR))
    return p


def seq_caption(kind, text, keep_next=False):
    p = doc.add_paragraph(style='Legende SG')
    p.add_run(f'{kind} ')
    fld = OxmlElement('w:fldSimple')
    fld.set(qn('w:instr'), f' SEQ {kind} \\* ARABIC ')
    r = OxmlElement('w:r')
    t = OxmlElement('w:t')
    t.text = '1'
    r.append(t)
    fld.append(r)
    p._p.append(fld)
    p.add_run(f' : {text}')
    if keep_next:
        p.paragraph_format.keep_with_next = True


def field(instr):
    p = doc.add_paragraph(style=BODY)
    r = p.add_run()
    for tag, txt in (('begin', None), (None, instr), ('separate', None), (None, None), ('end', None)):
        if tag:
            fc = OxmlElement('w:fldChar')
            fc.set(qn('w:fldCharType'), tag)
            r._r.append(fc)
        elif txt:
            it = OxmlElement('w:instrText')
            it.set(qn('xml:space'), 'preserve')
            it.text = f' {txt} '
            r._r.append(it)
        else:
            t = OxmlElement('w:t')
            t.text = 'Clic droit → Mettre à jour les champs'
            r._r.append(t)


def shade(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear')
    sh.set(qn('w:color'), 'auto')
    sh.set(qn('w:fill'), fill)
    tcpr.append(sh)


def borders(t):
    tblpr = t._tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement(f'w:{side}')
        e.set(qn('w:val'), 'single')
        e.set(qn('w:sz'), '4')
        e.set(qn('w:space'), '0')
        e.set(qn('w:color'), '808080')
        b.append(e)
    tblpr.append(b)
    mar = OxmlElement('w:tblCellMar')
    for side, v in (('left', 80), ('right', 80)):
        e = OxmlElement(f'w:{side}')
        e.set(qn('w:w'), str(v))
        e.set(qn('w:type'), 'dxa')
        mar.append(e)
    tblpr.append(mar)


def table(rows, widths, caption):
    seq_caption('Tableau', caption, keep_next=True)
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    borders(t)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    k = 16.0 / sum(widths)
    for i, row in enumerate(rows):
        trpr = t.rows[i]._tr.get_or_add_trPr()
        trpr.append(OxmlElement('w:cantSplit'))
        if i == 0:
            h = OxmlElement('w:tblHeader')
            h.set(qn('w:val'), 'true')
            trpr.append(h)
        for j, v in enumerate(row):
            c = t.cell(i, j)
            c.width = Cm(widths[j] * k)
            c.text = ''
            p = c.paragraphs[0]
            p.style = st['Cellule SG']
            add_runs(p, v, bold=(i == 0))
            if i == 0:
                shade(c, 'DCE6F2')
    doc.add_paragraph(style=BODY)


def image(path, caption, w):
    p = doc.add_paragraph(style=BODY)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(w))
    seq_caption('Figure', caption)


def keep(i, style=None):
    el = copy.deepcopy(ORIG[i])
    SECT.addprevious(el)
    p = Paragraph(el, doc)
    if style:
        p.style = st[style]
        ppr = el.find(qn('w:pPr'))
        if ppr is not None and ppr.find(qn('w:numPr')) is not None:
            ppr.remove(ppr.find(qn('w:numPr')))
    return p


def text_of(i):
    return Paragraph(E[i], doc).text.strip()


# ------------------------------------------------------------------ cover fix (typo only)
for i in range(0, 31):
    p = Paragraph(E[i], doc)
    for r in p.runs:
        if 'DELA ' in r.text:
            r.text = r.text.replace('DELA ', 'DE LA ')

# ------------------------------------------------------------------ remove old body (from "Résumé")
SECT = E[-1]


def is_empty(el):
    return (el.tag == qn('w:p') and not Paragraph(el, doc).text.strip()
            and el.find('.//' + qn('w:drawing')) is None and el.find('.//' + qn('w:sectPr')) is None)


Paragraph(E[106], doc).style = st['Normal']          # section-break line: no page break before
Paragraph(E[31], doc).paragraph_format.page_break_before = True   # "Remerciements" on its own page

# blank lines after the acknowledgements (blank pages) and a few on the cover (address spilled to page 2)
for k in list(range(37, 51)) + [11, 12, 17, 23, 24, 25]:
    if is_empty(E[k]):
        body.remove(E[k])
for k, e in enumerate(E[51:-1], 51):
    if k != 106:          # keep the section break
        body.remove(e)

# ================================================================== Résumé + TOC
heading(1, 'Résumé').paragraph_format.page_break_before = False
para("Ce rapport présente le stage réalisé dans le cadre du Master 2 en Informatique, option Intelligence Artificielle et "
     "Internet des Objets (IA4IoT), au sein de l’Union des Aveugles de la Wilaya de Mostaganem.")
para("Le stage avait deux objectifs : comprendre les besoins réels des personnes non-voyantes dans leur vie quotidienne, puis "
     "concevoir et réaliser une solution technologique adaptée. À partir de l’observation du fonctionnement de l’association et des "
     "échanges avec les bénéficiaires et les responsables, nous avons réalisé **VISION Smart Glasses** : des lunettes équipées d’un "
     "Raspberry Pi et de capteurs (obstacles, lumière, température, humidité, GPS, chute), reliées à une application mobile Android "
     "pilotée à la voix en arabe, français et anglais (détection d’objets par IA, guidage, lecture et traduction de textes, rappels, "
     "historique et procédure SOS).")
para("Ce rapport décrit l’organisme d’accueil, l’environnement du stage, les tâches réalisées, les problèmes techniques rencontrés "
     "et leurs solutions, le projet final, ainsi qu’une évaluation de l’apport du stage.")
para("**Mots-clés** : stage, personnes non-voyantes, association, lunettes intelligentes, IoT, intelligence artificielle, "
     "application mobile.", align=WD_ALIGN_PARAGRAPH.LEFT)

heading(1, 'Table des matières')
field('TOC \\o "1-3" \\h \\z \\u')
heading(2, 'Liste des figures')
field('TOC \\h \\z \\c "Figure"')
heading(2, 'Liste des tableaux')
field('TOC \\h \\z \\c "Tableau"')

# ================================================================== 1. Introduction
heading(1, '1. Introduction')
for i in (108, 109, 110, 111):
    keep(i)
para("Au-delà de l’observation, ce stage a abouti à la conception et à la réalisation d’un prototype : **VISION Smart Glasses**. "
     "Ce rapport présente d’abord l’environnement du stage (l’organisme, l’équipe, la communication, les outils et les contraintes), "
     "puis le développement du projet (objectif, tâches, échéancier, problèmes rencontrés et projet final), et se termine par une "
     "évaluation critique de l’apport du stage.")

# ================================================================== 2. Environnement
heading(1, '2. Environnement du stage')
heading(2, '2.1 Présentation de l’organisme')
para(text_of(114))
para("L’association est une organisation à caractère social qui accompagne les personnes non-voyantes et malvoyantes ainsi que leurs "
     "familles. Son siège se trouve à Mostaganem (adresse indiquée en page de garde) ; elle peut être contactée par téléphone au "
     "045 42 37 67 ou par courrier électronique (Nonvoyants@yahoo.fr). Fondée en 1971, elle existe depuis plus de cinquante ans.")
table([
    ['Élément', 'Description'],
    ['Nom', 'Union des Aveugles de la Wilaya de Mostaganem'],
    ['Statut', 'Association à caractère social'],
    ['Date de création', '1971 (plus de 50 ans d’existence)'],
    ['Emplacement', 'Mostaganem, Algérie'],
    ['Taille', '[Nombre d’employés et de bénévoles à compléter]'],
    ['Bénéficiaires', 'Personnes non-voyantes et malvoyantes de la wilaya et leurs familles'],
    ['Domaine', 'Accompagnement social, éducation, sensibilisation, soutien matériel et moral'],
], [4, 12], 'Fiche d’identité de l’organisme d’accueil')
heading(2, '2.2 Domaine d’activité')
para(text_of(117))
for i in (118, 119, 120, 121):
    bullet(text_of(i))
para("Concrètement, pour bénéficier de l’accompagnement, la personne remplit une fiche de renseignements administratifs et personnels "
     "(identité, situation familiale, niveau scolaire, situation professionnelle, carte de handicap et taux d’incapacité). Selon les "
     "disponibilités, l’association propose des aides financières, des vêtements à l’occasion des fêtes, des fournitures scolaires "
     "pour les enfants ou des médicaments.")
heading(2, '2.3 Organisation et fonctionnement')
para(text_of(123))
para("Le stage s’est déroulé auprès de l’équipe administrative de l’association, en contact direct avec les responsables qui "
     "accueillent et orientent les bénéficiaires.")
heading(2, '2.4 L’équipe projet')
table([
    ['Membre', 'Rôle dans le projet'],
    ['Étudiante stagiaire', 'Analyse des besoins, conception, développement de l’application et des lunettes, tests, rédaction'],
    ['Encadrant pédagogique (université)', 'Orientation scientifique et méthodologique, validation des choix techniques'],
    ['Maître de stage (association)', 'Accueil, présentation de l’association, mise en relation avec les bénéficiaires'],
    ['Bénéficiaires de l’association', 'Expression des besoins, retours sur les fonctions et l’ergonomie vocale'],
], [5, 11], 'Composition de l’équipe projet')
heading(2, '2.5 Communication au sein de l’équipe projet')
para(text_of(125))
bullet("Réunions de suivi avec l’encadrant pédagogique pour valider chaque étape (besoins, conception, réalisation).")
bullet("Échanges directs avec le maître de stage lors des présences à l’association.")
bullet("Partage du code et des documents sur un dépôt GitHub du projet.")
heading(2, '2.6 Communication hors équipe projet')
bullet("Échanges avec les bénéficiaires non-voyants pour recueillir leurs difficultés et tester les premières versions.")
bullet("Contacts avec des fournisseurs de composants électroniques (prix, disponibilité).")
bullet("Recherche documentaire : solutions existantes, articles scientifiques, documentation technique.")
heading(2, '2.7 Les outils utilisés pendant le stage')
table([
    ['Catégorie', 'Outils'],
    ['Matériel', 'PC de développement, smartphones Android de test, Raspberry Pi 4, capteurs (HC-SR04, LDR, DHT21, MPU-6050, GPS), '
                 'moteur vibrant, LED, buzzer, plaque d’essai et câbles'],
    ['Développement mobile', 'Visual Studio Code, Node.js, Expo, React Native, TypeScript, Android Studio, Gradle, ADB'],
    ['Développement embarqué', 'Raspberry Pi OS, Python 3, SSH, systemd'],
    ['Intelligence artificielle', 'Google Colab, Ultralytics YOLOv8, TensorFlow Lite, Google ML Kit'],
    ['Conception et documentation', 'UML (cas d’utilisation, séquence, classes, composants, déploiement), Microsoft Word, Excel'],
    ['Gestion de projet', 'Git et GitHub'],
], [4.5, 11.5], 'Outils utilisés pendant le stage')
heading(2, '2.8 Contraintes particulières')
para(text_of(127))
for i in (128, 129, 130):
    bullet(text_of(i))
para("Pour le projet lui-même, nous avons dû tenir compte de contraintes supplémentaires :")
bullet("**Accessibilité totale** : l’utilisateur ne voit pas l’écran ; toutes les fonctions doivent être accessibles à la voix.")
bullet("**Langue** : prise en charge de l’arabe, du français et de l’anglais.")
bullet("**Coût** : utiliser des composants disponibles en Algérie et un prix final accessible.")
bullet("**Matériel modeste** : fonctionner sur des téléphones d’entrée de gamme et sans connexion internet permanente.")
bullet("**Sécurité** : le système est une aide et ne doit jamais remplacer la canne blanche.")

# ================================================================== 3. Développement
heading(1, '3. Développement')
heading(2, '3.1 Objectif du projet')
para(text_of(133))
para("L’objectif donné au projet est de proposer aux bénéficiaires un outil d’assistance **intelligent, multilingue et accessible** "
     "qui les aide à se déplacer en sécurité, à reconnaître leur environnement, à accéder aux textes écrits, à organiser leurs "
     "rendez-vous et à prévenir un proche en cas d’urgence.")
heading(2, '3.2 Analyse des besoins des bénéficiaires')
para("L’observation et les échanges au sein de l’association ont permis d’identifier les besoins suivants, et la fonction du système "
     "qui y répond :")
table([
    ['Besoin observé', 'Fonction réalisée'],
    ['Se déplacer sans heurter les obstacles, y compris en hauteur', 'Capteur ultrasonique + vibration ; annonce vocale prioritaire'],
    ['Savoir ce qui se trouve devant soi', 'Reconnaissance d’objets par IA (YOLOv8n) avec position et distance'],
    ['Trouver une porte ou aller à un lieu', 'Guidage visuel vers un objet ; itinéraire GPS piéton'],
    ['Lire un document, une étiquette, une boîte de médicament', 'Lecture OCR et traduction, lecture des codes QR'],
    ['Ne pas oublier un rendez-vous ou un médicament', 'Rappels vocaux ponctuels, quotidiens ou hebdomadaires'],
    ['Être secouru en cas de chute ou de danger', 'Détection de chute, SOS avec SMS de position et appel'],
    ['Utiliser le téléphone sans voir l’écran', 'Commandes vocales en arabe, français et anglais, mot de réveil « Vision »'],
], [7, 9], 'Besoins identifiés et fonctions correspondantes')
heading(2, '3.3 Tâches effectuées')
para(text_of(135))
for i in (136, 137, 138, 139):
    bullet(text_of(i))
para("Ces activités ont été suivies des tâches de réalisation du projet :")
table([
    ['N°', 'Tâche', 'Livrable'],
    ['T1', 'Découverte de l’association et observation', 'Présentation de l’organisme'],
    ['T2', 'Analyse des besoins des bénéficiaires', 'Liste des besoins (tableau 3)'],
    ['T3', 'Étude des solutions existantes et des technologies', 'État de l’art, choix des modèles'],
    ['T4', 'Conception UML du système', 'Diagrammes de cas d’utilisation, séquence, classes, composants, déploiement'],
    ['T5', 'Choix et achat des composants, câblage des lunettes', 'Prototype matériel + schéma de câblage'],
    ['T6', 'Programmation du Raspberry Pi (capteurs, WebSocket)', 'Programme glasses.py'],
    ['T7', 'Entraînement du modèle de détection (Colab)', 'Modèle YOLOv8n au format TFLite'],
    ['T8', 'Développement de l’application mobile', 'Application Android (APK)'],
    ['T9', 'Tests avec les bénéficiaires et corrections', 'Version améliorée'],
    ['T10', 'Étude économique (BMC, business plan)', 'BMC et business plan'],
    ['T11', 'Rédaction du rapport et du mémoire', 'Rapport de stage, mémoire'],
], [1.2, 8.3, 6.5], 'Tâches réalisées pour atteindre l’objectif')
heading(2, '3.4 Échéancier des tâches')
para("Le tableau suivant présente l’ordre de réalisation des tâches ; les dates sont à compléter selon le calendrier exact du stage.")
table([
    ['Tâche', 'Début', 'Fin', 'Durée'],
    ['T1 – Découverte de l’association', '../../2026', '../../2026', '… semaine(s)'],
    ['T2 – Analyse des besoins', '../../2026', '../../2026', '… semaine(s)'],
    ['T3 – État de l’art et choix techniques', '../../2026', '../../2026', '… semaine(s)'],
    ['T4 – Conception UML', '../../2026', '../../2026', '… semaine(s)'],
    ['T5 – Matériel et câblage', '../../2026', '../../2026', '… semaine(s)'],
    ['T6 – Programme Raspberry Pi', '../../2026', '../../2026', '… semaine(s)'],
    ['T7 – Entraînement du modèle', '../../2026', '../../2026', '… semaine(s)'],
    ['T8 – Application mobile', '../../2026', '../../2026', '… semaine(s)'],
    ['T9 – Tests et corrections', '../../2026', '../../2026', '… semaine(s)'],
    ['T10 – BMC et business plan', '../../2026', '../../2026', '… semaine(s)'],
    ['T11 – Rédaction', '../../2026', '../../2026', '… semaine(s)'],
], [7, 3, 3, 3], 'Échéancier des tâches (dates à compléter)')
heading(2, '3.5 Organisation du travail')
para(text_of(141))
for i in (142, 143, 144):
    bullet(text_of(i))
bullet("Une phase de réalisation et de tests (prototype, application, modèle d’IA).")
heading(2, '3.6 Problèmes rencontrés et leur résolution')
para("Sur le plan humain et organisationnel, " + text_of(147)[0].lower() + text_of(147)[1:])
for i in (148, 149, 150):
    bullet(text_of(i))
para("Sur le plan technique, les principaux problèmes et leurs solutions sont résumés ci-dessous :")
table([
    ['Problème', 'Solution apportée'],
    ['La compilation de l’application Android échouait sous Windows (chemins de fichiers trop longs).',
     'Compilation depuis un dossier au chemin court (C:\\sg).'],
    ['L’application ne s’installait pas sur un téléphone 32 bits (Redmi 9A).',
     'Génération d’un APK universel (armeabi-v7a et arm64-v8a).'],
    ['La reconnaissance vocale ne fonctionnait pas sur certains téléphones.',
     'Essai successif des services de reconnaissance, téléchargement automatique du pack de langue, message vocal en cas d’échec.'],
    ['L’application prenait sa propre voix pour une commande.', 'Fermeture du micro pendant la synthèse vocale.'],
    ['Certains mots arabes (« أين ») n’étaient pas reconnus.', 'Normalisation du texte (suppression des hamza et signes diacritiques).'],
    ['La sortie Echo du HC-SR04 (5 V) risquait d’endommager le GPIO (3,3 V).', 'Diviseur de tension 1 kΩ / 2 kΩ.'],
    ['Lectures instables du capteur DHT21.', 'Pilote du noyau Linux et filtrage des valeurs non plausibles.'],
    ['La perte du Wi-Fi n’était pas détectée.', 'Chien de garde : sans message pendant 6 s, annonce « Lunettes déconnectées » et reconnexion.'],
    ['Les rappels répétés (« tous les jours à 8 h ») étaient décalés à 20 h.', 'Correction de l’analyse de l’heure pour les rappels répétés.'],
    ['Erreurs de saisie dans le business plan (quantités, montants, formules).', 'Vérification et correction de toutes les feuilles de saisie.'],
], [8, 8], 'Problèmes techniques rencontrés et solutions')
heading(2, '3.7 Présentation du projet final réalisé')
para("Le projet final, **VISION Smart Glasses**, est composé de deux parties : des lunettes équipées d’un Raspberry Pi et de capteurs, "
     "et une application mobile Android. Les lunettes détectent les obstacles et alertent immédiatement par vibration ; elles envoient "
     "en continu leurs mesures à l’application par WebSocket (Wi-Fi). L’application reconnaît les objets avec la caméra et un modèle "
     "YOLOv8n exécuté sur le téléphone, et toutes ses fonctions sont accessibles à la voix.")
image(os.path.join(IMG, 'architecture.png'), 'Architecture générale de VISION Smart Glasses', 14)
para("Les principales fonctions réalisées sont :")
for t in ["Guidage : reconnaissance d’objets avec leur position (gauche, devant, droite) et leur distance, alertes d’obstacles.",
          "Orientation : recherche visuelle d’une porte ou d’un objet, itinéraire GPS vers un lieu.",
          "Lecture et traduction de textes (arabe, français, anglais), lecture des codes QR.",
          "Rappels vocaux, historique des objets détectés avec carte.",
          "Sécurité : verrouillage par empreinte, détection de chute, SOS (SMS de position et appel), alertes batterie.",
          "Fonctions complémentaires : météo, « Où est mon téléphone ? », description de la scène."]:
    bullet(t)
image(os.path.join(IMG, 'uc_global.png'), 'Diagramme de cas d’utilisation global', 15)
image(os.path.join(IMG, 'deployment.png'), 'Diagramme de déploiement', 15)
para("La conception complète (descriptions textuelles des cas d’utilisation, diagrammes de séquence, diagramme de composants) et "
     "les détails de réalisation sont présentés dans le mémoire de fin d’études. Le diagramme de classes de conception, le Business "
     "Model Canvas et la synthèse du business plan sont donnés en annexe.")

# ================================================================== 4. Conclusion
heading(1, '4. Conclusion')
heading(2, '4.1 Évaluation critique de l’apport du stage')
para(text_of(153))
for i in (154, 155, 156):
    bullet(text_of(i))
bullet("La réalisation d’un projet complet, de l’analyse des besoins jusqu’au prototype fonctionnel.")
bullet("Le développement de compétences en IA embarquée, en IoT, en développement mobile et en conception UML.")
bullet("Une première expérience de la démarche startup (Business Model Canvas et business plan).")
para("Ce stage a aussi montré l’importance d’impliquer les utilisateurs dès le début : leurs retours ont orienté nos choix, par exemple "
     "la commande entièrement vocale, la priorité donnée aux alertes d’obstacles et la prise en charge de la langue arabe.")
heading(2, '4.2 Principales retombées du stage')
bullet("Pour l’association : un prototype d’outil d’assistance adapté aux besoins de ses bénéficiaires, qui pourra être testé à plus grande échelle.")
bullet("Pour l’étudiante : une expérience professionnelle concrète et un projet de startup avec un modèle économique étudié.")
bullet("Pour la suite : des perspectives d’amélioration (reconnaissance des billets de banque, estimation de profondeur, lunettes "
       "plus légères, version iOS) et une possible création d’entreprise avec l’appui de l’Algerian Startup Fund.")

# ================================================================== Annexes
heading(1, 'Annexes')
heading(2, 'Annexe A : Diagramme de classes de conception')
image(os.path.join(IMG, 'class.png'), 'Diagramme de classes de conception', 16)
table(CF.B[68][1], CF.B[68][2], 'Responsabilités des classes de conception')
heading(2, 'Annexe B : Business Model Canvas (corrigé)')
image(BMC, 'Business Model Canvas de VISION Smart Glasses', 16)
heading(2, 'Annexe C : Synthèse du business plan (corrigé)')
for blk in MT.BP_BLOCKS:
    if blk[0] == 'p':
        para(blk[1])
    else:
        table(blk[1], blk[2], blk[3])

doc.save(out)
print('saved', out)
