"""Dựng lại hình iclr24-0079_fig1 dưới dạng SVG có thể chỉnh sửa.

Retrieval-based Disentangled Representation Learning with Natural Language Supervision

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
    'width': '170.88',
    'height': '102.72003',
    'viewBox': '0 0 170.88 102.72003',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#fbe5d6',
    'c03': '#000000',
    'c04': '#f8cbad',
    'c05': '#ed7d31',
    'c06': '#7f7f7f',
    'c07': '#c5e0b4',
    'c08': '#385723',
    'c09': '#e2f0d9',
    'c10': '#70ad47',
    'c11': '#d6e8d5',
}
P = PALETTE

FONTS = {
    'f01': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAC+Calibri, Calibri, 'Segoe UI', sans-serif
    'f02': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAE+Calibri, Calibri, 'Segoe UI', sans-serif
    'f03': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAG+Calibri, Calibri, 'Segoe UI', sans-serif
    'f04': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAI+Calibri, Calibri, 'Segoe UI', sans-serif
    'f05': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAK+Calibri, Calibri, 'Segoe UI', sans-serif
    'f06': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAM+Calibri, Calibri, 'Segoe UI', sans-serif
    'f07': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAO+Calibri, Calibri, 'Segoe UI', sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Text',
    't0002': 'Encoder',
    't0003': '...',
    't0004': '...',
    't0005': 'kitten',
    't0006': 'cat',
    't0007': 'cute',
    't0008': 'adorable',
    't0009': '...',
    't0010': '...',
    't0011': 'kitten',
    't0012': 'cat',
    't0013': 'furry',
    't0014': 'adorable',
    't0015': 'This is a cute ',
    't0016': 'cat',
    't0017': '.',
    't0018': 'Image',
    't0019': 'Encoder',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-317.96,657.56)', 'd': 'M317.96 554.83999H488.84V657.56H317.96Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M0 0H454V255H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M0 .1200057H453.84V255.00002H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M10.68354 253.6617H108.858V155.6009H10.68354Z'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M10.32 155.4H108.96V253.79999H10.32Z'})
    g7 = E(root, 'g', {'clip-path': 'url(#clip_1)'})
    g8 = E(g7, 'g', {'clip-path': 'url(#clip_2)'})
    g9 = E(g8, 'g', {'clip-path': 'url(#clip_3)'})
    E(g9, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M0 255H453.84V.1200057H0Z', 'fill': P['c01']})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M0 255H453.5V-.1250327H0Z', 'fill': P['c01']})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M138.9176 81.98233 199.6581 63.53787V21.56096L138.9176 3.116502Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(0,.00003090709,-.00003090709,-0,76.09779,69.4503)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 771405 234244.7 0H767351.4L1001596 771405Z'})
    x10 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 60.121137 184.01212)', 'font-size': '50', 'font-family': F['f01']})
    S(x10, 't0001', x='0 20.04 44.280008 66.32001', y='-1062', n=4)
    x11 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 56.197938 189.947)', 'font-size': '50', 'font-family': F['f01']})
    S(x11, 't0002', x='0 24.480002 50.510007 71.44 98.020008 124.05 149.03', y='-1062', n=7)
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M294.574 50.89339H310.3233V34.16308H294.574Z', 'fill': P['c02']})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M279.7344 50.89339H295.0831V34.16308H279.7344Z', 'fill': P['c04']})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M340.8068 50.82646H356.0632V34.25961H340.8068Z', 'fill': P['c05']})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M371.2736 50.89339H386.6338V34.20536H371.2736Z', 'fill': P['c02']})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,95.78205,81.65333)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H2305056V211938H0Z'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,101.57706,81.66066)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,107.565578,81.66066)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,113.554058,81.66066)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,119.54259,81.66066)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,125.53107,81.66066)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,131.51955,81.66066)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,137.50807,81.66066)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,143.49655,81.66066)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,149.48503,81.66066)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,155.47354,81.66066)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,161.46196,81.66066)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M232.538 59.79465H259.9005V30.14512H232.538Z', 'fill': P['c01']})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M423.4606 59.79474H450.8231V30.14521H423.4606Z', 'fill': P['c01']})
    x12 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 94.48465 185.7078)', 'font-size': '75', 'font-family': F['f02']})
    S(x12, 't0003', x='0 18.75 37.5', y='-1062', n=3)
    x13 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 163.83788 185.61359)', 'font-size': '75', 'font-family': F['f02']})
    S(x13, 't0004', x='0 18.75 37.5', y='-1062', n=3)
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M378.7038 50.89339 378.7037 63.35166H379.2037L379.2038 50.89339ZM375.9537 62.35165 378.9537 68.35166 381.9537 62.35167Z', 'fill': P['c06'], 'fill-opacity': '.502'})
    x14 = E(g8, 'text', {'fill': P['c06'], 'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 141.8137 172.1423)', 'font-size': '41.66666', 'font-family': F['f03']})
    S(x14, 't0005', x='0 18.749999 28.124999 42.20833 56.29166 77.12499', y='-1062', n=6)
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M348.185 50.82578 348.0624 95.67115 348.5624 95.67252 348.685 50.82715ZM345.3151 94.66364 348.2987 100.6718 351.3151 94.68005Z', 'fill-opacity': '.8'})
    x15 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 129.1952 158.4826)', 'font-size': '91.66666', 'font-family': F['f04']})
    S(x15, 't0006', x='0 37.766664 80.66666', y='-1062', n=3)
    x16 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 104.98162 159.51886)', 'font-size': '66.66666', 'font-family': F['f05']})
    S(x16, 't0007', x='0 28.126664 62.98666 84.64666', y='-1062', n=4)
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M287.6587 50.89339 287.6588 94.46128H287.1588L287.1587 50.89339ZM290.4088 93.46126 287.4088 99.46127 284.4088 93.46127Z', 'fill-opacity': '.2'})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M302.1987 50.89283 302.165 65.74906 302.665 65.75019 302.6987 50.89396ZM299.4173 64.74284 302.4037 70.74961 305.4173 64.75642Z', 'fill': P['c06'], 'fill-opacity': '.502'})
    x17 = E(g8, 'text', {'fill': P['c06'], 'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 107.98734 171.10605)', 'font-size': '50', 'font-family': F['f01']})
    S(x17, 't0008', x='0 23.960001 50.02 76.579998 92.73999 116.69999 142.76 154.22', y='-1062', n=8)
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M401.0271 214.1349H416.7764V197.4469H401.0271Z', 'fill': P['c07']})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,155.13916,17.577775)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H200016V211938H0Z'})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M370.653 214.0797H386.4023V197.3917H370.653Z', 'fill': P['c08']})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M340.1398 214.0926H355.889V197.4046H340.1398Z', 'fill': P['c09']})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M294.5887 214.2093H310.338V197.5213H294.5887Z', 'fill': P['c09']})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M264.2379 214.0605H279.0015V197.3724H264.2379Z', 'fill': P['c10']})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,95.5989,17.577775)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H2305056V211938H0Z'})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M230.5811 223.1305H257.9435V193.4809H230.5811Z', 'fill': P['c01']})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M423.17 222.8225H450.5324V193.173H423.17Z', 'fill': P['c01']})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,101.3939,17.585114)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,107.38243,17.585114)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,113.37091,17.585114)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,119.35943,17.585114)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,125.34791,17.585114)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,131.3364,17.585114)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,137.3249,17.585114)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,143.31339,17.585114)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,149.30188,17.585114)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,155.2904,17.585114)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,161.2788,17.585114)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 211938'})
    x18 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 163.83676 121.46011)', 'font-size': '75', 'font-family': F['f02']})
    S(x18, 't0009', x='0 18.75 37.5', y='-1062', n=3)
    x19 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 94.0968 121.46011)', 'font-size': '75', 'font-family': F['f02']})
    S(x19, 't0010', x='0 18.75 37.5', y='-1062', n=3)
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M378.7776 197.3917 378.7777 163.4923H378.2777L378.2776 197.3917ZM381.5277 164.4923 378.5277 158.4923 375.5277 164.4923Z', 'fill-opacity': '.8'})
    x20 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 137.03437 148.30849)', 'font-size': '83.33333', 'font-family': F['f06']})
    S(x20, 't0011', x='0 38.024999 57.3 84.24166 111.43333 153.12499', y='-1062', n=6)
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M271.3697 197.3754 271.0721 171.9818 271.572 171.976 271.8697 197.3695ZM268.334 173.014 271.2635 166.9792 274.3336 172.9436Z', 'fill-opacity': '.502'})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M348.2644 197.4057 348.3093 187.3857 347.8093 187.3835 347.7644 197.4034ZM351.0548 188.398 348.0817 182.3846 345.0548 188.3712Z', 'fill': P['c06'], 'fill-opacity': '.502'})
    x21 = E(g8, 'text', {'fill': P['c06'], 'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 131.47884 135.77924)', 'font-size': '50', 'font-family': F['f01']})
    S(x21, 't0012', x='0 20.94 44.43', y='-1062', n=3)
    x22 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 98.744358 142.65619)', 'font-size': '58.33333', 'font-family': F['f07']})
    S(x22, 't0013', x='0 17.71 48.428335 68.763339 89.39', y='-1062', n=5)
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M302.2134 197.5222 302.1688 185.8522 302.6688 185.8503 302.7134 197.5203ZM299.4226 186.8627 302.3997 180.8513 305.4226 186.8398Z', 'fill': P['c06'], 'fill-opacity': '.502'})
    x23 = E(g8, 'text', {'fill': P['c06'], 'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 107.98576 136.43868)', 'font-size': '50', 'font-family': F['f01']})
    S(x23, 't0014', x='0 23.960001 50.02 76.579998 92.73999 116.69999 142.76 154.22', y='-1062', n=8)
    g24 = E(g8, 'g', {'clip-path': 'url(#clip_4)'})
    g25 = E(g24, 'g', {'clip-path': 'url(#clip_5)'})
    g26 = E(g25, 'g', {'transform': 'matrix(.08738191,0,0,.08728084,1.9215002,2.062687)'})
    E(g26, 'image', {'id': 'image_6', 'width': '441', 'height': '441', 'xlink:href': IMG('img_83e10b44dc.jpg')})
    E(g8, 'path', {'transform': 'matrix(.00003090709,0,0,.00003090709,1.9214687,76.22404)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H1238683V584775H0Z'})
    x27 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 4.83182 183.54108)', 'font-size': '66.66666', 'font-family': F['f05']})
    S(x27, 't0015', x='0 32.293329 67.18666 82.27999 108.306659 123.39999 138.49332 164.51998 179.6133 211.37329 226.46662 254.6266 289.51997 311.2133 344.5733', y='-1062', n=15)
    x28 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 15.745838 190.98326)', 'font-size': '66.66666', 'font-family': F['f05']})
    S(x28, 't0016', x='0 27.559996 58.71999', y='-1062', n=3)
    x29 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 24.809126 190.98326)', 'font-size': '66.66666', 'font-family': F['f05']})
    S(x29, 't0017', x='0', y='-1062', n=1)
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M139.0278 242.0504 199.7684 223.6059V181.6289L139.0278 163.1845Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(0,.00003090709,-.00003090709,-0,76.14109,6.6203768)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 771404.9 234244.9 0H767352.1L1001597 771404.9Z'})
    x30 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 58.314439 120.23545)', 'font-size': '50', 'font-family': F['f01']})
    S(x30, 't0018', x='0 12.5 52.600004 76.55 99.55', y='-1062', n=5)
    x31 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0942048 0 -0 .0942048 56.351839 126.17035)', 'font-size': '50', 'font-family': F['f01']})
    S(x31, 't0019', x='0 24.480002 50.510007 71.44 98.020008 124.05 149.03', y='-1062', n=7)
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M199.7682 204.5815 225.025 204.5814V203.0814L199.7682 203.0815ZM224.025 206.8314 230.025 203.8314 224.025 200.8314Z'})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M108.5682 204.5815 133.825 204.5814V203.0814L108.5682 203.0815ZM132.825 206.8314 138.825 203.8314 132.825 200.8314Z'})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M108.5682 42.1815 133.825 42.18143V40.68143L108.5682 40.6815ZM132.825 44.43144 138.825 41.43142 132.825 38.43144Z'})
    E(g8, 'path', {'transform': 'matrix(.39252,0,0,-.39252,-2.2720032,101.630008)', 'd': 'M199.658 42.45292 224.9148 42.45285V40.95285L199.6579 40.95292ZM223.9148 44.70286 229.9148 41.70284 223.9148 38.70286Z'})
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
