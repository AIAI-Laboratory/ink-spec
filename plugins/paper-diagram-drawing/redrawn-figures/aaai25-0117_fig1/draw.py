"""Dựng lại hình aaai25-0117_fig1 dưới dạng SVG có thể chỉnh sửa.

Evolutionary Classifier Chain for Multi-Dimensional Classification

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
    'width': '497.28',
    'height': '137.27997',
    'viewBox': '0 0 497.28 137.27997',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#e2efd9',
    'c02': '#595959',
    'c03': '#fbe5d5',
    'c04': '#ededed',
    'c05': '#7f7f7f',
    'c06': '#d8d8d8',
    'c07': '#c7c8c8',
    'c08': '#f4b183',
    'c09': '#a8d08d',
    'c10': '#000000',
    'c11': '#3f3f3f',
    'c12': '#c00000',
    'c13': '#1e4e79',
    'c14': '#0c0c0c',
}
P = PALETTE

FONTS = {
    'f01': "TimesNewRomanPS-ItalicMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: LFUQDT+TimesNewRomanPS-ItalicMT, 'Times New Roman', Times, serif
    'f02': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: KSBAZJ+TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f03': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: LUVEME+TimesNewRomanPSMT, 'Times New Roman', Times, serif
    'f04': "SimHei, 'Sim Hei', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: IYLSPQ+SimHei, sans-serif
    'f05': "TimesNewRomanPS-BoldItal, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: XWWJPM+TimesNewRomanPS-BoldItal, 'Times New Roman', Times, serif
}
F = FONTS

LABELS = {
    't0001': 'F',
    't0002': '1',
    't0003': 'Encoding',
    't0004': '...',
    't0005': 'F',
    't0006': 'n',
    't0007': 'F',
    't0008': '1',
    't0009': '...',
    't0010': 'F',
    't0011': '1',
    't0012': '...',
    't0013': 'F',
    't0014': 'n',
    't0015': 'F',
    't0016': '2',
    't0017': 'F',
    't0018': '3',
    't0019': 'C',
    't0020': '3',
    't0021': 'C',
    't0022': '1',
    't0023': 'C',
    't0024': '2',
    't0025': 'F',
    't0026': 'n',
    't0027': 'Input for ',
    't0028': 'C',
    't0029': '3',
    't0030': 'Input for ',
    't0031': 'C',
    't0032': '2',
    't0033': 'Input for ',
    't0034': 'C',
    't0035': '1',
    't0036': 'F',
    't0037': '1',
    't0038': 'F',
    't0039': '3',
    't0040': 'F',
    't0041': 'n',
    't0042': 'Chain order',
    't0043': 'Original feature ',
    't0044': 'space',
    't0045': '[ 0',
    't0046': ' ',
    't0047': '1',
    't0048': ' ',
    't0049': '0',
    't0050': ' ',
    't0051': '1',
    't0052': ' ',
    't0053': '…',
    't0054': '   ',
    't0055': '1',
    't0056': ' ',
    't0057': '0',
    't0058': ' ',
    't0059': '0',
    't0060': ' ',
    't0061': '0  ',
    't0062': ' ',
    't0063': '…',
    't0064': '  ',
    't0065': '1',
    't0066': ' ',
    't0067': '0',
    't0068': ' ',
    't0069': '0',
    't0070': ' ',
    't0071': '1',
    't0072': '      ',
    't0073': '3',
    't0074': '    ',
    't0075': '1',
    't0076': '   ',
    't0077': ' 2',
    't0078': ' ',
    't0079': '] ',
    't0080': '0',
    't0081': '...',
    't0082': '1',
    't0083': '1',
    't0084': '...',
    't0085': '1',
    't0086': '...',
    't0087': '1',
    't0088': '3',
    't0089': '1',
    't0090': '2',
    't0091': '0',
    't0092': '0',
    't0093': '...',
    't0094': '0',
    't0095': '0',
    't0096': '...',
    't0097': '0',
    't0098': '...',
    't0099': '0',
    't0100': '1',
    't0101': '2',
    't0102': '3',
    't0103': '1',
    't0104': '0',
    't0105': '1',
    't0106': 'Crossover',
    't0107': 'Mutation',
    't0108': 'Swapping',
    't0109': 'Predicted ',
    't0110': 'C',
    't0111': '3',
    't0112': 'Predicted ',
    't0113': 'C',
    't0114': '2',
    't0115': 'Predicted ',
    't0116': 'C',
    't0117': '1',
    't0118': 'Feature Selection and Chain Order Encoding',
    't0119': 'Evolving Stage',
    't0120': 'Classifier Chain Prediction',
    't0121': 'Parent ',
    't0122': '1',
    't0123': 'Parent ',
    't0124': '2',
    't0125': '0',
    't0126': '...',
    't0127': '0',
    't0128': '1',
    't0129': '...',
    't0130': '0',
    't0131': '...',
    't0132': '1',
    't0133': '3',
    't0134': '2',
    't0135': '1',
    't0136': '0',
    't0137': 'Offspring',
    't0138': 'SVM',
    't0139': 'SVM',
    't0140': 'SVM',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-57.46,739.86)', 'd': 'M57.46 602.58H554.74V739.86H57.46Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.48,0,0,-.48,-1.5029984,135.31098)', 'd': 'M0 0H1041.8565V278.02644H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(1,0,0,-1,-57.46,739.86)', 'd': 'M0 0H612V792H0Z'})
    g5 = E(root, 'g', {})
    g6 = E(g5, 'g', {'clip-path': 'url(#clip_1)'})
    g7 = E(g6, 'g', {})
    g8 = E(g7, 'g', {'clip-path': 'url(#clip_2)'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M702.578 .125H1034.23V276.504H702.578Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M702.578 .125H1034.23V276.504H702.578Z'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M394.211 .391H689.01199V276.77H394.211Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M394.211 .391H689.01199V276.77H394.211Z'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M7.363 .203H381.535V276.582H7.363Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M7.363 .203H381.535V276.582H7.363Z'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M65.137 123.871H90.094V145.129H65.137Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M65.137 123.871H90.094V145.129H65.137Z'})
    x9 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x9, 't0001', x='69.1976', y='-138.1267', n=1)
    x10 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '11.6982', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x10, 't0002', x='80.1927', y='-135.5413', n=1)
    x11 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '15.9999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x11, 't0003', x='9.65 20.321934 29.21788 36.32184 44.32179 53.217737 57.665708 66.56165', y='-96.3787', n=8)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M90.094 123.871H115.047V145.129H90.094Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M90.094 123.871H115.047V145.129H90.094Z'})
    x12 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x12, 't0004', x='95.8226 100.3226 104.8226', y='-138.1267', n=3)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M114.742 123.871H139.699V145.129H114.742Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M114.742 123.871H139.699V145.129H114.742Z'})
    x13 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x13, 't0005', x='118.8035', y='-138.1267', n=1)
    x14 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '11.6982', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x14, 't0006', x='129.7986', y='-135.5413', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M139.699 123.871H164.65201V145.129H139.699Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M139.699 123.871H164.65201V145.129H139.699Z'})
    x15 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x15, 't0007', x='143.7585', y='-138.1267', n=1)
    x16 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '11.6982', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x16, 't0008', x='154.7536', y='-135.5413', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M164.352 123.871H189.30501V145.129H164.352Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M164.352 123.871H189.30501V145.129H164.352Z'})
    x17 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x17, 't0009', x='170.0805 174.5805 179.0805', y='-138.1267', n=3)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M214.445 123.871H239.39801V145.129H214.445Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M214.445 123.871H239.39801V145.129H214.445Z'})
    x18 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x18, 't0010', x='218.5044', y='-138.1267', n=1)
    x19 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '11.6982', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x19, 't0011', x='229.4995', y='-135.5413', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M238.539 123.871H263.492V145.129H238.539Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M238.539 123.871H263.492V145.129H238.539Z'})
    x20 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x20, 't0012', x='244.2684 248.7684 253.2684', y='-138.1267', n=3)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M263.613 123.871H288.57V145.129H263.613Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M263.613 123.871H288.57V145.129H263.613Z'})
    x21 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x21, 't0013', x='267.6743', y='-138.1267', n=1)
    x22 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '11.6982', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x22, 't0014', x='278.6695', y='-135.5413', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M739.023 42.352H763.98V63.61H739.023Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M739.023 42.352H763.98V63.61H739.023Z'})
    x23 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x23, 't0015', x='743.0837', y='-219.6465', n=1)
    x24 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '11.6982', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x24, 't0016', x='754.0788', y='-217.0612', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M764.258 42.352H789.211V63.61H764.258Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M764.258 42.352H789.211V63.61H764.258Z'})
    x25 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x25, 't0017', x='768.3177', y='-219.6465', n=1)
    x26 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '11.6982', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x26, 't0018', x='779.3128', y='-217.0612', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M288.547 123.871H318.485V145.129H288.547Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M288.547 123.871H318.485V145.129H288.547Z'})
    x27 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x27, 't0019', x='295.0163', y='-138.1267', n=1)
    x28 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '10', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x28, 't0020', x='307.0222', y='-138.1267', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M313.621 123.871H342.578V145.129H313.621Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M313.621 123.871H342.578V145.129H313.621Z'})
    x29 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x29, 't0021', x='319.5923', y='-138.1267', n=1)
    x30 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '10', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x30, 't0022', x='331.5981', y='-138.1267', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M338.699 123.871H368.09V145.129H338.699Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M338.699 123.871H368.09V145.129H338.699Z'})
    x31 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x31, 't0023', x='344.8893', y='-138.1267', n=1)
    x32 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '10', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x32, 't0024', x='356.8951', y='-138.1267', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M189.609 123.871H214.562V145.129H189.609Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M189.609 123.871H214.562V145.129H189.609Z'})
    x33 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x33, 't0025', x='193.6684', y='-138.1267', n=1)
    x34 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '11.6982', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x34, 't0026', x='204.6635', y='-135.5413', n=1)
    E(g8, 'path', {'transform': 'matrix(0,-.48,.48,0,377.24867,33.24597)', 'stroke-width': '.5', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0C-3.972-1.195-6.711-2.918-7.699-4.851V-24.269H-15.41-7.699V-43.691C-6.711-45.621-3.972-47.343 0-48.539'})
    x35 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x35, 't0027', x='719.4658 725.45986 734.45986 743.45986 752.45986 757.46389 761.96389 767.9579 776.9579 782.9519', y='-243.2365', n=10)
    x36 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '23.9999', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x36, 't0028', x='787.4491', y='-243.2365', n=1)
    x37 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x37, 't0029', x='803.4568', y='-243.2365', n=1)
    x38 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x38, 't0030', x='829.8456 835.8396 844.8396 853.8396 862.8396 867.8436 872.3436 878.33767 887.33767 893.33169', y='-243.2365', n=10)
    x39 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '23.9999', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x39, 't0031', x='897.8289', y='-243.2365', n=1)
    x40 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x40, 't0032', x='913.8367', y='-243.2365', n=1)
    E(g8, 'path', {'transform': 'matrix(0,-.48,.48,0,481.10725,34.049974)', 'stroke-width': '.5', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0C-3.977-1.196-6.711-2.918-7.7-4.848V-24.27H-15.411-7.7V-43.688C-6.711-45.622-3.977-47.344 0-48.54'})
    x41 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x41, 't0033', x='939.1305 945.1245 954.1245 963.1245 972.1245 977.12857 981.62857 987.62258 996.62258 1002.6166', y='-243.2365', n=10)
    x42 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '23.9999', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x42, 't0034', x='1007.1138', y='-243.2365', n=1)
    x43 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x43, 't0035', x='1023.1216', y='-243.2365', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M860.035 42.352H884.99197V63.61H860.035Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M860.035 42.352H884.99197V63.61H860.035Z'})
    x44 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x44, 't0036', x='864.0966', y='-219.6465', n=1)
    x45 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '11.6982', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x45, 't0037', x='875.0917', y='-217.0612', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M955.641 42.352H980.594V63.61H955.641Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M955.641 42.352H980.594V63.61H955.641Z'})
    x46 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x46, 't0038', x='959.7005', y='-219.6465', n=1)
    x47 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '11.6982', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x47, 't0039', x='970.6956', y='-217.0612', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M980.879 42.352H1005.83609V63.61H980.879Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M980.879 42.352H1005.83609V63.61H980.879Z'})
    x48 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x48, 't0040', x='984.9404', y='-219.6465', n=1)
    x49 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '11.6982', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x49, 't0041', x='995.9355', y='-217.0612', n=1)
    E(g8, 'path', {'transform': 'matrix(0,-.48,.48,0,167.08933,83.12997)', 'stroke-width': '.5', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0C-3.977-1.195-6.711-2.918-7.7-4.851V-24.269H-15.411-7.7V-43.691C-6.711-45.621-3.977-47.343 0-48.539'})
    x50 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x50, 't0042', x='289.9203 301.9263 310.9263 318.9183 323.9223 332.9223 337.4223 346.4223 352.4163 361.4163 369.4083', y='-73.8087', n=11)
    E(g8, 'path', {'transform': 'matrix(0,.48,-.48,-0,29.762763,61.08789)', 'stroke-width': '.5', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0C-3.981-1.84-6.719-4.492-7.704-7.461V-37.281H-15.411-7.704V-67.109C-6.715-70.078-3.977-72.722 0-74.562'})
    x51 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x51, 't0043', x='43.7796 56.7756 62.7696 67.7736 76.7736 81.777599 90.777599 98.76959 103.77359 108.27359 114.26759 122.2596 130.2516 135.2556 144.2556 150.2496 158.24161', y='-205.0806', n=17)
    S(x51, 't0044', x='81.0036 88.0056 97.0056 104.997608 112.98961', y='-183.48059', n=5)
    S(x51, 't0045', x='65.0556 71.04961 75.54961', y='-112.07459', n=3)
    x52 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x52, 't0046', x='84.5626', y='-112.0796', n=1)
    x53 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x53, 't0047', x='88.0626', y='-112.0796', n=1)
    x54 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x54, 't0048', x='97.0626', y='-112.0796', n=1)
    x55 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x55, 't0049', x='100.5625', y='-112.0796', n=1)
    x56 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x56, 't0050', x='109.5625', y='-112.0796', n=1)
    x57 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x57, 't0051', x='113.0625', y='-112.0796', n=1)
    x58 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x58, 't0052', x='122.0625', y='-112.0796', n=1)
    x59 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f04']})
    S(x59, 't0053', x='125.56248', y='-112.0796', n=1)
    x60 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x60, 't0054', x='139.56238 143.06235 146.56232', y='-112.0796', n=3)
    x61 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x61, 't0055', x='150.0622', y='-112.0796', n=1)
    x62 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x62, 't0056', x='159.0622', y='-112.0796', n=1)
    x63 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x63, 't0057', x='162.5622', y='-112.0796', n=1)
    x64 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x64, 't0058', x='171.5621', y='-112.0796', n=1)
    x65 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x65, 't0059', x='175.0621', y='-112.0796', n=1)
    x66 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x66, 't0060', x='184.0621', y='-112.0796', n=1)
    x67 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x67, 't0061', x='187.5621 196.5621 201.0621', y='-112.0796', n=3)
    x68 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x68, 't0062', x='205.562', y='-112.0796', n=1)
    x69 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f04']})
    S(x69, 't0063', x='209.06197', y='-112.0796', n=1)
    x70 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x70, 't0064', x='223.06186 226.56183', y='-112.0796', n=2)
    x71 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x71, 't0065', x='230.0618', y='-112.0796', n=1)
    x72 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x72, 't0066', x='239.0618', y='-112.0796', n=1)
    x73 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x73, 't0067', x='242.5618', y='-112.0796', n=1)
    x74 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x74, 't0068', x='251.5617', y='-112.0796', n=1)
    x75 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x75, 't0069', x='255.0617', y='-112.0796', n=1)
    x76 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x76, 't0070', x='264.0617', y='-112.0796', n=1)
    x77 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x77, 't0071', x='267.5617', y='-112.0796', n=1)
    x78 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x78, 't0072', x='276.5616 280.06159 283.56156 287.06153 290.5615 294.06147', y='-112.0796', n=6)
    x79 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x79, 't0073', x='297.5614', y='-112.0796', n=1)
    x80 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x80, 't0074', x='306.5614 310.06138 313.56135 317.0613', y='-112.0796', n=4)
    x81 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x81, 't0075', x='320.5613', y='-112.0796', n=1)
    x82 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x82, 't0076', x='329.5613 333.06129 336.56126', y='-112.0796', n=3)
    x83 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x83, 't0077', x='340.0612 344.5612', y='-112.0796', n=2)
    x84 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x84, 't0078', x='353.5612', y='-112.0796', n=1)
    x85 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x85, 't0079', x='357.0611 363.05509', y='-112.0796', n=2)
    E(g8, 'path', {'transform': 'matrix(0,.48,-.48,-0,65.55444,57.16725)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-dasharray': '3,3', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0H36.847'})
    E(g8, 'path', {'transform': 'matrix(0,.48,-.48,-0,101.6538,56.893167)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-dasharray': '3,3', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0H36.852'})
    E(g8, 'path', {'transform': 'matrix(0,.48,-.48,-0,136.9866,56.893167)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-dasharray': '3,3', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0H36.852'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M421.062 62.328H441.238V79.516H421.062Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M421.062 62.328H441.238V79.516H421.062Z'})
    x86 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x86, 't0080', x='426.6521', y='-201.7005', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M440.938 62.328H460.86799V79.516H440.938Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M440.938 62.328H460.86799V79.516H440.938Z'})
    x87 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x87, 't0081', x='445.6561 449.15608 452.65605', y='-202.9005', n=3)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M460.867 62.328H481.043V79.516H460.867Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M460.867 62.328H481.043V79.516H460.867Z'})
    x88 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x88, 't0082', x='466.4561', y='-201.7005', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M481.043 62.328H501.219V79.516H481.043Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M481.043 62.328H501.219V79.516H481.043Z'})
    x89 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x89, 't0083', x='486.6321', y='-201.7005', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M500.973 62.328H521.149V79.516H500.973Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M500.973 62.328H521.149V79.516H500.973Z'})
    x90 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x90, 't0084', x='505.813 509.31297 512.8129', y='-202.9005', n=3)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M541.473 62.328H561.64907V79.516H541.473Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M541.473 62.328H561.64907V79.516H541.473Z'})
    x91 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x91, 't0085', x='547.063', y='-201.7005', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M560.953 62.328H581.129V79.516H560.953Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M560.953 62.328H581.129V79.516H560.953Z'})
    x92 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x92, 't0086', x='565.793 569.293 572.793', y='-202.9005', n=3)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M581.227 62.328H601.403V79.516H581.227Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M581.227 62.328H601.403V79.516H581.227Z'})
    x93 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x93, 't0087', x='586.8169', y='-201.7005', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M601.383 62.328H621.559V79.516H601.383Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M601.383 62.328H621.559V79.516H601.383Z'})
    x94 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x94, 't0088', x='606.9739', y='-201.7005', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M621.656 62.328H641.83206V79.516H621.656Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M621.656 62.328H641.83206V79.516H621.656Z'})
    x95 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x95, 't0089', x='627.2479', y='-201.7005', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M641.934 62.328H662.11007V79.516H641.934Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M641.934 62.328H662.11007V79.516H641.934Z'})
    x96 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x96, 't0090', x='647.5219', y='-201.7005', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M521.395 62.328H541.57107V79.516H521.395Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M521.395 62.328H541.57107V79.516H521.395Z'})
    x97 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x97, 't0091', x='526.984', y='-201.7005', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M421.113 114.77H441.289V131.958H421.113Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M421.113 114.77H441.289V131.958H421.113Z'})
    x98 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x98, 't0092', x='426.7031', y='-149.2596', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M440.984 114.77H460.918V131.958H440.984Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M440.984 114.77H460.918V131.958H440.984Z'})
    x99 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x99, 't0093', x='445.7061 449.20606 452.70603', y='-150.4596', n=3)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M460.918 114.77H481.094V131.958H460.918Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M460.918 114.77H481.094V131.958H460.918Z'})
    x100 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x100, 't0094', x='466.5071', y='-149.2596', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M481.094 114.77H501.27V131.958H481.094Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M481.094 114.77H501.27V131.958H481.094Z'})
    x101 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x101, 't0095', x='486.6831', y='-149.2596', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M501.023 114.77H521.19906V131.958H501.023Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M501.023 114.77H521.19906V131.958H501.023Z'})
    x102 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x102, 't0096', x='505.863 509.36299 512.863', y='-150.4596', n=3)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M541.523 114.77H561.69906V131.958H541.523Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M541.523 114.77H561.69906V131.958H541.523Z'})
    x103 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x103, 't0097', x='547.114', y='-149.2596', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M561.004 114.77H581.18008V131.958H561.004Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M561.004 114.77H581.18008V131.958H561.004Z'})
    x104 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x104, 't0098', x='565.844 569.344 572.844', y='-150.4596', n=3)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M581.277 114.77H601.453V131.958H581.277Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M581.277 114.77H601.453V131.958H581.277Z'})
    x105 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x105, 't0099', x='586.8679', y='-149.2596', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M601.434 114.77H621.61007V131.958H601.434Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M601.434 114.77H621.61007V131.958H601.434Z'})
    x106 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x106, 't0100', x='607.0249', y='-149.2596', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M621.707 114.77H641.88699V131.958H621.707Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M621.707 114.77H641.88699V131.958H621.707Z'})
    x107 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x107, 't0101', x='627.2989', y='-149.2596', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M641.984 114.77H662.16006V131.958H641.984Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M641.984 114.77H662.16006V131.958H641.984Z'})
    x108 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x108, 't0102', x='647.5729', y='-149.2596', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M521.445 114.77H541.62106V131.958H521.445Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M521.445 114.77H541.62106V131.958H521.445Z'})
    x109 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x109, 't0103', x='527.035', y='-149.2596', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,234.24466,43.64998)', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0V.36L.027 21.051'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,232.07315,44.364686)', 'd': 'M0 0 4.524-9.039 9.012-.082C6.168-1.485 2.836-1.477 0-.067', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,236.08213,53.29509)', 'd': 'M0 0-3.789 7.606-7.574 .082C-5.184 1.254-2.383 1.246 0 .059', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,253.61316,43.64998)', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0V.36L.028 21.051'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,251.44406,44.364686)', 'd': 'M0 0 4.519-9.039 9.007-.082C6.164-1.485 2.836-1.477-.004-.067', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,255.45059,53.29509)', 'd': 'M0 0-3.789 7.606-7.574 .082C-5.183 1.254-2.382 1.246 0 .059', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(0,.48,-.48,-0,282.32679,23.135735)', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0H10.09'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,284.49635,27.437012)', 'd': 'M0 0-4.52 9.039-9.012 .082C-6.168 1.484-2.836 1.477 0 .066', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M581.594 29.875H600.75V43.285H581.594Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M581.594 29.875H600.75V43.285H581.594Z'})
    x110 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x110, 't0104', x='586.6739', y='-236.0425', n=1)
    E(g8, 'path', {'transform': 'matrix(0,-.48,.48,0,282.35319,73.65765)', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0H9.719'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,280.18406,69.534458)', 'd': 'M0 0 4.519-9.039 9.007-.086C6.164-1.484 2.832-1.476-.004-.07', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M581.258 152.043H600.61V165.59H581.258Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M581.258 152.043H600.61V165.59H581.258Z'})
    x111 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x111, 't0105', x='586.4379', y='-113.8066', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '1', 'stroke-linecap': 'square', 'stroke-dasharray': '7,5', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M601.5 40.09H621.43V156.668H601.5Z'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '1', 'stroke-linecap': 'square', 'stroke-dasharray': '7,5', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M642.062 40.09H661.992V156.668H642.062Z'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,292.0021,80.68149)', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0V10.359H40.558V-.899'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,289.8306,81.39765)', 'd': 'M0 0 4.524-9.043 9.012-.086C6.168-1.484 2.836-1.48 0-.07', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,309.64598,80.70598)', 'd': 'M0 0 3.8-7.602 7.574-.071C5.183-1.246 2.382-1.243 0-.059', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(0,-.48,.48,0,255.96277,67.02933)', 'stroke-width': '.5', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0C-3.973-1.196-6.711-2.918-7.7-4.852V-24.27H-15.411-7.7V-43.692C-6.711-45.621-3.973-47.344 0-48.539'})
    x112 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x112, 't0106', x='475.3481 487.35414 493.3481 502.3481 509.35014 516.3521 525.3521 534.3521 542.3441', y='-112.2126', n=9)
    E(g8, 'path', {'transform': 'matrix(0,.48,-.48,-0,277.62278,15.654457)', 'stroke-width': '.5', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0C-2.832-.488-4.781-1.195-5.492-1.988V-9.711H-10.969-5.492V-17.937C-4.781-18.73-2.832-19.437 0-19.929'})
    x113 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x113, 't0107', x='559.947 575.94906 584.94906 589.95309 597.94509 602.9491 607.9531 616.9531', y='-262.5705', n=8)
    S(x113, 't0108', x='594.291 604.299 617.295 625.287 634.287 643.287 648.291 657.291', y='-73.894489', n=8)
    E(g8, 'path', {'transform': 'matrix(0,-.48,.48,0,312.71318,86.471248)', 'stroke-width': '.5', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0C-3.977-1.117-6.715-2.73-7.7-4.539V-22.679H-15.411-7.7V-40.816C-6.711-42.621-3.973-44.23 0-45.347'})
    E(g8, 'path', {'transform': 'matrix(-.004063248,.48,-.48,-.004063248,365.66896,60.620668)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0 12.149-.001'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,367.31318,66.045337)', 'd': 'M0 0-3.582 7.007-7.019 .007C-4.816 1.113-2.219 1.132 0 .054', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    x114 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x114, 't0109', x='723.8858 732.43978 737.36776 743.5837 750.5836 754.4756 760.6915 764.5835 770.79946 777.7994', y='-123.4167', n=10)
    x115 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18.0001', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x115, 't0110', x='781.2867', y='-123.4167', n=1)
    x116 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '12.0001', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x116, 't0111', x='793.2927', y='-123.4167', n=1)
    E(g8, 'path', {'transform': 'matrix(.00095505596,.48,-.48,.00095505596,417.30278,32.390718)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0 65.27 .001'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,419.05378,63.29445)', 'd': 'M0 0-3.504 7.047-7.015 .078C-4.801 1.164-2.207 1.156 0 .055', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,386.07829,74.291248)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H35.238'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,402.57063,72.600208)', 'd': 'M0 0 7.039 3.523 .067 7.019C1.157 4.805 1.149 2.211 .055 0', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(-.000551232,.48,-.48,-.000551232,417.3741,81.90567)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H10.301'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,419.05958,86.42853)', 'd': 'M0 0-3.531 7.039-7.02 .058C-4.805 1.152-2.211 1.148 0 .054', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    x117 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x117, 't0112', x='821.6516 830.20559 835.13357 841.3495 848.3494 852.2414 858.45736 862.3493 868.56527 875.5652', y='-81.0317', n=10)
    x118 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18.0001', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x118, 't0113', x='879.0526', y='-81.0317', n=1)
    x119 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '12.0001', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x119, 't0114', x='891.0585', y='-81.0317', n=1)
    E(g8, 'path', {'transform': 'matrix(-.0021631199,.48,-.48,-.0021631199,469.4576,37.747438)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H90.239'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,470.9538,80.64789)', 'd': 'M0 0-3.551 7.023-7.015 .031C-4.808 1.132-2.211 1.14 .004 .05', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,430.97895,91.63317)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H49.769'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,454.44468,89.944049)', 'd': 'M0 0 7.043 3.519 .066 7.019C1.156 4.804 1.152 2.211 .054 0', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.00018264,.48,-.48,.00018264,469.24757,99.247829)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0 18.691-.001'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,470.94084,107.79573)', 'd': 'M0 0-3.52 7.043-7.016 .07C-4.805 1.16-2.207 1.152 0 .055', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    x120 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x120, 't0115', x='941.2705 949.82449 954.75247 960.9684 967.9683 971.8603 978.07626 981.9682 988.18417 995.1841', y='-38.2387', n=10)
    x121 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18.0001', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x121, 't0116', x='998.6715', y='-38.2387', n=1)
    x122 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '12.0001', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x122, 't0117', x='1010.6774', y='-38.2387', n=1)
    E(g8, 'path', {'transform': 'matrix(0,.48,-.48,-0,365.66868,37.089334)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H11.399'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,367.35829,42.13893)', 'd': 'M0 0-3.52 7.039-7.016 .066C-4.805 1.156-2.207 1.148 0 .055', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    x123 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x123, 't0118', x='22.9048 33.9028 41.894804 50.894804 56.8888 66.896808 74.56481 82.55681 87.05681 97.06481 105.05681 110.06081 118.05281 126.044818 132.03882 137.04282 146.04282 156.05081 160.55081 169.55081 179.5588 189.5668 194.0668 207.0628 217.0708 226.0708 231.0748 241.0828 245.5828 259.5868 267.5788 277.5868 285.5788 293.2468 297.7468 309.7528 319.7608 327.7528 336.7528 346.7608 351.7648 361.7728', y='-7.7448', n=42)
    S(x123, 't0119', x='485.36079 497.3668 506.3668 515.3668 520.37088 529.37088 534.3749 544.3829 553.3829 557.8829 567.89089 573.8849 582.8849 591.8849', y='-6.4848005', n=14)
    S(x123, 't0120', x='763.6588 776.6548 781.6588 790.6588 797.6608 804.66287 809.6669 815.6609 820.6649 828.6569 836.32498 840.82498 853.8209 863.8289 872.8289 877.83297 887.84097 892.34097 903.3389 911.00698 918.99899 929.00698 934.011 942.003 947.997 953.00106 962.00106', y='-5.2248', n=27)
    x124 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f05'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x124, 't0121', x='404.2708 415.2688 424.2688 431.2708 439.26283 449.2708 454.2748', y='-220.37882', n=7)
    x125 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x125, 't0122', x='458.7671', y='-220.3765', n=1)
    x126 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f05'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x126, 't0123', x='401.1202 412.1182 421.1182 428.1202 436.1122 446.1202 451.1242', y='-167.1916', n=7)
    x127 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x127, 't0124', x='455.6211', y='-167.1916', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M419.621 221.547H439.797V238.73799H419.621Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M419.621 221.547H439.797V238.73799H419.621Z'})
    x128 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x128, 't0125', x='425.2101', y='-42.4787', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M439.492 221.547H459.422V238.73799H439.492Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M439.492 221.547H459.422V238.73799H439.492Z'})
    x129 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x129, 't0126', x='444.2131 447.71308 451.21305', y='-43.6787', n=3)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M459.426 221.547H479.602V238.73799H459.426Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M459.426 221.547H479.602V238.73799H459.426Z'})
    x130 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x130, 't0127', x='465.0141', y='-42.4787', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M479.598 221.547H499.774V238.73799H479.598Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M479.598 221.547H499.774V238.73799H479.598Z'})
    x131 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x131, 't0128', x='485.1891', y='-42.4787', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M499.531 221.547H519.70706V238.73799H499.531Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M499.531 221.547H519.70706V238.73799H499.531Z'})
    x132 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x132, 't0129', x='504.37 507.86997 511.36994', y='-43.6787', n=3)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M540.031 221.547H560.20706V238.73799H540.031Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M540.031 221.547H560.20706V238.73799H540.031Z'})
    x133 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x133, 't0130', x='545.62', y='-42.4787', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M559.512 221.547H579.68807V238.73799H559.512Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M559.512 221.547H579.68807V238.73799H559.512Z'})
    x134 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f03']})
    S(x134, 't0131', x='564.351 567.851 571.351', y='-43.6787', n=3)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M579.785 221.547H599.961V238.73799H579.785Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M579.785 221.547H599.961V238.73799H579.785Z'})
    x135 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x135, 't0132', x='585.3749', y='-42.4787', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M599.941 221.547H620.117V238.73799H599.941Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M599.941 221.547H620.117V238.73799H599.941Z'})
    x136 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x136, 't0133', x='605.5319', y='-42.4787', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M620.215 221.547H640.39108V238.73799H620.215Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M620.215 221.547H640.39108V238.73799H620.215Z'})
    x137 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x137, 't0134', x='625.8059', y='-42.4787', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M640.488 221.547H660.664V238.73799H640.488Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M640.488 221.547H660.664V238.73799H640.488Z'})
    x138 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x138, 't0135', x='646.0799', y='-42.4787', n=1)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'd': 'M519.949 221.547H540.12899V238.73799H519.949Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,-1.5029984,1.8582916)', 'stroke-width': '.25', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M519.949 221.547H540.12899V238.73799H519.949Z'})
    x139 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f03']})
    S(x139, 't0136', x='525.541', y='-42.4787', n=1)
    x140 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '18', 'font-family': F['f05'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x140, 't0137', x='395.851 408.84703 414.517 420.511 427.513 436.513 443.515 448.519 458.527', y='-63.7547', n=9)
    E(g8, 'path', {'transform': 'matrix(0,.48,-.48,-0,266.91828,75.62853)', 'stroke-width': '4.5', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H41.386'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,270.28739,94.65189)', 'd': 'M0 0-7.019 14.039-13.992 .133C-9.578 2.305-4.402 2.297 .004 .11', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.29128606,-.48,.48,.29128606,174.49948,78.92108)', 'stroke-width': '1.282', 'stroke-linecap': 'round', 'stroke-dasharray': '3.847,3.847', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H79.317'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,195.95508,39.847894)', 'd': 'M0 0 9.691-8.223 6.871 4.171 0 0', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,354.3402,53.069978)', 'stroke-width': '1', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0C0-8.687 10.566-15.73 23.601-15.73 36.637-15.73 47.199-8.687 47.199 0 47.199 8.692 36.637 15.735 23.601 15.735 10.566 15.735 0 8.692 0 0Z'})
    x141 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x141, 't0138', x='749.3807 757.1646 767.2725', y='-167.1336', n=3)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,405.9493,74.29317)', 'stroke-width': '1', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0C-.058-4.234 2.426-8.304 6.895-11.312 11.364-14.32 17.45-16.011 23.797-16.011 30.145-16.011 36.231-14.32 40.7-11.312 45.168-8.304 47.649-4.234 47.59 0 47.473 8.703 36.852 15.719 23.797 15.719 10.739 15.719 .121 8.703 0 0Z'})
    x142 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x142, 't0139', x='857.1006 864.8845 874.99246', y='-122.9217', n=3)
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,457.82868,91.635089)', 'stroke-width': '1', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0C-.058-4.23 2.422-8.305 6.891-11.308 11.36-14.316 17.446-16.008 23.793-16.008 30.145-16.008 36.231-14.316 40.7-11.308 45.164-8.305 47.649-4.23 47.59 0 47.469 8.707 36.852 15.719 23.793 15.719 10.739 15.719 .118 8.707 0 0Z'})
    x143 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48 0 -0 .48 -1.5029984 135.31098)', 'font-size': '13.9999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x143, 't0140', x='965.1805 972.9644 983.0723', y='-86.7897', n=3)
    E(g8, 'path', {'transform': 'matrix(.21230112,-.48,.48,.21230112,315.6159,112.3258)', 'stroke-width': '1.372', 'stroke-linecap': 'round', 'stroke-dasharray': '4.115,4.115', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0C18.398 5.925 33.433 14.705 50.792 16.363 65.415 17.763 81.675 14.102 96.728 6.053 109.113-.557 120.67-10.142 132.689-13.836 147.101-18.273 162.183-14.229 172.738-4.663L172.964-4.427'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,348.93635,26.773163)', 'd': 'M0 0 8.93 1.028 2.813 7.504C3.117 4.703 2.098 1.922 .055-.019', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,365.69895,79.90149)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H-.039V60.351H191.93V30.601'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,456.1357,95.011898)', 'd': 'M0 0 3.52-7.039 7.016-.066C4.801-1.156 2.207-1.152-.004-.054', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(0,.48,-.48,-0,228.60996,103.59189)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-dasharray': '3,3', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0H36.848'})
    E(g8, 'path', {'transform': 'matrix(0,.48,-.48,-0,257.6106,103.59189)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-dasharray': '3,3', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0H36.848'})
    E(g8, 'path', {'transform': 'matrix(0,.48,-.48,-0,286.43507,103.59189)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-dasharray': '3,3', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0H36.848'})
    E(g8, 'path', {'transform': 'matrix(0,.48,-.48,-0,65.444049,61.147897)', 'stroke-width': '.5', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0C-3.981-1.839-6.719-4.488-7.704-7.457V-37.277H-15.411-7.704V-67.109C-6.715-70.074-3.977-72.722 0-74.558'})
    E(g8, 'path', {'transform': 'matrix(0,.48,-.48,-0,101.5338,61.23381)', 'stroke-width': '.5', 'stroke-linecap': 'square', 'stroke-miterlimit': '3', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0C-3-1.84-5.066-4.492-5.808-7.461V-37.281H-11.621-5.808V-67.11C-5.062-70.078-3-72.727 0-74.563'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,47.65764,57.389978)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-dasharray': '1,2', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0V-12.796H71.969C71.969-15.953 76.699-15.953 76.699-12.796H147.16C147.16-15.953 151.891-15.953 151.891-12.796H201.102V8.18'})
    E(g8, 'path', {'transform': 'matrix(0,-.48,.48,0,142.49701,59.62725)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0-3.519 3.52 0 7.039'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,83.337,57.449975)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-dasharray': '15,9', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0V-23.3H72.832C72.773-24.644 73.848-25.765 75.191-25.765 76.535-25.765 77.609-24.644 77.551-23.3H151.352V8.051'})
    E(g8, 'path', {'transform': 'matrix(0,-.48,.48,0,154.29636,59.625337)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0-3.519 3.52 0 7.039'})
    E(g8, 'path', {'transform': 'matrix(.48,0,0,.48,119.42867,58.44789)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0V-40.461H101.45V5.976'})
    E(g8, 'path', {'transform': 'matrix(0,-.48,.48,0,166.43509,59.62725)', 'stroke-width': '1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0-3.519 3.52 0 7.043'})
    E(g6, 'g', {'clip-path': 'url(#clip_3)'})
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
