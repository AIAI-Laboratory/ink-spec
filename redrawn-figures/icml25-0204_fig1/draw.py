"""Dựng lại hình icml25-0204_fig1 dưới dạng SVG có thể chỉnh sửa.

TabFlex: Scaling Tabular Learning to Millions with Linear Attention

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
    'width': '210.23999',
    'height': '162.24005',
    'viewBox': '0 0 210.23999 162.24005',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#f6f6f4',
    'c02': '#ebe8e3',
    'c03': '#f9f6f1',
    'c04': '#000000',
    'c05': '#d8e2dc',
    'c06': '#ffcad4',
    'c07': '#ffe5d9',
}
P = PALETTE

FONTS = {
    'f01': "'Nimbus Roman No9 L', 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: Nimbus Roman No9 L, sans-serif
    'f02': "'Computer Modern', 'CMU Serif', 'Latin Modern Roman', 'LM Roman 10', serif",  # PDF gốc: Computer Modern, sans-serif
    'f03': "Euler, Constantia, Georgia, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: Euler, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'InputFeature',
    't0002': 'Projection',
    't0003': '×',
    't0004': '12',
    't0005': 'LabelPrediction',
    't0006': '(',
    't0007': 'x',
    't0008': '1',
    't0009': ',y',
    't0010': '1',
    't0011': ')',
    't0012': '(',
    't0013': 'x',
    't0014': '2',
    't0015': ',y',
    't0016': '2',
    't0017': ')',
    't0018': '(',
    't0019': 'x',
    't0020': 'n',
    't0021': ',y',
    't0022': 'n',
    't0023': ')',
    't0024': '···',
    't0025': 'x',
    't0026': 'test',
    't0027': ',',
    't0028': '1',
    't0029': 'x',
    't0030': 'test',
    't0031': ',',
    't0032': '2',
    't0033': 'x',
    't0034': 'test',
    't0035': ',m',
    't0036': '···',
    't0037': 'MLP',
    't0038': 'MLP',
    't0039': 'MLP',
    't0040': '···',
    't0041': 'MLP',
    't0042': 'MLP',
    't0043': 'MLP',
    't0044': '···',
    't0045': 'Attention',
    't0046': 'MLP',
    't0047': 'MLP',
    't0048': 'MLP',
    't0049': '···',
    't0050': 'MLP',
    't0051': 'MLP',
    't0052': 'MLP',
    't0053': '···',
    't0054': 'MLP',
    't0055': 'MLP',
    't0056': 'MLP',
    't0057': '···',
    't0058': '',
    't0059': 'ŷ',
    't0060': 'test',
    't0061': ',',
    't0062': '1',
    't0063': '',
    't0064': 'ŷ',
    't0065': 'test',
    't0066': ',',
    't0067': '2',
    't0068': '',
    't0069': 'ŷ',
    't0070': 'test',
    't0071': ',m',
    't0072': '···',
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
    g1 = E(root, 'defs', {})
    g2 = E(g1, 'clipPath', {'id': 'clip_1'})
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-66.78,726.46)', 'd': 'M66.78 564.22H277.02V726.46H66.78Z', 'clip-rule': 'evenodd'})
    g3 = E(root, 'g', {'clip-path': 'url(#clip_1)'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M-79.37114 48.18947H31.18123V-178.58499H-79.37114ZM31.18123-178.58499', 'fill': P['c01']})
    x4 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970758 554.06936)', 'font-size': '9.9626', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x4, 't0001', x='85.823 89.69845 95.237659 100.77686 106.31607 112.12426 117.96235 122.38574 127.36704 130.68459 136.22379 140.46787', y='-777.778', n=12)
    x5 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970758 554.06936)', 'font-size': '9.9626', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x5, 't0002', x='93.313999 99.401149 103.64521 108.62651 111.94405 116.36745 120.79084 124.10838 126.87798 131.85929', y='-765.823', n=10)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M31.18166 48.18947H127.56062V-178.58499H31.18166ZM127.56062-178.58499', 'fill': P['c02']})
    x6 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.3917 0 -0 1.3917 -190.87192 1088.9212)', 'font-size': '9.9626', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x6, 't0003', x='205.362', y='-768.631', n=1)
    x7 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.3917 0 -0 1.3917 -190.87192 1088.9212)', 'font-size': '9.9626', 'font-family': F['f02']})
    S(x7, 't0004', x='213.11 218.0913', y='-768.631', n=2)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M127.56062 48.18947H232.44373V-178.58499H127.56062ZM232.44373-178.58499', 'fill': P['c03']})
    x8 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970766 554.0693)', 'font-size': '9.9626', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x8, 't0005', x='286.814 293.45906 298.44035 303.97956 308.40296 313.6632 319.75038 323.99446 328.41786 333.95707 336.72666 341.15007 344.4676 347.23719 352.21849', y='-770.849', n=15)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.98883,2.98883', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M31.18166 17.00824H127.56062V-178.58455H31.18166ZM127.56062-178.58455'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M-35.16675 8.50412H-66.8819C-69.08284 8.50412-70.867 6.71996-70.867 4.51901V-4.51901C-70.867-6.71996-69.08284-8.50412-66.8819-8.50412H-35.16675C-32.9658-8.50412-31.18164-6.71996-31.18164-4.51901V4.51901C-31.18164 6.71996-32.9658 8.50412-35.16675 8.50412ZM-70.867-8.50412', 'fill': P['c05']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M-35.16675 8.50412H-66.8819C-69.08284 8.50412-70.867 6.71996-70.867 4.51901V-4.51901C-70.867-6.71996-69.08284-8.50412-66.8819-8.50412H-35.16675C-32.9658-8.50412-31.18164-6.71996-31.18164-4.51901V4.51901C-31.18164 6.71996-32.9658 8.50412-35.16675 8.50412ZM-70.867-8.50412'})
    x9 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.0693)', 'font-size': '9.9626', 'font-family': F['f02']})
    S(x9, 't0006', x='76.832', y='-743.384', n=1)
    x10 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.0693)', 'font-size': '9.9626', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x10, 't0007', x='80.707', y='-743.384', n=1)
    x11 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.0693)', 'font-size': '6.9738', 'font-family': F['f02']})
    S(x11, 't0008', x='86.401', y='-741.88998', n=1)
    x12 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.0693)', 'font-size': '9.9626', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x12, 't0009', x='90.87 95.30336', y='-743.384', n=2)
    x13 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.0693)', 'font-size': '6.9738', 'font-family': F['f02']})
    S(x13, 't0010', x='100.18201', y='-741.88998', n=1)
    x14 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.0693)', 'font-size': '9.9626', 'font-family': F['f02']})
    S(x14, 't0011', x='104.65201', y='-743.384', n=1)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M-35.16675-14.17339H-66.8819C-69.08284-14.17339-70.867-15.95755-70.867-18.1585V-27.19653C-70.867-29.39748-69.08284-31.18164-66.8819-31.18164H-35.16675C-32.9658-31.18164-31.18164-29.39748-31.18164-27.19653V-18.1585C-31.18164-15.95755-32.9658-14.17339-35.16675-14.17339ZM-70.867-31.18164', 'fill': P['c05']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M-35.16675-14.17339H-66.8819C-69.08284-14.17339-70.867-15.95755-70.867-18.1585V-27.19653C-70.867-29.39748-69.08284-31.18164-66.8819-31.18164H-35.16675C-32.9658-31.18164-31.18164-29.39748-31.18164-27.19653V-18.1585C-31.18164-15.95755-32.9658-14.17339-35.16675-14.17339ZM-70.867-31.18164'})
    x15 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.06936)', 'font-size': '9.9626', 'font-family': F['f02']})
    S(x15, 't0012', x='76.832', y='-720.707', n=1)
    x16 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.06936)', 'font-size': '9.9626', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x16, 't0013', x='80.707', y='-720.707', n=1)
    x17 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.06936)', 'font-size': '6.9738', 'font-family': F['f02']})
    S(x17, 't0014', x='86.401', y='-719.21298', n=1)
    x18 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.06936)', 'font-size': '9.9626', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x18, 't0015', x='90.87 95.30336', y='-720.707', n=2)
    x19 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.06936)', 'font-size': '6.9738', 'font-family': F['f02']})
    S(x19, 't0016', x='100.18201', y='-719.21298', n=1)
    x20 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.06936)', 'font-size': '9.9626', 'font-family': F['f02']})
    S(x20, 't0017', x='104.65201', y='-720.707', n=1)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M-34.88817-59.52846H-67.16048C-69.36142-59.52846-71.14558-61.31262-71.14558-63.51357V-72.5516C-71.14558-74.75255-69.36142-76.53671-67.16048-76.53671H-34.88817C-32.68723-76.53671-30.90306-74.75255-30.90306-72.5516V-63.51357C-30.90306-61.31262-32.68723-59.52846-34.88817-59.52846ZM-71.14558-76.53671', 'fill': P['c05']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M-34.88817-59.52846H-67.16048C-69.36142-59.52846-71.14558-61.31262-71.14558-63.51357V-72.5516C-71.14558-74.75255-69.36142-76.53671-67.16048-76.53671H-34.88817C-32.68723-76.53671-30.90306-74.75255-30.90306-72.5516V-63.51357C-30.90306-61.31262-32.68723-59.52846-34.88817-59.52846ZM-71.14558-76.53671'})
    x21 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970754 554.06936)', 'font-size': '9.9626', 'font-family': F['f02']})
    S(x21, 't0018', x='75.879', y='-675.353', n=1)
    x22 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970754 554.06936)', 'font-size': '9.9626', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x22, 't0019', x='79.753', y='-675.353', n=1)
    x23 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970754 554.06936)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x23, 't0020', x='85.447', y='-673.85806', n=1)
    x24 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970754 554.06936)', 'font-size': '9.9626', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x24, 't0021', x='90.869998 95.30335', y='-675.353', n=2)
    x25 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970754 554.06936)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x25, 't0022', x='100.18199', y='-673.85806', n=1)
    x26 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970754 554.06936)', 'font-size': '9.9626', 'font-family': F['f02']})
    S(x26, 't0023', x='105.60499', y='-675.353', n=1)
    x27 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .69585 .69585 0 512.85098 -6.7523806)', 'font-size': '14.3462', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x27, 't0024', x='95.867 102.25105 108.620769', y='-710.085', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M-35.16675-82.206H-66.8819C-69.08284-82.206-70.867-83.99016-70.867-86.1911V-95.22914C-70.867-97.43008-69.08284-99.21425-66.8819-99.21425H-35.16675C-32.9658-99.21425-31.18164-97.43008-31.18164-95.22914V-86.1911C-31.18164-83.99016-32.9658-82.206-35.16675-82.206ZM-70.867-99.21425', 'fill': P['c06']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M-35.16675-82.206H-66.8819C-69.08284-82.206-70.867-83.99016-70.867-86.1911V-95.22914C-70.867-97.43008-69.08284-99.21425-66.8819-99.21425H-35.16675C-32.9658-99.21425-31.18164-97.43008-31.18164-95.22914V-86.1911C-31.18164-83.99016-32.9658-82.206-35.16675-82.206ZM-70.867-99.21425'})
    x28 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.06936)', 'font-size': '9.9626', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x28, 't0025', x='81.571', y='-654.447', n=1)
    x29 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.06936)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x29, 't0026', x='87.265 89.20371 92.30008 95.012889', y='-652.952', n=4)
    x30 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.06936)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x30, 't0027', x='96.951999', y='-652.952', n=1)
    x31 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.06936)', 'font-size': '6.9738', 'font-family': F['f02']})
    S(x31, 't0028', x='99.31799', y='-652.952', n=1)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M-35.16675-104.88353H-66.8819C-69.08284-104.88353-70.867-106.6677-70.867-108.86864V-117.90668C-70.867-120.10762-69.08284-121.89178-66.8819-121.89178H-35.16675C-32.9658-121.89178-31.18164-120.10762-31.18164-117.90668V-108.86864C-31.18164-106.6677-32.9658-104.88353-35.16675-104.88353ZM-70.867-121.89178', 'fill': P['c06']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M-35.16675-104.88353H-66.8819C-69.08284-104.88353-70.867-106.6677-70.867-108.86864V-117.90668C-70.867-120.10762-69.08284-121.89178-66.8819-121.89178H-35.16675C-32.9658-121.89178-31.18164-120.10762-31.18164-117.90668V-108.86864C-31.18164-106.6677-32.9658-104.88353-35.16675-104.88353ZM-70.867-121.89178'})
    x32 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.0693)', 'font-size': '9.9626', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x32, 't0029', x='81.571', y='-631.769', n=1)
    x33 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.0693)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x33, 't0030', x='87.265 89.20371 92.30008 95.012889', y='-630.27499', n=4)
    x34 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.0693)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x34, 't0031', x='96.951999', y='-630.27499', n=1)
    x35 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97076 554.0693)', 'font-size': '6.9738', 'font-family': F['f02']})
    S(x35, 't0032', x='99.31799', y='-630.27499', n=1)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M-35.16675-150.2386H-66.8819C-69.08284-150.2386-70.867-152.02277-70.867-154.22371V-163.26175C-70.867-165.46269-69.08284-167.24686-66.8819-167.24686H-35.16675C-32.9658-167.24686-31.18164-165.46269-31.18164-163.26175V-154.22371C-31.18164-152.02277-32.9658-150.2386-35.16675-150.2386ZM-70.867-167.24686', 'fill': P['c06']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M-35.16675-150.2386H-66.8819C-69.08284-150.2386-70.867-152.02277-70.867-154.22371V-163.26175C-70.867-165.46269-69.08284-167.24686-66.8819-167.24686H-35.16675C-32.9658-167.24686-31.18164-165.46269-31.18164-163.26175V-154.22371C-31.18164-152.02277-32.9658-150.2386-35.16675-150.2386ZM-70.867-167.24686'})
    x36 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970758 554.06936)', 'font-size': '9.9626', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x36, 't0033', x='80.022', y='-586.415', n=1)
    x37 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970758 554.06936)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x37, 't0034', x='85.716 87.65472 90.75108 93.46389', y='-584.92098', n=4)
    x38 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970758 554.06936)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x38, 't0035', x='95.402 97.76612', y='-584.92098', n=2)
    x39 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .69585 .69585 0 449.73106 56.367494)', 'font-size': '14.3462', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x39, 't0036', x='95.867 102.25105 108.620769', y='-619.376', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M15.85757 8.50412H-15.85757C-18.05852 8.50412-19.84268 6.71996-19.84268 4.51901V-4.51901C-19.84268-6.71996-18.05852-8.50412-15.85757-8.50412H15.85757C18.05852-8.50412 19.84268-6.71996 19.84268-4.51901V4.51901C19.84268 6.71996 18.05852 8.50412 15.85757 8.50412ZM-19.84268-8.50412', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M15.85757 8.50412H-15.85757C-18.05852 8.50412-19.84268 6.71996-19.84268 4.51901V-4.51901C-19.84268-6.71996-18.05852-8.50412-15.85757-8.50412H15.85757C18.05852-8.50412 19.84268-6.71996 19.84268-4.51901V4.51901C19.84268 6.71996 18.05852 8.50412 15.85757 8.50412ZM-19.84268-8.50412'})
    x40 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x40, 't0037', x='133.461 142.31775 148.40489', y='-742.632', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M15.85757-14.17339H-15.85757C-18.05852-14.17339-19.84268-15.95755-19.84268-18.1585V-27.19653C-19.84268-29.39748-18.05852-31.18164-15.85757-31.18164H15.85757C18.05852-31.18164 19.84268-29.39748 19.84268-27.19653V-18.1585C19.84268-15.95755 18.05852-14.17339 15.85757-14.17339ZM-19.84268-31.18164', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M15.85757-14.17339H-15.85757C-18.05852-14.17339-19.84268-15.95755-19.84268-18.1585V-27.19653C-19.84268-29.39748-18.05852-31.18164-15.85757-31.18164H15.85757C18.05852-31.18164 19.84268-29.39748 19.84268-27.19653V-18.1585C19.84268-15.95755 18.05852-14.17339 15.85757-14.17339ZM-19.84268-31.18164'})
    x41 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x41, 't0038', x='133.461 142.31775 148.40489', y='-719.955', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M15.85757-59.52846H-15.85757C-18.05852-59.52846-19.84268-61.31262-19.84268-63.51357V-72.5516C-19.84268-74.75255-18.05852-76.53671-15.85757-76.53671H15.85757C18.05852-76.53671 19.84268-74.75255 19.84268-72.5516V-63.51357C19.84268-61.31262 18.05852-59.52846 15.85757-59.52846ZM-19.84268-76.53671', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M15.85757-59.52846H-15.85757C-18.05852-59.52846-19.84268-61.31262-19.84268-63.51357V-72.5516C-19.84268-74.75255-18.05852-76.53671-15.85757-76.53671H15.85757C18.05852-76.53671 19.84268-74.75255 19.84268-72.5516V-63.51357C19.84268-61.31262 18.05852-59.52846 15.85757-59.52846ZM-19.84268-76.53671'})
    x42 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x42, 't0039', x='133.461 142.31775 148.40489', y='-674.601', n=3)
    x43 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .69585 .69585 0 548.35598 -42.257448)', 'font-size': '14.3462', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x43, 't0040', x='146.891 153.27507 159.64479', y='-710.085', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M15.85757-82.206H-15.85757C-18.05852-82.206-19.84268-83.99016-19.84268-86.1911V-95.22914C-19.84268-97.43008-18.05852-99.21425-15.85757-99.21425H15.85757C18.05852-99.21425 19.84268-97.43008 19.84268-95.22914V-86.1911C19.84268-83.99016 18.05852-82.206 15.85757-82.206ZM-19.84268-99.21425', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M15.85757-82.206H-15.85757C-18.05852-82.206-19.84268-83.99016-19.84268-86.1911V-95.22914C-19.84268-97.43008-18.05852-99.21425-15.85757-99.21425H15.85757C18.05852-99.21425 19.84268-97.43008 19.84268-95.22914V-86.1911C19.84268-83.99016 18.05852-82.206 15.85757-82.206ZM-19.84268-99.21425'})
    x44 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x44, 't0041', x='133.461 142.31775 148.40489', y='-651.923', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M15.85757-104.88353H-15.85757C-18.05852-104.88353-19.84268-106.6677-19.84268-108.86864V-117.90668C-19.84268-120.10762-18.05852-121.89178-15.85757-121.89178H15.85757C18.05852-121.89178 19.84268-120.10762 19.84268-117.90668V-108.86864C19.84268-106.6677 18.05852-104.88353 15.85757-104.88353ZM-19.84268-121.89178', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M15.85757-104.88353H-15.85757C-18.05852-104.88353-19.84268-106.6677-19.84268-108.86864V-117.90668C-19.84268-120.10762-18.05852-121.89178-15.85757-121.89178H15.85757C18.05852-121.89178 19.84268-120.10762 19.84268-117.90668V-108.86864C19.84268-106.6677 18.05852-104.88353 15.85757-104.88353ZM-19.84268-121.89178'})
    x45 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x45, 't0042', x='133.461 142.31775 148.40489', y='-629.246', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M15.85757-150.2386H-15.85757C-18.05852-150.2386-19.84268-152.02277-19.84268-154.22371V-163.26175C-19.84268-165.46269-18.05852-167.24686-15.85757-167.24686H15.85757C18.05852-167.24686 19.84268-165.46269 19.84268-163.26175V-154.22371C19.84268-152.02277 18.05852-150.2386 15.85757-150.2386ZM-19.84268-167.24686', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M15.85757-150.2386H-15.85757C-18.05852-150.2386-19.84268-152.02277-19.84268-154.22371V-163.26175C-19.84268-165.46269-18.05852-167.24686-15.85757-167.24686H15.85757C18.05852-167.24686 19.84268-165.46269 19.84268-163.26175V-154.22371C19.84268-152.02277 18.05852-150.2386 15.85757-150.2386ZM-19.84268-167.24686'})
    x46 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x46, 't0043', x='133.461 142.31775 148.40489', y='-583.892', n=3)
    x47 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .69585 .69585 0 485.2361 20.862427)', 'font-size': '14.3462', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x47, 't0044', x='146.891 153.27507 159.64479', y='-619.376', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M-23.40472 0H-31.67937'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,34.543199,35.052186)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,34.543199,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M-23.40472-22.67752H-31.67937'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,34.543199,50.832338)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,34.543199,50.832338)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M-23.40472-68.0326H-31.67937'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,34.543199,82.39267)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,34.543199,82.39267)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M-23.40472-90.71013H-31.67937'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,34.543199,98.17283)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,34.543199,98.17283)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M-23.40472-113.38766H-31.67937'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,34.543199,113.95299)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,34.543199,113.95299)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M-23.40472-158.74274H-31.67937'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,34.543199,145.51332)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,34.543199,145.51332)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M41.77719-87.73729 19.84267 0'})
    E(g3, 'path', {'transform': 'matrix(.16875059,.6750719,.6750719,-.16875059,80.805698,94.944278)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.16875059,.6750719,.6750719,-.16875059,80.805698,94.944278)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M41.55138-87.80315 19.84267-22.67752'})
    E(g3, 'path', {'transform': 'matrix(.22003474,.6601111,.6601111,-.22003474,80.56045,95.01582)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.22003474,.6601111,.6601111,-.22003474,80.56045,95.01582)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M40.35368-88.54327 19.84267-68.0326'})
    E(g3, 'path', {'transform': 'matrix(.49203555,.49202163,.49202163,-.49203555,79.259677,95.81966)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.49203555,.49202163,.49202163,-.49203555,79.259677,95.81966)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M41.91936-110.38293 19.84267 0'})
    E(g3, 'path', {'transform': 'matrix(.13645619,.6823157,.6823157,-.13645619,80.96009,110.68981)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.13645619,.6823157,.6823157,-.13645619,80.96009,110.68981)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M41.77719-110.41483 19.84267-22.67752'})
    E(g3, 'path', {'transform': 'matrix(.16875059,.6750719,.6750719,-.16875059,80.805698,110.72444)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.16875059,.6750719,.6750719,-.16875059,80.805698,110.72444)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M41.1501-110.64699 19.84267-68.0326'})
    E(g3, 'path', {'transform': 'matrix(.31116326,.62234047,.62234047,-.31116326,80.12465,110.976589)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.31116326,.62234047,.62234047,-.31116326,80.12465,110.976589)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M42.08696-155.70928 19.84267 0'})
    E(g3, 'path', {'transform': 'matrix(.09839319,.6888289,.6888289,-.09839319,81.14213,142.21895)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.09839319,.6888289,.6888289,-.09839319,81.14213,142.21895)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M42.01656-155.72023 19.84267-22.67752'})
    E(g3, 'path', {'transform': 'matrix(.114383827,.6863447,.6863447,-.114383827,81.06565,142.23084)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.114383827,.6863447,.6863447,-.114383827,81.06565,142.23084)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M41.77719-155.76988 19.84267-68.0326'})
    E(g3, 'path', {'transform': 'matrix(.16875059,.6750719,.6750719,-.16875059,80.805698,142.28476)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.16875059,.6750719,.6750719,-.16875059,80.805698,142.28476)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M20.34082 0H39.95442'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.63167,35.052186)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.63167,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M20.34082-22.67752H39.95442'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.63167,50.832338)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.63167,50.832338)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M20.34082-68.0326H39.95442'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.63167,82.39267)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.63167,82.39267)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M19.84267 0H39.45627'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.28502,35.052186)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.28502,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M19.84267 0 40.35367-20.511'})
    E(g3, 'path', {'transform': 'matrix(.49203555,.49203555,.49203555,-.49203555,79.25967,48.479356)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.49203555,.49203555,.49203555,-.49203555,79.25967,48.479356)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M19.84267 0 41.55136-65.12604'})
    E(g3, 'path', {'transform': 'matrix(.22003474,.6601111,.6601111,-.22003474,80.56044,79.235958)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.22003474,.6601111,.6601111,-.22003474,80.56044,79.235958)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M19.84267-22.67752 40.35367-2.1665'})
    E(g3, 'path', {'transform': 'matrix(.49203555,-.49203555,-.49203555,-.49203555,79.25967,37.40516)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.49203555,-.49203555,-.49203555,-.49203555,79.25967,37.40516)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M19.84267-22.67752H39.45627'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.28502,50.832338)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.28502,50.832338)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M19.84267-22.67752 41.15009-65.29233'})
    E(g3, 'path', {'transform': 'matrix(.31116326,.62234047,.62234047,-.31116326,80.12463,79.41655)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.31116326,.62234047,.62234047,-.31116326,80.12463,79.41655)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M19.84267-68.0326 41.55136-2.90654'})
    E(g3, 'path', {'transform': 'matrix(.22003474,-.6601111,-.6601111,-.22003474,80.56044,38.20889)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.22003474,-.6601111,-.6601111,-.22003474,80.56044,38.20889)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M19.84267-68.0326 41.15009-25.41777'})
    E(g3, 'path', {'transform': 'matrix(.31116326,-.62234047,-.62234047,-.31116326,80.12463,53.80844)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.31116326,-.62234047,-.62234047,-.31116326,80.12463,53.80844)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M19.84267-68.0326H39.45627'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.28502,82.39267)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.28502,82.39267)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M20.34082-90.71013H39.95442'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.63167,98.17283)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.63167,98.17283)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M20.34082-113.38766H39.95442'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.63167,113.95299)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.63167,113.95299)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M20.34082-158.74274H39.95442'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.63167,145.51332)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,78.63167,145.51332)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M42.52022 7.35349V-166.09577C42.52022-168.2967 44.30438-170.08087 46.50533-170.08087H66.8819C69.08284-170.08087 70.867-168.2967 70.867-166.09577V7.35349C70.867 9.55443 69.08284 11.3386 66.8819 11.3386H46.50533C44.30438 11.3386 42.52022 9.55443 42.52022 7.35349ZM70.867-170.08087', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M42.52022 7.35349V-166.09577C42.52022-168.2967 44.30438-170.08087 46.50533-170.08087H66.8819C69.08284-170.08087 70.867-168.2967 70.867-166.09577V7.35349C70.867 9.55443 69.08284 11.3386 66.8819 11.3386H46.50533C44.30438 11.3386 42.52022 9.55443 42.52022 7.35349ZM70.867-170.08087'})
    x48 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 -1.0437751 1.0437751 0 761.16439 324.30278)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x48, 't0045', x='205.387 212.57999 215.3496 218.1192 222.5426 227.5239 230.2935 233.06311 238.0444', y='-638.276', n=9)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M117.90625 8.50412H86.19109C83.99014 8.50412 82.20598 6.71996 82.20598 4.51901V-4.51901C82.20598-6.71996 83.99014-8.50412 86.19109-8.50412H117.90625C120.1072-8.50412 121.89136-6.71996 121.89136-4.51901V4.51901C121.89136 6.71996 120.1072 8.50412 117.90625 8.50412ZM82.20598-8.50412', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M117.90625 8.50412H86.19109C83.99014 8.50412 82.20598 6.71996 82.20598 4.51901V-4.51901C82.20598-6.71996 83.99014-8.50412 86.19109-8.50412H117.90625C120.1072-8.50412 121.89136-6.71996 121.89136-4.51901V4.51901C121.89136 6.71996 120.1072 8.50412 117.90625 8.50412ZM82.20598-8.50412'})
    x49 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970758 554.06936)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x49, 't0046', x='235.509 244.36576 250.4529', y='-742.632', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M117.90625-14.17339H86.19109C83.99014-14.17339 82.20598-15.95755 82.20598-18.1585V-27.19653C82.20598-29.39748 83.99014-31.18164 86.19109-31.18164H117.90625C120.1072-31.18164 121.89136-29.39748 121.89136-27.19653V-18.1585C121.89136-15.95755 120.1072-14.17339 117.90625-14.17339ZM82.20598-31.18164', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M117.90625-14.17339H86.19109C83.99014-14.17339 82.20598-15.95755 82.20598-18.1585V-27.19653C82.20598-29.39748 83.99014-31.18164 86.19109-31.18164H117.90625C120.1072-31.18164 121.89136-29.39748 121.89136-27.19653V-18.1585C121.89136-15.95755 120.1072-14.17339 117.90625-14.17339ZM82.20598-31.18164'})
    x50 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970758 554.06936)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x50, 't0047', x='235.509 244.36576 250.4529', y='-719.955', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M117.90625-59.52846H86.19109C83.99014-59.52846 82.20598-61.31262 82.20598-63.51357V-72.5516C82.20598-74.75255 83.99014-76.53671 86.19109-76.53671H117.90625C120.1072-76.53671 121.89136-74.75255 121.89136-72.5516V-63.51357C121.89136-61.31262 120.1072-59.52846 117.90625-59.52846ZM82.20598-76.53671', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M117.90625-59.52846H86.19109C83.99014-59.52846 82.20598-61.31262 82.20598-63.51357V-72.5516C82.20598-74.75255 83.99014-76.53671 86.19109-76.53671H117.90625C120.1072-76.53671 121.89136-74.75255 121.89136-72.5516V-63.51357C121.89136-61.31262 120.1072-59.52846 117.90625-59.52846ZM82.20598-76.53671'})
    x51 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970758 554.06936)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x51, 't0048', x='235.509 244.36576 250.4529', y='-674.601', n=3)
    x52 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .69585 .69585 0 619.3654 -113.26686)', 'font-size': '14.3462', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x52, 't0049', x='248.938 255.32207 261.69178', y='-710.085', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M117.90625-82.206H86.19109C83.99014-82.206 82.20598-83.99016 82.20598-86.1911V-95.22914C82.20598-97.43008 83.99014-99.21425 86.19109-99.21425H117.90625C120.1072-99.21425 121.89136-97.43008 121.89136-95.22914V-86.1911C121.89136-83.99016 120.1072-82.206 117.90625-82.206ZM82.20598-99.21425', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M117.90625-82.206H86.19109C83.99014-82.206 82.20598-83.99016 82.20598-86.1911V-95.22914C82.20598-97.43008 83.99014-99.21425 86.19109-99.21425H117.90625C120.1072-99.21425 121.89136-97.43008 121.89136-95.22914V-86.1911C121.89136-83.99016 120.1072-82.206 117.90625-82.206ZM82.20598-99.21425'})
    x53 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970758 554.06936)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x53, 't0050', x='235.509 244.36576 250.4529', y='-651.923', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M117.90625-104.88353H86.19109C83.99014-104.88353 82.20598-106.6677 82.20598-108.86864V-117.90668C82.20598-120.10762 83.99014-121.89178 86.19109-121.89178H117.90625C120.1072-121.89178 121.89136-120.10762 121.89136-117.90668V-108.86864C121.89136-106.6677 120.1072-104.88353 117.90625-104.88353ZM82.20598-121.89178', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M117.90625-104.88353H86.19109C83.99014-104.88353 82.20598-106.6677 82.20598-108.86864V-117.90668C82.20598-120.10762 83.99014-121.89178 86.19109-121.89178H117.90625C120.1072-121.89178 121.89136-120.10762 121.89136-117.90668V-108.86864C121.89136-106.6677 120.1072-104.88353 117.90625-104.88353ZM82.20598-121.89178'})
    x54 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970758 554.06936)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x54, 't0051', x='235.509 244.36576 250.4529', y='-629.246', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M117.90625-150.2386H86.19109C83.99014-150.2386 82.20598-152.02277 82.20598-154.22371V-163.26175C82.20598-165.46269 83.99014-167.24686 86.19109-167.24686H117.90625C120.1072-167.24686 121.89136-165.46269 121.89136-163.26175V-154.22371C121.89136-152.02277 120.1072-150.2386 117.90625-150.2386ZM82.20598-167.24686', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M117.90625-150.2386H86.19109C83.99014-150.2386 82.20598-152.02277 82.20598-154.22371V-163.26175C82.20598-165.46269 83.99014-167.24686 86.19109-167.24686H117.90625C120.1072-167.24686 121.89136-165.46269 121.89136-163.26175V-154.22371C121.89136-152.02277 120.1072-150.2386 117.90625-150.2386ZM82.20598-167.24686'})
    x55 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.970758 554.06936)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x55, 't0052', x='235.509 244.36576 250.4529', y='-583.892', n=3)
    x56 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .69585 .69585 0 556.24557 -50.146997)', 'font-size': '14.3462', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x56, 't0053', x='248.938 255.32207 261.69178', y='-619.376', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M78.64394 0H70.3693'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,35.052186)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M78.64394-22.67752H70.3693'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,50.832338)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,50.832338)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M78.64394-68.0326H70.3693'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,82.39267)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,82.39267)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M78.64394-90.71013H70.3693'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,98.17283)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,98.17283)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M78.64394-113.38766H70.3693'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,113.95299)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,113.95299)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M78.64394-158.74274H70.3693'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,145.51332)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,145.51332)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M168.93016-82.206H137.21501C135.01407-82.206 133.2299-83.99016 133.2299-86.1911V-95.22914C133.2299-97.43008 135.01407-99.21425 137.21501-99.21425H168.93016C171.1311-99.21425 172.91527-97.43008 172.91527-95.22914V-86.1911C172.91527-83.99016 171.1311-82.206 168.93016-82.206ZM133.2299-99.21425', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M168.93016-82.206H137.21501C135.01407-82.206 133.2299-83.99016 133.2299-86.1911V-95.22914C133.2299-97.43008 135.01407-99.21425 137.21501-99.21425H168.93016C171.1311-99.21425 172.91527-97.43008 172.91527-95.22914V-86.1911C172.91527-83.99016 171.1311-82.206 168.93016-82.206ZM133.2299-99.21425'})
    x57 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97077 554.06936)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x57, 't0054', x='286.532 295.38877 301.47593', y='-651.923', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M168.93016-104.88353H137.21501C135.01407-104.88353 133.2299-106.6677 133.2299-108.86864V-117.90668C133.2299-120.10762 135.01407-121.89178 137.21501-121.89178H168.93016C171.1311-121.89178 172.91527-120.10762 172.91527-117.90668V-108.86864C172.91527-106.6677 171.1311-104.88353 168.93016-104.88353ZM133.2299-121.89178', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M168.93016-104.88353H137.21501C135.01407-104.88353 133.2299-106.6677 133.2299-108.86864V-117.90668C133.2299-120.10762 135.01407-121.89178 137.21501-121.89178H168.93016C171.1311-121.89178 172.91527-120.10762 172.91527-117.90668V-108.86864C172.91527-106.6677 171.1311-104.88353 168.93016-104.88353ZM133.2299-121.89178'})
    x58 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97077 554.06936)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x58, 't0055', x='286.532 295.38877 301.47593', y='-629.246', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M168.93016-150.2386H137.21501C135.01407-150.2386 133.2299-152.02277 133.2299-154.22371V-163.26175C133.2299-165.46269 135.01407-167.24686 137.21501-167.24686H168.93016C171.1311-167.24686 172.91527-165.46269 172.91527-163.26175V-154.22371C172.91527-152.02277 171.1311-150.2386 168.93016-150.2386ZM133.2299-167.24686', 'fill': P['c07']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M168.93016-150.2386H137.21501C135.01407-150.2386 133.2299-152.02277 133.2299-154.22371V-163.26175C133.2299-165.46269 135.01407-167.24686 137.21501-167.24686H168.93016C171.1311-167.24686 172.91527-165.46269 172.91527-163.26175V-154.22371C172.91527-152.02277 171.1311-150.2386 168.93016-150.2386ZM133.2299-167.24686'})
    x59 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97077 554.06936)', 'font-size': '9.9626', 'font-family': F['f01']})
    S(x59, 't0056', x='286.532 295.38877 301.47593', y='-583.892', n=3)
    x60 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .69585 .69585 0 591.7506 -85.652057)', 'font-size': '14.3462', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x60, 't0057', x='299.962 306.34608 312.7158', y='-619.376', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M78.64394 0H70.3693'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,35.052186)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M78.64394-22.67752H70.3693'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,50.832338)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,50.832338)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M78.64394-68.0326H70.3693'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,82.39267)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,82.39267)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M129.66785-90.71013H121.39322'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,141.05875,98.17283)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,141.05875,98.17283)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M129.66785-113.38766H121.39322'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,141.05875,113.95299)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,141.05875,113.95299)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M129.66785-158.74274H121.39322'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,141.05875,145.51332)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,141.05875,145.51332)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M219.95452-81.85468H188.23935C186.0384-81.85468 184.25424-83.63884 184.25424-85.83978V-95.58046C184.25424-97.7814 186.0384-99.56557 188.23935-99.56557H219.95452C222.15546-99.56557 223.93962-97.7814 223.93962-95.58046V-85.83978C223.93962-83.63884 222.15546-81.85468 219.95452-81.85468ZM184.25424-99.56557', 'fill': P['c06']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M219.95452-81.85468H188.23935C186.0384-81.85468 184.25424-83.63884 184.25424-85.83978V-95.58046C184.25424-97.7814 186.0384-99.56557 188.23935-99.56557H219.95452C222.15546-99.56557 223.93962-97.7814 223.93962-95.58046V-85.83978C223.93962-83.63884 222.15546-81.85468 219.95452-81.85468ZM184.25424-99.56557'})
    x61 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '9.9626', 'font-family': F['f03']})
    S(x61, 't0058', x='338.388', y='-652.482', n=-1)
    x62 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '9.9626', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x62, 't0059', x='337.094', y='-652.482', n=1)
    x63 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x63, 't0060', x='341.979 343.91773 347.0141 349.7269', y='-650.987', n=4)
    x64 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x64, 't0061', x='351.665', y='-650.987', n=1)
    x65 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '6.9738', 'font-family': F['f02']})
    S(x65, 't0062', x='354.031', y='-650.987', n=1)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M219.95452-104.53221H188.23935C186.0384-104.53221 184.25424-106.31638 184.25424-108.51732V-118.258C184.25424-120.45894 186.0384-122.2431 188.23935-122.2431H219.95452C222.15546-122.2431 223.93962-120.45894 223.93962-118.258V-108.51732C223.93962-106.31638 222.15546-104.53221 219.95452-104.53221ZM184.25424-122.2431', 'fill': P['c06']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M219.95452-104.53221H188.23935C186.0384-104.53221 184.25424-106.31638 184.25424-108.51732V-118.258C184.25424-120.45894 186.0384-122.2431 188.23935-122.2431H219.95452C222.15546-122.2431 223.93962-120.45894 223.93962-118.258V-108.51732C223.93962-106.31638 222.15546-104.53221 219.95452-104.53221ZM184.25424-122.2431'})
    x66 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '9.9626', 'font-family': F['f03']})
    S(x66, 't0063', x='338.388', y='-629.804', n=-1)
    x67 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '9.9626', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x67, 't0064', x='337.094', y='-629.804', n=1)
    x68 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x68, 't0065', x='341.979 343.91773 347.0141 349.7269', y='-628.31', n=4)
    x69 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x69, 't0066', x='351.665', y='-628.31', n=1)
    x70 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97075 554.06936)', 'font-size': '6.9738', 'font-family': F['f02']})
    S(x70, 't0067', x='354.031', y='-628.31', n=1)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'd': 'M219.95452-149.88729H188.23935C186.0384-149.88729 184.25424-151.67145 184.25424-153.87239V-163.61307C184.25424-165.81401 186.0384-167.59818 188.23935-167.59818H219.95452C222.15546-167.59818 223.93962-165.81401 223.93962-163.61307V-153.87239C223.93962-151.67145 222.15546-149.88729 219.95452-149.88729ZM184.25424-167.59818', 'fill': P['c06']})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.99628', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M219.95452-149.88729H188.23935C186.0384-149.88729 184.25424-151.67145 184.25424-153.87239V-163.61307C184.25424-165.81401 186.0384-167.59818 188.23935-167.59818H219.95452C222.15546-167.59818 223.93962-165.81401 223.93962-163.61307V-153.87239C223.93962-151.67145 222.15546-149.88729 219.95452-149.88729ZM184.25424-167.59818'})
    x71 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97077 554.06936)', 'font-size': '9.9626', 'font-family': F['f03']})
    S(x71, 't0068', x='336.174', y='-584.45', n=-1)
    x72 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97077 554.06936)', 'font-size': '9.9626', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x72, 't0069', x='335.545', y='-584.45', n=1)
    x73 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97077 554.06936)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x73, 't0070', x='340.42903 342.36775 345.4641 348.1769', y='-582.956', n=4)
    x74 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.69585 0 -0 .69585 -47.97077 554.06936)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x74, 't0071', x='350.11604 352.48014', y='-582.956', n=2)
    x75 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .69585 .69585 0 627.25497 -121.1564)', 'font-size': '14.3462', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x75, 't0072', x='350.985 357.36906 363.73878', y='-619.376', n=3)
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M78.64394 0H70.3693'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,35.052186)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M78.64394-22.67752H70.3693'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,50.832338)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,50.832338)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M78.64394-68.0326H70.3693'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,82.39267)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,105.55376,82.39267)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M180.6922-90.71013H172.41756'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,176.56406,98.17283)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,176.56406,98.17283)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M180.6922-113.38766H172.41756'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,176.56406,113.95299)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,176.56406,113.95299)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,52.02498,35.052186)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M180.6922-158.74274H172.41756'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,176.56406,145.51332)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(.69585,0,0,-.69585,176.56406,145.51332)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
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
