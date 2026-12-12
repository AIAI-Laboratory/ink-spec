"""Draw Figure 2 V3: QReST model architecture in classic human-drawn academic paper style.

Cloned from Figure 2 while keeping the exact 4-zone layout:
  1. Desaturated pastel fills + neutral charcoal/black strokes & ink + borderless soft zone washes
     (eliminating saturated multi-colored 'AI dashboard' styling, matching classic TikZ/Illustrator TKG figures).
  2. Decluttered micro-annotations (removed contrastive z_q, gate lambda_q / shifts delta_g subtext,
     redundant card footers 'fwd / rev sets', '1-hop role events', 'event timing', 'gap g_m', '[R]'/'[E]' chips,
     '(o)', 'v_{1:J}/attn', and 'S(q,o)/o_1..o_7').
"""
from pathlib import Path
import json
import math
import xml.etree.ElementTree as ET
import fitz

FONT_REG = fitz.Font("tiro")
FONT_BOLD = fitz.Font("tibo")


def _measure(msg: str, size: float, weight: str = "normal") -> float:
    font = FONT_BOLD if weight == "bold" else FONT_REG
    return float(font.text_length(msg, fontsize=size))


OUT = Path(__file__).resolve().parent
PDF_OUT = OUT.parents[2] / "pdf"

# Tight outer viewBox around actual ink (x: 4..646, y: 4..253.2)
VB_X, VB_Y, VB_W, VB_H = 3.5, 3.5, 643.0, 250.2

# Classic academic paper monochrome ink & uniform charcoal strokes
INK = '#141414'
STROKE = '#262626'
SUB_INK = '#3F4752'
SOFT_LINE = '#8C96A4'
WHITE = '#FFFFFF'

# Whisper-soft borderless zone washes (classic CENET / ACL / AAAI figure style)
ZONE_INPUT_BG = '#F3F6F9'
ZONE_A_BG = '#EEF5FA'
ZONE_B_BG = '#EFF7F3'
ZONE_C_BG = '#F6F3FA'

# Soft, desaturated pastel fills (all paired with clean dark STROKE borders & dark INK text)
BLUE_SOFT = '#ACC7F0'      # muted periwinkle blue (vectors / trapezoids / Exact bars)
BLUE_WASH = '#E1ECFB'      # very pale blue fill
GREEN_SOFT = '#9FD4B8'     # muted sage-mint green (vectors / Related bars)
GREEN_WASH = '#E0F2E8'     # very pale mint fill
SAND_SOFT = '#EED2AE'      # muted warm sand (relation encoder / time mod)
SAND_WASH = '#F9EFE0'      # very pale sand fill
ROSE_SOFT = '#F1BFC5'      # muted soft coral-pink (anchor node s)
ROSE_WASH = '#F9E6E8'      # very pale rose fill (Stage 1 box)
LAV_WASH = '#EAE4F7'       # very pale lavender fill (Stage 2 box)
LAV_TINY = '#F5F2FC'       # whisper lavender container
GRAY_SOFT = '#CBD3DC'      # muted cool gray (entity bar)
GRAY_WASH = '#ECEFF3'      # pale neutral gray (Unseen cells/bars)

S_HEAD, S_TITLE, S_TEXT, S_SMALL = 11.0, 9.4, 8.7, 8.1

svg = ET.Element(
    'svg', xmlns='http://www.w3.org/2000/svg',
    width=f'{VB_W:.1f}pt', height=f'{VB_H:.1f}pt',
    viewBox=f'{VB_X:.1f} {VB_Y:.1f} {VB_W:.1f} {VB_H:.1f}',
    role='img', fill=INK,
    attrib={
        'font-family': "Tinos, 'Times New Roman', Times, serif",
        'font-size': '8.7', 'data-spec': 'qrest-architecture-v8-fig2-v3', 'data-spec-version': '17',
    },
)
ET.SubElement(svg, 'title').text = 'Figure 2 (V3): QReST model architecture'
ET.SubElement(svg, 'desc').text = (
    'Model architecture of QReST: '
    '(a) Ordered Dyadic Transitions; (b) Multi-Scale Event Evidence; '
    '(c) Dual Scoring and Regime-Aware Calibration.'
)
panels, containers, nodes, edges = [], [], [], []


def add(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def rect(parent, x, y, w, h, fill=WHITE, stroke='none', radius=0, weight=.78, dash=None):
    attrs = {'stroke_dasharray': dash.replace(' ', ',')} if dash else {}
    return add(parent, 'rect', x=x, y=y, width=w, height=h, rx=radius, fill=fill,
               stroke=stroke, stroke_width=weight, **attrs)


def poly(parent, pts, fill=WHITE, stroke=STROKE, weight=.78):
    d = 'M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + ' Z'
    return add(parent, 'path', d=d, fill=fill, stroke=stroke, stroke_width=weight, stroke_linejoin='round')


def label(parent, msg, x, y, size=S_TEXT, weight='normal', color=INK, align='middle', style='normal'):
    attrs = {'font_style': style} if style != 'normal' else {}
    el = add(parent, 'text', x=x, y=y, font_size=size, font_weight=weight, fill=color, text_anchor=align, **attrs)
    el.text = msg
    return el


def mlabel(parent, parts, x, y, size=S_TEXT, weight='normal', color=INK, align='middle'):
    g = add(parent, 'g')
    items = []
    total_w = 0.0
    prev_kind = ''
    for text, kind in parts:
        if not text:
            continue
        fsize = size if not kind else .74 * size
        dy = {'': 0.0, 'sub': .27 * size, 'sup': -.35 * size}[kind]
        kern = 0.35 if (prev_kind and not kind and not text.startswith((' ', ',', ')', ']'))) else 0.0
        if kind == 'sub' and items and items[-1][0].endswith('L'):
            kern = -0.65
        elif kind == 'sub' and items and items[-1][0].endswith(('c', 'v', 'h')):
            kern = -0.35
        if text == ' ':
            total_w += 2.4
            items.append(('', fsize, dy, 2.4, 0.0))
            prev_kind = ''
            continue
        w = _measure(text, fsize, weight)
        items.append((text, fsize, dy, kern, w))
        total_w += kern + w
        prev_kind = kind
    if align == 'middle':
        cx = x - total_w / 2.0
    elif align == 'end':
        cx = x - total_w
    else:
        cx = float(x)
    for text, fsize, dy, kern, w in items:
        cx += kern
        if text:
            el = add(g, 'text', x=f'{cx:.2f}', y=f'{y + dy:.2f}', font_size=f'{fsize:.2f}',
                     font_weight=weight, fill=color, text_anchor='start')
            el.text = text
        cx += w
    return g


def line(parent, pts, color=STROKE, width=.82, arrow=False, dash=None):
    draw_pts = list(pts)
    head_poly = None
    if arrow and len(draw_pts) >= 2:
        (x0, y0), (x1, y1) = draw_pts[-2], draw_pts[-1]
        dx, dy = x1 - x0, y1 - y0
        seg_len = math.hypot(dx, dy)
        if seg_len > 1e-4:
            ux, uy = dx / seg_len, dy / seg_len
            px, py = -uy, ux
            hl = min(4.3, 0.55 * seg_len)
            hw = 2.1
            draw_pts[-1] = (x1 - ux * (hl * 0.72), y1 - uy * (hl * 0.72))
            head_poly = [
                (x1, y1),
                (x1 - ux * hl + px * hw, y1 - uy * hl + py * hw),
                (x1 - ux * hl - px * hw, y1 - uy * hl - py * hw),
            ]
    d = 'M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in draw_pts)
    attrs = {}
    if dash:
        attrs['stroke_dasharray'] = dash.replace(' ', ',')
    p = add(parent, 'path', d=d, fill='none', stroke=color, stroke_width=width,
            stroke_linejoin='round', stroke_linecap='round', **attrs)
    if head_poly is not None:
        s = ' '.join(f'{hx:.2f},{hy:.2f}' for hx, hy in head_poly)
        add(parent, 'polygon', points=s, fill=color, stroke='none')
    return p


def dot(parent, x, y, r, fill, stroke=STROKE, weight=.72):
    return add(parent, 'circle', cx=x, cy=y, r=r, fill=fill, stroke=stroke, stroke_width=weight)


def vec_bar(parent, x, y, w, h, n_circles, fill, stroke=STROKE, r=None):
    rect(parent, x, y, w, h, fill, stroke, 0, .75)
    rad = r if r is not None else min(h * .31, (w / (n_circles + .5)) * .36)
    step = w / (n_circles + .4)
    x0 = x + (w - (n_circles - 1) * step) / 2
    cy = y + h / 2
    for i in range(n_circles):
        dot(parent, x0 + i * step, cy, rad, WHITE, stroke, .6)


def trapezoid(parent, cx, cy, w_top, w_bot, h, fill, stroke=STROKE):
    pts = [
        (cx - w_top / 2, cy - h / 2), (cx + w_top / 2, cy - h / 2),
        (cx + w_bot / 2, cy + h / 2), (cx - w_bot / 2, cy + h / 2),
    ]
    return poly(parent, pts, fill, stroke, .78)


def plus(parent, x, y, color=STROKE, size=2.3, weight=.9):
    line(parent, [(x - size, y), (x + size, y)], color, weight)
    line(parent, [(x, y - size), (x, y + size)], color, weight)


def adder(parent, x, y, r=3.4):
    dot(parent, x, y, r, WHITE, STROKE, .82)
    plus(parent, x, y, STROKE, r * .48, .85)


def mul_circle(parent, x, y, r=3.2):
    dot(parent, x, y, r, WHITE, STROKE, .78)
    d = r * .42
    line(parent, [(x - d, y - d), (x + d, y + d)], STROKE, .78)
    line(parent, [(x - d, y + d), (x + d, y - d)], STROKE, .78)


def dots3(parent, cx, cy, step=2.6, r=.85, color=STROKE):
    for k in (-1, 0, 1):
        dot(parent, cx + k * step, cy, r, color, 'none', 0)


rect(svg, VB_X, VB_Y, VB_W, VB_H, WHITE)
frames = add(svg, 'g')
parts = add(svg, 'g')
wires = add(svg, 'g')


def zone(key, title, box, bg):
    g = add(frames, 'g', id=f'c:{key}-frame', data_kind='container', data_role='boundary', data_panel=key)
    x, y, w, h = box
    # Pure borderless soft pastel backdrop matching classic academic paper figures
    rect(g, x, y, w, h, bg, 'none', 0, 0)
    label(g, title, x + 7.5, y + 16.2, S_HEAD, 'bold', INK, 'start')
    panels.append(dict(id=key, label=title, axis='stages', order=len(panels)))
    containers.append(dict(id=f'{key}-frame', label=title, kind='panel', role='boundary', panel=key,
                           title_position='top-left'))


def card(key, title, panel, box, note, fill=WHITE, stroke=STROKE, role='novel', radius=0, weight=.78):
    g = add(parts, 'g', id=f'n:{key}', data_kind='node', data_role=role, data_panel=panel,
            data_parent=f'{panel}-frame')
    ET.SubElement(g, 'desc').text = note
    if fill:
        rect(g, *box, fill, stroke, radius, weight)
    nodes.append({'id': key, 'label': title, 'kind': 'module', 'role': role, 'panel': panel,
                  'parent': f'{panel}-frame', 'notes': note, 'x-box': list(box)})
    return g


def connect(key, src, dst, pts, width=.85):
    g = add(wires, 'g', id=f'e:{key}', data_kind='edge', data_from=src, data_to=dst, data_edge_kind='data')
    line(g, pts, STROKE, width, arrow=True)
    edges.append({'id': key, 'from': src, 'to': dst, 'kind': 'data', 'head': 'filled', 'style': 'solid',
                  'route': 'straight' if len(pts) == 2 else 'orthogonal', 'weight': 'normal'})
    return g


# ==============================================================================
# 4 ARCHITECTURAL ZONES (exact same layout)
# ==============================================================================
zone('input', 'Query & History', (4, 4, 114, 244), ZONE_INPUT_BG)
zone('dyadic', '(a)  Ordered Dyadic Transitions', (128, 4, 292, 113), ZONE_A_BG)
zone('evidence', '(b)  Multi-Scale Event Evidence', (128, 124, 292, 124), ZONE_B_BG)
zone('output', '(c)  Dual Scoring & Regime Calibration', (432, 4, 214, 244), ZONE_C_BG)

# ==============================================================================
# ZONE 1: QUERY & CAUSAL PREFIX (x=4..118, inner x=10..112, w=102, center=61)
# ==============================================================================
LXC = 61

# 1. Query card (decluttered: removed trailing '(o)')
q = card('query', 'Query', 'input', (10, 27, 102, 23),
         'Directional query (s, r, ?, t).', WHITE, STROKE, 'external')
label(q, 'Query', 14.5, 41.8, S_TITLE, 'bold', INK, 'start')
dot(q, 58.0, 38.6, 5.2, ROSE_SOFT, STROKE, .75)
label(q, 's', 58.0, 41.4, 8.6, 'normal', INK, style='normal')
line(q, [(63.8, 38.6), (86.2, 38.6)], STROKE, .82, arrow=True)
label(q, 'r, t', 75.0, 33.4, 8.1, 'normal', INK, style='normal')
dot(q, 93.5, 38.6, 5.2, WHITE, STROKE, .75)
label(q, '?', 93.5, 41.7, 8.7, 'normal', INK)

connect('query-history', 'query', 'history', [(LXC, 50), (LXC, 56)])

# 2. Strict-Prefix Snapshots (< t): G_1 ... G_{<t} (clean graph snapshots like reference figure)
hist = card('history', 'Prefix (< t)', 'input', (10, 56, 102, 79),
            'Strict causal TKG prefix snapshots G_1 ... G_{<t}.', WHITE, STROKE, 'external')
art = add(hist, 'g', data_symbol='strict-prefix-snapshots')
label(hist, 'History (< t)', LXC, 68.5, S_TITLE, 'bold', INK)

# Snapshot G_1
rect(art, 14.0, 75.0, 41.0, 53.5, WHITE, STROKE, 0, .65)
rect(art, 37.5, 79.0, 14.2, 45.5, 'none', SUB_INK, 0, .6, '2.2 1.5')
dot(art, 23.2, 101.5, 4.9, ROSE_SOFT, STROKE, .72)
label(art, 's', 23.2, 104.2, 8.3, 'normal', INK, style='normal')
for ny, fill_c in [(86, BLUE_SOFT), (101.5, GREEN_SOFT), (117, BLUE_SOFT)]:
    dot(art, 44.6, ny, 3.6, fill_c, STROKE, .65)
    line(art, [(28.3, 101.5), (40.5, ny)], STROKE, .72, arrow=True)
mlabel(art, [('G', ''), ('1', 'sub')], 23.5, 124.8, 8.6, 'normal', INK)

dots3(art, 61, 101.5, 2.3, .85, STROKE)

# Snapshot G_{<t}
rect(art, 67.0, 75.0, 41.0, 53.5, WHITE, STROKE, 0, .65)
rect(art, 90.5, 79.0, 14.2, 45.5, 'none', SUB_INK, 0, .6, '2.2 1.5')
dot(art, 76.2, 101.5, 4.9, ROSE_SOFT, STROKE, .72)
label(art, 's', 76.2, 104.2, 8.3, 'normal', INK, style='normal')
for ny, fill_c, rev in [(86, GREEN_SOFT, True), (101.5, BLUE_SOFT, False), (117, GREEN_SOFT, False)]:
    dot(art, 97.6, ny, 3.6, fill_c, STROKE, .65)
    if rev:
        line(art, [(93.8, ny), (81.3, 99.3)], STROKE, .75, arrow=True)
    else:
        line(art, [(81.3, 101.5), (93.5, ny)], STROKE, .72, arrow=True)
mlabel(art, [('G', ''), ('<t', 'sub')], 78.0, 124.8, 8.6, 'normal', INK)

# 3. Relation Encoder card (decluttered: removed [R] badge, tiny pixel grids, and ±Δ)
rel = card('relation', 'Relation encoder', 'input', (10, 142, 102, 70),
           'Relation self-attention and directional encoder producing R^(0) and R^(1).',
           WHITE, STROKE, 'novel')
art = add(rel, 'g', data_symbol='relation-self-attention')
label(rel, 'Relation Encoder', LXC, 154.0, S_TITLE, 'bold', INK)
trapezoid(art, LXC, 171.0, 82, 58, 17.5, SAND_WASH, STROKE)
label(art, 'Self-Attention', LXC, 174.0, 8.3, 'normal', INK, style='normal')
line(art, [(45, 179.8), (32, 189.0)], STROKE, .78, arrow=True)
line(art, [(77, 179.8), (90, 189.0)], STROKE, .78, arrow=True)
vec_bar(art, 16, 189.8, 31, 8.6, 3, SAND_SOFT, STROKE)
vec_bar(art, 75, 189.8, 31, 8.6, 3, SAND_SOFT, STROKE)
mlabel(rel, [('R', ''), ('(0)', 'sup')], 31.5, 208.0, 8.5, 'normal', INK)
mlabel(rel, [('R', ''), ('(1)', 'sup')], 90.5, 208.0, 8.5, 'normal', INK)

# 4. Entities card (decluttered: removed [E] badge)
ent = card('lookups', 'Entities', 'input', (10, 219, 102, 21),
           'Shared entity embeddings with role adaptation.', WHITE, STROKE, 'novel')
vec_bar(ent, 17.0, 225.2, 30, 8.6, 3, GRAY_SOFT, STROKE)
label(ent, 'Entities', 56.0, 232.8, S_TITLE, 'bold', INK, 'start')

# Shared embedding buses (clean neutral dashed lines)
rel_bus = add(wires, 'g', id='e:rel-shared', data_kind='edge', data_from='relation', data_to='evidence', data_edge_kind='data')
line(rel_bus, [(112, 177), (128, 177)], SUB_INK, .8, arrow=True, dash='3.4 2.3')
line(rel_bus, [(120, 177), (120, 102), (128, 102)], SUB_INK, .8, arrow=True, dash='3.4 2.3')
dot(rel_bus, 120, 177, 1.3, SUB_INK, 'none', 0)

ent_bus = add(wires, 'g', id='e:ent-shared', data_kind='edge', data_from='lookups', data_to='output', data_edge_kind='data')
line(ent_bus, [(61, 240), (61, 251.8), (547, 251.8), (547, 248)], SUB_INK, .8, arrow=True, dash='3.4 2.3')
line(ent_bus, [(274, 251.8), (274, 248)], SUB_INK, .8, arrow=True, dash='3.4 2.3')
dot(ent_bus, 274, 251.8, 1.3, SUB_INK, 'none', 0)

# ==============================================================================
# ZONE (a): ORDERED DYADIC TRANSITIONS (x=128..420, w=292)
# ==============================================================================
YA0, YA1 = 27, 110
YAM = 68.5
S_TITLE_A = 9.3

connect('history-snapshots', 'history', 'snapshots', [(112, 80), (122, 80), (122, YAM), (133, YAM)], .88)

# A1. Pair Snapshots (decluttered: removed 'gap g_m' bracket clutter; clean centered τ_1..τ_4)
snap = card('snapshots', 'Pair snapshots', 'dyadic', (133, YA0, 66, YA1 - YA0),
            'Synchronized forward and reverse pair snapshots tau_1..tau_4.')
art = add(snap, 'g', data_symbol='pair-snapshots')
label(snap, 'Pair Snapshots', 166, 39.0, S_TITLE_A, 'bold', INK)
for i, (top_on, bot_on) in enumerate(((1, 0), (1, 1), (1, 1))):
    sx = (138, 155.5, 180.5)[i]
    if i == 2:
        dots3(art, 174.8, 67.0, 2.0, .78, STROKE)
    rect(art, sx, 47.0, 13.4, 39.0, BLUE_WASH if i >= 1 else '#F8FAFC', STROKE, 0, .65)
    rect(art, sx + 2.0, 51.0, 9.4, 13.0, BLUE_SOFT if top_on else WHITE, STROKE, 0, .6)
    dot(art, sx + 6.7, 57.5, 2.1, WHITE, STROKE, .5)
    rect(art, sx + 2.0, 68.5, 9.4, 13.0, GREEN_SOFT if bot_on else WHITE, STROKE, 0, .6)
    dot(art, sx + 6.7, 75.0, 2.1, WHITE, STROKE, .5)
    t_str = ('1', '2', '4')[i]
    mlabel(art, [('τ', ''), (t_str, 'sub')], sx + 6.7, 99.5, 8.7, 'normal', INK)

connect('snapshots-pool', 'snapshots', 'pool', [(199, YAM), (205.5, YAM)])

# A2. Query Pooling (decluttered: removed 'fwd / rev sets' footer)
pool = card('pool', 'Query pool', 'dyadic', (205.5, YA0, 64, YA1 - YA0),
            'Query-conditioned snapshot pooling producing forward/reverse vectors x^f, x^b.')
art = add(pool, 'g', data_symbol='relation-pooling-encoder')
label(pool, 'Query Pooling', 237.5, 39.0, S_TITLE_A, 'bold', INK)
trapezoid(art, 237.5, 57.5, 52, 38, 17.0, BLUE_WASH, STROKE)
label(art, 'Attn Pool', 237.5, 60.5, 8.3, 'normal', INK, style='normal')
line(art, [(222.0, 66.0), (222.0, 74.5)], STROKE, .8, arrow=True)
line(art, [(253.0, 66.0), (253.0, 90.5)], STROKE, .8, arrow=True)
vec_bar(art, 210.0, 75.0, 25, 8.8, 2, BLUE_SOFT, STROKE)
mlabel(pool, [('x', ''), ('f', 'sup')], 238.5, 82.5, 8.9, 'normal', INK, align='start')
vec_bar(art, 240.0, 91.0, 25, 8.8, 2, GREEN_SOFT, STROKE)
mlabel(pool, [('x', ''), ('b', 'sup')], 236.5, 98.5, 8.9, 'normal', INK, align='end')

connect('pool-compose', 'pool', 'compose', [(269.5, YAM), (276, YAM)])

# A3. Transition (with stacked ×J indicator)
stack = add(parts, 'g', id='a:compose-stack', data_kind='annotation')
for k in (2, 1):
    rect(stack, 276 + 1.4 * k, YA0 - 2.0 * k, 62, YA1 - YA0, WHITE, SOFT_LINE, 0, .55)
label(stack, '×J', 341.8, 20.2, 8.5, 'bold', SUB_INK, 'end')
comp = card('compose', 'Transition', 'dyadic', (276, YA0, 62, YA1 - YA0),
            'Before/after interaction and gap modulation.')
art = add(comp, 'g', data_symbol='transition-composer')
label(comp, 'Transition', 307, 39.0, S_TITLE_A, 'bold', INK)
vec_bar(art, 281.0, 47.0, 20.5, 8.4, 2, BLUE_SOFT, STROKE)
mul_circle(art, 307, 51.2, 3.1)
vec_bar(art, 312.5, 47.0, 20.5, 8.4, 2, GREEN_SOFT, STROKE)
line(art, [(307, 55.8), (307, 63.5)], STROKE, .78, arrow=True)
rect(art, 280.5, 64.0, 53, 16.0, SAND_WASH, STROKE, 0, .75)
label(art, 'Gap Mod.', 307, 74.8, 8.3, 'normal', INK, style='normal')
line(art, [(307, 80.0), (307, 87.8)], STROKE, .78, arrow=True)
vec_bar(art, 285, 88.2, 44, 9.0, 4, BLUE_SOFT, STROKE)

connect('compose-causal', 'compose', 'causal', [(338.0, YAM), (344.5, YAM)])

# A4. Causal Readout (decluttered: removed 'v_{1:J}' and 'attn' micro-labels above matrix)
causal = card('causal', 'Causal readout', 'dyadic', (344.5, YA0, 70.5, YA1 - YA0),
              'Causal attention readout producing dyadic context c_tr.')
art = add(causal, 'g', data_symbol='causal-attention-readout')
label(causal, 'Causal Readout', 379.75, 39.0, S_TITLE_A, 'bold', INK)
for r in range(4):
    for col in range(4):
        active = col <= r
        fill = WHITE if not active else ('#7DA7E8' if r == 3 else (BLUE_SOFT if col == r else BLUE_WASH))
        rect(art, 353.5 + 8.6 * col, 47.0 + 7.2 * r, 7.6, 6.2, fill, STROKE if active else '#BAC4D0', 0, .55)
    w_bar = (6.0, 8.8, 11.8, 15.2)[r]
    rect(art, 391.5, 48.3 + 7.2 * r, w_bar, 3.8, '#7DA7E8' if r == 3 else BLUE_SOFT, STROKE, 0, .45)
line(art, [(379.75, 76.5), (379.75, 83.2)], STROKE, .8, arrow=True)
vec_bar(art, 355.75, 83.8, 48, 9.0, 4, BLUE_SOFT, STROKE)
mlabel(causal, [('Context c', ''), ('tr', 'sub')], 379.75, 104.5, 8.6, 'normal', INK)

# ==============================================================================
# ZONE (b): MULTI-SCALE EVENT EVIDENCE (x=128..420, w=292)
# ==============================================================================
YB0, YB1 = 151, 211
BW = 88
boxes = [
    ('kernel', 'Temporal kernels', 134),
    ('profile', 'Role-event vectors', 230),
    ('exact', 'Exact recurrence', 326),
]

fan_g = connect(
    'history-evidence', 'history', 'exact',
    [(112, 114), (122, 114), (122, 145), (370, 145), (370, YB0)], .88,
)
edges[-1]['x-fanout'] = ['kernel', 'profile', 'exact']
for fx in (178, 274):
    line(fan_g, [(fx, 145), (fx, YB0)], STROKE, .88, arrow=True)
    dot(fan_g, fx, 145, 1.4, STROKE, 'none', 0)

# B1. Temporal Kernels (decluttered: removed corner 'Δt', muted sage Gaussian curves)
kern = card('kernel', 'Temporal kernels', 'evidence', (134, YB0, BW, YB1 - YB0),
            'Multi-scale log-time Gaussian kernels.')
art = add(kern, 'g', data_symbol='temporal-kernel')
label(kern, 'Temporal Kernels', 178, 163.5, 9.35, 'bold', INK)
for r, name in enumerate(('fwd', 'rev')):
    mlabel(art, [('κ', ''), (name, 'sub')], 138.5, 181.5 + 12.5 * r, 8.5, 'normal', INK, align='start')
for i, fill_c in enumerate(['#EEF7F2', '#E2F2E9', '#D3EBDD', GREEN_SOFT]):
    mu = .15 + .23 * i
    pts = [(164 + k * 52 / 30, 201.0 - 25.0 * math.exp(-.5 * ((k / 30 - mu) / .115) ** 2)) for k in range(31)]
    poly(art, [(164, 201.0)] + pts + [(216, 201.0)], fill_c, 'none', 0)
    line(art, pts, '#3A6B52', .85)
line(art, [(163, 201.0), (217, 201.0)], STROKE, .75)

# B2. Role-Event Vectors (decluttered: removed redundant '1-hop role events' footer)
prof = card('profile', 'Role-event vectors', 'evidence', (230, YB0, BW, YB1 - YB0),
            '1-hop role-event occurrence vectors with smooth asinh saturation.')
art = add(prof, 'g', data_symbol='role-event-asinh')
label(prof, 'Role-Event Vectors', 274, 163.5, 9.3, 'bold', INK)
dot(art, 255, 187, 4.3, GREEN_WASH, STROKE, .75)
label(art, 'x', 255, 189.6, 8.0, 'normal', INK, style='normal')
for ny, rev in [(174.5, False), (187.0, True), (199.5, False)]:
    dot(art, 238.2, ny, 2.6, GREEN_SOFT if not rev else BLUE_SOFT, STROKE, .55)
    if rev:
        line(art, [(250.4, 187), (241.4, ny)], STROKE, .72, arrow=True)
    else:
        line(art, [(241.2, ny), (250.4, 187)], STROKE, .72, arrow=True)
line(art, [(261.5, 187), (271.5, 187)], STROKE, .78, arrow=True)
line(art, [(275, 201.0), (311, 201.0)], STROKE, .75)
line(art, [(275, 201.0), (275, 173.0)], STROKE, .75)
lin_pts = [(275 + 23 * u, 201.0 - 25.5 * u) for u in (0.0, 0.5, 1.0)]
line(art, lin_pts, SOFT_LINE, .65, dash='2.0 1.4')
asinh_pts = [(275 + 35 * (k / 24), 201.0 - 10.4 * math.asinh(4.2 * (k / 24))) for k in range(25)]
poly(art, [(275, 201.0)] + asinh_pts + [(310, 201.0)], GREEN_WASH, 'none', 0)
line(art, asinh_pts, '#3A6B52', 1.05)

# B3. Exact Recurrence (decluttered: removed redundant 'event timing' footer)
exact = card('exact', 'Exact recurrence', 'evidence', (326, YB0, BW, YB1 - YB0),
             'Multi-timestamp exact recurrence.')
art = add(exact, 'g', data_symbol='fourier-exact-recurrence')
label(exact, 'Exact Recurrence', 370, 163.5, 9.35, 'bold', INK)
f_pts = [
    (335 + k * 69 / 36, 189.0 - 7.8 * math.sin(2 * math.pi * (1.8 * (k / 36) + .08)) * math.exp(-.35 * (k / 36)))
    for k in range(37)
]
line(art, f_pts, '#568B70', .9)
for x, yh in [(340, 176.5), (355, 180.0), (371, 175.5), (386, 181.0), (400, 174.5)]:
    line(art, [(x, 201.0), (x, yh)], STROKE, .8)
    dot(art, x, yh, 2.3, GREEN_SOFT, STROKE, .6)
line(art, [(333.5, 201.0), (406.5, 201.0)], STROKE, .75)

# Bottom fusion bus: clean pastel vector bars -> Fuse
bonus = card('bonus', 'Fusion gate', 'evidence', (134, 217, 282, 27),
             'Query-conditioned context fusion.', None, 'none')
art = add(bonus, 'g', data_symbol='fusion-gate-vectors')
bar_cxs = (178, 274, 350)
bus_y = 236.5
for i, ((key, _, _), cx) in enumerate(zip(boxes, bar_cxs)):
    connect(f'{key}-bonus', key, 'bonus', [(cx, YB1), (cx, 218.2)], .82)
    vec_bar(art, cx - 16.0, 218.5, 32, 8.4, 3, GREEN_SOFT, STROKE)
    line(art, [(cx, 226.9), (cx, bus_y)], STROKE, .85)
    if i > 0:
        dot(art, cx, bus_y, 1.4, STROKE, 'none', 0)
line(art, [(bar_cxs[0], bus_y), (373.5, bus_y)], STROKE, .88, arrow=True)
rect(art, 374, 229.3, 42, 14.4, GREEN_WASH, STROKE, 0, .78)
label(art, 'Fusion', 395, 239.3, 8.4, 'normal', INK, style='normal')

# ==============================================================================
# ZONE (c): DUAL SCORING & REGIME CALIBRATION (x=432..646, w=214)
# ==============================================================================
XC = 547

# C1. Dual-Branch Scoring card
score = card('score', 'Dual-Branch Scoring', 'output', (456, 27, 182, 64),
             'Complementary Evidence Branch (p_0) and Transition Branch (p_1).')
art = add(score, 'g', data_symbol='dual-scoring-branches')
label(score, 'Dual-Branch Scoring', XC, 39.0, 9.5, 'bold', INK)

connect('context-score', 'causal', 'score', [(415, 53.5), (456, 53.5)], .9)
connect('bonus-branch-logits', 'bonus', 'score', [(416, bus_y), (426, bus_y), (426, 68), (456, 68)], .9)

branch_specs = [
    (502.5, 'Evidence Branch', '0', GREEN_SOFT, GREEN_WASH),
    (591.5, 'Transition Branch', '1', BLUE_SOFT, BLUE_WASH),
]
for x, title_s, idx_s, fill_c, bg_c in branch_specs:
    rect(art, x - 40.5, 44.0, 81.0, 16.5, bg_c, STROKE, 0, .75)
    label(art, title_s, x, 55.0, 8.3, 'normal', INK, style='normal')
    line(art, [(x, 60.5), (x, 67.0)], STROKE, .78, arrow=True)
    vec_bar(art, x - 25.0, 67.3, 32.0, 8.8, 3, fill_c, STROKE)
    mlabel(art, [('p', ''), (idx_s, 'sub')], x + 10.5, 75.0, 9.0, 'normal', INK, align='start')

# Symmetric merge bar exiting left -> ⊕
line(art, [(456, 84.3), (591.5, 84.3)], STROKE, .82)
line(art, [(502.5, 76.1), (502.5, 84.3)], STROKE, .82)
line(art, [(591.5, 76.1), (591.5, 84.3)], STROKE, .82)
dot(art, 502.5, 84.3, 1.35, STROKE, 'none', 0)

# C2. Regime-Aware Calibration card (decluttered: removed 'contrastive z_q' & 'gate lambda_q, shifts delta_g')
calibrator = card(
    'calibration', 'Regime-Aware Calibration', 'output', (456, 99, 182, 77),
    'Stage-1 Query Encoder and Stage-2 Frozen-Backbone Regime Calibrator producing Regime Shifts.',
)
art = add(calibrator, 'g', data_symbol='regime-aware-calibration')
label(calibrator, 'Regime-Aware Calibration', XC, 110.5, 9.5, 'bold', INK)

# Stage 1 (left) | dashed divider | Stage 2 (Frozen Backbone) (right)
label(art, 'Stage 1', 495.0, 121.5, 8.0, 'normal', SUB_INK)
rect(art, 461.5, 125.0, 67.0, 21.0, ROSE_WASH, STROKE, 0, .75)
label(art, 'Query Encoder', 495.0, 138.3, 8.4, 'normal', INK, style='normal')

line(art, [(534.5, 115.0), (534.5, 148.0)], SOFT_LINE, .68, dash='2.2 1.5')
line(art, [(528.5, 135.5), (540.5, 135.5)], STROKE, .82, arrow=True)

label(art, 'Stage 2 (Frozen Backbone)', 586.0, 121.5, 7.75, 'normal', SUB_INK)
rect(art, 540.5, 125.0, 91.0, 21.0, LAV_WASH, STROKE, 0, .75)
label(art, 'Regime Calibrator', 586.0, 138.3, 8.4, 'normal', INK, style='normal')

# Arrow down from Stage-2 Regime Calibrator -> Regime Shifts strip [U|E|R|U|E|R|U]
line(art, [(586.0, 146.0), (586.0, 152.8)], STROKE, .82, arrow=True)

GROUP_FILLS = {
    'E': (BLUE_SOFT, BLUE_WASH),
    'R': (GREEN_SOFT, GREEN_WASH),
    'U': (GRAY_WASH, GRAY_WASH),
}
groups = ('U', 'E', 'R', 'U', 'E', 'R', 'U')
mask_x, cell_step = 518.5, 15.6

rect(art, 461.5, 153.2, 170.0, 18.8, LAV_TINY, STROKE, 0, .72)
label(art, 'Regime Shifts', 489.5, 165.4, 8.0, 'normal', INK)
for i, group in enumerate(groups):
    x = mask_x + i * cell_step
    _, pale_c = GROUP_FILLS[group]
    rect(art, x, 155.8, cell_step, 13.6, pale_c, STROKE, 0, .6)
    label(art, group, x + cell_step / 2, 165.4, 8.3, 'bold' if group != 'U' else 'normal', INK)
rect(art, mask_x, 155.8, cell_step * len(groups), 13.6, 'none', STROKE, 0, .78)

# Two-input ⊕ combiner
connect('scores-bypass', 'score', 'distribution', [(456, 84.3), (448.5, 84.3), (448.5, 185), (XC - 3.6, 185)], .85)
mlabel(wires, [('p', ''), ('0,1', 'sub')], 440.5, 140, 8.7, 'normal', INK)
line(wires, [(XC, 176), (XC, 181.6)], STROKE, .85)
adder(wires, XC, 185, 3.3)
connect('calibration-distribution', 'calibration', 'distribution', [(XC, 188.4), (XC, 194)], .88)

# C3. Calibrated Scores card (decluttered like 'Final Entity Distribution' in reference figure)
dist = card('distribution', 'Calibrated scores', 'output', (456, 194, 182, 48),
            'Order-preserving regime-calibrated entity scores.',
            WHITE, STROKE, 'external', 0, .82)
art = add(dist, 'g', data_symbol='entity-probability-bars')
label(art, 'Calibrated', 484.5, 215.0, 8.8, 'bold', INK)
label(art, 'Scores', 484.5, 226.5, 8.8, 'bold', INK)

probabilities = (.08, .28, .18, .09, .35, .21, .08)
baseline = 234.5
line(art, [(512, baseline), (631, baseline)], STROKE, .78)
for i, (prob, group) in enumerate(zip(probabilities, groups)):
    fill_c, pale_c = GROUP_FILLS[group]
    bw = 12.2
    bx = mask_x + i * cell_step + (cell_step - bw) / 2
    h_tot = prob * 96
    rect(art, bx, baseline - h_tot, bw, h_tot, fill_c if group != 'U' else pale_c, STROKE, 0, .62)

caption = (
    'Architecture of QReST for directional TKG forecasting over strict causal history (< t): '
    '(a) Ordered Dyadic Transitions, (b) Multi-Scale Event Evidence, and '
    '(c) Dual-Branch Scoring with Stage-2 Regime-Aware Calibration (Frozen Backbone).'
)
spec = {
    'meta': {
        'id': 'qrest-architecture-v8-fig2-v3', 'title': 'Figure 2 (V3): QReST architecture',
        'width_pt': VB_W, 'max_height_pt': VB_H, 'version': 17, 'caption_draft': caption,
    },
    'panels': panels, 'containers': containers, 'nodes': nodes, 'edges': edges, 'annotations': [],
}

ET.indent(svg, space='  ')
for t in svg.iter('text'):
    if len(t):
        if t.text is not None and not t.text.strip():
            t.text = None
        for c in t:
            c.tail = None

OUT.mkdir(parents=True, exist_ok=True)
PDF_OUT.mkdir(parents=True, exist_ok=True)
svg_path = OUT / 'fig.svg'
ET.ElementTree(svg).write(svg_path, encoding='utf-8', xml_declaration=True)
(OUT / 'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n')
(OUT / 'caption.txt').write_text(caption + '\n')

fig_svg = PDF_OUT / 'Figure_2_V3.svg'
fig_pdf = PDF_OUT / 'Figure_2_V3.pdf'
fig_png = PDF_OUT / 'Figure_2_V3.png'
fig_svg.write_bytes(svg_path.read_bytes())

svg_doc = fitz.open(str(svg_path))
pdf_bytes = svg_doc.convert_to_pdf()
fig_pdf.write_bytes(pdf_bytes)
pdf_doc = fitz.open('pdf', pdf_bytes)
pix = pdf_doc[0].get_pixmap(dpi=320, alpha=False)
pix.save(str(fig_png))
print('wrote', fig_svg, fig_pdf, fig_png)
