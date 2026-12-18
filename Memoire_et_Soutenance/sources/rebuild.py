# -*- coding: utf-8 -*-
"""Rebuild the thesis body: keep front matter + original texts, fix structure, add chapters 3-4.

Usage: python rebuild.py <in.docx> <out.docx>
"""
import copy
import os
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.text.paragraph import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'memoire'))
import content_fr as CF  # noqa: E402
import memoire_text as MT  # noqa: E402

IMG = os.path.join(HERE, '..', 'memoire', 'img')
BP_DIR = os.path.join(HERE, '..', 'bp')

src, out = sys.argv[1], sys.argv[2]
doc = Document(src)
body = doc.element.body
E = list(body.iterchildren())          # original element list (indices match struct.txt)
ORIG = {i: copy.deepcopy(e) for i, e in enumerate(E)}
NAVY = RGBColor(0x1F, 0x38, 0x64)
GREY = RGBColor(0x55, 0x55, 0x55)


# ------------------------------------------------------------------ styles
def font(style, name='Times New Roman', size=12, bold=None, color=None, italic=None):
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
    if italic is not None:
        style.font.italic = italic
    style.font.color.rgb = color or RGBColor(0, 0, 0)


st = doc.styles
font(st['Heading 1'], size=18, bold=True, color=NAVY)
st['Heading 1'].paragraph_format.page_break_before = True
st['Heading 1'].paragraph_format.space_before = Pt(0)
st['Heading 1'].paragraph_format.space_after = Pt(24)
st['Heading 1'].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
font(st['Heading 2'], size=14, bold=True, color=NAVY)
st['Heading 2'].paragraph_format.space_before = Pt(16)
st['Heading 2'].paragraph_format.space_after = Pt(6)
font(st['Heading 3'], size=12, bold=True, color=RGBColor(0x26, 0x26, 0x26))
st['Heading 3'].paragraph_format.space_before = Pt(10)
st['Heading 3'].paragraph_format.space_after = Pt(4)
for s in ('Heading 1', 'Heading 2', 'Heading 3'):
    st[s].paragraph_format.keep_with_next = True
    st[s].font.italic = False

from docx.enum.style import WD_STYLE_TYPE  # noqa: E402
cap = st.add_style('Legende SG', WD_STYLE_TYPE.PARAGRAPH)
cap.base_style = st['Normal']
font(cap, size=10, italic=True, color=GREY)
cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.paragraph_format.space_after = Pt(10)
cell_style = st.add_style('Cellule SG', WD_STYLE_TYPE.PARAGRAPH)
cell_style.base_style = st['Normal']
font(cell_style, size=10)
cell_style.paragraph_format.space_after = Pt(1)
cell_style.paragraph_format.space_before = Pt(0)
cell_style.paragraph_format.line_spacing = 1.0

BODY = 'Normal (Web)'
BULLET_NUMPR = copy.deepcopy(E[362].find(qn('w:pPr')).find(qn('w:numPr')))


# ------------------------------------------------------------------ helpers
def strip_numpr(p_el):
    ppr = p_el.find(qn('w:pPr'))
    if ppr is not None:
        n = ppr.find(qn('w:numPr'))
        if n is not None:
            ppr.remove(n)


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


def new_p(style=BODY, text='', align=WD_ALIGN_PARAGRAPH.JUSTIFY, **kw):
    p = doc.add_paragraph(style=style)
    if align is not None:
        p.alignment = align
    if text:
        add_runs(p, text, **kw)
    return p


def heading(level, text):
    p = doc.add_paragraph(style=f'Heading {level}')
    p.add_run(text)
    if level == 1:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def bullet(text):
    p = new_p(text=text)
    ppr = p._p.get_or_add_pPr()
    ppr.append(copy.deepcopy(BULLET_NUMPR))
    return p


def seq_caption(kind, text, before=False):
    """Caption with a SEQ field so Word can build the list of figures / tables."""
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
    if before:
        p.paragraph_format.keep_with_next = True
    return p


def field_paragraph(instr, placeholder='Clic droit → Mettre à jour les champs'):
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
            t.text = placeholder
            r._r.append(t)
    return p


def shade(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear')
    sh.set(qn('w:color'), 'auto')
    sh.set(qn('w:fill'), fill)
    tcpr.append(sh)


def cell_text(cell, text, bold=False, lines=None):
    cell.text = ''
    p = cell.paragraphs[0]
    p.style = st['Cellule SG']
    add_runs(p, text, bold=bold)
    for ln in lines or []:
        q = cell.add_paragraph(style='Cellule SG')
        add_runs(q, ln)


def no_split(row, header=False):
    trpr = row._tr.get_or_add_trPr()
    trpr.append(OxmlElement('w:cantSplit'))
    if header:
        h = OxmlElement('w:tblHeader')
        h.set(qn('w:val'), 'true')
        trpr.append(h)


def table(rows, widths, caption=None):
    if caption is None:
        caption = MT.TABLE_CAPTIONS.get(rows[0][0] + '|' + rows[0][1])
    if caption:
        seq_caption('Tableau', caption, before=True)
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    scale = 16.0 / sum(widths)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.width = Cm(widths[j] * scale)
            cell_text(c, val, bold=(i == 0))
            if i == 0:
                shade(c, 'DCE6F2')
        no_split(t.rows[i], header=(i == 0))
    doc.add_paragraph(style=BODY).paragraph_format.space_after = Pt(4)
    return t


def image(path, caption, width_cm):
    p = doc.add_paragraph(style=BODY)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(min(width_cm, 16)))
    seq_caption('Figure', caption)


def use_case(u):
    L = CF.UC_LABELS
    seq_caption('Tableau', f"Description textuelle du cas d'utilisation « {u['name']} »", before=True)
    t = doc.add_table(rows=0, cols=2)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER

    def row(label, text, lines=None, head=False):
        r = t.add_row()
        a, b = r.cells
        a.width, b.width = Cm(3.8), Cm(12.2)
        cell_text(a, label, bold=True)
        shade(a, 'DCE6F2' if head else 'F2F2F2')
        cell_text(b, text, bold=head, lines=lines)
        if head:
            shade(b, 'DCE6F2')
        no_split(r)

    row(L['name'], u['name'], head=True)
    row(L['actors'], u['actors'])
    row(L['goal'], u['goal'])
    row(L['pre'], u['pre'])
    row(L['nominal'], f"1. {u['nominal'][0]}", [f'{i + 2}. {s}' for i, s in enumerate(u['nominal'][1:])])
    row(L['alt'], u['alt'][0], u['alt'][1:])
    row(L['err'], u['err'][0], u['err'][1:])
    row(L['post'], u['post'])
    doc.add_paragraph(style=BODY)


def screens(items):
    t = doc.add_table(rows=(len(items) + 1) // 2, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    shots = os.path.join(HERE, 'screens')
    for k, (fname, title, text) in enumerate(items):
        c = t.cell(k // 2, k % 2)
        c.width = Cm(8)
        c.text = ''
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        shot = os.path.join(shots, fname)
        if os.path.exists(shot):
            p.add_run().add_picture(shot, height=Cm(11))
        else:
            inner = c.add_table(rows=1, cols=1)
            inner.style = 'Table Grid'
            inner.alignment = WD_TABLE_ALIGNMENT.CENTER
            ic = inner.cell(0, 0)
            ic.width = Cm(5.5)
            trpr = inner.rows[0]._tr.get_or_add_trPr()
            h = OxmlElement('w:trHeight')
            h.set(qn('w:val'), str(int(Cm(9.5).twips)))
            h.set(qn('w:hRule'), 'exact')
            trpr.append(h)
            shade(ic, 'F4F4F6')
            ip = ic.paragraphs[0]
            ip.alignment = WD_ALIGN_PARAGRAPH.CENTER
            ip.paragraph_format.space_before = Pt(110)
            add_runs(ip, "[ Capture d'écran à insérer ]\n" + title, italic=True, size=9)
        q = c.add_paragraph(style='Legende SG')
        q.add_run('Figure ')
        fld = OxmlElement('w:fldSimple')
        fld.set(qn('w:instr'), ' SEQ Figure \\* ARABIC ')
        r = OxmlElement('w:r')
        tt = OxmlElement('w:t')
        tt.text = '1'
        r.append(tt)
        fld.append(r)
        q._p.append(fld)
        q.add_run(f' : {title}')
        d = c.add_paragraph(style='Cellule SG')
        d.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_runs(d, text)
    doc.add_paragraph(style=BODY)


def keep(i, style=None, strip=True, text_fix=None):
    """Re-append an original element (deep copy) optionally restyled."""
    el = copy.deepcopy(ORIG[i])
    SECT.addprevious(el)
    if el.tag == qn('w:p'):
        p = Paragraph(el, doc)
        if style:
            p.style = st[style]
            if strip:
                strip_numpr(el)
        if text_fix:
            for old, new in text_fix:
                replace_text(p, old, new)
        return p
    return el


def replace_text(p, old, new):
    """Replace text across runs, keeping the formatting of the first run touched."""
    runs = p.runs
    full = ''.join(r.text for r in runs)
    k = full.find(old)
    if k < 0:
        print('  !! not found:', old[:50])
        return False
    pos = 0
    first = last = None
    for idx, r in enumerate(runs):
        a, b = pos, pos + len(r.text)
        if first is None and k < b:
            first, f_off = idx, k - a
        if first is not None and k + len(old) <= b:
            last, l_off = idx, k + len(old) - a
            break
        pos = b
    if first == last:
        r = runs[first]
        r.text = r.text[:f_off] + new + r.text[l_off:]
    else:
        runs[first].text = runs[first].text[:f_off] + new
        for r in runs[first + 1:last]:
            r.text = ''
        runs[last].text = runs[last].text[l_off:]
    return True


def heading_from(i, level, text):
    """Original heading-like paragraph rewritten as a proper heading."""
    h = heading(level, text)
    return h


def body_block(blocks):
    """Render content_fr-style blocks (p, bul, tbl, img, uc, screens)."""
    for blk in blocks:
        k = blk[0]
        if k == 'p':
            new_p(text=blk[1])
        elif k == 'bul':
            for it in blk[1]:
                bullet(it)
        elif k == 'tbl':
            table(blk[1], blk[2], caption=blk[3] if len(blk) > 3 else None)
        elif k == 'img':
            image(os.path.join(IMG, blk[1]), blk[2], blk[3])
        elif k == 'uc':
            use_case(blk[1])
        elif k == 'screens':
            screens(blk[1])
        elif k == 'bold':
            new_p(text=f'**{blk[1]}**').paragraph_format.keep_with_next = True


# ================================================================== FRONT MATTER
P = lambda i: Paragraph(E[i], doc)  # noqa: E731

# Résumés: bring them in line with the final application
for i, fixes in MT.RESUME_FIXES.items():
    for old, new in fixes:
        replace_text(P(i), old, new)

# List of figures (title 120, template table 122)
fig_list = field_paragraph('TOC \\h \\z \\c "Figure"')._p
E[122].addprevious(fig_list)
body.remove(E[122])
# List of tables (title 141, old field 142, template table 143)
tab_list = field_paragraph('TOC \\h \\z \\c "Tableau"')._p
E[142].addprevious(tab_list)
body.remove(E[142])
body.remove(E[143])
# Abbreviations (table 161): drop the "Page" column, fill real abbreviations
tbl = E[161]
rows = tbl.findall(qn('w:tr'))
for tr in rows:
    tcs = tr.findall(qn('w:tc'))
    if len(tcs) == 3:
        tr.remove(tcs[2])
grid = tbl.find(qn('w:tblGrid'))
gcs = grid.findall(qn('w:gridCol'))
if len(gcs) == 3:
    grid.remove(gcs[2])
for tr in rows[1:]:
    tbl.remove(tr)
from docx.table import Table  # noqa: E402
T = Table(tbl, doc)
for ab, full in MT.ABBREVIATIONS:
    r = T.add_row()
    r.cells[0].text = ab
    r.cells[1].text = full
    for c in r.cells:
        for p in c.paragraphs:
            for run in p.runs:
                run.font.size = Pt(11)
# Table of contents after its title (174)
toc = field_paragraph('TOC \\o "1-3" \\h \\z \\u')._p
E[174].addnext(toc)

# ================================================================== BODY
end_sect = E[-1]
SECT = end_sect
for e in E[225:-1]:
    body.remove(e)


def move_before_sect():
    """python-docx appends before sectPr already; nothing to do."""


# ---------------- Introduction générale
heading(1, 'Introduction générale')
for i in range(227, 233):
    if ORIG[i].tag == qn('w:p') and ''.join(ORIG[i].itertext()).strip():
        keep(i)
new_p(text=MT.INTRO_PLAN)

# ---------------- Chapitre 1
heading(1, "Chapitre 1 : Contexte de l'étude et état de l'art")
heading(2, '1.1 Introduction')
keep(354, BODY, text_fix=[(' ***', ''), ('***', '')])
heading(2, "1.2 Présentation de l’Union des aveugles de Mostaganem")
for i in range(241, 246):
    keep(i)
def blob_of(i):
    blip = ORIG[i].find('.//' + qn('a:blip'))
    rid = blip.get(qn('r:embed'))
    part = doc.part.related_parts[rid]
    path = os.path.join(HERE, f'img_{i}' + os.path.splitext(part.partname)[1])
    open(path, 'wb').write(part.blob)
    return path


image(blob_of(248), 'Logo officiel de l’Union des aveugles', 4.5)
image(blob_of(246), 'Fiche de renseignements administratifs des adhérents', 9)
heading(2, '1.3 Les personnes aveugles')
heading(3, '1.3.1 La cécité')
for i in (357, 358):
    keep(i)
keep(359, BODY)
heading(3, '1.3.2 Niveaux de cécité')
for i in (361, 362, 363):
    keep(i)
heading(3, '1.3.3 Les défis multidimensionnels des personnes aveugles')
keep(366)
for i in (368, 369):
    keep(i)
p = keep(370, BODY, strip=False)
for r in p.runs:
    r.bold = True
el = ORIG[368].find(qn('w:pPr'))
if el is not None and el.find(qn('w:numPr')) is not None:
    p._p.get_or_add_pPr().append(copy.deepcopy(el.find(qn('w:numPr'))))
keep(371, BODY)
for i in (373, 374, 375, 376, 378, 380, 382, 384):
    keep(i)
heading(2, "1.4 État de l’art des solutions technologiques destinées aux personnes aveugles")
keep(387)
keep(388)
for n, (ti, tx) in enumerate([(389, 390), (391, 392), (393, 394), (395, 396), (397, 398), (400, 401), (402, 403)], 1):
    heading(3, f"1.4.{n} " + Paragraph(E[ti], doc).text.strip())
    keep(tx)
heading(2, '1.5 Étude comparative des solutions existantes')
for i in (406, 407, 408):
    keep(i)
seq_caption('Tableau', 'Comparaison des solutions existantes avec la solution proposée', before=True)
tb = keep(409)
# add our solution as last row
T2 = Table(tb, doc)
for pel in tb.iter(qn('w:p')):
    pp = Paragraph(pel, doc)
    if pp.style is not None and pp.style.name.startswith('Heading'):
        pp.style = st['Normal']
last = copy.deepcopy(T2.rows[-1]._tr)
tb.append(last)
from docx.table import _Row  # noqa: E402
nr = _Row(last, T2)
for c, v in zip(nr.cells, MT.COMPARE_ROW):
    ts = list(c._tc.iter(qn('w:t')))
    for k, tnode in enumerate(ts):
        tnode.text = v.replace('\n', ' ') if k == 0 else ''
    for r in c._tc.iter(qn('w:r')):
        rpr = r.find(qn('w:rPr'))
        if rpr is None:
            rpr = OxmlElement('w:rPr')
            r.insert(0, rpr)
        if rpr.find(qn('w:b')) is None:
            rpr.append(OxmlElement('w:b'))
new_p(text=MT.COMPARE_COMMENT)
heading(2, '1.6 Description détaillée du fonctionnement du système proposé')
keep(412, text_fix=MT.SYSTEM_FIXES)
keep(413, text_fix=[(' ************', ''), ('************', '')])
heading(2, '1.7 Conclusion')
new_p(text=MT.CH1_CONCLUSION)

# ---------------- Chapitre 2
heading(1, 'Chapitre 2 : Technologies et ressources')
heading(2, '2.1 Introduction')
new_p(text=MT.CH2_INTRO)
heading(2, '2.2 Modèles neuronaux')
heading(3, '2.2.1 Les réseaux de neurones convolutifs (CNN)')
keep(441)
keep(442)
keep(443, text_fix=[('mouvement.', 'mouvement [21].')])
heading(3, '2.2.2 Artificial Neural Network (ANN)')
for i in (446, 447, 448):
    keep(i)
heading(3, '2.2.3 Spiking Neural Network (SNN)')
for i in (451, 452, 453, 454, 455, 457, 459, 461, 463):
    keep(i, text_fix=[(' st le modèle', ' est le modèle')] if i == 455 else None)
heading(3, '2.2.4 Réseaux neuronaux récurrents (RNN)')
for i in (469, 470, 471):
    keep(i)
heading(3, '2.2.5 Long Short-Term Memory (LSTM)')
for i in (474, 475, 476, 477):
    keep(i)
heading(3, '2.2.6 Gated Recurrent Unit (GRU)')
for i in (480, 481, 482):
    keep(i)
heading(3, '2.2.7 Generative Adversarial Networks (GAN)')
for i in (484, 485, 486, 487):
    keep(i)
heading(2, "2.3 Modèles de détection d’objets")
heading(3, '2.3.1 YOLO (You Only Look Once)')
for i in (492, 493, 494):
    keep(i)
heading(3, '2.3.2 SSD (Single Shot MultiBox Detector)')
for i in (497, 498, 499):
    keep(i)
heading(3, '2.3.3 RetinaNet')
for i in (502, 503, 504):
    keep(i)
heading(3, '2.3.4 Faster R-CNN')
for i in (506, 507, 508):
    keep(i)
heading(2, '2.4 Modèles de guidage (navigation et assistance au déplacement)')
keep(511)
heading(3, '2.4.1 Modèles de fusion de capteurs (Sensor Fusion)')
keep(513)
keep(514)
heading(3, '2.4.2 SLAM (Simultaneous Localization and Mapping)')
for i in (516, 517, 518):
    keep(i)
heading(2, '2.5 Modèles de lecture (reconnaissance et restitution du texte)')
keep(522)
heading(3, '2.5.1 Optical Character Recognition (OCR)')
keep(524)
keep(525)
heading(3, '2.5.2 Text-to-Speech (TTS)')
keep(527)
keep(528)
heading(2, '2.6 Modèles de traduction (parole et texte multilingues)')
keep(530)
heading(3, '2.6.1 Modèles Transformer (NMT)')
keep(532)
keep(533)
heading(3, '2.6.2 Reconnaissance vocale (Speech-to-Text)')
keep(535)
keep(536)
heading(2, '2.7 Bases de données en vision par ordinateur')
heading(3, '2.7.1 Microsoft COCO')
for i in (542, 543, 544):
    keep(i)
heading(3, '2.7.2 KITTI Vision Benchmark Suite')
for i in (546, 547, 548):
    keep(i)
heading(2, '2.8 Bases de données pour la lecture automatique (OCR)')
heading(3, '2.8.1 ICDAR 2013 Robust Reading')
for i in (551, 552, 553):
    keep(i)
heading(3, '2.8.2 SynthText')
for i in (555, 556, 557):
    keep(i)
heading(2, '2.9 Bases de données pour la traduction et la reconnaissance vocale')
heading(3, '2.9.1 WMT (Workshop on Machine Translation)')
keep(561)
keep(562)
heading(3, '2.9.2 Europarl Corpus')
keep(564)
keep(565)
heading(3, '2.9.3 LibriSpeech')
keep(567)
keep(568)
heading(2, "2.10 Bases de données pour l’identification d’objets")
heading(3, '2.10.1 ImageNet')
keep(572)
keep(573)
heading(3, '2.10.2 Open Images (V4 à V7)')
keep(575)
keep(576)
new_p(text=MT.OPEN_IMAGES_V7)
heading(3, '2.10.3 LAION-400M')
keep(578)
keep(579)
heading(2, '2.11 Choix des modèles')
new_p(text=MT.CHOICE_INTRO)
heading(3, '2.11.1 YOLOv8n pour la détection d’objets')
for i in (592, 593, 594, 595, 596):
    keep(i)
new_p(text=MT.YOLO_EXTRA)
heading(3, '2.11.2 Modèles pré-entraînés pour la lecture, la traduction et la voix')
for t in MT.PRETRAINED:
    bullet(t)
heading(3, '2.11.3 Pourquoi les réseaux SNN n’ont pas été retenus')
new_p(text=MT.SNN_WHY_NOT)
heading(2, '2.12 Choix des bases de données')
keep(599)
keep(600)
new_p(text='**Open Images V7**', align=WD_ALIGN_PARAGRAPH.LEFT)
new_p(text=MT.OIV7_CHOICE)
new_p(text='**ICDAR 2013 Robust Reading**', align=WD_ALIGN_PARAGRAPH.LEFT)
new_p(text=MT.ICDAR_ROLE)
heading(2, '2.13 Conclusion')
new_p(text=MT.CH2_CONCLUSION)

# ---------------- Chapitre 3 : conception (from the report blocks)
B = CF.B
heading(1, 'Chapitre 3 : Analyse et conception')
heading(2, '3.1 Introduction')
new_p(text=MT.CH3_INTRO)
heading(2, '3.2 Architecture générale du système')
body_block([B[1], B[2], B[3]])
heading(2, '3.3 Spécification des besoins fonctionnels')
sub = 0
i = 4
while i < 34:
    blk = B[i]
    if blk[0] == 'h2':
        sub += 1
        heading(3, f"3.3.{sub} " + blk[1].split(' ', 1)[1])
    elif blk[0] == 'h3':
        body_block([('bold', blk[1])])
    else:
        body_block([blk])
    i += 1
heading(2, '3.4 Identification des acteurs')
body_block([B[38]])
heading(2, "3.5 Diagramme de cas d'utilisation global")
body_block([B[40]])
new_p(text=MT.UC_COMMENT)
heading(2, "3.6 Descriptions textuelles des cas d'utilisation")
new_p(text=MT.UC_DESC_INTRO)
for blk in B[42:51]:
    body_block([blk])
heading(2, '3.7 Diagrammes de séquence')
new_p(text=MT.SEQ_INTRO)
seq_items = [b for b in B[52:66]]
n = 0
for blk in seq_items:
    if blk[0] == 'img':
        n += 1
        heading(3, f"3.7.{n} " + blk[2].replace('Diagramme de séquence ', '').strip('« »'))
    body_block([blk])
heading(2, '3.8 Diagramme de classes de conception')
body_block([B[67]])
new_p(text=MT.CLASS_COMMENT)
body_block([B[68]])
heading(2, '3.9 Diagramme de composants')
body_block([B[70], B[71]])
heading(2, '3.10 Diagramme de déploiement')
body_block([B[73], B[74]])
heading(2, '3.11 Conclusion')
new_p(text=MT.CH3_CONCLUSION)

# ---------------- Chapitre 4 : réalisation
heading(1, 'Chapitre 4 : Réalisation')
heading(2, '4.1 Introduction')
body_block([B[77]])
sec = 1
i = 78
while i < 91:
    blk = B[i]
    if blk[0] == 'h2':
        sec += 1
        heading(2, f"4.{sec} " + blk[1].split(' ', 1)[1])
    else:
        body_block([blk])
    i += 1
body_block(MT.WIRING_EXTRA)
sec += 1
heading(2, f'4.{sec} Entraînement et intégration du modèle de détection')
body_block(MT.TRAINING)
sec += 1
heading(2, f'4.{sec} Présentation des interfaces')
new_p(text=MT.SCREENS_INTRO)
body_block([B[92]])
sec += 1
heading(2, f'4.{sec} Étude de faisabilité économique (projet startup)')
heading(3, f'4.{sec}.1 Business Model Canvas')
new_p(text=MT.BMC_TEXT)
image(os.path.join(BP_DIR, 'BMC_corrige.png'), 'Business Model Canvas de VISION Smart Glasses', 16)
heading(3, f'4.{sec}.2 Business plan prévisionnel sur cinq ans')
body_block(MT.BP_BLOCKS)
sec += 1
heading(2, f'4.{sec} Conclusion')
new_p(text=MT.CH4_CONCLUSION)

# ---------------- Conclusion générale
heading(1, 'Conclusion générale')
for t in MT.CONCLUSION:
    new_p(text=t)
for t in MT.PERSPECTIVES:
    bullet(t)
new_p(text=MT.CONCLUSION_END)

# ---------------- Bibliographie
heading(1, 'Bibliographie')
for i in range(696, 778):
    if ORIG[i].tag == qn('w:p') and ''.join(ORIG[i].itertext()).strip():
        keep(i)
for ref in MT.NEW_REFS:
    new_p(text=ref, align=WD_ALIGN_PARAGRAPH.LEFT)

# make sure sectPr stays last
body.remove(end_sect)
body.append(end_sect)

# collapse long runs of empty paragraphs in the front matter (blank pages)
doc.save(out)
print('saved', out)
