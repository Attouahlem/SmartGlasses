# -*- coding: utf-8 -*-
"""Small UML drawing kit on matplotlib: use case, sequence, class, component, deployment."""
import math

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon, Rectangle

INK = '#1B1B1F'
MUTED = '#5E5E66'
FILL = '#FFF6CC'
FILL2 = '#EEF3FB'
FILL3 = '#F4F4F6'
ACC = '#B38F00'
FONT = 'DejaVu Sans'
plt.rcParams['font.family'] = FONT


class Canvas:
    def __init__(self, w, h, scale=0.052):
        self.w, self.h = w, h
        self.fig = plt.figure(figsize=(w * scale, h * scale))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, w)
        self.ax.set_ylim(h, 0)  # y grows downwards
        self.ax.axis('off')

    def text(self, x, y, s, size=8, weight='normal', ha='center', va='center', color=INK, style='normal', **kw):
        self.ax.text(x, y, s, fontsize=size, fontweight=weight, ha=ha, va=va, color=color, fontstyle=style, **kw)

    def line(self, x1, y1, x2, y2, dashed=False, color=INK, lw=0.9, head=None, open_head=True, head_size=1.6):
        self.ax.plot([x1, x2], [y1, y2], color=color, lw=lw, ls=(0, (4, 3)) if dashed else '-', solid_capstyle='round')
        if head:
            self.arrow_head(x1, y1, x2, y2, head, color, open_head, head_size)

    def arrow_head(self, x1, y1, x2, y2, kind, color=INK, open_head=True, size=1.6):
        ang = math.atan2(y2 - y1, x2 - x1)
        L, W = size * 1.5, size * 0.8
        bx, by = x2 - L * math.cos(ang), y2 - L * math.sin(ang)
        p1 = (bx + W * math.sin(ang), by - W * math.cos(ang))
        p2 = (bx - W * math.sin(ang), by + W * math.cos(ang))
        if kind == 'open':
            self.ax.plot([p1[0], x2, p2[0]], [p1[1], y2, p2[1]], color=color, lw=0.9)
        elif kind == 'filled':
            self.ax.add_patch(Polygon([p1, (x2, y2), p2], closed=True, fc=color, ec=color, lw=0.6))
        elif kind == 'triangle':  # generalisation / realisation
            self.ax.add_patch(Polygon([p1, (x2, y2), p2], closed=True, fc='white', ec=color, lw=0.9))
        elif kind == 'diamond':  # composition (filled) at the target end
            mx, my = x2 - 2 * L * math.cos(ang), y2 - 2 * L * math.sin(ang)
            self.ax.add_patch(Polygon([(x2, y2), p1 if False else (bx + W * math.sin(ang), by - W * math.cos(ang)), (mx, my), (bx - W * math.sin(ang), by + W * math.cos(ang))], closed=True, fc=color, ec=color, lw=0.6))
        elif kind == 'odiamond':  # aggregation
            mx, my = x2 - 2 * L * math.cos(ang), y2 - 2 * L * math.sin(ang)
            self.ax.add_patch(Polygon([(x2, y2), (bx + W * math.sin(ang), by - W * math.cos(ang)), (mx, my), (bx - W * math.sin(ang), by + W * math.cos(ang))], closed=True, fc='white', ec=color, lw=0.8))

    def rect(self, x, y, w, h, fc='white', ec=INK, lw=0.9, round_=0.0, dashed=False, z=1):
        if round_:
            p = FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={round_}', fc=fc, ec=ec, lw=lw, ls='--' if dashed else '-', zorder=z)
        else:
            p = Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, ls='--' if dashed else '-', zorder=z)
        self.ax.add_patch(p)

    def ellipse(self, cx, cy, w, h, label, size=7.5):
        self.ax.add_patch(Ellipse((cx, cy), w, h, fc=FILL, ec=INK, lw=0.9, zorder=2))
        self.text(cx, cy, label, size=size, zorder=3)

    def actor(self, x, y, label, size=7.5):
        r = 2.2
        self.ax.add_patch(plt.Circle((x, y), r, fc='white', ec=INK, lw=0.9, zorder=3))
        self.line(x, y + r, x, y + 9)
        self.line(x - 5, y + 5, x + 5, y + 5)
        self.line(x, y + 9, x - 4, y + 15)
        self.line(x, y + 9, x + 4, y + 15)
        self.text(x, y + 19, label, size=size, va='top', weight='bold')

    def save(self, path):
        self.fig.savefig(path, dpi=220, facecolor='white')
        plt.close(self.fig)


# ------------------------------------------------------------------ helpers

def edge_point(cx, cy, w, h, tx, ty):
    """Point on the border of an ellipse (cx,cy,w,h) towards (tx,ty)."""
    ang = math.atan2(ty - cy, tx - cx)
    a, b = w / 2, h / 2
    r = a * b / math.sqrt((b * math.cos(ang)) ** 2 + (a * math.sin(ang)) ** 2)
    return cx + r * math.cos(ang), cy + r * math.sin(ang)


def box_edge(x, y, w, h, tx, ty):
    """Point on a rectangle border towards (tx,ty)."""
    cx, cy = x + w / 2, y + h / 2
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    sx = (w / 2) / abs(dx) if dx else float('inf')
    sy = (h / 2) / abs(dy) if dy else float('inf')
    s = min(sx, sy)
    return cx + dx * s, cy + dy * s


# ------------------------------------------------------------------ use case

def use_case(path, title, actors, cases, links, rels, size=(190, 150), boundary=(40, 8, 110, 136)):
    """actors: {id: (x, y, label)}; cases: {id: (cx, cy, w, h, label)};
    links: [(actor, case)]; rels: [(from_case, to_case, '<<include>>' | '<<extend>>')]."""
    c = Canvas(*size)
    bx, by, bw, bh = boundary
    c.rect(bx, by, bw, bh, fc='#FAFAFB', ec=INK, lw=1.0)
    c.text(bx + bw / 2, by + 4, title, size=8.5, weight='bold')
    for _id, (cx, cy, w, h, label) in cases.items():
        c.ellipse(cx, cy, w, h, label)
    for _id, (x, y, label) in actors.items():
        c.actor(x, y, label)
    for a, k in links:
        ax_, ay, _ = actors[a]
        cx, cy, w, h, _ = cases[k]
        px, py = edge_point(cx, cy, w, h, ax_, ay + 6)
        sx = ax_ + (5 if px > ax_ else -5)
        c.line(sx, ay + 6, px, py, lw=0.7, color='#444')
    for f, t, kind in rels:
        fx, fy, fw, fh, _ = cases[f]
        tx, ty, tw, th, _ = cases[t]
        p1 = edge_point(fx, fy, fw, fh, tx, ty)
        p2 = edge_point(tx, ty, tw, th, fx, fy)
        c.line(*p1, *p2, dashed=True, head='open', lw=0.8, color=MUTED)
        c.text((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 - 1.6, kind, size=6, color=MUTED, style='italic',
               bbox=dict(fc='white', ec='none', pad=0.2))
    c.save(path)


# ------------------------------------------------------------------ sequence

def sequence(path, participants, steps, width=None, gap=34, top=6, step_h=7.2):
    """participants: [(id, label, kind)] kind: actor|object|ext.
    steps: ('msg', a, b, text) | ('ret', a, b, text) | ('self', a, text) | ('note', a, text)
           | ('alt', label) | ('else', label) | ('end',) | ('loop', label) | ('opt', label)"""
    n = len(participants)
    W = width or (gap * n + 10)
    xs = {p[0]: 10 + gap * i + gap / 2 - 5 for i, p in enumerate(participants)}
    rows = sum(1 for s in steps if s[0] != 'end') + 2
    H = top + 16 + rows * step_h + 6
    c = Canvas(W, H)
    # heads
    for pid, label, kind in participants:
        x = xs[pid]
        if kind == 'actor':
            c.actor(x, top, '')
            c.text(x, top + 19, label, size=6.8, va='top', weight='bold')
        else:
            bw = min(gap - 3, max(18, len(label) * 1.25 + 4))
            c.rect(x - bw / 2, top + 4, bw, 9, fc=FILL if kind == 'object' else FILL2, round_=0.8, z=3)
            c.text(x, top + 8.5, label, size=6.6, weight='bold', zorder=4)
    y0 = top + 24
    ybot = H - 4
    for pid in xs:
        c.line(xs[pid], y0 - 2, xs[pid], ybot, dashed=True, color='#9A9AA2', lw=0.6)
    y = y0 + 2
    frames = []
    left = min(xs.values()) - gap / 2 + 3
    right = max(xs.values()) + gap / 2 - 3
    for s in steps:
        k = s[0]
        if k in ('msg', 'ret'):
            a, b, txt = s[1], s[2], s[3]
            x1, x2 = xs[a], xs[b]
            c.line(x1, y, x2 - (0.6 if x2 > x1 else -0.6), y, dashed=(k == 'ret'), head='open' if k == 'ret' else 'filled', lw=0.8)
            c.text((x1 + x2) / 2, y - 1.6, txt, size=6, va='bottom', bbox=dict(fc='white', ec='none', pad=0.1))
            y += step_h
        elif k == 'self':
            a, txt = s[1], s[2]
            x = xs[a]
            c.ax.plot([x, x + 5, x + 5, x + 0.6], [y - 1.5, y - 1.5, y + 1.5, y + 1.5], color=INK, lw=0.8)
            c.arrow_head(x + 5, y + 1.5, x + 0.4, y + 1.5, 'filled', size=1.2)
            c.text(x + 6.5, y, txt, size=6, ha='left')
            y += step_h
        elif k == 'note':
            a, txt = s[1], s[2]
            x = xs[a]
            c.rect(x + 2, y - 3, min(60, len(txt) * 1.15 + 4), 6, fc='#FFFBEA', ec=ACC, lw=0.6, z=3)
            c.text(x + 4, y, txt, size=5.8, ha='left', color='#5C4A00', zorder=4)
            y += step_h
        elif k in ('alt', 'loop', 'opt'):
            frames.append([k, s[1], y - 3.5, []])
            y += 3
        elif k == 'else':
            frames[-1][3].append((y - 3, s[1]))
            y += 3
        elif k == 'end':
            kind, label, fy, elses = frames.pop()
            depth = len(frames)
            lx, rx = left + depth * 1.6, right - depth * 1.6
            c.rect(lx, fy, rx - lx, y - fy - 2, fc='none', ec='#7A7A82', lw=0.7, z=0)
            tag = f'{kind} '
            c.ax.add_patch(Polygon([(lx, fy), (lx + 9, fy), (lx + 11, fy + 2), (lx + 11, fy + 4.5), (lx, fy + 4.5)], closed=True, fc='#EDEDF0', ec='#7A7A82', lw=0.6))
            c.text(lx + 1, fy + 2.3, tag.strip(), size=6, ha='left', weight='bold')
            c.text(lx + 12.5, fy + 2.3, f'[{label}]', size=6, ha='left', color=MUTED)
            for ey, elabel in elses:
                c.line(lx, ey, rx, ey, dashed=True, color='#7A7A82', lw=0.6)
                c.text(lx + 12.5, ey + 2.2, f'[{elabel}]', size=6, ha='left', color=MUTED)
            y += 1
    c.save(path)


# ------------------------------------------------------------------ class diagram

def class_box(c, x, y, w, name, attrs, ops, stereo=None, fc=FILL):
    lh = 3.4
    hh = 7 if not stereo else 9.5
    ah = max(1, len(attrs)) * lh + 2
    oh = max(1, len(ops)) * lh + 2
    h = hh + ah + oh
    c.rect(x, y, w, h, fc='white', z=2)
    c.rect(x, y, w, hh, fc=fc, z=2)
    if stereo:
        c.text(x + w / 2, y + 2.6, f'«{stereo}»', size=5.6, style='italic', color=MUTED, zorder=3)
        c.text(x + w / 2, y + 6.4, name, size=7, weight='bold', zorder=3)
    else:
        c.text(x + w / 2, y + hh / 2, name, size=7, weight='bold', zorder=3)
    c.line(x, y + hh + ah, x + w, y + hh + ah, lw=0.8)
    for i, a in enumerate(attrs):
        c.text(x + 1.5, y + hh + 1.8 + lh * i + lh / 2, a, size=5.5, ha='left', zorder=3)
    for i, o in enumerate(ops):
        c.text(x + 1.5, y + hh + ah + 1.8 + lh * i + lh / 2, o, size=5.5, ha='left', zorder=3)
    return (x, y, w, h)


def class_diagram(path, size, classes, rels):
    """classes: {id: (x, y, w, name, attrs, ops, stereo)}; rels: [(a, b, kind, label, mult_a, mult_b)]
    kind: assoc | dep | gen | comp | agg | real."""
    c = Canvas(*size)
    boxes = {}
    for cid, (x, y, w, name, attrs, ops, stereo) in classes.items():
        boxes[cid] = class_box(c, x, y, w, name, attrs, ops, stereo, fc=FILL2 if stereo in ('service', 'utility') else FILL)
    for a, b, kind, label, ma, mb in rels:
        ax_, ay, aw, ah = boxes[a]
        bx, by, bw, bh = boxes[b]
        p1 = box_edge(ax_, ay, aw, ah, bx + bw / 2, by + bh / 2)
        p2 = box_edge(bx, by, bw, bh, ax_ + aw / 2, ay + ah / 2)
        head = {'assoc': 'open', 'dep': 'open', 'gen': 'triangle', 'real': 'triangle', 'comp': None, 'agg': None}[kind]
        c.line(*p1, *p2, dashed=kind in ('dep', 'real'), head=head, lw=0.8, color='#333')
        if kind in ('comp', 'agg'):
            c.arrow_head(p2[0], p2[1], p1[0], p1[1], 'diamond' if kind == 'comp' else 'odiamond', size=1.4)
        if label:
            c.text((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, label, size=5.4, color=MUTED, style='italic',
                   bbox=dict(fc='white', ec='none', pad=0.1))
        if ma:
            c.text(p1[0] + (2 if p2[0] >= p1[0] else -2), p1[1] + (2.4 if p2[1] >= p1[1] else -2.4), ma, size=5.4)
        if mb:
            c.text(p2[0] + (2 if p1[0] >= p2[0] else -2), p2[1] + (2.4 if p1[1] >= p2[1] else -2.4), mb, size=5.4)
    c.save(path)


# ------------------------------------------------------------------ component / deployment

def component(c, x, y, w, h, name, sub=None, fc=FILL):
    c.rect(x, y, w, h, fc=fc, round_=0.6, z=2)
    # UML component icon
    ix, iy = x + w - 6, y + 1.6
    c.rect(ix, iy, 4.4, 3.6, fc='white', lw=0.6, z=3)
    c.rect(ix - 0.9, iy + 0.6, 1.8, 0.8, fc='white', lw=0.6, z=4)
    c.rect(ix - 0.9, iy + 2.1, 1.8, 0.8, fc='white', lw=0.6, z=4)
    c.text(x + w / 2 - 2, y + (h / 2 if not sub else h / 2 - 1.8), name, size=6.4, weight='bold', zorder=4)
    if sub:
        c.text(x + w / 2 - 2, y + h / 2 + 2.2, sub, size=5.2, color=MUTED, zorder=4)
    return (x, y, w, h)


def package(c, x, y, w, h, name, fc='#FAFAFB', stereo=None):
    c.rect(x, y - 4, min(w * 0.45, len(name) * 1.4 + 8), 4, fc='#EDEDF0', lw=0.8, z=1)
    c.rect(x, y, w, h, fc=fc, lw=0.9, z=1)
    c.text(x + 2, y - 2, (f'«{stereo}» ' if stereo else '') + name, size=6.6, weight='bold', ha='left', zorder=2)


def node3d(c, x, y, w, h, name, stereo='device', fc='#F4F4F6'):
    d = 3
    c.ax.add_patch(Polygon([(x, y), (x + d, y - d), (x + w + d, y - d), (x + w, y)], closed=True, fc='#E2E2E7', ec=INK, lw=0.8, zorder=1))
    c.ax.add_patch(Polygon([(x + w, y), (x + w + d, y - d), (x + w + d, y + h - d), (x + w, y + h)], closed=True, fc='#D6D6DC', ec=INK, lw=0.8, zorder=1))
    c.rect(x, y, w, h, fc=fc, lw=0.9, z=1)
    c.text(x + w / 2, y + 3, f'«{stereo}»', size=5.6, style='italic', color=MUTED, zorder=2)
    c.text(x + w / 2, y + 6.6, name, size=7, weight='bold', zorder=2)


def artifact(c, x, y, w, h, name, fc='white'):
    c.ax.add_patch(Polygon([(x, y), (x + w - 2.4, y), (x + w, y + 2.4), (x + w, y + h), (x, y + h)], closed=True, fc=fc, ec=INK, lw=0.7, zorder=3))
    c.text(x + w / 2, y + 2.4, '«artifact»', size=4.8, style='italic', color=MUTED, zorder=4)
    c.text(x + w / 2, y + h / 2 + 1.4, name, size=5.8, weight='bold', zorder=4)


def connect(c, b1, b2, label=None, dashed=False, head='open', both=False, color='#333', loff=(0, -1.6)):
    x1, y1, w1, h1 = b1
    x2, y2, w2, h2 = b2
    p1 = box_edge(x1, y1, w1, h1, x2 + w2 / 2, y2 + h2 / 2)
    p2 = box_edge(x2, y2, w2, h2, x1 + w1 / 2, y1 + h1 / 2)
    c.line(*p1, *p2, dashed=dashed, head=head, color=color, lw=0.8)
    if both:
        c.arrow_head(p2[0], p2[1], p1[0], p1[1], head, color)
    if label:
        c.text((p1[0] + p2[0]) / 2 + loff[0], (p1[1] + p2[1]) / 2 + loff[1], label, size=5.4, color=MUTED,
               bbox=dict(fc='white', ec='none', pad=0.15), zorder=5)
