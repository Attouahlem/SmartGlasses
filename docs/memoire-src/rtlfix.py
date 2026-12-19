# -*- coding: utf-8 -*-
"""Mark Arabic text runs right-to-left (w:rtl) in every bidi paragraph, so Word orders mixed
Arabic/Latin lines correctly. Usage: python rtlfix.py in.docx out.docx"""
import copy, re, sys
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
AR = re.compile(r'[\u0600-\u06FF]')
# a Latin island: starts and ends with a letter/digit, must contain a Latin letter
LAT = re.compile(r"[A-Za-z0-9$&./\\:~_-]*[A-Za-z](?:[A-Za-z0-9 .,:/\\_@&'’+=#-]*[A-Za-z0-9+])?")
ORDER = ['rStyle','rFonts','b','bCs','i','iCs','caps','smallCaps','strike','color','spacing','w','kern','position',
         'sz','szCs','highlight','u','effect','shd','vertAlign','rtl','cs','lang']
def key(e):
    n = e.tag.split('}')[1]
    return ORDER.index(n) if n in ORDER else 50
def setup(r):
    rpr = r.find(qn('w:rPr'))
    if rpr is None:
        rpr = OxmlElement('w:rPr'); r.insert(0, rpr)
    def add(n, v=None):
        if rpr.find(qn('w:'+n)) is None:
            e = OxmlElement('w:'+n)
            if v: e.set(qn('w:val'), v)
            rpr.append(e)
    b, i, sz = (rpr.find(qn('w:'+n)) for n in ('b', 'i', 'sz'))
    if b is not None and b.get(qn('w:val')) not in ('0', 'false'): add('bCs')
    if i is not None and i.get(qn('w:val')) not in ('0', 'false'): add('iCs')
    if sz is not None: add('szCs', sz.get(qn('w:val')))
    add('rtl')
    for c in sorted(list(rpr), key=key): rpr.append(c)
def split(text):
    out, pos = [], 0
    for m in LAT.finditer(text):
        if m.start() > pos: out.append((text[pos:m.start()], True))
        out.append((m.group(), False)); pos = m.end()
    if pos < len(text): out.append((text[pos:], True))
    return out
doc = Document(sys.argv[1]); n = 0
for p in doc.element.body.iter(qn('w:p')):
    ppr = p.find(qn('w:pPr'))
    if ppr is None or ppr.find(qn('w:bidi')) is None: continue
    bidi = ppr.find(qn('w:bidi')); st = ppr.find(qn('w:pStyle'))
    if st is not None: ppr.remove(st); ppr.insert(0, st)      # schema order: style first
    whole = ''.join(t.text or '' for t in p.iter(qn('w:t')))
    if not AR.search(whole): continue
    for r in list(p.iter(qn('w:r'))):
        ts = r.findall(qn('w:t'))
        if len(ts) != 1 or any(c.tag not in (qn('w:t'), qn('w:rPr')) for c in r): continue
        parts = split(ts[0].text or ''); ref = r
        for k, (seg, rtl) in enumerate(parts):
            nr = r if k == 0 else copy.deepcopy(base)
            if k == 0: base = copy.deepcopy(r)
            t = nr.find(qn('w:t')); t.text = seg; t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
            if rtl: setup(nr)
            if k: ref.addnext(nr); ref = nr
            n += 1
doc.save(sys.argv[2]); print('runs', n)
