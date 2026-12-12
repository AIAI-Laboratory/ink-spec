"""Dựng lại hình aaai25-0067_fig1 dưới dạng SVG có thể chỉnh sửa.

Multiple Purchase Chains with Negative Transfer Elimination for Multi-Behavior Recommendation

Chỉnh sửa nhanh:
  * CANVAS  — kích thước trang và viewBox (đơn vị pt như bản PDF gốc).
  * PALETTE — toàn bộ màu tô / màu nét; đổi một mã màu sẽ đổi mọi phần tử dùng nó.
  * FONTS   — họ font của các khối chữ.
  * LABELS  — nội dung từng dòng chữ theo thứ tự đọc. Khi đổi độ dài một nhãn,
              vị trí từng ký tự được bỏ và chữ được đặt từ điểm đầu dòng.
  * build() — các khối, đường nối, ký hiệu và chữ theo đúng thứ tự chồng lớp.
              Hình học giữ nguyên toạ độ, transform và vùng cắt (clipPath) của hình gốc.
  * assets/ — chỉ những vùng hình gốc vốn là ảnh raster (ảnh chụp, render, heatmap...).

Chạy:  python3 draw.py   ->  fig.svg, fig.pdf, fig.png
        Renderer ưu tiên: Chrome/Chromium qua playwright (khớp bản in nhất), sau đó rsvg-convert,
        cairosvg, pymupdf. Bản giao kèm theo được render bằng Chrome.
"""
from pathlib import Path
import base64
import re
import xml.etree.ElementTree as ET

OUT = Path(__file__).resolve().parent
PNG_DPI = 300

CANVAS = {
    'width': '384.47999',
    'height': '228.48001',
    'viewBox': '0 0 384.47999 228.48001',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#4874cb',
    'c03': '#325395',
    'c04': '#fee695',
    'c05': '#7f7f7f',
    'c06': '#588e31',
    'c07': '#000000',
    'c08': '#2e54a1',
    'c09': '#c81d31',
    'c10': '#c65f10',
    'c11': '#f8cdac',
    'c12': '#bfbfbf',
    'c13': '#91ace0',
    'c14': '#e02e4b',
    'c15': '#f5b482',
    'c16': '#b6c7ea',
    'c17': '#d9d9d9',
    'c18': '#a6a6a6',
    'c19': '#ef949e',
    'c20': '#afabab',
    'c21': '#4c79cc',
    'c22': '#f5b7bf',
    'c23': '#3869c4',
    'c24': '#fadbdf',
}
P = PALETTE

FONTS = {
    'f01': "MicrosoftYaHei-Bold, MicrosoftYaHei, 'Microsoft Ya Hei', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: YWSWBG+MicrosoftYaHei-Bold, sans-serif
    'f02': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: ESHXQI+TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f03': "sans, Georgia, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: serif
    'f04': "Arial-BoldMT, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: CWLLTB+Arial-BoldMT, Helvetica, Arial, sans-serif
    'f05': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: DCWGQU+CambriaMath, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Negative Graphs ',
    't0002': 'Construction',
    't0003': 'Initialization Module',
    't0004': 'H Graph',
    't0005': ' ',
    't0006': 'K Graph',
    't0007': ' ',
    't0008': 'P Graph',
    't0009': ' ',
    't0010': 'V Graph',
    't0011': ' ',
    't0012': 'Interaction Graphs',
    't0013': 'K/H Graph',
    't0014': ' ',
    't0015': 'H Graph',
    't0016': ' ',
    't0017': 'K Graph',
    't0018': ' ',
    't0019': 'e.g., Negative Graph for K in BT Module (e.g., ...h->k...)',
    't0020': 'H GCN',
    't0021': 'h',
    't0022': 'e',
    't0023': 'K GCN',
    't0024': 'P GCN',
    't0025': 'v',
    't0026': 'e',
    't0027': 'V GCN',
    't0028': 'k',
    't0029': 'e',
    't0030': 'p',
    't0031': 'e',
    't0032': 'Behavior-Transfer Module :',
    't0033': ' BT Module(e.g., ...h->k...)',
    't0034': 'K GCN',
    't0035': '  K/H GCN',
    't0036': 'h',
    't0037': 'e',
    't0038': '→•',
    't0039': '→•',
    't0040': '(',
    't0041': '(',
    't0042': ')',
    't0043': ')',
    't0044': '0',
    't0045': 'kh',
    't0046': 'e',
    't0047': '→',
    't0048': '→',
    't0049': 'k',
    't0050': 'h',
    't0051': 'e',
    't0052': '→',
    't0053': '→',
    't0054': '+→',
    't0055': '+→',
    't0056': 'k,',
    't0057': 'h',
    't0058': 'e',
    't0059': '−→',
    't0060': '−→',
    't0061': ',',
    't0062': 'kh',
    't0063': 'e',
    't0064': 'BT Module',
    't0065': 'Multiple Purchase Chain',
    't0066': 'PC1:',
    't0067': 'PC2:',
    't0068': 'PCn:',
    't0069': 'BT Module',
    't0070': 'BT Module',
    't0071': 'v',
    't0072': 'e',
    't0073': 'v',
    't0074': 'e',
    't0075': 'v',
    't0076': 'e',
    't0077': 'h',
    't0078': 'e',
    't0079': '→•',
    't0080': '→•',
    't0081': 'k',
    't0082': 'h',
    't0083': 'e',
    't0084': '→',
    't0085': '→',
    't0086': 'p',
    't0087': 'e',
    't0088': '→•',
    't0089': '→•',
    't0090': 'k',
    't0091': 'v',
    't0092': 'e',
    't0093': '→',
    't0094': '→',
    't0095': 'p',
    't0096': 'v',
    't0097': 'e',
    't0098': '→',
    't0099': '→',
    't0100': 'p',
    't0101': 'k',
    't0102': 'e',
    't0103': '→',
    't0104': '→',
    't0105': 'k',
    't0106': 'h',
    't0107': 'e',
    't0108': '→',
    't0109': '→',
    't0110': 'k',
    't0111': 'g',
    't0112': 'Aggregate(e.g., k )',
    't0113': 'Joint Learning Modul',
    't0114': 'e',
    't0115': 'BT Module',
    't0116': 'v',
    't0117': 'g',
    't0118': 'p',
    't0119': 'g',
    't0120': 'k',
    't0121': 'g',
    't0122': 'h',
    't0123': 'g',
    't0124': 'ℒ',
    't0125': 'ℎ',
    't0126': 'ℒ',
    't0127': '𝑣',
    't0128': 'ℒ',
    't0129': '𝑘',
    't0130': 'ℒ',
    't0131': '𝑝',
    't0132': 'kv',
    't0133': 'e',
    't0134': '→',
    't0135': '→',
    't0136': 'k',
    't0137': 'e',
}
L = LABELS

_MIME = {'png': 'png', 'jpg': 'jpeg', 'jpeg': 'jpeg', 'gif': 'gif', 'svg': 'svg+xml', 'webp': 'webp'}


def IMG(name):
    """Nhúng một ảnh raster từ assets/ (đúng các vùng ảnh của hình gốc)."""
    data = (OUT / 'assets' / name).read_bytes()
    return f'data:image/{_MIME[name.rsplit(".", 1)[1]]};base64,' + base64.b64encode(data).decode()


def E(parent, tag, attrs, text=None, pre=None):
    el = ET.SubElement(parent, tag, attrs)
    if text is not None:
        el.text = text
    if pre is not None:
        el.text = pre
    return el


def S(text_el, key, x, y, n, attrs=None, tail=None):
    """Một dòng chữ (tspan). x là vị trí từng ký tự; nếu nhãn đổi độ dài thì chỉ giữ điểm đầu."""
    msg = LABELS[key]
    if x is not None and len(msg) != n:
        x = x.split()[0] if x.split() else x
    a = dict(attrs or {})
    if x is not None:
        a['x'] = x
    if y is not None:
        a['y'] = y
    el = ET.SubElement(text_el, 'tspan', a)
    el.text = msg
    if tail:
        el.tail = tail
    return el


def build():
    root = ET.Element('svg', {**ROOT_ATTRS, **CANVAS})
    E(root, 'style', {})
    g1 = E(root, 'defs', {})
    g2 = E(g1, 'clipPath', {'id': 'clip_1'})
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-109.08,735.64)', 'd': 'M109.08 507.16H493.56V735.64H109.08Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.49265,0,0,-.49265,-5.054428,262.96983)', 'd': 'M.758545 56.693H819.213V538.583H.758545Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.49265,0,0,-.49265,-5.054428,262.96983)', 'd': 'M251.64 160.156H253.92V148.516H251.64Z', 'clip-rule': 'evenodd'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.49265,0,0,-.49265,-5.054428,262.96983)', 'd': 'M257.88 160.156H260.16V148.516H257.88Z', 'clip-rule': 'evenodd'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.49265,0,0,-.49265,-5.054428,262.96983)', 'd': 'M257.88 160.156H260.16V148.516H257.88Z', 'clip-rule': 'evenodd'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.49265,0,0,-.49265,-5.054428,262.96983)', 'd': 'M257.88 160.156H260.16V148.516H257.88Z', 'clip-rule': 'evenodd'})
    g8 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g8, 'path', {'transform': 'matrix(.49265,0,0,-.49265,-5.054428,262.96983)', 'd': 'M257.88 160.156H260.16V148.516H257.88Z', 'clip-rule': 'evenodd'})
    g9 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g9, 'path', {'transform': 'matrix(.49265,0,0,-.49265,-5.054428,262.96983)', 'd': 'M257.88 160.156H260.16V148.516H257.88Z', 'clip-rule': 'evenodd'})
    g10 = E(g1, 'clipPath', {'id': 'clip_9'})
    E(g10, 'path', {'transform': 'matrix(.49265,0,0,-.49265,-5.054428,262.96983)', 'd': 'M257.88 160.156H260.16V148.516H257.88Z', 'clip-rule': 'evenodd'})
    g11 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g11, 'path', {'transform': 'matrix(.49265,0,0,-.49265,-5.054428,262.96983)', 'd': 'M257.88 160.156H260.16V148.516H257.88Z', 'clip-rule': 'evenodd'})
    g12 = E(g1, 'clipPath', {'id': 'clip_11'})
    E(g12, 'path', {'transform': 'matrix(.49265,0,0,-.49265,-5.054428,262.96983)', 'd': 'M257.88 160.156H260.16V148.516H257.88Z', 'clip-rule': 'evenodd'})
    g13 = E(g1, 'clipPath', {'id': 'clip_12'})
    E(g13, 'path', {'transform': 'matrix(.49265,0,0,-.49265,-5.054428,262.96983)', 'd': 'M257.88 160.156H260.16V148.516H257.88Z', 'clip-rule': 'evenodd'})
    g14 = E(g1, 'clipPath', {'id': 'clip_13'})
    E(g14, 'path', {'transform': 'matrix(.49265,0,0,-.49265,-5.054428,262.96983)', 'd': 'M764.88 246.796H779.4V109.51601H764.88Z', 'clip-rule': 'evenodd'})
    g15 = E(g1, 'clipPath', {'id': 'clip_14'})
    E(g15, 'path', {'transform': 'matrix(1,0,0,-1,-109.08,735.64)', 'd': 'M0 0H612V792H0Z', 'clip-rule': 'evenodd'})
    g16 = E(root, 'g', {'clip-path': 'url(#clip_1)'})
    g17 = E(g16, 'g', {'clip-path': 'url(#clip_2)'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,-5.113546,-.32006837)', 'd': 'M0 0H841.8V-473.52H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    x18 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '12.231', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x18, 't0001', x='364.08 374.52 381.60005 389.76005 396.96003 402.00004 405.59999 412.55998 419.76 423.36003 432.71675 437.99674 445.0768 453.23677 461.15998 467.15995', y='-497.596', n=16)
    S(x18, 't0002', x='375.84 384.11997 392.15574 400.07569 406.19569 411.2357 416.3957 424.43565 430.79563 435.83564 439.43559 447.47135', y='-482.836', n=12)
    S(x18, 't0003', x='16.320008 20.399989 28.320052 31.920002 37.08004 40.679994 47.759984 51.48003 55.079984 61.31998 68.520069 73.56 77.16005 85.32002 93.24009 96.83999 109.439968 117.47573 125.63572 133.55568 137.27573', y='-80.59601', n=21)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,172.0631,10.85321)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0H82.8V17.4L117.6-17.28 82.8-52.08V-34.68H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,2.2170859,59.211748)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0C0 12.36 10.08 22.44 22.44 22.44H112.44C124.92 22.44 135 12.36 135 0V-295.56C135-308.04 124.92-318 112.44-318H22.44C10.08-318 0-308.04 0-295.56V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,307.79804,60.15764)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0C0 13.92 11.16 25.08 25.08 25.08H125.28C139.08 25.08 150.36 13.92 150.36 0V-153.24C150.36-167.04 139.08-178.32 125.28-178.32H25.08C11.16-178.32 0-167.04 0-153.24V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,56.073587,9.966446)', 'd': 'M0 0C.12 2.52 2.04 4.56 4.44 4.56 6.84 4.56 8.76 2.52 8.76-.12 8.76-2.76 6.84-4.8 4.44-4.8 2.04-4.8 .12-2.76 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,56.1327,10.025589)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,62.51745,9.966446)', 'd': 'M0 0C0 2.52 1.92 4.56 4.32 4.56 6.72 4.56 8.64 2.52 8.64-.12 8.64-2.76 6.72-4.8 4.32-4.8 1.92-4.8 0-2.76 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,62.51745,10.025589)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,68.90219,9.966446)', 'd': 'M0 0C0 2.52 2.04 4.56 4.32 4.56 6.72 4.56 8.64 2.52 8.64-.12 8.64-2.76 6.72-4.8 4.32-4.8 2.04-4.8 0-2.76 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,68.90219,10.025589)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 2.04 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 2.04-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,49.688844,21.553574)', 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,49.688844,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,56.073587,21.553574)', 'd': 'M0 0C.12 2.64 2.04 4.68 4.44 4.68 6.72 4.68 8.76 2.64 8.76 0 8.76-2.64 6.72-4.68 4.44-4.68 2.04-4.68 .12-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,56.1327,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.6 4.68 8.64 2.64 8.64 0 8.64-2.64 6.6-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,62.51745,21.553574)', 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,62.51745,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,68.90219,21.553574)', 'd': 'M0 0C0 2.64 2.04 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 2.04-4.68 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,68.90219,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 2.04 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 2.04-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,75.286937,21.553574)', 'd': 'M0 0C.12 2.64 2.04 4.68 4.44 4.68 6.84 4.68 8.76 2.64 8.76 0 8.76-2.64 6.84-4.68 4.44-4.68 2.04-4.68 .12-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,75.346057,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.260953,12.3311619)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0-13.08-14.04'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,57.847127,12.0355839)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 42.84-16.08'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.260953,12.3311619)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 16.08-15.48'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,66.18276,11.62175)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 22.32-15.24'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,71.03044,12.3311619)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0-25.8-15.36'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,66.300998,11.503525)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 6.6-17.16'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,71.089557,12.3311619)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0-39.84-15.36'})
    x19 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x19, 't0004', x='110.16 118.799968 121.91997 129.96 134.4 140.52 147.59999', y='-467.716', n=7)
    x20 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x20, 't0005', x='154.32', y='-467.716', n=1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,93.317928,9.966446)', 'd': 'M0 0C.12 2.52 2.04 4.56 4.44 4.56 6.84 4.56 8.76 2.52 8.76-.12 8.76-2.76 6.84-4.8 4.44-4.8 2.04-4.8 .12-2.76 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,93.377048,10.025589)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,99.76179,9.966446)', 'd': 'M0 0C0 2.52 1.92 4.56 4.32 4.56 6.72 4.56 8.64 2.52 8.64-.12 8.64-2.76 6.72-4.8 4.32-4.8 1.92-4.8 0-2.76 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,99.76179,10.025589)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,106.08742,9.966446)', 'd': 'M0 0C.12 2.52 2.04 4.56 4.44 4.56 6.72 4.56 8.64 2.52 8.64-.12 8.64-2.76 6.72-4.8 4.44-4.8 2.04-4.8 .12-2.76 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,106.14653,10.025589)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.6 4.68 8.52 2.64 8.52 0 8.52-2.64 6.6-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,86.992298,21.553574)', 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,86.992298,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,93.317928,21.553574)', 'd': 'M0 0C.12 2.64 2.04 4.68 4.44 4.68 6.72 4.68 8.76 2.64 8.76 0 8.76-2.64 6.72-4.68 4.44-4.68 2.04-4.68 .12-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,93.377048,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.6 4.68 8.64 2.64 8.64 0 8.64-2.64 6.6-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,99.70267,21.553574)', 'd': 'M0 0C.12 2.64 2.04 4.68 4.44 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.44-4.68 2.04-4.68 .12-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,99.76179,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.6 4.68 8.52 2.64 8.52 0 8.52-2.64 6.6-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,106.08742,21.553574)', 'd': 'M0 0C.12 2.64 2.04 4.68 4.44 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.44-4.68 2.04-4.68 .12-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,106.14653,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.6 4.68 8.52 2.64 8.52 0 8.52-2.64 6.6-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,112.47215,21.553574)', 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,112.47215,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,95.50529,12.3311619)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0-12.96-14.04'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,95.09146,12.0355839)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 42.72-16.08'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,108.21566,12.3311619)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0-25.68-15.36'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,108.27477,12.3311619)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0-39.6-15.36'})
    x21 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x21, 't0006', x='195.48 202.67998 205.79998 213.84001 218.40001 224.40001 231.48', y='-467.716', n=7)
    x22 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x22, 't0007', x='238.31999', y='-467.716', n=1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,147.4109,9.966446)', 'd': 'M0 0C0 2.52 1.92 4.56 4.32 4.56 6.72 4.56 8.64 2.52 8.64-.12 8.64-2.76 6.72-4.8 4.32-4.8 1.92-4.8 0-2.76 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,147.4109,10.025589)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,153.79564,9.966446)', 'd': 'M0 0C.12 2.52 2.04 4.56 4.44 4.56 6.84 4.56 8.76 2.52 8.76-.12 8.76-2.76 6.84-4.8 4.44-4.8 2.04-4.8 .12-2.76 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,153.85475,10.025589)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,160.2395,9.966446)', 'd': 'M0 0C0 2.52 1.92 4.56 4.32 4.56 6.72 4.56 8.64 2.52 8.64-.12 8.64-2.76 6.72-4.8 4.32-4.8 1.92-4.8 0-2.76 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,160.2395,10.025589)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,140.96703,21.553574)', 'd': 'M0 0C.12 2.64 2.04 4.68 4.44 4.68 6.84 4.68 8.76 2.64 8.76 0 8.76-2.64 6.84-4.68 4.44-4.68 2.04-4.68 .12-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,141.02614,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,147.4109,21.553574)', 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,147.4109,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,153.79564,21.553574)', 'd': 'M0 0C.12 2.64 2.04 4.68 4.44 4.68 6.72 4.68 8.76 2.64 8.76 0 8.76-2.64 6.72-4.68 4.44-4.68 2.04-4.68 .12-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,153.85475,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.6 4.68 8.64 2.64 8.64 0 8.64-2.64 6.6-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,160.2395,21.553574)', 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,160.2395,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,166.62425,21.553574)', 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,166.62425,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,149.53914,12.3311619)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0-12.96-14.04'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,149.53914,12.3311619)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 16.08-15.48'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,162.36775,12.3311619)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0-25.92-15.36'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,157.5792,11.503525)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 6.6-17.16'})
    x23 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x23, 't0008', x='302.16 309.12 312.24003 320.28004 324.84004 330.84004 337.92', y='-467.716', n=7)
    x24 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x24, 't0009', x='344.64', y='-467.716', n=1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,2.2170859,8.015564)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0C0 6.48 5.16 11.76 11.64 11.76H333.12C339.48 11.76 344.76 6.48 344.76 0V-46.68C344.76-53.04 339.48-58.32 333.12-58.32H11.64C5.16-58.32 0-53.04 0-46.68V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,134.46407,13.277069)', 'd': 'M0 0C1.44 0 2.52-1.2 2.52-2.76 2.52-4.2 1.44-5.4 .12-5.4-1.32-5.4-2.4-4.2-2.4-2.76-2.4-1.2-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,134.52318,13.277069)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.32 0 2.4-1.2 2.4-2.76 2.4-4.2 1.32-5.4 0-5.4-1.44-5.4-2.52-4.2-2.52-2.76-2.52-1.2-1.44 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,130.08933,13.277069)', 'd': 'M0 0C1.44 0 2.52-1.2 2.52-2.76 2.52-4.2 1.44-5.4 .12-5.4-1.2-5.4-2.4-4.2-2.4-2.76-2.4-1.2-1.2 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,130.14844,13.277069)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.32 0 2.4-1.2 2.4-2.76 2.4-4.2 1.32-5.4 0-5.4-1.32-5.4-2.52-4.2-2.52-2.76-2.52-1.2-1.32 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,125.77371,13.277069)', 'd': 'M0 0C1.44 0 2.52-1.2 2.52-2.76 2.52-4.2 1.44-5.4 0-5.4-1.32-5.4-2.4-4.2-2.4-2.76-2.4-1.2-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,125.77371,13.277069)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.44 0 2.52-1.2 2.52-2.76 2.52-4.2 1.44-5.4 0-5.4-1.32-5.4-2.4-4.2-2.4-2.76-2.4-1.2-1.32 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,45.964406,13.277069)', 'd': 'M0 0C1.44 0 2.52-1.2 2.52-2.76 2.52-4.2 1.44-5.4 .12-5.4-1.32-5.4-2.4-4.2-2.4-2.76-2.4-1.2-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,46.023527,13.277069)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.32 0 2.4-1.2 2.4-2.76 2.4-4.2 1.32-5.4 0-5.4-1.44-5.4-2.52-4.2-2.52-2.76-2.52-1.2-1.44 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,41.589677,13.277069)', 'd': 'M0 0C1.44 0 2.52-1.2 2.52-2.76 2.52-4.2 1.44-5.4 .12-5.4-1.2-5.4-2.4-4.2-2.4-2.76-2.4-1.2-1.2 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,41.648794,13.277069)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.32 0 2.4-1.2 2.4-2.76 2.4-4.2 1.32-5.4 0-5.4-1.32-5.4-2.52-4.2-2.52-2.76-2.52-1.2-1.32 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,37.27406,13.277069)', 'd': 'M0 0C1.44 0 2.52-1.2 2.52-2.76 2.52-4.2 1.44-5.4 0-5.4-1.32-5.4-2.4-4.2-2.4-2.76-2.4-1.2-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,37.27406,13.277069)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.44 0 2.52-1.2 2.52-2.76 2.52-4.2 1.44-5.4 0-5.4-1.32-5.4-2.4-4.2-2.4-2.76-2.4-1.2-1.32 0 0 0'})
    x25 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x25, 't0010', x='25.8 33.36001 36.48001 44.52004 48.960035 55.08004 62.160028', y='-467.716', n=7)
    x26 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x26, 't0011', x='68.880008', y='-467.716', n=1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,9.19301,9.966446)', 'd': 'M0 0C0 2.52 1.92 4.56 4.32 4.56 6.72 4.56 8.76 2.52 8.76-.12 8.76-2.76 6.72-4.8 4.32-4.8 1.92-4.8 0-2.76 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,9.19301,10.025589)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.76 2.64 8.76 0 8.76-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,15.577755,9.966446)', 'd': 'M0 0C.12 2.52 2.04 4.56 4.44 4.56 6.84 4.56 8.76 2.52 8.76-.12 8.76-2.76 6.84-4.8 4.44-4.8 2.04-4.8 .12-2.76 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,15.636871,10.025589)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.021616,9.966446)', 'd': 'M0 0C0 2.52 1.92 4.56 4.32 4.56 6.72 4.56 8.64 2.52 8.64-.12 8.64-2.76 6.72-4.8 4.32-4.8 1.92-4.8 0-2.76 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.021616,10.025589)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,2.749148,21.553574)', 'd': 'M0 0C.12 2.64 2.04 4.68 4.44 4.68 6.84 4.68 8.76 2.64 8.76 0 8.76-2.64 6.84-4.68 4.44-4.68 2.04-4.68 .12-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,2.8082662,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,9.19301,21.553574)', 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,9.19301,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,15.577755,21.553574)', 'd': 'M0 0C.12 2.64 2.04 4.68 4.44 4.68 6.84 4.68 8.76 2.64 8.76 0 8.76-2.64 6.84-4.68 4.44-4.68 2.04-4.68 .12-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,15.636871,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.021616,21.553574)', 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.021616,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,28.40636,21.553574)', 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,28.40636,21.553574)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.64 8.64 0 8.64-2.64 6.72-4.68 4.32-4.68 1.92-4.68 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,11.321259,12.3311619)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0-12.96-14.04'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,10.966551,12.0355839)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0 42.84-16.08'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,11.321259,12.3311619)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0 16.08-15.48'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,19.24307,11.62175)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0 22.44-15.24'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,24.149865,12.3311619)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0-25.92-15.36'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,19.361308,11.503525)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0 6.72-17.16'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,24.149865,12.3311619)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0-39.72-15.36'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,11.321259,12.3311619)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0V-14.04'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,25.686934,11.680878)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0-6.12-16.68'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,19.24307,11.680878)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0-2.88-18.36'})
    x27 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '12.231', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x27, 't0012', x='95.76 99.83998 107.76005 112.79998 120.00002 125.160037 132.24002 138.60002 143.75995 147.35999 155.39575 163.31581 167.03583 176.39255 181.55255 188.63254 196.79259 204.71259', y='-447.076', n=18)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,229.99874,7.7790987)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0C0 6.48 5.16 11.64 11.64 11.64H296.52C303 11.64 308.28 6.48 308.28 0V-46.68C308.28-53.16 303-58.32 296.52-58.32H11.64C5.16-58.32 0-53.16 0-46.68V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,345.2788,10.38028)', 'd': 'M0 0C.12 2.4 2.04 4.32 4.44 4.32 6.84 4.32 8.76 2.4 8.76 0 8.76-2.4 6.84-4.32 4.44-4.32 2.04-4.32 .12-2.4 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,345.33796,10.38028)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.4 1.92 4.32 4.32 4.32 6.72 4.32 8.64 2.4 8.64 0 8.64-2.4 6.72-4.32 4.32-4.32 1.92-4.32 0-2.4 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,351.72273,10.38028)', 'd': 'M0 0C.12 2.4 2.04 4.32 4.44 4.32 6.72 4.32 8.64 2.4 8.64 0 8.64-2.4 6.72-4.32 4.44-4.32 2.04-4.32 .12-2.4 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,351.7818,10.38028)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.4 1.92 4.32 4.32 4.32 6.6 4.32 8.52 2.4 8.52 0 8.52-2.4 6.6-4.32 4.32-4.32 1.92-4.32 0-2.4 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,358.10743,10.38028)', 'd': 'M0 0C.12 2.4 2.04 4.32 4.44 4.32 6.84 4.32 8.76 2.4 8.76 0 8.76-2.4 6.84-4.32 4.44-4.32 2.04-4.32 .12-2.4 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,358.16658,10.38028)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.4 1.92 4.32 4.32 4.32 6.72 4.32 8.64 2.4 8.64 0 8.64-2.4 6.72-4.32 4.32-4.32 1.92-4.32 0-2.4 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,338.8941,20.962403)', 'd': 'M0 0C0 2.28 2.04 4.2 4.44 4.2 6.72 4.2 8.76 2.28 8.76-.12 8.76-2.52 6.72-4.44 4.44-4.44 2.04-4.44 0-2.52 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,338.8941,21.021515)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.4 2.04 4.32 4.44 4.32 6.72 4.32 8.76 2.4 8.76 0 8.76-2.4 6.72-4.32 4.44-4.32 2.04-4.32 0-2.4 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,345.2788,20.962403)', 'd': 'M0 0C.12 2.28 2.04 4.2 4.44 4.2 6.84 4.2 8.76 2.28 8.76-.12 8.76-2.52 6.84-4.44 4.44-4.44 2.04-4.44 .12-2.52 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,345.33796,21.021515)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.4 1.92 4.32 4.32 4.32 6.72 4.32 8.64 2.4 8.64 0 8.64-2.4 6.72-4.32 4.32-4.32 1.92-4.32 0-2.4 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,351.72273,20.962403)', 'd': 'M0 0C0 2.28 1.92 4.2 4.32 4.2 6.72 4.2 8.64 2.28 8.64-.12 8.64-2.52 6.72-4.44 4.32-4.44 1.92-4.44 0-2.52 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,351.72273,21.021515)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.4 1.92 4.32 4.32 4.32 6.72 4.32 8.64 2.4 8.64 0 8.64-2.4 6.72-4.32 4.32-4.32 1.92-4.32 0-2.4 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,358.10743,20.962403)', 'd': 'M0 0C.12 2.28 2.04 4.2 4.44 4.2 6.84 4.2 8.76 2.28 8.76-.12 8.76-2.52 6.84-4.44 4.44-4.44 2.04-4.44 .12-2.52 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,358.16658,21.021515)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.4 1.92 4.32 4.32 4.32 6.72 4.32 8.64 2.4 8.64 0 8.64-2.4 6.72-4.32 4.32-4.32 1.92-4.32 0-2.4 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,364.55134,20.962403)', 'd': 'M0 0C0 2.28 1.92 4.2 4.32 4.2 6.72 4.2 8.64 2.28 8.64-.12 8.64-2.52 6.72-4.44 4.32-4.44 1.92-4.44 0-2.52 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,364.55134,21.021515)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.4 1.92 4.32 4.32 4.32 6.72 4.32 8.64 2.4 8.64 0 8.64-2.4 6.72-4.32 4.32-4.32 1.92-4.32 0-2.4 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,347.4662,12.50853)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 16.08-14.16'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,355.388,11.917343)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 22.44-13.92'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,355.5063,11.799118)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 6.6-15.6'})
    x28 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x28, 't0013', x='704.64 711.95999 716.87997 725.52 728.64 736.68008 741.12008 747.24008 754.32009', y='-468.196', n=9)
    x29 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x29, 't0014', x='761.04006', y='-468.196', n=1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,245.42855,10.38028)', 'd': 'M0 0C.12 2.52 2.04 4.68 4.44 4.68 6.84 4.68 8.76 2.52 8.76-.12 8.76-2.64 6.84-4.8 4.44-4.8 2.04-4.8 .12-2.64 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,245.48766,10.439392)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.8 4.32 4.8 6.72 4.8 8.64 2.64 8.64 0 8.64-2.52 6.72-4.68 4.32-4.68 1.92-4.68 0-2.52 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,251.87242,10.38028)', 'd': 'M0 0C0 2.52 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64-.12 8.64-2.64 6.72-4.8 4.32-4.8 1.92-4.8 0-2.64 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,251.87242,10.439392)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.8 4.32 4.8 6.72 4.8 8.64 2.64 8.64 0 8.64-2.52 6.72-4.68 4.32-4.68 1.92-4.68 0-2.52 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,258.25715,10.38028)', 'd': 'M0 0C0 2.52 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64-.12 8.64-2.64 6.72-4.8 4.32-4.8 1.92-4.8 0-2.64 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,258.25715,10.439392)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.8 4.32 4.8 6.72 4.8 8.64 2.64 8.64 0 8.64-2.52 6.72-4.68 4.32-4.68 1.92-4.68 0-2.52 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,239.04381,21.967408)', 'd': 'M0 0C0 2.52 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64-.12 8.64-2.64 6.72-4.8 4.32-4.8 1.92-4.8 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,239.04381,22.026535)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.8 4.32 4.8 6.72 4.8 8.64 2.64 8.64 0 8.64-2.52 6.72-4.68 4.32-4.68 1.92-4.68 0-2.52 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,245.42855,21.967408)', 'd': 'M0 0C.12 2.52 2.04 4.68 4.44 4.68 6.72 4.68 8.64 2.52 8.64-.12 8.64-2.64 6.72-4.8 4.44-4.8 2.04-4.8 .12-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,245.48766,22.026535)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.8 4.32 4.8 6.6 4.8 8.52 2.64 8.52 0 8.52-2.52 6.6-4.68 4.32-4.68 1.92-4.68 0-2.52 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,251.81331,21.967408)', 'd': 'M0 0C.12 2.52 2.04 4.68 4.44 4.68 6.84 4.68 8.76 2.52 8.76-.12 8.76-2.64 6.84-4.8 4.44-4.8 2.04-4.8 .12-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,251.87242,22.026535)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.8 4.32 4.8 6.72 4.8 8.64 2.64 8.64 0 8.64-2.52 6.72-4.68 4.32-4.68 1.92-4.68 0-2.52 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,258.25715,21.967408)', 'd': 'M0 0C0 2.52 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64-.12 8.64-2.64 6.72-4.8 4.32-4.8 1.92-4.8 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,258.25715,22.026535)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 1.92 4.8 4.32 4.8 6.72 4.8 8.64 2.64 8.64 0 8.64-2.52 6.72-4.68 4.32-4.68 1.92-4.68 0-2.52 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,264.6419,21.967408)', 'd': 'M0 0C0 2.52 2.04 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64-.12 8.64-2.64 6.72-4.8 4.32-4.8 2.04-4.8 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,264.6419,22.026535)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.64 2.04 4.8 4.32 4.8 6.72 4.8 8.64 2.64 8.64 0 8.64-2.52 6.72-4.68 4.32-4.68 2.04-4.68 0-2.52 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,247.6159,12.74501)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0-13.08-14.04'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,247.20207,12.390305)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 42.84-16.2'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,247.6159,12.74501)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 15.96-15.48'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,255.47863,12.0355839)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 22.44-15.36'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,260.38539,12.74501)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0-25.8-15.36'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,255.59685,11.917343)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 6.72-17.16'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,260.38539,12.74501)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0-39.72-15.36'})
    x30 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x30, 't0015', x='503.88 512.52 515.64 523.68008 528.24008 534.24008 541.32009', y='-467.236', n=7)
    x31 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x31, 't0016', x='548.16006', y='-467.236', n=1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,271.8543,14.459427)', 'd': 'M0 0H24V-7.92H0Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,292.42738,10.734985)', 'd': 'M0 0C0 2.52 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64 0 8.64-2.64 6.72-4.8 4.32-4.8 1.92-4.8 0-2.64 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,292.42738,10.734985)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.52 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64 0 8.64-2.64 6.72-4.8 4.32-4.8 1.92-4.8 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,298.81208,10.734985)', 'd': 'M0 0C.12 2.52 2.04 4.68 4.44 4.68 6.84 4.68 8.76 2.52 8.76 0 8.76-2.64 6.84-4.8 4.44-4.8 2.04-4.8 .12-2.64 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,298.87123,10.734985)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.52 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64 0 8.64-2.64 6.72-4.8 4.32-4.8 1.92-4.8 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,305.19685,10.734985)', 'd': 'M0 0C.12 2.52 2.04 4.68 4.44 4.68 6.84 4.68 8.76 2.52 8.76 0 8.76-2.64 6.84-4.8 4.44-4.8 2.04-4.8 .12-2.64 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,305.25599,10.734985)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.52 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64 0 8.64-2.64 6.72-4.8 4.32-4.8 1.92-4.8 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,285.98353,22.322113)', 'd': 'M0 0C.12 2.52 2.04 4.68 4.44 4.68 6.84 4.68 8.76 2.52 8.76 0 8.76-2.64 6.84-4.8 4.44-4.8 2.04-4.8 .12-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,286.0426,22.322113)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.52 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64 0 8.64-2.64 6.72-4.8 4.32-4.8 1.92-4.8 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,292.42738,22.322113)', 'd': 'M0 0C0 2.52 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64 0 8.64-2.64 6.72-4.8 4.32-4.8 1.92-4.8 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,292.42738,22.322113)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.52 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64 0 8.64-2.64 6.72-4.8 4.32-4.8 1.92-4.8 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,298.81208,22.322113)', 'd': 'M0 0C.12 2.52 2.04 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64 0 8.64-2.64 6.72-4.8 4.32-4.8 2.04-4.8 .12-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,298.87123,22.322113)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.52 1.92 4.68 4.2 4.68 6.6 4.68 8.52 2.52 8.52 0 8.52-2.64 6.6-4.8 4.2-4.8 1.92-4.8 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,305.19685,22.322113)', 'd': 'M0 0C.12 2.52 2.04 4.68 4.44 4.68 6.84 4.68 8.76 2.52 8.76 0 8.76-2.64 6.84-4.8 4.44-4.8 2.04-4.8 .12-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,305.25599,22.322113)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.52 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64 0 8.64-2.64 6.72-4.8 4.32-4.8 1.92-4.8 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,311.6407,22.322113)', 'd': 'M0 0C0 2.52 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64 0 8.64-2.64 6.72-4.8 4.32-4.8 1.92-4.8 0-2.64 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,311.6407,22.322113)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.52 1.92 4.68 4.32 4.68 6.72 4.68 8.64 2.52 8.64 0 8.64-2.64 6.72-4.8 4.32-4.8 1.92-4.8 0-2.64 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,294.5556,13.099701)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0-12.96-14.04'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,294.20088,12.74501)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 42.72-16.2'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,307.38423,13.099701)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0-25.92-15.36'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,307.38423,13.099701)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0-39.72-15.36'})
    x32 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x32, 't0017', x='594.96 602.27999 605.39999 613.44 617.88 624 630.96', y='-467.236', n=7)
    x33 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x33, 't0018', x='637.80007', y='-467.236', n=1)
    x34 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '12.231', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x34, 't0019', x='436.92005 444.1201 447.60594 455.76594 459.25178 462.8518 466.4518 476.8918 483.97175 492.13175 499.21183 504.37174 507.9718 514.9318 522.0118 525.6118 535.0918 540.25186 547.33187 555.49197 563.4119 567.13186 572.0519 580.08767 585.3677 588.9677 597.4878 601.0877 604.80776 612.72769 616.3277 624.36776 632.04769 635.6477 648.2477 656.28347 664.44357 672.4835 676.08358 683.1635 686.88027 691.68026 698.7603 702.24618 710.4061 714.00607 717.4919 721.0919 724.57778 728.1777 731.6635 739.5835 744.8635 754.2235 762.1435 765.62936 769.1152 772.601', y='-444.556', n=58)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.73389,101.00816)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.793016,101.00816)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.73389,105.97409)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.793016,106.0332)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.73389,110.999118)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.793016,110.999118)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.64975,101.00816)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.708864,101.00816)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.64975,105.97409)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.708864,106.0332)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.64975,110.999118)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.708864,110.999118)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    x35 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x35, 't0020', x='34.56 43.079969 46.19997 54.359998 61.44005', y='-278.596', n=5)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,6.1188747,95.68756)', 'd': 'M0 0H54.12V-35.28H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,6.23711,95.74667)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H53.88V-35.16H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,8.779184,97.63844)', 'd': 'M0 0H54V-35.28H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,8.838303,97.75668)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H54V-35.16H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,11.439493,99.64847)', 'd': 'M0 0H54V-35.28H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,11.498611,99.70758)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H53.88V-35.16H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,17.410412,104.49614)', 'd': 'M0 0C.12 1.92 1.68 3.48 3.6 3.48 5.52 3.48 7.2 1.92 7.2-.12 7.2-2.04 5.52-3.6 3.6-3.6 1.68-3.6 .12-2.04 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,17.46953,104.55525)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.04 1.56 3.6 3.48 3.6 5.4 3.6 7.08 2.04 7.08 0 7.08-1.92 5.4-3.48 3.48-3.48 1.56-3.48 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.671914,104.49614)', 'd': 'M0 0C0 1.92 1.68 3.48 3.6 3.48 5.52 3.48 7.08 1.92 7.08-.12 7.08-2.04 5.52-3.6 3.6-3.6 1.68-3.6 0-2.04 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.671914,104.55525)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.04 1.68 3.6 3.6 3.6 5.52 3.6 7.08 2.04 7.08 0 7.08-1.92 5.52-3.48 3.6-3.48 1.68-3.48 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,27.874299,104.49614)', 'd': 'M0 0C.12 1.92 1.68 3.48 3.6 3.48 5.52 3.48 7.08 1.92 7.08-.12 7.08-2.04 5.52-3.6 3.6-3.6 1.68-3.6 .12-2.04 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,27.933415,104.55525)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.04 1.56 3.6 3.48 3.6 5.4 3.6 6.96 2.04 6.96 0 6.96-1.92 5.4-3.48 3.48-3.48 1.56-3.48 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,12.208029,113.18648)', 'd': 'M0 0C0 1.92 1.56 3.48 3.6 3.48 5.52 3.48 7.08 1.92 7.08 0 7.08-1.92 5.52-3.48 3.6-3.48 1.56-3.48 0-1.92 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,12.208029,113.18648)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.92 1.56 3.48 3.6 3.48 5.52 3.48 7.08 1.92 7.08 0 7.08-1.92 5.52-3.48 3.6-3.48 1.56-3.48 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,17.410412,113.18648)', 'd': 'M0 0C.12 1.92 1.68 3.48 3.6 3.48 5.52 3.48 7.08 1.92 7.08 0 7.08-1.92 5.52-3.48 3.6-3.48 1.68-3.48 .12-1.92 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,17.46953,113.18648)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.92 1.56 3.48 3.48 3.48 5.4 3.48 6.96 1.92 6.96 0 6.96-1.92 5.4-3.48 3.48-3.48 1.56-3.48 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.671914,113.18648)', 'd': 'M0 0C0 1.92 1.56 3.48 3.6 3.48 5.52 3.48 7.08 1.92 7.08 0 7.08-1.92 5.52-3.48 3.6-3.48 1.56-3.48 0-1.92 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.671914,113.18648)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.92 1.56 3.48 3.6 3.48 5.52 3.48 7.08 1.92 7.08 0 7.08-1.92 5.52-3.48 3.6-3.48 1.56-3.48 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,27.874299,113.18648)', 'd': 'M0 0C.12 1.92 1.68 3.48 3.6 3.48 5.52 3.48 7.08 1.92 7.08 0 7.08-1.92 5.52-3.48 3.6-3.48 1.68-3.48 .12-1.92 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,27.933415,113.18648)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.92 1.56 3.48 3.48 3.48 5.4 3.48 6.96 1.92 6.96 0 6.96-1.92 5.4-3.48 3.48-3.48 1.56-3.48 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,33.1358,113.18648)', 'd': 'M0 0C0 1.92 1.56 3.48 3.48 3.48 5.52 3.48 7.08 1.92 7.08 0 7.08-1.92 5.52-3.48 3.48-3.48 1.56-3.48 0-1.92 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,33.1358,113.18648)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.92 1.56 3.48 3.48 3.48 5.52 3.48 7.08 1.92 7.08 0 7.08-1.92 5.52-3.48 3.48-3.48 1.56-3.48 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,19.183953,106.269687)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0-10.56-10.56'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,18.888361,106.0332)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 34.92-12'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,19.183953,106.269687)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 13.08-11.52'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,25.627814,105.73761)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 18.36-11.52'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,29.647839,106.269687)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0-21.12-11.52'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,25.74605,105.6785)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 5.4-12.72'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,29.647839,106.269687)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0-32.4-11.52'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,45.432348,109.81676)', 'd': 'M0 0 5.4 2.88 5.28 2.16 .12 5.28 0 5.4V5.52L-.12 5.64V5.76L0 5.88V6L.12 6.12H.36 .48 .6L6.48 2.52 .48-.84H.36 .24 .12L0-.72-.12-.6-.24-.48V-.36L-.12-.24V-.12L0 0ZM-15 3.36 5.52 3V2.16L-15 2.4V3.36Z'})
    x36 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.487', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x36, 't0021', x='123.84', y='-281.596', n=1)
    x37 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '16.264', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x37, 't0022', x='117.6', y='-285.556', n=1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,7.41947,132.34072)', 'd': 'M0 0H48.6V-31.68H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,7.478588,132.45896)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H48.48V-31.56H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,9.78419,134.11426)', 'd': 'M0 0H48.6V-31.8H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,9.8433079,134.23249)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H48.6V-31.56H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,12.148909,135.88779)', 'd': 'M0 0H48.6V-31.8H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,12.208029,136.00603)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H48.6V-31.56H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,17.528649,140.2034)', 'd': 'M0 0C.12 1.68 1.56 3.12 3.24 3.12 5.04 3.12 6.48 1.68 6.48 0 6.48-1.8 5.04-3.24 3.24-3.24 1.56-3.24 .12-1.8 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,17.587765,140.2034)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.44 3.12 3.12 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.12-3.24 1.44-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.258088,140.2034)', 'd': 'M0 0C.12 1.68 1.44 3.12 3.24 3.12 5.04 3.12 6.36 1.68 6.36 0 6.36-1.8 5.04-3.24 3.24-3.24 1.44-3.24 .12-1.8 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.317208,140.2034)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.32 3.12 3.12 3.12 4.92 3.12 6.24 1.68 6.24 0 6.24-1.8 4.92-3.24 3.12-3.24 1.32-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,26.98753,140.2034)', 'd': 'M0 0C0 1.68 1.44 3.12 3.12 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.12-3.24 1.44-3.24 0-1.8 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,26.98753,140.2034)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.44 3.12 3.12 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.12-3.24 1.44-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,12.858326,148.00699)', 'd': 'M0 0C0 1.68 1.44 3.12 3.24 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.24-3.24 1.44-3.24 0-1.8 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,12.858326,148.00699)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.44 3.12 3.24 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.24-3.24 1.44-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,17.528649,148.00699)', 'd': 'M0 0C.12 1.68 1.56 3.12 3.24 3.12 5.04 3.12 6.48 1.68 6.48 0 6.48-1.8 5.04-3.24 3.24-3.24 1.56-3.24 .12-1.8 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,17.587765,148.00699)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.44 3.12 3.12 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.12-3.24 1.44-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.258088,148.00699)', 'd': 'M0 0C0 1.68 1.44 3.12 3.24 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.24-3.24 1.44-3.24 0-1.8 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.258088,148.00699)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.44 3.12 3.24 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.24-3.24 1.44-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,26.98753,148.00699)', 'd': 'M0 0C0 1.68 1.44 3.12 3.12 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.12-3.24 1.44-3.24 0-1.8 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,26.98753,148.00699)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.44 3.12 3.12 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.12-3.24 1.44-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,31.657849,148.00699)', 'd': 'M0 0C.12 1.68 1.44 3.12 3.24 3.12 5.04 3.12 6.36 1.68 6.36 0 6.36-1.8 5.04-3.24 3.24-3.24 1.44-3.24 .12-1.8 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,31.716969,148.00699)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.32 3.12 3.12 3.12 4.92 3.12 6.24 1.68 6.24 0 6.24-1.8 4.92-3.24 3.12-3.24 1.32-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,19.124835,141.79959)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0-9.48-9.48'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,18.829245,141.56311)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 31.56-10.92'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,28.524598,141.79959)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0-18.96-10.32'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,28.583714,141.79959)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0-29.28-10.32'})
    x38 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x38, 't0023', x='39.24 46.439985 49.559988 57.600015 64.800067', y='-212.716', n=5)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.73389,136.36075)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.793016,136.41986)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.73389,141.38578)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.793016,141.38578)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.73389,146.35169)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.793016,146.35169)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.64975,136.36075)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.708864,136.41986)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.64975,141.38578)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.708864,141.38578)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.64975,146.35169)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.708864,146.35169)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,45.432348,145.22844)', 'd': 'M0 0 5.28 3V2.28L.12 5.4 0 5.52-.12 5.64V5.76 5.88L0 6V6.12H.12L.24 6.24H.48L.6 6.12 6.48 2.64 .48-.72 .36-.84H.24 .12L0-.72-.12-.6V-.48-.36-.24-.12L0 0ZM-18.84 3.36 5.52 3V2.16L-18.84 2.52V3.36Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,7.5377056,180.46277)', 'd': 'M0 0H48.72V-31.8H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,7.655942,180.58101)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H48.48V-31.56H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,9.961544,182.2363)', 'd': 'M0 0H48.6V-31.8H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,10.020662,182.35454)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H48.6V-31.56H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,12.326263,184.06897)', 'd': 'M0 0H48.6V-31.68H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,12.385384,184.12808)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H48.6V-31.56H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,18.060709,187.7934)', 'd': 'M0 0C0 1.68 1.44 3.12 3.24 3.12 5.04 3.12 6.48 1.68 6.48 0 6.48-1.8 5.04-3.24 3.24-3.24 1.44-3.24 0-1.8 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,18.060709,187.7934)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.44 3.12 3.24 3.12 5.04 3.12 6.48 1.68 6.48 0 6.48-1.8 5.04-3.24 3.24-3.24 1.44-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.79015,187.7934)', 'd': 'M0 0C0 1.68 1.44 3.12 3.24 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.24-3.24 1.44-3.24 0-1.8 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.79015,187.7934)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.44 3.12 3.24 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.24-3.24 1.44-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,27.519593,187.7934)', 'd': 'M0 0C0 1.68 1.44 3.12 3.12 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.12-3.24 1.44-3.24 0-1.8 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,27.519593,187.7934)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.44 3.12 3.12 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.12-3.24 1.44-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,13.33127,195.59699)', 'd': 'M0 0C.12 1.68 1.56 3.12 3.24 3.12 5.04 3.12 6.48 1.68 6.48 0 6.48-1.8 5.04-3.24 3.24-3.24 1.56-3.24 .12-1.8 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,13.390387,195.59699)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.44 3.12 3.12 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.12-3.24 1.44-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,18.060709,195.59699)', 'd': 'M0 0C0 1.68 1.44 3.12 3.24 3.12 5.04 3.12 6.36 1.68 6.36 0 6.36-1.8 5.04-3.24 3.24-3.24 1.44-3.24 0-1.8 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,18.060709,195.59699)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.44 3.12 3.24 3.12 5.04 3.12 6.36 1.68 6.36 0 6.36-1.8 5.04-3.24 3.24-3.24 1.44-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.79015,195.59699)', 'd': 'M0 0C0 1.68 1.44 3.12 3.24 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.24-3.24 1.44-3.24 0-1.8 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.79015,195.59699)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.44 3.12 3.24 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.24-3.24 1.44-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,27.519593,195.59699)', 'd': 'M0 0C0 1.68 1.44 3.12 3.12 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.12-3.24 1.44-3.24 0-1.8 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,27.519593,195.59699)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.44 3.12 3.12 3.12 4.92 3.12 6.36 1.68 6.36 0 6.36-1.8 4.92-3.24 3.12-3.24 1.44-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,32.18991,195.59699)', 'd': 'M0 0C.12 1.68 1.44 3.12 3.24 3.12 5.04 3.12 6.36 1.68 6.36 0 6.36-1.8 5.04-3.24 3.24-3.24 1.44-3.24 .12-1.8 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,32.24903,195.59699)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.68 1.32 3.12 3.12 3.12 4.92 3.12 6.24 1.68 6.24 0 6.24-1.8 4.92-3.24 3.12-3.24 1.32-3.24 0-1.8 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,19.656897,189.38959)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0-9.6-9.48'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,19.656897,189.38959)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 11.76-10.44'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,29.056656,189.38959)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0-18.96-10.32'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,25.568696,188.7984)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 4.92-11.64'})
    x39 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x39, 't0024', x='32.04 39 42.120004 50.16003 57.239976', y='-115.996', n=5)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.793016,184.30544)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.793016,184.36457)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.793016,189.27136)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.793016,189.33048)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.793016,194.23726)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.793016,194.29639)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.64975,184.30544)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.708864,184.36457)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.64975,189.27136)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.708864,189.33048)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.64975,194.23726)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.708864,194.29639)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,45.432348,190.63108)', 'd': 'M0 0 5.4-2.88V-2.16L.24-5.4 .12-5.52 0-5.64V-5.76-5.88-6L.12-6.12H.24L.36-6.24 .48-6.12H.6L6.48-2.52 .48 .72 .36 .84H.24 .12L0 .72-.12 .6V.48L-.24 .36-.12 .24V.12L0 0ZM-18.24-3.6 5.64-3V-2.04L-18.24-2.76V-3.6Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.376324,174.96479)', 'd': 'M0 0C0-1.44-1.2-2.52-2.64-2.52-4.08-2.52-5.28-1.44-5.28 0-5.28 1.32-4.08 2.4-2.64 2.4-1.2 2.4 0 1.32 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.376324,174.96479)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0-1.44-1.2-2.52-2.64-2.52-4.08-2.52-5.28-1.44-5.28 0-5.28 1.32-4.08 2.4-2.64 2.4-1.2 2.4 0 1.32 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.376324,170.59006)', 'd': 'M0 0C0-1.44-1.2-2.52-2.64-2.52-4.08-2.52-5.28-1.44-5.28-.12-5.28 1.32-4.08 2.4-2.64 2.4-1.2 2.4 0 1.32 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.376324,170.64917)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0-1.32-1.2-2.4-2.64-2.4-4.08-2.4-5.28-1.32-5.28 0-5.28 1.44-4.08 2.52-2.64 2.52-1.2 2.52 0 1.44 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.376324,166.21533)', 'd': 'M0 0C0-1.44-1.2-2.52-2.64-2.52-4.08-2.52-5.28-1.44-5.28-.12-5.28 1.2-4.08 2.4-2.64 2.4-1.2 2.4 0 1.2 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.376324,166.27445)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0-1.32-1.2-2.4-2.64-2.4-4.08-2.4-5.28-1.32-5.28 0-5.28 1.32-4.08 2.52-2.64 2.52-1.2 2.52 0 1.32 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.376324,91.49019)', 'd': 'M0 0C.12-1.44-1.08-2.52-2.64-2.52-4.08-2.52-5.28-1.44-5.28-.12-5.28 1.32-4.08 2.4-2.64 2.4-1.08 2.4 .12 1.32 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.435442,91.5493)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0-1.32-1.2-2.4-2.76-2.4-4.2-2.4-5.4-1.32-5.4 0-5.4 1.44-4.2 2.52-2.76 2.52-1.2 2.52 0 1.44 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.376324,87.17456)', 'd': 'M0 0C.12-1.32-1.08-2.52-2.64-2.52-4.08-2.52-5.28-1.32-5.28 0-5.28 1.32-4.08 2.52-2.64 2.52-1.08 2.52 .12 1.32 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.435442,87.17456)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0-1.32-1.2-2.52-2.76-2.52-4.2-2.52-5.4-1.32-5.4 0-5.4 1.32-4.2 2.52-2.76 2.52-1.2 2.52 0 1.32 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.376324,82.799839)', 'd': 'M0 0C.12-1.44-1.08-2.52-2.64-2.52-4.08-2.52-5.28-1.44-5.28 0-5.28 1.32-4.08 2.4-2.64 2.4-1.08 2.4 .12 1.32 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,22.435442,82.799839)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0-1.44-1.2-2.52-2.76-2.52-4.2-2.52-5.4-1.44-5.4 0-5.4 1.32-4.2 2.4-2.76 2.4-1.2 2.4 0 1.32 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.73389,56.728807)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.793016,56.787919)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.73389,61.753816)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.793016,61.753816)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.73389,66.71974)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,58.793016,66.778858)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.64975,56.728807)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.708864,56.787919)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.64975,61.753816)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.708864,61.753816)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.64975,66.71974)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,53.708864,66.778858)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,45.432348,65.53737)', 'd': 'M0 0 5.4 2.88 5.28 2.16 .24 5.4 .12 5.52 0 5.64V5.76 5.88 6L.12 6.12 .24 6.24H.36 .48L.6 6.12 6.48 2.52 .36-.72H.24 .12 0L-.12-.6H-.24V-.48-.24-.12L-.12 0H0ZM-13.56 3.72 5.52 3V2.04L-13.56 2.88V3.72Z'})
    x40 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.193', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x40, 't0025', x='123.84', y='-373.756', n=1)
    x41 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '15.76', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x41, 't0026', x='117.35999', y='-377.716', n=1)
    x42 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x42, 't0027', x='35.63999 43.2 46.320005 54.36003 61.55997', y='-373.156', n=5)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,6.82829,51.23082)', 'd': 'M0 0H54.12V-35.16H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,6.9465267,51.289934)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H53.88V-35.16H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,9.4886,53.181718)', 'd': 'M0 0H54V-35.28H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,9.547718,53.299943)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H54V-35.04H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,12.148909,55.19171)', 'd': 'M0 0H54V-35.16H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,12.208029,55.250856)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H53.88V-35.16H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,18.238064,59.448228)', 'd': 'M0 0C.12 1.92 1.68 3.48 3.6 3.48 5.64 3.48 7.2 1.92 7.2 0 7.2-1.92 5.64-3.6 3.6-3.6 1.68-3.6 .12-1.92 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,18.297183,59.448228)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.92 1.56 3.48 3.48 3.48 5.52 3.48 7.08 1.92 7.08 0 7.08-1.92 5.52-3.6 3.48-3.6 1.56-3.6 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,23.499566,59.448228)', 'd': 'M0 0C0 1.92 1.56 3.48 3.6 3.48 5.52 3.48 7.08 1.92 7.08 0 7.08-1.92 5.52-3.6 3.6-3.6 1.56-3.6 0-1.92 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,23.499566,59.448228)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.92 1.56 3.48 3.6 3.48 5.52 3.48 7.08 1.92 7.08 0 7.08-1.92 5.52-3.6 3.6-3.6 1.56-3.6 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,28.70195,59.448228)', 'd': 'M0 0C.12 1.92 1.68 3.48 3.6 3.48 5.52 3.48 7.08 1.92 7.08 0 7.08-1.92 5.52-3.6 3.6-3.6 1.68-3.6 .12-1.92 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,28.761067,59.448228)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.92 1.56 3.48 3.48 3.48 5.4 3.48 6.96 1.92 6.96 0 6.96-1.92 5.4-3.6 3.48-3.6 1.56-3.6 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,13.035681,68.07944)', 'd': 'M0 0C0 1.92 1.56 3.48 3.6 3.48 5.52 3.48 7.08 1.92 7.08-.12 7.08-2.04 5.52-3.6 3.6-3.6 1.56-3.6 0-2.04 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,13.035681,68.138568)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.04 1.56 3.6 3.6 3.6 5.52 3.6 7.08 2.04 7.08 0 7.08-1.92 5.52-3.48 3.6-3.48 1.56-3.48 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,18.238064,68.07944)', 'd': 'M0 0C.12 1.92 1.68 3.48 3.6 3.48 5.52 3.48 7.08 1.92 7.08-.12 7.08-2.04 5.52-3.6 3.6-3.6 1.68-3.6 .12-2.04 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,18.297183,68.138568)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.04 1.56 3.6 3.48 3.6 5.4 3.6 6.96 2.04 6.96 0 6.96-1.92 5.4-3.48 3.48-3.48 1.56-3.48 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,23.499566,68.07944)', 'd': 'M0 0C0 1.92 1.56 3.48 3.6 3.48 5.52 3.48 7.08 1.92 7.08-.12 7.08-2.04 5.52-3.6 3.6-3.6 1.56-3.6 0-2.04 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,23.499566,68.138568)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.04 1.56 3.6 3.6 3.6 5.52 3.6 7.08 2.04 7.08 0 7.08-1.92 5.52-3.48 3.6-3.48 1.56-3.48 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,28.70195,68.07944)', 'd': 'M0 0C.12 1.92 1.68 3.48 3.6 3.48 5.52 3.48 7.08 1.92 7.08-.12 7.08-2.04 5.52-3.6 3.6-3.6 1.68-3.6 .12-2.04 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,28.761067,68.138568)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.04 1.56 3.6 3.48 3.6 5.4 3.6 6.96 2.04 6.96 0 6.96-1.92 5.4-3.48 3.48-3.48 1.56-3.48 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,33.904336,68.07944)', 'd': 'M0 0C.12 1.92 1.68 3.48 3.6 3.48 5.52 3.48 7.2 1.92 7.2-.12 7.2-2.04 5.52-3.6 3.6-3.6 1.68-3.6 .12-2.04 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,33.96345,68.138568)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 2.04 1.56 3.6 3.48 3.6 5.4 3.6 7.08 2.04 7.08 0 7.08-1.92 5.4-3.48 3.48-3.48 1.56-3.48 0-1.92 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,20.011605,61.22177)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0-10.56-10.44'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,19.716013,60.926179)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0 34.92-12.12'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,20.011605,61.22177)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0 13.08-11.52'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,26.455466,60.689699)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0 18.36-11.4'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,30.47549,61.22177)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0-21.12-11.52'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,26.5737,60.571458)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0 5.4-12.84'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,30.47549,61.22177)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0-32.4-11.52'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,20.011605,61.22177)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0V-10.44'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,31.716969,60.689699)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0-5.04-12.6'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,26.455466,60.689699)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0-2.28-13.8'})
    x43 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.487', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x43, 't0028', x='122.52', y='-208.156', n=1)
    x44 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '16.264', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x44, 't0029', x='116.28', y='-212.11602', n=1)
    x45 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.461', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x45, 't0030', x='123', y='-114.07601', n=1)
    x46 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '16.219', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x46, 't0031', x='116.76', y='-118.15601', n=1)
    x47 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '12.231', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x47, 't0032', x='226.44 234.83998 242.04003 249.96002 257.04 264.12 267.72007 275.88005 281.04005 286.44004 294.12004 299.28004 306.36003 314.27998 320.39997 325.31993 332.51997 337.67997 341.27998 353.99995 362.0357 370.1957 378.11567 381.71574 388.91999 392.52', y='-93.43601', n=26)
    S(x47, 't0033', x='230.76001 234.36003 242.40001 250.0801 253.68001 266.28 274.44007 282.48008 290.52003 294.11997 301.2 306.0001 313.2 316.68586 324.84587 328.3317 331.81755 335.53755 339.02339 342.50923 345.99507 354.03507 359.31507 368.67518 376.47505 380.07508 383.5609 387.04676', y='-78.67601', n=28)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,130.14844,152.49996)', 'd': 'M0 0H46.2V-30.12H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,130.26668,152.55908)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H46.08V-30H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,132.39493,154.15525)', 'd': 'M0 0H46.2V-30.12H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,132.51316,154.2735)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H46.08V-30H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,134.70052,155.86969)', 'd': 'M0 0H46.2V-30.12H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,134.75965,155.9288)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H46.08V-30.12H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,140.43497,159.535)', 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,140.43497,159.535)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,144.455,159.535)', 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.52 1.44 5.52 0 5.52-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,144.455,159.535)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.52 1.44 5.52 0 5.52-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,148.47502,159.535)', 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,148.47502,159.535)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,136.41495,166.21533)', 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,136.41495,166.21533)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,140.43497,166.21533)', 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,140.43497,166.21533)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,144.455,166.21533)', 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,144.455,166.21533)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,148.47502,166.21533)', 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,148.47502,166.21533)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,152.49504,166.21533)', 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,152.49504,166.21533)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,141.79468,160.89472)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0-8.16-8.16'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,141.55821,160.71735)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 26.88-9.24'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,149.83473,160.89472)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0-16.32-8.88'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,149.83473,160.89472)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0-24.96-8.88'})
    x48 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x48, 't0034', x='289.44 296.63999 299.76 307.92 314.99998', y='-173.356', n=5)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,132.86786,180.99483)', 'd': 'M0 0H41.64V-27H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,132.92697,181.05396)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H41.52V-26.88H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,134.87789,182.47278)', 'd': 'M0 0H41.64V-27H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,134.99611,182.591)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H41.52V-26.88H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,136.947,184.00986)', 'd': 'M0 0H41.64V-27H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,137.00612,184.06897)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H41.52V-26.88H0V0Z'})
    x49 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.565', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x49, 't0035', x='274.56 277.68003 280.68006 288.00004 292.92 301.5601 304.6801 312.72013 319.92008', y='-118.636', n=9)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,141.73557,187.20221)', 'd': 'M0 0C0 1.44 1.32 2.64 2.76 2.64 4.32 2.64 5.52 1.44 5.52-.12 5.52-1.56 4.32-2.76 2.76-2.76 1.32-2.76 0-1.56 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,141.73557,187.26134)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.56 1.32 2.76 2.76 2.76 4.32 2.76 5.52 1.56 5.52 0 5.52-1.44 4.32-2.64 2.76-2.64 1.32-2.64 0-1.44 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,145.75559,187.20221)', 'd': 'M0 0C.12 1.44 1.32 2.64 2.76 2.64 4.32 2.64 5.52 1.44 5.52-.12 5.52-1.56 4.32-2.76 2.76-2.76 1.32-2.76 .12-1.56 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,145.8147,187.26134)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.56 1.2 2.76 2.64 2.76 4.2 2.76 5.4 1.56 5.4 0 5.4-1.44 4.2-2.64 2.64-2.64 1.2-2.64 0-1.44 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,149.77562,187.20221)', 'd': 'M0 0C.12 1.44 1.32 2.64 2.76 2.64 4.32 2.64 5.52 1.44 5.52-.12 5.52-1.56 4.32-2.76 2.76-2.76 1.32-2.76 .12-1.56 0 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,149.83473,187.26134)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.56 1.2 2.76 2.64 2.76 4.2 2.76 5.4 1.56 5.4 0 5.4-1.44 4.2-2.64 2.64-2.64 1.2-2.64 0-1.44 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,137.71553,193.88256)', 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.52 1.44 5.52 0 5.52-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,137.71553,193.88256)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.52 1.44 5.52 0 5.52-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,141.73557,193.88256)', 'd': 'M0 0C0 1.44 1.32 2.64 2.76 2.64 4.32 2.64 5.52 1.44 5.52 0 5.52-1.56 4.32-2.76 2.76-2.76 1.32-2.76 0-1.56 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,141.73557,193.88256)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.44 1.32 2.64 2.76 2.64 4.32 2.64 5.52 1.44 5.52 0 5.52-1.56 4.32-2.76 2.76-2.76 1.32-2.76 0-1.56 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,145.75559,193.88256)', 'd': 'M0 0C.12 1.44 1.32 2.64 2.76 2.64 4.32 2.64 5.52 1.44 5.52 0 5.52-1.56 4.32-2.76 2.76-2.76 1.32-2.76 .12-1.56 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,145.8147,193.88256)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.44 1.2 2.64 2.64 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.64-2.76 1.2-2.76 0-1.56 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,149.77562,193.88256)', 'd': 'M0 0C.12 1.44 1.32 2.64 2.76 2.64 4.32 2.64 5.52 1.44 5.52 0 5.52-1.56 4.32-2.76 2.76-2.76 1.32-2.76 .12-1.56 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,149.83473,193.88256)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.44 1.2 2.64 2.64 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.64-2.76 1.2-2.76 0-1.56 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,153.79564,193.88256)', 'd': 'M0 0C.12 1.44 1.32 2.64 2.88 2.64 4.32 2.64 5.52 1.44 5.52 0 5.52-1.56 4.32-2.76 2.88-2.76 1.32-2.76 .12-1.56 0 0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,153.85475,193.88256)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0C0 1.44 1.2 2.64 2.76 2.64 4.2 2.64 5.4 1.44 5.4 0 5.4-1.56 4.2-2.76 2.76-2.76 1.2-2.76 0-1.56 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,143.09528,188.56194)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 10.08-8.88'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,148.06119,188.20723)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 14.16-8.76'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,148.17943,188.08899)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 4.08-9.84'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,167.09719,163.55503)', 'd': 'M0 0 5.4-3V-2.28L.12-5.4 0-5.52V-5.64-5.76-5.88-6L.12-6.12H.24L.36-6.24H.48L.6-6.12 6.48-2.52 .48 .72 .36 .84H.24L.12 .72H0L-.12 .6V.48L-.24 .36-.12 .12 0 0ZM-19.56-3.6 5.64-3 5.52-2.16-19.56-2.64V-3.6Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,167.51102,193.0549)', 'd': 'M0 0 5.28 3.12V2.28L0 5.4V5.52L-.12 5.64V5.76 5.88 6L0 6.12 .12 6.24H.24 .36L.48 6.12 6.36 2.64 .48-.72 .36-.84H.24L.12-.72H0L-.12-.6-.24-.48V-.36L-.12-.24V-.12L0 0ZM-19.56 3.24 5.52 3.12V2.28L-19.56 2.4V3.24Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,178.9799,158.35263)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,178.9799,158.41176)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.76V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,178.9799,162.60913)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,178.9799,162.66825)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.76V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,178.9799,166.86563)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,178.9799,166.92475)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.76V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,174.60517,158.35263)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,174.66429,158.41176)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.88V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,174.60517,162.60913)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,174.66429,162.66825)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.88V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,174.60517,166.86563)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,174.66429,166.92475)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.88V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,178.9799,185.72428)', 'd': 'M0 0V-8.76H-8.88V0H0Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,178.9799,185.72428)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.88H-8.76V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,178.9799,189.98076)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,178.9799,190.03989)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.76V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,178.9799,194.23726)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,178.9799,194.29639)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.76V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,174.60517,185.72428)', 'd': 'M0 0V-8.76H-8.88V0H0Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,174.66429,185.72428)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.88H-8.88V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,174.60517,189.98076)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,174.66429,190.03989)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.88V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,174.60517,194.23726)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,174.66429,194.29639)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.88V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,181.52199,173.0139)', 'd': 'M0 0 3.12-5.28H2.4L5.4 0 5.52 .12 5.64 .24H5.76 5.88L6 .12H6.12L6.24 0V-.12-.36L6.12-.48 2.76-6.36-.72-.48V-.36L-.84-.12-.72 0V.12H-.6L-.48 .24H-.36-.12L0 .12V0ZM-5.16 17.76H3.12V-5.52H2.28V17.4L2.76 16.92H-5.16V17.76Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,182.8817,176.14716)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-12.48M-6.36-6.24H6.24'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,179.74845,179.22129)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0 3.48 2.88 6.24 6.36 6.24 9.84 6.24 12.6 3.48 12.6 0 12.6-3.48 9.84-6.24 6.36-6.24 2.88-6.24 0-3.48 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,181.52199,185.4878)', 'd': 'M0 0 3.12 5.28H2.4L5.4 0 5.52-.12H5.64 5.76 5.88 6L6.12 0 6.24 .12V.24 .36L6.12 .48 2.76 6.36-.72 .48V.36L-.84 .24-.72 .12V0L-.6-.12H-.48-.36-.12 0V0ZM-5.16-14.04H3.12V5.52H2.28V-13.68L2.76-13.2H-5.16V-14.04Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,193.58206,177.6251)', 'd': 'M0 0 5.28-3V-2.28L.12-5.4 0-5.52-.12-5.64V-5.76-5.88-6L0-6.12H.12L.24-6.24H.36L.48-6.12 6.36-2.64 .36 .72 .24 .84H.12L0 .72H-.12V.6L-.24 .48V.36 .24L-.12 .12 0 0ZM-14.64-3.36 5.52-3V-2.16L-14.64-2.52V-3.36Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,102.303859,171.41771)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c18'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,102.303859,171.47684)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.76V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,102.303859,175.67421)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c18'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,102.303859,175.73332)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.76V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,102.303859,179.9307)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c18'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,102.303859,179.98983)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.76V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,97.92912,171.41771)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c18'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,97.98825,171.47684)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.88V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,97.92912,175.67421)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c18'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,97.98825,175.73332)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.88V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,97.92912,179.9307)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c18'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,97.98825,179.98983)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.88V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,113.240688,176.62009)', 'd': 'M0 0 5.16-3.12V-2.28L0-5.4-.12-5.52-.24-5.64V-5.76-5.88-6L-.12-6.12 0-6.24H.12 .24L.36-6.12 6.36-2.76 .36 .72H.24 .12 0-.12L-.24 .6V.48 .24 .12L-.12 0H0ZM-21.96-3.24 5.4-3.12V-2.28L-21.96-2.4V-3.24Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,113.89099,160.8356)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0 10.56 8.52 19.08 19.08 19.08H127.32C137.76 19.08 146.28 10.56 146.28 0V-75.96C146.28-86.4 137.76-94.92 127.32-94.92H19.08C8.52-94.92 0-86.4 0-75.96V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,125.064289,171.47684)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,125.064289,171.53595)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.88V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,125.064289,175.73332)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,125.064289,175.79245)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.88V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,125.064289,180.04895)', 'd': 'M0 0V-8.76H-8.88V0H0Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,125.064289,180.04895)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.88V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,120.68956,171.47684)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,120.68956,171.53595)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.76V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,120.68956,175.73332)', 'd': 'M0 0V-8.88H-8.88V0H0Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,120.68956,175.79245)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.76V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,120.68956,180.04895)', 'd': 'M0 0V-8.76H-8.88V0H0Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,120.68956,180.04895)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-8.76H-8.76V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,128.13842,162.60913)', 'd': 'M0 0 4.32 4.2 3.6 4.44 5.16-1.44V-1.56L5.28-1.68 5.4-1.8H5.52 5.64 5.76L5.88-1.68 6-1.56V-1.44-1.32L4.32 5.4-.6 .6-.72 .48-.84 .36V.24L-.72 .12V0L-.6-.12H-.48-.24-.12L0 0ZM-5.76-31.32 4.44 4.44 3.6 4.68-6.6-31.08-5.76-31.32Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,129.97109,186.07898)', 'd': 'M0 0 5.76-2.16 5.16-2.64 4.2 3.36V3.48 3.6L4.32 3.72 4.44 3.84H4.56 4.68 4.8L4.92 3.72 5.04 3.6V3.48L6.12-3.24-.36-.84H-.48V-.72L-.6-.6V-.48-.36L-.48-.24-.36-.12-.24 0H-.12 0ZM-9.6 16.8 5.88-2.28 5.16-2.88-10.32 16.2-9.6 16.8Z'})
    x50 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '8.493', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x50, 't0036', x='214.92', y='-141.916', n=1)
    x51 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '14.56', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x51, 't0037', x='197.76', y='-145.636', n=1)
    x52 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '8.493', 'font-family': F['f03']})
    S(x52, 't0038', x='207.36 203.64', y='-141.916', n=2)
    x53 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '8.493', 'font-family': F['f03']})
    S(x53, 't0039', x='207.36 203.64', y='-141.916', n=2)
    g54 = E(g17, 'g', {'clip-path': 'url(#clip_3)'})
    x55 = E(g54, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.37161619 0 -0 .653104 -5.054428 262.96983)', 'font-size': '8.649043', 'font-family': F['f03']})
    S(x55, 't0040', x='333.59809', y='-113.92961', n=1)
    x56 = E(g54, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.37161619 0 -0 .653104 -5.054428 262.96983)', 'font-size': '8.649043', 'font-family': F['f03']})
    S(x56, 't0041', x='333.59809', y='-113.92961', n=1)
    g57 = E(g17, 'g', {'clip-path': 'url(#clip_4)'})
    x58 = E(g57, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.37161619 0 -0 .653104 -5.054428 262.96983)', 'font-size': '8.649043', 'font-family': F['f03']})
    S(x58, 't0042', x='341.87043', y='-113.92961', n=1)
    x59 = E(g57, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.37161619 0 -0 .653104 -5.054428 262.96983)', 'font-size': '8.649043', 'font-family': F['f03']})
    S(x59, 't0043', x='341.87043', y='-113.92961', n=1)
    E(g17, 'g', {'clip-path': 'url(#clip_5)'})
    x60 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '8.533', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x60, 't0044', x='254.04', y='-150.916', n=1)
    E(g17, 'g', {'clip-path': 'url(#clip_6)'})
    x61 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '8.533', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x61, 't0045', x='262.2 251.64008', y='-140.596', n=2)
    x62 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '14.627', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x62, 't0046', x='246.36002', y='-144.316', n=1)
    x63 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '8.533', 'font-family': F['f03']})
    S(x63, 't0047', x='255.48001', y='-140.596', n=1)
    x64 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '8.533', 'font-family': F['f03']})
    S(x64, 't0048', x='255.48001', y='-140.596', n=1)
    E(g17, 'g', {'clip-path': 'url(#clip_7)'})
    x65 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '8.493', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x65, 't0049', x='428.64', y='-142.516', n=1)
    E(g17, 'g', {'clip-path': 'url(#clip_8)'})
    x66 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '8.493', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x66, 't0050', x='417.36', y='-142.516', n=1)
    x67 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '14.56', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x67, 't0051', x='411.84', y='-146.23601', n=1)
    x68 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '8.493', 'font-family': F['f03']})
    S(x68, 't0052', x='421.56', y='-142.516', n=1)
    x69 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '8.493', 'font-family': F['f03']})
    S(x69, 't0053', x='421.56', y='-142.516', n=1)
    x70 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '8.886', 'font-family': F['f03']})
    S(x70, 't0054', x='367.8 352.92005', y='-172.03601', n=2)
    x71 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '8.886', 'font-family': F['f03']})
    S(x71, 't0055', x='367.8 352.92005', y='-172.03601', n=2)
    E(g17, 'g', {'clip-path': 'url(#clip_9)'})
    x72 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '8.886', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x72, 't0056', x='361.08 365.88', y='-172.036', n=2)
    E(g17, 'g', {'clip-path': 'url(#clip_10)'})
    x73 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '8.886', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x73, 't0057', x='348.12', y='-172.036', n=1)
    x74 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '15.234', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x74, 't0058', x='341.76', y='-175.87599', n=1)
    x75 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.373', 'font-family': F['f03']})
    S(x75, 't0059', x='375.24003 357.84004', y='-117.43599', n=2)
    x76 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.373', 'font-family': F['f03']})
    S(x76, 't0060', x='375.24003 357.84004', y='-117.43599', n=2)
    E(g17, 'g', {'clip-path': 'url(#clip_11)'})
    x77 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.373', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x77, 't0061', x='372.48', y='-117.436', n=1)
    E(g17, 'g', {'clip-path': 'url(#clip_12)'})
    x78 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.373', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x78, 't0062', x='366.72 352.56', y='-117.436', n=2)
    x79 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '16.067', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x79, 't0063', x='345.6', y='-121.395999', n=1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,288.9394,56.728807)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,288.9394,56.728807)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,288.9394,61.694704)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,288.9394,61.694704)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,288.9394,66.60149)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,288.9394,66.660617)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,283.79615,56.728807)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,283.85523,56.728807)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,283.79615,61.694704)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,283.85523,61.694704)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,283.79615,66.60149)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,283.85523,66.660617)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,55.90114)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,55.96025)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,60.86705)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,60.86705)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,65.83296)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,65.83296)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,55.90114)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,55.96025)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,60.86705)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,60.86705)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,65.83296)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,65.83296)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,126.12842,64.9462)', 'd': 'M0 0 5.28 3V2.16L.12 5.4 0 5.52-.12 5.64V5.76 5.88L0 6V6.12H.12L.36 6.24H.48L.6 6.12 6.36 2.52 .36-.72 .24-.84H.12L0-.72H-.12L-.24-.6V-.48-.36-.24L-.12-.12 0 0ZM-18.48 3.6 5.52 3V2.16L-18.48 2.64V3.6Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,143.21352,62.640596)', 'd': 'M0 0C1.44-.12 2.52-1.2 2.52-2.52 2.52-3.96 1.44-5.04 0-5.04-1.32-5.04-2.4-3.96-2.4-2.52-2.4-1.2-1.32-.12 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,143.21352,62.699708)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.4 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.4-2.4-1.08-1.32 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,138.83878,62.640596)', 'd': 'M0 0C1.32-.12 2.52-1.2 2.52-2.52 2.52-3.96 1.32-5.04 0-5.04-1.32-5.04-2.52-3.96-2.52-2.52-2.52-1.2-1.32-.12 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,138.83878,62.699708)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.32 0 2.52-1.08 2.52-2.4 2.52-3.84 1.32-4.92 0-4.92-1.32-4.92-2.52-3.84-2.52-2.4-2.52-1.08-1.32 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,134.40493,62.640596)', 'd': 'M0 0C1.44-.12 2.52-1.2 2.52-2.52 2.52-3.96 1.44-5.04 .12-5.04-1.32-5.04-2.4-3.96-2.4-2.52-2.4-1.2-1.32-.12 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,134.46407,62.699708)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.32 0 2.4-1.08 2.4-2.4 2.4-3.84 1.32-4.92 0-4.92-1.44-4.92-2.52-3.84-2.52-2.4-2.52-1.08-1.44 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,226.80638,65.53737)', 'd': 'M0 0 5.4 2.88V2.16L.24 5.4 .12 5.52 0 5.64V5.76 5.88 6L.12 6.12H.24L.36 6.24 .48 6.12H.72L6.48 2.52 .48-.72 .36-.84H.12 0L-.12-.72V-.6L-.24-.48V-.36L-.12-.24V-.12L0 0ZM-13.92 3.6 5.64 3 5.52 2.04-13.92 2.64V3.6Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,177.08814,58.85704)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0 2.88 2.4 5.28 5.28 5.28H81.36C84.24 5.28 86.52 2.88 86.52 0V-20.88C86.52-23.76 84.24-26.16 81.36-26.16H5.28C2.4-26.16 0-23.76 0-20.88V0Z'})
    x80 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '12.231', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x80, 't0064', x='378.24 386.27995 393.96003 397.5599 410.15998 418.31996 426.35997 434.40003 438.0001', y='-399.556', n=9)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,166.62425,56.728807)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c20'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,166.68337,56.728807)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.44V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,166.62425,61.694704)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c20'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,166.68337,61.694704)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.44V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,166.62425,66.60149)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c20'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,166.68337,66.660617)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.44V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,161.5401,56.728807)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c20'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,161.5401,56.728807)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,161.5401,61.694704)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c20'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,161.5401,61.694704)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,161.5401,66.60149)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c20'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,161.5401,66.660617)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,173.95487,65.360019)', 'd': 'M0 0 5.28 3.12V2.4L0 5.4-.12 5.52V5.64L-.24 5.76-.12 5.88V6L0 6.12 .12 6.24H.24 .36 .48L6.36 2.76 .48-.72H.36 .24 .12L0-.6H-.12L-.24-.36V-.24L-.12-.12V0H0ZM-15.36 3.24 5.52 3.12V2.28H-15.36V3.24Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,240.16704,56.787919)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,240.16704,56.84703)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,240.16704,61.753816)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,240.16704,61.753816)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,240.16704,66.71974)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,240.16704,66.71974)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,235.08289,56.787919)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,235.08289,56.84703)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,235.08289,61.753816)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,235.08289,61.753816)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,235.08289,66.71974)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,235.08289,66.71974)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,246.78826,65.71474)', 'd': 'M0 0 5.28 3V2.28L.12 5.4 0 5.52-.12 5.64V5.76 5.88 6L0 6.12 .12 6.24H.24 .36L.48 6.12 6.36 2.64 .48-.72H.36L.24-.84 .12-.72H0L-.12-.6-.24-.48V-.36L-.12-.12V0H0ZM-13.44 3.24 5.52 3.12V2.28L-13.44 2.4V3.24Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,93.14057,82.031299)', 'd': 'M0 0C0-1.32-1.2-2.52-2.64-2.52-4.08-2.52-5.28-1.32-5.28 0-5.28 1.32-4.08 2.52-2.64 2.52-1.2 2.52 0 1.32 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,93.14057,82.031299)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0-1.32-1.2-2.52-2.64-2.52-4.08-2.52-5.28-1.32-5.28 0-5.28 1.32-4.08 2.52-2.64 2.52-1.2 2.52 0 1.32 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,93.14057,77.656558)', 'd': 'M0 0C0-1.44-1.2-2.52-2.64-2.52-4.08-2.52-5.28-1.44-5.28 0-5.28 1.32-4.08 2.4-2.64 2.4-1.2 2.4 0 1.32 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,93.14057,77.656558)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0-1.44-1.2-2.52-2.64-2.52-4.08-2.52-5.28-1.44-5.28 0-5.28 1.32-4.08 2.4-2.64 2.4-1.2 2.4 0 1.32 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,93.14057,73.28183)', 'd': 'M0 0C0-1.44-1.2-2.52-2.64-2.52-4.08-2.52-5.28-1.44-5.28-.12-5.28 1.32-4.08 2.4-2.64 2.4-1.2 2.4 0 1.32 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,93.14057,73.34096)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0-1.32-1.2-2.4-2.64-2.4-4.08-2.4-5.28-1.32-5.28 0-5.28 1.44-4.08 2.52-2.64 2.52-1.2 2.52 0 1.44 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,83.3861,64.47325)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0C0 18.72 15.24 33.84 33.96 33.84H391.44C410.16 33.84 425.4 18.72 425.4 0V-135.6C425.4-154.32 410.16-169.56 391.44-169.56H33.96C15.24-169.56 0-154.32 0-135.6V0Z'})
    x81 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '12.231', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x81, 't0065', x='423.6 436.19999 444.12004 447.84 452.88 456.47996 464.63999 468.35997 475.44 479.16 487.19578 495.1158 500.27583 506.6358 514.5558 521.6358 527.6358 534.83578 538.4358 546.7158 554.6358 561.7158 565.4358', y='-244.396', n=23)
    S(x81, 't0066', x='183.72 191.75577 200.03583 207.59583', y='-273.796', n=4)
    S(x81, 't0067', x='181.2 189.23577 197.51583 205.07582', y='-342.076', n=4)
    S(x81, 't0068', x='182.52 190.55577 198.83583 206.8758', y='-399.556', n=4)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,264.1098,62.640596)', 'd': 'M0 0C1.44-.12 2.52-1.2 2.52-2.52 2.52-3.96 1.44-5.04 .12-5.04-1.32-5.04-2.4-3.96-2.4-2.52-2.4-1.2-1.32-.12 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,264.16896,62.699708)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.32 0 2.4-1.08 2.4-2.4 2.4-3.84 1.32-4.92 0-4.92-1.44-4.92-2.52-3.84-2.52-2.4-2.52-1.08-1.44 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,259.7351,62.640596)', 'd': 'M0 0C1.44-.12 2.52-1.2 2.52-2.52 2.52-3.96 1.44-5.04 0-5.04-1.32-5.04-2.4-3.96-2.4-2.52-2.4-1.2-1.32-.12 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,259.7351,62.699708)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.4 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.4-2.4-1.08-1.32 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,255.36034,62.640596)', 'd': 'M0 0C1.44-.12 2.52-1.2 2.52-2.52 2.52-3.96 1.44-5.04 0-5.04-1.32-5.04-2.4-3.96-2.4-2.52-2.4-1.2-1.32-.12 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,255.36034,62.699708)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.4 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.4-2.4-1.08-1.32 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,276.11079,86.40604)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c22'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,276.11079,86.40604)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,276.11079,91.37193)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c22'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,276.11079,91.37193)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,276.11079,96.33786)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c22'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,276.11079,96.33786)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,271.02668,86.40604)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c22'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,271.02668,86.40604)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,271.02668,91.37193)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c22'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,271.02668,91.37193)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,271.02668,96.33786)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c22'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,271.02668,96.33786)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,85.93309)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,85.9922)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,90.899)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,90.958118)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,95.8649)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,95.92403)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,85.93309)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,85.9922)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,90.899)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,90.958118)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,95.8649)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,95.92403)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,124.473117,95.096378)', 'd': 'M0 0 5.4 2.88V2.04L.24 5.4H.12V5.52L0 5.76V5.88L.12 6 .24 6.12H.36 .48 .6 .72L6.48 2.4 .48-.84H.24 .12 0L-.12-.72V-.6L-.24-.48V-.36L-.12-.24V-.12L0 0ZM-15.12 3.72 5.64 2.88V2.04L-15.12 2.88V3.72Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,262.8092,95.214618)', 'd': 'M0 0 5.28 3V2.28L0 5.4V5.52L-.12 5.64V5.76 5.88 6L0 6.12H.12L.24 6.24H.36L.48 6.12 6.36 2.64 .36-.72 .24-.84H.12L0-.72H-.12L-.24-.6V-.48-.36-.24L-.12-.12 0 0ZM-26.52 3.48 5.52 3.12V2.16L-26.52 2.52V3.48Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,207.12007,88.53429)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0 2.88 2.4 5.16 5.28 5.16H81.36C84.24 5.16 86.52 2.88 86.52 0V-21C86.52-23.88 84.24-26.28 81.36-26.28H5.28C2.4-26.28 0-23.88 0-21V0Z'})
    x82 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '12.231', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x82, 't0069', x='439.2 447.23997 454.92005 458.63996 471.24003 479.2758 487.4358 495.35566 498.95573', y='-338.116', n=9)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,127.66548,88.711627)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0 2.88 2.28 5.16 5.28 5.16H81.24C84.24 5.16 86.52 2.88 86.52 0V-21C86.52-23.88 84.24-26.28 81.24-26.28H5.28C2.28-26.28 0-23.88 0-21V0Z'})
    x83 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '12.231', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x83, 't0070', x='282 290.03996 297.72004 301.43995 314.04 322.07579 330.23579 338.15565 341.7557', y='-338.116', n=9)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,180.81256,92.436069)', 'd': 'M0 0 5.4-3V-2.28L.12-5.4 0-5.52V-5.64L-.12-5.76V-5.88L0-6 .12-6.12 .36-6.24H.48L.6-6.12 6.48-2.64 .48 .72 .36 .84H.24L.12 .72H0L-.12 .6V.48 .36 .24L0 .12V0ZM-21.36-3.36 5.52-3.12V-2.16L-21.36-2.52V-3.36Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,194.17324,86.22867)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,194.17324,86.22867)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,194.17324,91.194599)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,194.17324,91.194599)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,194.17324,96.10138)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,194.17324,96.16049)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,189.02997,86.22867)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,189.08908,86.22867)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,189.02997,91.194599)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,189.08908,91.194599)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,189.02997,96.10138)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,189.08908,96.16049)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,203.69124,92.37694)', 'd': 'M0 0 5.28-3V-2.28L0-5.4-.12-5.52V-5.64L-.24-5.76V-5.88L-.12-6V-6.12H0L.24-6.24H.36L.48-6.12 6.36-2.64 .36 .72 .24 .84H.12L0 .72H-.12L-.24 .6V.48 .36 .24L-.12 .12 0 0ZM-19.8-3.24 5.52-3.12V-2.28L-19.8-2.4V-3.24Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,153.79564,65.71474)', 'd': 'M0 0 5.28 3 5.16 2.28 0 5.4-.12 5.52-.24 5.64V5.76 5.88L-.12 6V6.12H0L.12 6.24H.24L.48 6.12 6.36 2.64 .36-.72 .24-.84H.12L0-.72H-.12L-.24-.6V-.48-.36-.24L-.12-.12 0 0ZM-13.92 3.24 5.4 3.12V2.28L-13.92 2.4V3.24Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,275.57875,65.47826)', 'd': 'M0 0 5.4 2.88V2.16L.12 5.4H0V5.52L-.12 5.64 0 5.76V6H.12L.24 6.12H.36 .48 .6L6.48 2.52 .48-.84H.36 .24 .12L0-.72-.12-.6V-.48-.36-.24-.12L0 0ZM-15.24 3.36 5.52 3V2.16L-15.24 2.52V3.36Z'})
    x84 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x84, 't0071', x='242.04', y='-374.716', n=1)
    x85 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '17.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x85, 't0072', x='235.56', y='-379.036', n=1)
    x86 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.193', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x86, 't0073', x='240.48', y='-315.79603', n=1)
    x87 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '15.76', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x87, 't0074', x='234', y='-319.756', n=1)
    x88 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.193', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x88, 't0075', x='242.04', y='-248.11602', n=1)
    x89 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '15.76', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x89, 't0076', x='235.56', y='-252.07602', n=1)
    x90 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x90, 't0077', x='348', y='-373.276', n=1)
    x91 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '17.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x91, 't0078', x='327.24', y='-377.596', n=1)
    x92 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f03']})
    S(x92, 't0079', x='338.88 334.44004', y='-373.276', n=2)
    x93 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f03']})
    S(x93, 't0080', x='338.88 334.44004', y='-373.276', n=2)
    x94 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x94, 't0081', x='501.6', y='-374.716', n=1)
    x95 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x95, 't0082', x='487.08', y='-374.716', n=1)
    x96 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '17.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x96, 't0083', x='479.87998', y='-379.036', n=1)
    x97 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f03']})
    S(x97, 't0084', x='492.47999', y='-374.716', n=1)
    x98 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f03']})
    S(x98, 't0085', x='492.47999', y='-374.716', n=1)
    x99 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.947', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x99, 't0086', x='597.24', y='-372.316', n=1)
    x100 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '17.053', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x100, 't0087', x='576.72', y='-376.636', n=1)
    x101 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.947', 'font-family': F['f03']})
    S(x101, 't0088', x='588.12 583.80007', y='-372.31599', n=2)
    x102 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.947', 'font-family': F['f03']})
    S(x102, 't0089', x='588.12 583.80007', y='-372.31599', n=2)
    x103 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x103, 't0090', x='405.36', y='-314.116', n=1)
    x104 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x104, 't0091', x='391.56', y='-314.116', n=1)
    x105 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '17.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x105, 't0092', x='384', y='-318.436', n=1)
    x106 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f03']})
    S(x106, 't0093', x='396.48', y='-314.116', n=1)
    x107 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f03']})
    S(x107, 't0094', x='396.48', y='-314.116', n=1)
    x108 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.947', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x108, 't0095', x='400.68', y='-250.876', n=1)
    x109 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.947', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x109, 't0096', x='387.36', y='-250.876', n=1)
    x110 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '17.053', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x110, 't0097', x='379.91999', y='-255.19602', n=1)
    x111 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.947', 'font-family': F['f03']})
    S(x111, 't0098', x='392.03999', y='-250.876', n=1)
    x112 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.947', 'font-family': F['f03']})
    S(x112, 't0099', x='392.03999', y='-250.876', n=1)
    x113 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.947', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x113, 't0100', x='572.4', y='-312.316', n=1)
    x114 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.947', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x114, 't0101', x='558.12', y='-312.316', n=1)
    x115 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '17.053', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x115, 't0102', x='551.27999', y='-316.63603', n=1)
    x116 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.947', 'font-family': F['f03']})
    S(x116, 't0103', x='563.63998', y='-312.316', n=1)
    x117 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.947', 'font-family': F['f03']})
    S(x117, 't0104', x='563.63998', y='-312.316', n=1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,345.98829,93.85489)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-14.64M-7.32-7.32H7.32'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,342.38209,97.46109)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0 4.08 3.24 7.32 7.32 7.32 11.4 7.32 14.64 4.08 14.64 0 14.64-4.08 11.4-7.32 7.32-7.32 3.24-7.32 0-4.08 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,344.62855,90.72165)', 'd': 'M0 0 3.12-5.28H2.4L5.4 0 5.52 .12 5.64 .24H5.76 5.88 6L6.12 .12 6.24 0V-.12-.24-.36L2.76-6.36-.72-.36V-.24-.12 0L-.6 .12V.24H-.36-.24-.12L0 .12V0ZM-36 61.8H3.24V-5.4H2.28V61.32L2.76 60.84H-36V61.8Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,356.33393,95.92403)', 'd': 'M0 0 5.28-2.88V-2.16L.12-5.4 0-5.52-.12-5.76V-5.88L0-6 .12-6.12H.24 .36 .48 .6L6.36-2.52 .36 .72 .24 .84H.12 0L-.12 .72-.24 .6V.48 .36 .24L-.12 .12 0 0ZM-13.68-3.6 5.52-2.88V-2.04L-13.68-2.64V-3.6Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,323.05049,82.85895)', 'd': 'M0 0C0-.84-.6-1.44-1.2-1.44-1.92-1.44-2.52-.84-2.52-.12-2.52 .6-1.92 1.2-1.2 1.2-.6 1.2 0 .6 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,323.05049,82.91806)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0-.72-.6-1.32-1.2-1.32-1.92-1.32-2.52-.72-2.52 0-2.52 .72-1.92 1.32-1.2 1.32-.6 1.32 0 .72 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,323.05049,80.553348)', 'd': 'M0 0C0-.72-.6-1.32-1.2-1.32-1.92-1.32-2.52-.72-2.52 0-2.52 .72-1.92 1.32-1.2 1.32-.6 1.32 0 .72 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,323.05049,80.553348)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0-.72-.6-1.32-1.2-1.32-1.92-1.32-2.52-.72-2.52 0-2.52 .72-1.92 1.32-1.2 1.32-.6 1.32 0 .72 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,323.05049,78.18863)', 'd': 'M0 0C0-.84-.6-1.44-1.2-1.44-1.92-1.44-2.52-.84-2.52-.12-2.52 .6-1.92 1.2-1.2 1.2-.6 1.2 0 .6 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,323.05049,78.24774)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0-.72-.6-1.32-1.2-1.32-1.92-1.32-2.52-.72-2.52 0-2.52 .72-1.92 1.32-1.2 1.32-.6 1.32 0 .72 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,116.5562)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,116.5562)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,121.46301)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,121.522129)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,126.42891)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,126.48802)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,116.5562)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,116.5562)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,121.46301)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,121.522129)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,126.42891)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,126.48802)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    x118 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x118, 't0105', x='675.6', y='-382.636', n=1)
    x119 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x119, 't0106', x='661.32', y='-382.636', n=1)
    x120 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '17.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x120, 't0107', x='654.24', y='-386.956', n=1)
    x121 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f03']})
    S(x121, 't0108', x='666.6', y='-382.636', n=1)
    x122 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f03']})
    S(x122, 't0109', x='666.6', y='-382.636', n=1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,339.24879,96.16049)', 'd': 'M0 0 5.16-3V-2.28L0-5.4H-.12L-.24-5.52V-5.64-5.76-6H-.12L0-6.12H.12 .24 .36L6.36-2.64 .36 .84H.24 .12 0L-.12 .72-.24 .6V.48 .36 .24L-.12 .12 0 0ZM-25.08-3.24H-8.88V-2.64L-9.36-3.12H5.4V-2.16H-9.84V-2.76L-9.36-2.4H-25.08V-3.24Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,344.62855,104.20055)', 'd': 'M0 0 3.12 5.28H2.4L5.4 0 5.52-.12 5.64-.24H5.76 5.88L6-.12H6.12L6.24 0V.12 .36 .48L2.76 6.36-.72 .48V.36 .12 0L-.6-.12-.36-.24H-.24-.12L0-.12V0ZM-36-40.68H3.24V5.52H2.28V-40.32L2.76-39.84H-36V-40.68Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,370.34486,90.07135)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,370.34486,90.13046)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,370.34486,95.03725)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,370.34486,95.096378)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,370.34486,100.003177)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,370.34486,100.06229)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,365.26075,90.07135)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,365.26075,90.13046)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,365.26075,95.03725)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,365.26075,95.096378)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,365.26075,100.003177)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,365.26075,100.06229)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    x123 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.932', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x123, 't0110', x='754.68', y='-302.716', n=1)
    x124 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '17.026', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x124, 't0111', x='745.56', y='-306.916', n=1)
    x125 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '12.231', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x125, 't0112', x='641.28 650.52 658.68 666.83999 672 679.0801 687.24008 694.32009 699.3601 706.44009 711.2401 718.44009 721.9259 730.0859 733.5717 737.05758 740.7776 748.09756 751.6976', y='-241.75598', n=19)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,243.3594,173.0139)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0C0 9.6 7.8 17.4 17.4 17.4H263.76C273.36 17.4 281.16 9.6 281.16 0V-69.6C281.16-79.32 273.36-87 263.76-87H17.4C7.8-87 0-79.32 0-69.6V0Z'})
    x126 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '12.231', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x126, 't0113', x='577.08 582.84 590.8758 594.47579 602.5158 607.5558 611.1558 617.87588 625.0758 632.1558 637.31588 645.2359 648.9559 656.8759 665.0359 668.6359 681.2359 689.3959 697.55599 705.4759', y='-80.476', n=20)
    x127 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '12.231', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x127, 't0114', x='709.08407', y='-80.476', n=1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,193.1091,117.73857)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,193.1091,117.73857)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,193.1091,122.70448)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,193.1091,122.70448)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,193.1091,127.670398)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,193.1091,127.670398)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,188.02497,117.73857)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,188.02497,117.73857)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,188.02497,122.70448)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,188.02497,122.70448)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,188.02497,127.670398)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,188.02497,127.670398)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,117.73857)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,117.73857)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,122.70448)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,122.70448)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,127.670398)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,117.02425,127.670398)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,117.73857)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,117.73857)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,122.70448)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,122.70448)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,127.670398)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,111.940097,127.670398)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,128.67049,120.33977)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0 2.88 2.28 5.28 5.16 5.28H81.24C84.12 5.28 86.52 2.88 86.52 0V-21C86.52-23.88 84.12-26.16 81.24-26.16H5.16C2.28-26.16 0-23.88 0-21V0Z'})
    x128 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '12.231', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x128, 't0115', x='282 290.03996 297.72004 301.43995 314.04 322.07579 330.23579 338.15565 341.7557', y='-273.916', n=9)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,125.47812,126.783618)', 'd': 'M0 0 5.4 3V2.16L.12 5.4 0 5.52V5.64 5.76 5.88 6L.12 6.12H.24L.36 6.24H.48L.6 6.12 6.48 2.52 .48-.72 .36-.84H.24L.12-.72H0L-.12-.6V-.48L-.24-.36-.12-.24V-.12L0 0ZM-17.16 3.48 5.64 3 5.52 2.16-17.16 2.64V3.48Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,179.74845,124.00508)', 'd': 'M0 0 5.4-2.88V-2.16L.12-5.4 0-5.52V-5.64-5.88-6H.12L.24-6.12H.36 .48 .6L6.48-2.52 .48 .84H.36 .24 .12L0 .72-.12 .6V.48L-.24 .36-.12 .24V.12L0 0ZM-17.16-3.48 5.64-3 5.52-2.04-17.16-2.64V-3.48Z'})
    x129 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x129, 't0116', x='531.12', y='-101.596', n=1)
    x130 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '17.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x130, 't0117', x='521.52', y='-105.916', n=1)
    x131 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '10.478', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x131, 't0118', x='713.76', y='-98.836', n=1)
    x132 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '17.962', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x132, 't0119', x='704.64', y='-103.276', n=1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,303.18684,205.94263)', 'd': 'M0 0V10.2H10.44V0H0Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,303.2459,205.94263)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V10.2H10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,303.18684,200.97672)', 'd': 'M0 0V10.2H10.44V0H0Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,303.2459,201.03583)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V10.32H10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,303.18684,196.0108)', 'd': 'M0 0V10.2H10.44V0H0Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,303.2459,196.06992)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V10.32H10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,308.33009,205.94263)', 'd': 'M0 0V10.2H10.32V0H0Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,308.33009,205.94263)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V10.2H10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,308.33009,200.97672)', 'd': 'M0 0V10.2H10.32V0H0Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,308.33009,201.03583)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V10.32H10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,308.33009,196.0108)', 'd': 'M0 0V10.2H10.32V0H0Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,308.33009,196.06992)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V10.32H10.32V0H0Z'})
    x133 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.981', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x133, 't0120', x='638.28', y='-99.916', n=1)
    x134 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '17.111', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x134, 't0121', x='629.28', y='-104.116', n=1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,260.3263,190.39459)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,260.3263,190.4537)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,260.3263,195.3605)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,260.3263,195.41962)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,260.3263,200.38553)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,260.3263,200.38553)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,255.24211,190.39459)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,255.24211,190.4537)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,255.24211,195.3605)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,255.24211,195.41962)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,255.24211,200.38553)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,255.24211,200.38553)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,296.0335,190.80841)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,296.09266,190.86753)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.44V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,296.0335,195.83344)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,296.09266,195.83344)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.44V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,296.0335,200.79936)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,296.09266,200.79936)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.44V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,290.9494,190.80841)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,290.9494,190.86753)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,290.9494,195.83344)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,290.9494,195.83344)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,290.9494,200.79936)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,290.9494,200.79936)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,349.12153,191.04489)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,349.1806,191.04489)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,349.12153,196.0108)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,349.1806,196.06992)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,349.12153,200.97672)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,349.1806,201.03583)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,344.03736,191.04489)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,344.0965,191.04489)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.44V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,344.03736,196.0108)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,344.0965,196.06992)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.44V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,344.03736,200.97672)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,344.0965,201.03583)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.44V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,277.47047,196.6611)', 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.4 2.52-3.84 1.44-4.92 .12-4.92-1.32-4.92-2.4-3.84-2.4-2.4-2.4-1.08-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,277.5296,196.6611)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.32 0 2.4-1.08 2.4-2.4 2.4-3.84 1.32-4.92 0-4.92-1.44-4.92-2.52-3.84-2.52-2.4-2.52-1.08-1.44 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,273.09577,196.6611)', 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.4 2.52-3.84 1.44-4.92 .12-4.92-1.32-4.92-2.4-3.84-2.4-2.4-2.4-1.08-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,273.15486,196.6611)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.32 0 2.4-1.08 2.4-2.4 2.4-3.84 1.32-4.92 0-4.92-1.44-4.92-2.52-3.84-2.52-2.4-2.52-1.08-1.44 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,268.721,196.6611)', 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.4 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.4-2.4-1.08-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,268.721,196.6611)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.4 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.4-2.4-1.08-1.32 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,330.55848,196.6611)', 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.4 2.52-3.84 1.44-4.92 .12-4.92-1.32-4.92-2.4-3.84-2.4-2.4-2.4-1.08-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,330.61756,196.6611)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.32 0 2.4-1.08 2.4-2.4 2.4-3.84 1.32-4.92 0-4.92-1.44-4.92-2.52-3.84-2.52-2.4-2.52-1.08-1.44 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.18373,196.6611)', 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.4 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.4-2.4-1.08-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.18373,196.6611)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.4 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.4-2.4-1.08-1.32 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,196.6611)', 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.4 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.4-2.4-1.08-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,196.6611)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.4 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.4-2.4-1.08-1.32 0 0 0'})
    x135 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.932', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x135, 't0122', x='603.48', y='-100.276', n=1)
    x136 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '17.026', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x136, 't0123', x='594.36', y='-104.476', n=1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,249.68505,171.41771)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0 2.16 1.8 3.96 3.96 3.96H199.2C201.36 3.96 203.16 2.16 203.16 0V-15.72C203.16-17.88 201.36-19.68 199.2-19.68H3.96C1.8-19.68 0-17.88 0-15.72V0Z'})
    x137 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '15.825', 'font-family': F['f05']})
    S(x137, 't0124', x='594.36', y='-173.716', n=1)
    x138 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '11.398', 'font-family': F['f05']})
    S(x138, 't0125', x='603.72', y='-170.476', n=-1)
    x139 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '15.825', 'font-family': F['f05']})
    S(x139, 't0126', x='524.28', y='-170.596', n=1)
    x140 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '11.398', 'font-family': F['f05']})
    S(x140, 't0127', x='533.64', y='-167.476', n=-1)
    x141 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '15.825', 'font-family': F['f05']})
    S(x141, 't0128', x='629.52', y='-172.516', n=1)
    x142 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '11.398', 'font-family': F['f05']})
    S(x142, 't0129', x='638.88', y='-169.39601', n=-1)
    x143 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '15.825', 'font-family': F['f05']})
    S(x143, 't0130', x='702.12', y='-172.876', n=1)
    x144 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '11.398', 'font-family': F['f05']})
    S(x144, 't0131', x='711.48', y='-169.75601', n=-1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,277.29316,174.61008)', 'd': 'M0 0C1.44 0 2.52-1.2 2.52-2.52 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.52-2.4-1.2-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,277.29316,174.61008)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.44 0 2.52-1.2 2.52-2.52 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.52-2.4-1.2-1.32 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,272.9184,174.61008)', 'd': 'M0 0C1.44 0 2.52-1.2 2.52-2.52 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.52-2.4-1.2-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,272.9184,174.61008)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.44 0 2.52-1.2 2.52-2.52 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.52-2.4-1.2-1.32 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,268.54365,174.61008)', 'd': 'M0 0C1.32 0 2.52-1.2 2.52-2.52 2.52-3.84 1.32-4.92 0-4.92-1.32-4.92-2.52-3.84-2.52-2.52-2.52-1.2-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,268.54365,174.61008)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.32 0 2.52-1.2 2.52-2.52 2.52-3.84 1.32-4.92 0-4.92-1.32-4.92-2.52-3.84-2.52-2.52-2.52-1.2-1.32 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,330.55848,174.72834)', 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.52 2.52-3.84 1.44-4.92 .12-4.92-1.32-4.92-2.4-3.84-2.4-2.52-2.4-1.08-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,330.61756,174.72834)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.32 0 2.4-1.08 2.4-2.52 2.4-3.84 1.32-4.92 0-4.92-1.44-4.92-2.52-3.84-2.52-2.52-2.52-1.08-1.44 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.18373,174.72834)', 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.52 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.52-2.4-1.08-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.18373,174.72834)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.52 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.52-2.4-1.08-1.32 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,174.72834)', 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.52 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.52-2.4-1.08-1.32 0 0 0Z', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,174.72834)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C1.44 0 2.52-1.08 2.52-2.52 2.52-3.84 1.44-4.92 0-4.92-1.32-4.92-2.4-3.84-2.4-2.52-2.4-1.08-1.32 0 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,254.11888,185.13309)', 'd': 'M0 0 3.24 5.16H2.52L5.4-.24H5.52L5.64-.36H5.76 5.88 6L6.12-.24 6.24-.12V0 .12L6.12 .24 2.88 6.24-.72 .36V.24L-.84 .12-.72 0V-.12L-.6-.24H-.48-.36-.24L-.12-.12 0 0ZM2.76-15.96 3.24 5.4H2.4L1.92-15.96H2.76Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,289.70796,183.65514)', 'd': 'M0 0 3.24 5.16H2.52L5.4-.12 5.52-.24 5.64-.36H5.76 5.88 6L6.12-.24 6.24-.12V0 .12L6.12 .24 2.88 6.24-.72 .48V.36L-.84 .24-.72 0V-.12H-.6L-.48-.24H-.36-.12V-.12L0 0ZM2.76-15.96 3.24 5.4H2.4L1.92-15.96H2.76Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,307.20686,183.65514)', 'd': 'M0 0 3.24 5.16H2.52L5.4-.12 5.52-.24 5.64-.36H5.76 5.88 6L6.12-.24V-.12L6.24 0V.12L6.12 .24 2.88 6.24-.72 .48-.84 .36V.24L-.72 0V-.12H-.6L-.48-.24H-.36-.24L-.12-.12 0 0ZM2.76-15.96 3.24 5.4H2.4L1.92-15.96H2.76Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,342.5594,184.66016)', 'd': 'M0 0 3.12 5.28H2.4L5.4 0V-.12L5.52-.24H5.64 5.88 6V-.12L6.12 0V.12 .24 .36L2.76 6.36-.72 .48-.84 .36V.24 .12L-.72 0-.6-.12-.48-.24H-.36L-.24-.12H-.12L0 0ZM3-12.6 3.12 5.4 2.28 5.52 2.04-12.6H3Z'})
    g145 = E(g17, 'g', {'clip-path': 'url(#clip_13)'})
    E(g145, 'path', {'transform': 'matrix(.49265,0,0,-.49265,374.53096,173.32427)', 'd': 'M0 0C.21 .96 .465 1.732 .758 2.325 1.058 2.91 1.41 3.375 1.816 3.705 2.228 4.027 2.678 4.297 3.173 4.507 3.668 4.717 4.245 4.822 4.905 4.83 5.603 4.822 6.21 4.627 6.728 4.237 7.253 3.847 7.71 3.27 8.108 2.512L6.263 1.71C5.881 2.475 5.55 3 5.266 3.3 4.988 3.592 4.636 3.742 4.215 3.75 3.99 3.742 3.788 3.697 3.593 3.622 3.405 3.532 3.233 3.375 3.068 3.142 2.91 2.902 2.775 2.58 2.663 2.19 2.55 1.792 2.393 1.14 2.198 .225L1.358-3.773C1.238-4.388 1.095-4.92 .93-5.378 .766-5.843 .578-6.278 .368-6.683 .158-7.095-.059-7.463-.299-7.778-.54-8.1-.809-8.415-1.117-8.73V-8.85C-.607-8.858-.112-8.918 .383-9.023 .878-9.143 1.358-9.285 1.838-9.45 2.333-9.645 2.798-9.788 3.24-9.893 3.691-10.005 4.125-10.058 4.553-10.05 5.033-10.058 5.43-9.998 5.761-9.863 6.09-9.743 6.405-9.525 6.72-9.21 7.035-8.903 7.463-8.34 7.988-7.53L8.903-8.13C7.935-9.645 7.103-10.68 6.413-11.243 5.723-11.813 5.018-12.09 4.313-12.09 3.713-12.09 3.15-12.03 2.618-11.895 2.085-11.775 1.56-11.595 1.043-11.37 .473-11.138-.03-10.958-.45-10.838-.869-10.718-1.297-10.658-1.739-10.65-2.22-10.658-2.677-10.755-3.112-10.935-3.547-11.123-4.17-11.505-4.98-12.09L-5.617-11.28C-4.612-10.38-3.772-9.758-3.082-9.413-2.197-8.565-1.552-7.208-1.155-5.348L0 0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,360.23567,170.53095)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-14.76M-7.32-7.32H7.32'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,356.62947,174.13715)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0C0 3.96 3.24 7.32 7.32 7.32 11.4 7.32 14.64 3.96 14.64 0 14.64-4.08 11.4-7.44 7.32-7.44 3.24-7.44 0-4.08 0 0'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,353.43714,172.89566)', 'd': 'M0 0 5.4-3 5.28-2.28 .12-5.4H0L-.12-5.52V-5.76-5.88L0-6V-6.12H.12 .36 .48 .6L6.48-2.64 .48 .72 .36 .84H.24 .12L0 .72-.12 .6V.48 .36 .24L0 .12V0ZM-8.76-3.24 5.52-3V-2.16L-8.76-2.28V-3.24Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,370.46315,172.77744)', 'd': 'M0 0 5.28-3V-2.28L0-5.4-.12-5.52V-5.64L-.24-5.76V-5.88L-.12-6V-6.12L0-6.24H.24 .36L.48-6.12 6.36-2.64 .36 .72H.24L.12 .84 0 .72H-.12L-.24 .6V.48 .36 .12L-.12 0H0ZM-13.44-3.24 5.52-3.12 5.4-2.28-13.44-2.4V-3.24Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,127.724597,126.133319)', 'd': 'M0 0-1.44-3.24-.6-3.6 .84-.36 0 0ZM-2.52-5.64-3.96-8.76-3.12-9.12-1.68-6-2.52-5.64ZM-5.04-11.16-6.48-14.4-5.64-14.76-4.2-11.52-5.04-11.16ZM-7.44-16.8-8.88-20.04-8.16-20.4-6.72-17.16-7.44-16.8ZM-9.96-22.44-11.4-25.56-10.68-25.92-9.24-22.8-9.96-22.44ZM-12.48-27.96-13.92-31.2-13.08-31.56-11.64-28.32-12.48-27.96ZM-15-33.6-16.44-36.84-15.6-37.2-14.16-33.96-15-33.6ZM-17.52-39.24-18.96-42.48-18.12-42.72-16.68-39.6-17.52-39.24ZM-20.04-44.88-21.48-48-20.64-48.36-19.2-45.12-20.04-44.88ZM-22.44-50.4-23.88-53.64-23.16-54-21.72-50.76-22.44-50.4ZM-24.96-56.04-26.4-59.28-25.56-59.64-24.24-56.4-24.96-56.04ZM-27.48-61.68-28.92-64.8-28.08-65.16-26.64-62.04-27.48-61.68Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,171.35369,125.7195)', 'd': 'M0 0 1.44-3.12 .6-3.48-.84-.36 0 0ZM2.52-5.52 3.96-8.76 3.24-9.12 1.8-5.88 2.52-5.52ZM5.04-11.16 6.48-14.4 5.76-14.76 4.32-11.52 5.04-11.16ZM7.68-16.8 9.12-19.92 8.28-20.28 6.84-17.16 7.68-16.8ZM10.2-22.32 11.64-25.56 10.8-25.92 9.36-22.68 10.2-22.32ZM12.72-27.96 14.16-31.08 13.32-31.44 11.88-28.32 12.72-27.96ZM15.24-33.48 16.68-36.72 15.84-37.08 14.4-33.84 15.24-33.48ZM17.76-39.12 19.2-42.24 18.48-42.6 17.04-39.48 17.76-39.12ZM20.28-44.64 21.72-47.88 21-48.24 19.56-45 20.28-44.64ZM22.92-50.28 24.36-53.4 23.52-53.88 22.08-50.64 22.92-50.28ZM25.44-55.8 26.88-59.04 26.04-59.4 24.6-56.16 25.44-55.8ZM27.96-61.44 29.16-64.2 28.44-64.56 27.12-61.8 27.96-61.44Z'})
    x146 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x146, 't0132', x='675.72 661.8', y='-304.636', n=2)
    x147 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '17.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x147, 't0133', x='654.24', y='-308.956', n=1)
    x148 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f03']})
    S(x148, 't0134', x='666.72', y='-304.636', n=1)
    x149 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.94', 'font-family': F['f03']})
    S(x149, 't0135', x='666.72', y='-304.636', n=1)
    x150 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '9.981', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x150, 't0136', x='664.44', y='-252.676', n=1)
    x151 = E(g17, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.49265 0 -0 .49265 -5.054428 262.96983)', 'font-size': '17.111', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x151, 't0137', x='657.36', y='-256.876', n=1)
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,52.886125)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,52.886125)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,57.852037)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,57.852037)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,62.817949)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,62.817949)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,52.886125)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,52.886125)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,57.852037)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,57.852037)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,62.817949)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,62.817949)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,90.01224)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,90.01224)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,94.91902)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,94.978137)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,99.88493)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,326.89314,99.94406)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,90.01224)', 'd': 'M0 0V-10.2H-10.44V0H0Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,90.01224)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,94.91902)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,94.978137)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,99.88493)', 'd': 'M0 0V-10.32H-10.44V0H0Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,321.80897,99.94406)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,207.29744,171.18125)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,207.35655,171.24036)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,207.29744,176.14716)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,207.35655,176.20627)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,207.29744,181.11307)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,207.35655,181.11307)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,202.21329,171.18125)', 'd': 'M0 0V-10.32H-10.32V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,202.2724,171.24036)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,202.21329,176.14716)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,202.2724,176.20627)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.2H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,202.21329,181.11307)', 'd': 'M0 0V-10.2H-10.32V0H0Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,202.2724,181.11307)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0V-10.32H-10.32V0H0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,320.5675,14.045593)', 'd': 'M0 0H21.6V5.16L32.04-5.28 21.6-15.84V-10.56H0V0Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,68.66572,88.5934)', 'd': 'M0 0H19.2V5.4L29.88-5.28 19.2-15.84V-10.56H0V0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,68.72483,88.5934)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H19.08V5.28L29.76-5.28 19.08-15.96V-10.68H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,292.9594,89.48016)', 'd': 'M0 0H18.48V5.16L29.28-5.16 18.48-15.48V-10.32H0V0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,292.9594,89.539279)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H18.48V5.16L29.28-5.16 18.48-15.48V-10.32H0V0Z'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,343.20973,147.94788)', 'd': 'M0 0V-22.2H5.64L-5.64-33.36-16.8-22.2H-11.16V0H0Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.49265,0,0,-.49265,343.2688,147.94788)', 'stroke-width': '.84', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0V-22.2H5.64L-5.64-33.48-16.92-22.2H-11.28V0H0Z'})
    E(g16, 'g', {'clip-path': 'url(#clip_14)'})
    return root


def _css_size():
    """Kích thước canvas theo CSS px (SVG không đơn vị = px; 'pt' = 4/3 px)."""
    def conv(v):
        m = re.match(r'\s*([0-9.]+)\s*(pt|px)?', v)
        num, unit = float(m.group(1)), m.group(2)
        return num * 4 / 3 if unit == 'pt' else num, (96 if unit != 'pt' else 72)
    (w, base), (h, _) = conv(CANVAS['width']), conv(CANVAS['height'])
    # Hình trích từ PDF: 1 đơn vị = 1 pt trên giấy, nên DPI tính theo 72 đơn vị / inch.
    units_per_inch = 72.0 if not CANVAS['width'].strip().endswith('px') else 96.0
    return w, h, units_per_inch


def _chrome_exe():
    import os
    import shutil
    for c in (os.environ.get('CHROME_PATH'), '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
              '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
              '/Applications/Chromium.app/Contents/MacOS/Chromium', shutil.which('google-chrome') or ''):
        if c and os.path.exists(c):
            return c
    return None


def render_chrome(svg_path, png_path, pdf_path, dpi):
    from playwright.sync_api import sync_playwright
    w, h, upi = _css_size()
    scale = dpi / upi
    with sync_playwright() as p:
        exe = _chrome_exe()
        browser = p.chromium.launch(**({'executable_path': exe} if exe else {}))
        page = browser.new_page(viewport={'width': max(1, int(w + 0.999)), 'height': max(1, int(h + 0.999))},
                                device_scale_factor=scale)
        page.goto(Path(svg_path).resolve().as_uri())
        png_path.write_bytes(page.screenshot(clip={'x': 0, 'y': 0, 'width': w, 'height': h}, omit_background=False))
        # Giữ đúng khổ giấy của hình gốc: 1 đơn vị SVG = 1 pt (như trang PDF bài báo).
        k = 4 / 3 if upi == 72 else 1.0
        pdf_path.write_bytes(page.pdf(width=f'{w * k / 96:.5f}in', height=f'{h * k / 96 + 0.0002:.5f}in', scale=k,
                                      print_background=True,
                                      margin={'top': '0', 'right': '0', 'bottom': '0', 'left': '0'}, page_ranges='1'))
        browser.close()
    return 'chrome'


def render_rsvg(svg_path, png_path, pdf_path, dpi):
    import subprocess
    subprocess.run(['rsvg-convert', '-d', str(dpi), '-p', str(dpi), '-b', 'white', '-o', str(png_path), str(svg_path)], check=True)
    subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', str(pdf_path), str(svg_path)], check=True)
    return 'rsvg-convert'


def render_cairosvg(svg_path, png_path, pdf_path, dpi):
    import cairosvg
    cairosvg.svg2png(url=str(svg_path), write_to=str(png_path), dpi=dpi, scale=dpi / 72, background_color='white')
    cairosvg.svg2pdf(url=str(svg_path), write_to=str(pdf_path))
    return 'cairosvg'


def render_pymupdf(svg_path, png_path, pdf_path, dpi):
    import pymupdf as fitz
    pdf_bytes = fitz.open(str(svg_path)).convert_to_pdf()
    pdf_path.write_bytes(pdf_bytes)
    png_path.write_bytes(fitz.open('pdf', pdf_bytes)[0].get_pixmap(dpi=dpi, alpha=False).tobytes('png'))
    return 'pymupdf (không hỗ trợ nét đứt và vị trí từng ký tự)'


def write(root):
    body = ET.tostring(root, encoding='unicode')
    svg_path = OUT / 'fig.svg'
    svg_path.write_text('<?xml version="1.0" encoding="utf-8"?>\n' + body + '\n', encoding='utf-8')
    w, h, upi = _css_size()
    dpi = PNG_DPI
    while (w / upi) * (h / upi) * dpi * dpi > 40e6 and dpi > 72:
        dpi -= 25
    errors = []
    for backend in (render_chrome, render_rsvg, render_cairosvg, render_pymupdf):
        try:
            used = backend(svg_path, OUT / 'fig.png', OUT / 'fig.pdf', dpi)
            print(f'wrote fig.svg, fig.pdf, fig.png ({dpi} dpi) bằng {used}')
            return used
        except Exception as e:  # thử renderer kế tiếp
            errors.append(f'{backend.__name__}: {e}')
            print(f'[{backend.__name__}] lỗi, thử renderer kế tiếp: {str(e)[:200]}')
    raise SystemExit('Không render được PNG/PDF:\n' + '\n'.join(errors))


if __name__ == '__main__':
    write(build())
