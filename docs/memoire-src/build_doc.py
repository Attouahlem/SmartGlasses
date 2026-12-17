# -*- coding: utf-8 -*-
"""Build the FR + AR report as DOCX (python-docx). Usage: python build_doc.py out.docx"""
import os
import re
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

import content_ar
import content_fr

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, 'img') if os.path.isdir(os.path.join(HERE, 'img')) else os.path.join(HERE, '..', 'uml')
SHOTS = os.path.join(HERE, 'screens')
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
GREY = RGBColor(0x5E, 0x5E, 0x66)
HEAD_FILL = 'DCE6F2'
LABEL_FILL = 'F2F2F2'

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.2)


def set_fonts(style, latin='Calibri', cs='Arial', size=11, cs_size=None):
    style.font.name = latin
    style.font.size = Pt(size)
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts')
        rpr.append(rf)
    for k in ('w:ascii', 'w:hAnsi', 'w:eastAsia'):
        rf.set(qn(k), latin)
    rf.set(qn('w:cs'), cs)
    szcs = rpr.find(qn('w:szCs'))
    if szcs is None:
        szcs = OxmlElement('w:szCs')
        rpr.append(szcs)
    szcs.set(qn('w:val'), str(int((cs_size or size + 1) * 2)))


st = doc.styles
set_fonts(st['Normal'], size=11, cs_size=12.5)
st['Normal'].paragraph_format.space_after = Pt(5)
st['Normal'].paragraph_format.line_spacing = 1.12
for name, size, color in [('Heading 1', 17, NAVY), ('Heading 2', 13.5, NAVY), ('Heading 3', 12, GREY), ('Title', 26, NAVY)]:
    s = st[name]
    set_fonts(s, latin='Calibri', cs='Arial', size=size, cs_size=size + 1)
    s.font.bold = True
    s.font.color.rgb = color
    s.font.italic = False
st['Heading 1'].paragraph_format.space_before = Pt(18)
st['Heading 1'].paragraph_format.space_after = Pt(8)
st['Heading 2'].paragraph_format.space_before = Pt(12)
st['Heading 2'].paragraph_format.space_after = Pt(5)
st['Heading 3'].paragraph_format.space_before = Pt(8)
for name in ('Caption',):
    set_fonts(st[name], size=9.5, cs_size=11)
    st[name].font.italic = True
    st[name].font.color.rgb = GREY
    st[name].font.bold = False


# ------------------------------------------------------------------ helpers
RTL = False


def bidi(p):
    """Mark a paragraph right-to-left. In a bidi paragraph Word mirrors jc left/right,
    so 'start' alignment is expressed by leaving jc unset."""
    if RTL:
        ppr = p._p.get_or_add_pPr()
        if ppr.find(qn('w:bidi')) is None:
            ppr.insert(0, OxmlElement('w:bidi'))
        if p.alignment in (WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT):
            p.alignment = None
    return p


def add_runs(p, text, bold=False, size=None, color=None, italic=False):
    parts = re.split(r'(\*\*[^*]+\*\*)', text)
    for part in parts:
        if not part:
            continue
        b = bold
        if part.startswith('**') and part.endswith('**'):
            part, b = part[2:-2], True
        r = p.add_run(part)
        r.bold = b
        r.italic = italic
        if RTL:
            rpr = r._r.get_or_add_rPr()
            if b:
                rpr.append(OxmlElement('w:bCs'))
        if size:
            r.font.size = Pt(size)
            if RTL:
                szcs = OxmlElement('w:szCs')
                szcs.set(qn('w:val'), str(int((size + 1) * 2)))
                r._r.get_or_add_rPr().append(szcs)
        if color:
            r.font.color.rgb = color
    return p


def para(text, style=None, align=None, **kw):
    p = doc.add_paragraph(style=style)
    if align is not None:
        p.alignment = align
    elif style is None:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    add_runs(p, text, **kw)
    return bidi(p)


def shade(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear')
    sh.set(qn('w:color'), 'auto')
    sh.set(qn('w:fill'), fill)
    tcpr.append(sh)


def cell_margins(table, top=60, bottom=60, left=90, right=90):
    tblpr = table._tbl.tblPr
    mar = OxmlElement('w:tblCellMar')
    for k, v in (('top', top), ('left', left), ('bottom', bottom), ('right', right)):
        e = OxmlElement(f'w:{k}')
        e.set(qn('w:w'), str(v))
        e.set(qn('w:type'), 'dxa')
        mar.append(e)
    tblpr.append(mar)


def rtl_table(table):
    if RTL:
        tblpr = table._tbl.tblPr
        tblpr.append(OxmlElement('w:bidiVisual'))


def repeat_header(row):
    trpr = row._tr.get_or_add_trPr()
    e = OxmlElement('w:tblHeader')
    e.set(qn('w:val'), 'true')
    trpr.append(e)


def no_split(row):
    trpr = row._tr.get_or_add_trPr()
    trpr.append(OxmlElement('w:cantSplit'))


def cell_text(cell, text, bold=False, size=9.5, lines=None):
    cell.text = ''
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.05
    add_runs(p, text, bold=bold, size=size)
    bidi(p)
    for ln in (lines or []):
        q = cell.add_paragraph()
        q.paragraph_format.space_after = Pt(1)
        q.paragraph_format.line_spacing = 1.05
        add_runs(q, ln, size=size)
        bidi(q)


TCOUNT = [0]
FCOUNT = [0]
LBL = {}


def caption(prefix, n, text):
    p = doc.add_paragraph(style='Caption')
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_runs(p, f'{prefix} {n} : {text}' if not RTL else f'{prefix} {n}: {text}')
    bidi(p)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def table(rows, widths):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    rtl_table(t)
    cell_margins(t)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.width = Cm(widths[j])
            cell_text(c, val, bold=(i == 0))
            if i == 0:
                shade(c, HEAD_FILL)
        no_split(t.rows[i])
    repeat_header(t.rows[0])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def image(fname, cap, width_cm):
    path = os.path.join(IMG, fname)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width_cm))
    FCOUNT[0] += 1
    caption(LBL['fig'], FCOUNT[0], cap)


def use_case(u, labels):
    t = doc.add_table(rows=0, cols=2)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    rtl_table(t)
    cell_margins(t)

    def row(label, text=None, lines=None, head=False):
        r = t.add_row()
        a, b = r.cells
        a.width, b.width = Cm(3.6), Cm(12.9)
        cell_text(a, label, bold=True)
        shade(a, HEAD_FILL if head else LABEL_FILL)
        cell_text(b, text or '', bold=head, lines=lines)
        if head:
            shade(b, HEAD_FILL)
        no_split(r)

    row(labels['name'], u['name'], head=True)
    row(labels['actors'], u['actors'])
    row(labels['goal'], u['goal'])
    row(labels['pre'], u['pre'])
    row(labels['nominal'], f"1. {u['nominal'][0]}", [f'{i + 2}. {s}' for i, s in enumerate(u['nominal'][1:])])
    row(labels['alt'], u['alt'][0], u['alt'][1:])
    row(labels['err'], u['err'][0], u['err'][1:])
    row(labels['post'], u['post'])
    TCOUNT[0] += 1
    caption(LBL['tab'], TCOUNT[0], f"{labels['name']} « {u['name']} »" if not RTL else f"{labels['name']} «{u['name']}»")
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def screens(items):
    t = doc.add_table(rows=(len(items) + 1) // 2, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    rtl_table(t)
    for k, (fname, title, text) in enumerate(items):
        c = t.cell(k // 2, k % 2)
        c.width = Cm(8.2)
        c.text = ''
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        shot = os.path.join(SHOTS, fname)
        if os.path.exists(shot):
            p.add_run().add_picture(shot, height=Cm(11))
        else:
            # placeholder frame: an inner 1x1 table with a fixed height
            p.text = ''
            inner = c.add_table(rows=1, cols=1)
            inner.style = 'Table Grid'
            inner.alignment = WD_TABLE_ALIGNMENT.CENTER
            ic = inner.cell(0, 0)
            ic.width = Cm(5.6)
            trpr = inner.rows[0]._tr.get_or_add_trPr()
            h = OxmlElement('w:trHeight')
            h.set(qn('w:val'), str(int(Cm(10.5).twips)))
            h.set(qn('w:hRule'), 'exact')
            trpr.append(h)
            shade(ic, 'F4F4F6')
            ip = ic.paragraphs[0]
            ip.alignment = WD_ALIGN_PARAGRAPH.CENTER
            ip.paragraph_format.space_before = Pt(120)
            add_runs(ip, LBL['shot'] + '\n' + title, size=9, color=GREY, italic=True)
            bidi(ip)
            ip.alignment = WD_ALIGN_PARAGRAPH.CENTER
        FCOUNT[0] += 1
        q = c.add_paragraph(style='Caption')
        add_runs(q, f"{LBL['fig']} {FCOUNT[0]} : {title}" if not RTL else f"{LBL['fig']} {FCOUNT[0]}: {title}")
        bidi(q)
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        d = c.add_paragraph()
        d.paragraph_format.space_after = Pt(10)
        add_runs(d, text, size=9.5)
        bidi(d)
        d.alignment = WD_ALIGN_PARAGRAPH.CENTER


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def bookmark(p, name, start=True, bid=0):
    el = OxmlElement('w:bookmarkStart' if start else 'w:bookmarkEnd')
    el.set(qn('w:id'), str(bid))
    if start:
        el.set(qn('w:name'), name)
        ppr = p._p.find(qn('w:pPr'))
        (ppr.addnext(el) if ppr is not None else p._p.insert(0, el))
    else:
        p._p.append(el)


def toc(title, bm):
    h = para(title, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, color=NAVY)
    p = doc.add_paragraph()
    bidi(p)
    r = p.add_run()
    for tag, txt in (('begin', None), (None, f'TOC \\o "1-2" \\h \\z \\b {bm}'), ('separate', None),
                     (None, None), ('end', None)):
        if tag:
            fc = OxmlElement('w:fldChar')
            fc.set(qn('w:fldCharType'), tag)
            r._r.append(fc)
        elif txt:
            it = OxmlElement('w:instrText')
            it.set(qn('xml:space'), 'preserve')
            it.text = txt
            r._r.append(it)
        else:
            t = OxmlElement('w:t')
            t.text = '(Mettre à jour la table : clic droit → Mettre à jour les champs)'
            r._r.append(t)
    return h


def cover(mod, lang_line):
    for _ in range(6):
        doc.add_paragraph()
    p = para(mod.TITLE, style='Title', align=WD_ALIGN_PARAGRAPH.CENTER)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = para(mod.SUBTITLE, align=WD_ALIGN_PARAGRAPH.CENTER, size=15, color=GREY)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    p = para(mod.META, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = para(lang_line, align=WD_ALIGN_PARAGRAPH.CENTER, size=11, color=GREY)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for _ in range(10):
        doc.add_paragraph()
    p = para('github.com/Attouahlem/SmartGlasses', align=WD_ALIGN_PARAGRAPH.CENTER, size=10, color=GREY)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    page_break()


def render(mod, bm, bid, lang_line, shot_label):
    global RTL
    LBL.update(fig=mod.FIG, tab=mod.TAB, shot=shot_label)
    FCOUNT[0] = 0
    TCOUNT[0] = 0
    cover(mod, lang_line)
    toc(mod.TOC, bm)
    page_break()
    first = True
    for blk in mod.B:
        kind = blk[0]
        if kind in ('h1', 'h2', 'h3'):
            p = doc.add_paragraph(style={'h1': 'Heading 1', 'h2': 'Heading 2', 'h3': 'Heading 3'}[kind])
            add_runs(p, blk[1])
            bidi(p)
            p.paragraph_format.keep_with_next = True
            if first:
                bookmark(p, bm, True, bid)
                first = False
            last_head = p
        elif kind == 'p':
            para(blk[1])
        elif kind in ('bul', 'num'):
            for item in blk[1]:
                p = doc.add_paragraph(style='List Bullet' if kind == 'bul' else 'List Number')
                add_runs(p, item)
                bidi(p)
                if not RTL:
                    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        elif kind == 'tbl':
            table(blk[1], blk[2])
        elif kind == 'img':
            image(blk[1], blk[2], blk[3])
        elif kind == 'uc':
            use_case(blk[1], mod.UC_LABELS)
        elif kind == 'screens':
            screens(blk[1])
        elif kind == 'pb':
            page_break()
    end = doc.add_paragraph()
    bookmark(end, bm, False, bid)


# footer page number
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run()
for tag, txt in (('begin', None), (None, 'PAGE'), ('end', None)):
    if tag:
        fc = OxmlElement('w:fldChar')
        fc.set(qn('w:fldCharType'), tag)
        r._r.append(fc)
    else:
        it = OxmlElement('w:instrText')
        it.text = txt
        r._r.append(it)
r.font.size = Pt(9)
r.font.color.rgb = GREY

RTL = False
render(content_fr, 'PARTIE_FR', 1, 'Partie 1 : version française — Partie 2 : version arabe', "[ Capture d'écran à insérer ]")
page_break()
RTL = True
render(content_ar, 'PARTIE_AR', 2, 'الجزء الثاني: النسخة العربية', '[ أدرج لقطة الشاشة هنا ]')

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'out.docx')
doc.save(out)
print('saved', out)
