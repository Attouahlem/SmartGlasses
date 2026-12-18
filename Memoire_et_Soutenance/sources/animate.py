# -*- coding: utf-8 -*-
"""Add a fade transition to every slide and automatic fade-in entrance animations.

Shapes whose name starts with "A<n>_" are animated; same <n> = same moment, groups play in order of <n>,
automatically after the slide appears ("after previous"). Usage: python animate.py in.pptx out.pptx
"""
import re
import shutil
import sys
import zipfile
from collections import defaultdict

STEP_MS = 350      # delay between two groups
DUR_MS = 500       # fade duration

src, out = sys.argv[1], sys.argv[2]


def effect(ctn, spid, node, delay=0):
    a, b, c = ctn, ctn + 1, ctn + 2
    return (f'<p:par><p:cTn id="{a}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" nodeType="{node}">'
            f'<p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>'
            f'<p:set><p:cBhvr><p:cTn id="{b}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>'
            f'</p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>'
            f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{c}" dur="{DUR_MS}"/>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>'
            f'</p:childTnLst></p:cTn></p:par>')


def timing(groups):
    ctn = 4
    pars = []
    for k, (g, ids) in enumerate(sorted(groups.items())):
        inner = []
        for j, spid in enumerate(ids):
            inner.append(effect(ctn + 1, spid, 'afterEffect' if j == 0 else 'withEffect'))
            ctn += 3
        pars.append(f'<p:par><p:cTn id="{ctn - 3 * len(ids)}" fill="hold"><p:stCondLst><p:cond delay="{k * STEP_MS}"/>'
                    f'</p:stCondLst><p:childTnLst>{"".join(inner)}</p:childTnLst></p:cTn></p:par>')
        ctn += 1
    # renumber ids sequentially to keep them unique
    body = ''.join(pars)
    counter = iter(range(4, 100000))
    body = re.sub(r'<p:cTn id="\d+"', lambda m: f'<p:cTn id="{next(counter)}"', body)
    return ('<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
            '<p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/>'
            '<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>'
            + body +
            '</p:childTnLst></p:cTn></p:par>'
            '</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond>'
            '</p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond>'
            '</p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')


zin = zipfile.ZipFile(src)
tmp = out + '.tmp'
zout = zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED)
report = []
for item in zin.infolist():
    data = zin.read(item.filename)
    if re.match(r'ppt/slides/slide\d+\.xml$', item.filename):
        xml = data.decode('utf-8')
        groups = defaultdict(list)
        for spid, g in re.findall(r'<p:cNvPr id="(\d+)" name="A(\d+)_[^"]*"', xml):
            groups[int(g)].append(spid)
        extra = '<p:transition spd="med"><p:fade/></p:transition>'
        if groups:
            extra += timing(groups)
        assert '<p:timing' not in xml and '<p:transition' not in xml
        if '</p:clrMapOvr>' in xml:
            xml = xml.replace('</p:clrMapOvr>', '</p:clrMapOvr>' + extra, 1)
        else:
            xml = xml.replace('</p:cSld>', '</p:cSld>' + extra, 1)
        report.append((item.filename, len(groups), sum(len(v) for v in groups.values())))
        data = xml.encode('utf-8')
    zout.writestr(item, data)
zout.close()
shutil.move(tmp, out)
for r in sorted(report, key=lambda r: int(re.findall(r'\d+', r[0])[0])):
    print(r)
