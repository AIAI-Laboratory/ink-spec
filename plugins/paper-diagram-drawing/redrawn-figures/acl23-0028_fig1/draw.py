"""Dựng lại hình acl23-0028_fig1 dưới dạng SVG có thể chỉnh sửa.

Hard Sample Aware Prompt-Tuning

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
    'width': '435.84004',
    'height': '204',
    'viewBox': '0 0 435.84004 204',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#deebf7',
    'c03': '#9dc3e6',
    'c04': '#2f528f',
    'c05': '#44546a',
    'c06': '#548235',
    'c07': '#000000',
    'c08': '#70ad47',
    'c09': '#bf9000',
    'c10': '#c00000',
    'c11': '#ffc000',
    'c12': '#fff2cc',
    'c13': '#fbe5d6',
    'c14': '#ed7d31',
    'c15': '#0d0d0d',
    'c16': '#d6dce5',
    'c17': '#7030a0',
    'c18': '#4472c4',
    'c19': '#e2f0d9',
    'c20': '#bdd7ee',
    'c21': '#5b9bd5',
}
P = PALETTE

FONTS = {
    'f01': "Helvetica, Arial, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAB+Helvetica, Helvetica, Arial, sans-serif
    'f02': "Helvetica-Bold, Helvetica, Arial, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAC+Helvetica-Bold, Helvetica, Arial, sans-serif
    'f03': "ArialMT, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAE+ArialMT, Helvetica, Arial, sans-serif
    'f04': "Helvetica-Bold, Helvetica, Arial, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAF+Helvetica-Bold, Helvetica, Arial, sans-serif
    'f05': "Helvetica-BoldOblique, Helvetica, Arial, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAG+Helvetica-BoldOblique, Helvetica, Arial, sans-serif
    'f06': "Helvetica, Arial, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAH+Helvetica, Helvetica, Arial, sans-serif
    'f07': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAJ+TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f08': "Helvetica, Arial, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAK+Helvetica, Helvetica, Arial, sans-serif
    'f09': "TimesNewRomanPS-BoldItal, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAM+TimesNewRomanPS-BoldItal, 'Times New Roman', Times, serif
    'f10': "Arial-BoldMT, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAO+Arial-BoldMT, Helvetica, Arial, sans-serif
    'f11': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAQ+TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f12': "TimesNewRomanPS-BoldItal, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAS+TimesNewRomanPS-BoldItal, 'Times New Roman', Times, serif
    'f13': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAU+TimesNewRomanPSMT, 'Times New Roman', Times, serif
    'f14': "Helvetica, Arial, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAV+Helvetica, Helvetica, Arial, sans-serif
    'f15': "Helvetica, Arial, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAW+Helvetica, Helvetica, Arial, sans-serif
    'f16': "TimesNewRomanPS-ItalicMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAY+TimesNewRomanPS-ItalicMT, 'Times New Roman', Times, serif
    'f17': "Helvetica-Oblique, Helvetica, Arial, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAZ+Helvetica-Oblique, Helvetica, Arial, sans-serif
}
F = FONTS

LABELS = {
    't0001': '…',
    't0002': 'Label',
    't0003': '•',
    't0004': 'Negative',
    't0005': 'Correct label: Negative',
    't0006': '•',
    't0007': 'Positive',
    't0008': 'Correct label: Neutral',
    't0009': '•',
    't0010': 'Positive',
    't0011': 'Correct label: Positive',
    't0012': 'Instances',
    't0013': ' ',
    't0014': 'after Stratification ',
    't0015': 'EASY',
    't0016': 'This is one of the best films.',
    't0017': '…',
    't0018': 'HARD',
    't0019': 'Just to distract the kids, as it claims.',
    't0020': '…',
    't0021': 'MISLEADING',
    't0022': 'The subject matter of this film is unusual.',
    't0023': '…',
    't0024': 'HARD',
    't0025': 'P',
    't0026': '1',
    't0027': ': ',
    't0028': 'It is  just passable',
    't0029': '. [SEP]',
    't0030': 'P',
    't0031': 'i',
    't0032': 'N',
    't0033': '1',
    't0034': ': ',
    't0035': "It's disappointing",
    't0036': '. [SEP]',
    't0037': 'N',
    't0038': 'j',
    't0039': '…',
    't0040': '…',
    't0041': 'The Positive',
    't0042': ' ',
    't0043': 'Samples',
    't0044': 'The Negative',
    't0045': ' ',
    't0046': 'Samples',
    't0047': 'Input & ',
    't0048': 'Template',
    't0049': 'EASY',
    't0050': ' ',
    't0051': 'Input & ',
    't0052': 'Template',
    't0053': '(a)',
    't0054': 'Training',
    't0055': ' ',
    't0056': 'Loss',
    't0057': ' ',
    't0058': '(b)',
    't0059': 'Pre',
    't0060': '-',
    't0061': 'trained ',
    't0062': 'Encoder',
    't0063': 'Adaptive Contrastive Loss',
    't0064': '…',
    't0065': 'Instances in Dataset',
    't0066': '•',
    't0067': 'Just to distract the kids, as it claims',
    't0068': '•',
    't0069': 'The subject matter of this film is unusual.',
    't0070': '•',
    't0071': 'This is one of the best films.',
    't0072': '…',
    't0073': 'Prediction',
    't0074': '•',
    't0075': 'Positive',
    't0076': '•',
    't0077': 'Negative',
    't0078': '•',
    't0079': 'Positive',
    't0080': '[CLS] ',
    't0081': 'This is one of the best films',
    't0082': '. ',
    't0083': 'It is ',
    't0084': '[Mask].',
    't0085': '[SEP] ',
    't0086': '[CLS] Just to distract the kids, as it claims.',
    't0087': ' ',
    't0088': 'It is ',
    't0089': '[Mask].',
    't0090': '[SEP] ',
    't0091': 'MLM',
    't0092': ' ',
    't0093': 'Head',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-80.56,766.41006)', 'd': 'M80.56 562.41006H516.4V766.41006H80.56Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,-80.573,766.42807)', 'd': 'M0 0H595.276V841.89H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M0 0H850V408H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M0 .2400091H849.84V408.00004H0Z'})
    g6 = E(root, 'g', {'clip-path': 'url(#clip_1)'})
    g7 = E(g6, 'g', {'clip-path': 'url(#clip_2)'})
    g8 = E(g7, 'g', {'clip-path': 'url(#clip_3)'})
    g9 = E(g8, 'g', {'clip-path': 'url(#clip_4)'})
    E(g9, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M0 408H849.84V.2400091H0Z', 'fill': P['c01']})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M0 408H850.375V-.2499894H0Z', 'fill': P['c01']})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M365.2374 356.0323H376.3802L387.5231 324.9744 376.3802 293.9165H365.2374L376.3802 324.9744Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,186.1489,22.263703)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H141514L283028 394435.5 141514 788871H0L141514 394435.5Z'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M384.1676 356.0324H395.3105L406.4533 324.9744 395.3105 293.9165H384.1676L395.3105 324.9744Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,195.94727,22.263642)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H141514L283028 394435.5 141514 788871H0L141514 394435.5Z'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M519.0902 356.0323H530.233L541.3758 324.9744 530.233 293.9165H519.0902L530.233 324.9744Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,265.784,22.263703)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H141514L283028 394435.5 141514 788871H0L141514 394435.5Z'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M538.0204 356.0324H549.1632L560.3061 324.9744 549.1632 293.9165H538.0204L549.1632 324.9744Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,275.58238,22.263642)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H141514L283028 394435.5 141514 788871H0L141514 394435.5Z'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,137.19229,2.2733002)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 68797.23C0 30801.57 30801.59 0 68797.27 0H968076.7C1006072 0 1036874 30801.57 1036874 68797.23V1570248C1036874 1608243 1006072 1639045 968076.7 1639045H68797.27C30801.59 1639045 0 1608243 0 1570248Z'})
    x10 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 144.48624 270.6484)', 'font-size': '66.66666', 'font-family': F['f01']})
    S(x10, 't0001', x='0', y='-1699', n=1)
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M288.3976 275.8941H334.5553V255.2949H288.3976Z', 'fill': P['c01']})
    x11 = E(g8, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 150.88129 281.9529)', 'font-size': '45.83333', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x11, 't0002', x='0 28.123332 53.634164 81.75749 107.268329', y='-1699', n=5)
    x12 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 140.99802 243.19458)', 'font-size': '50', 'font-family': F['f03']})
    S(x12, 't0003', x='0', y='-1699', n=1)
    x13 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 147.98572 243.19458)', 'font-size': '50', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x13, 't0004', x='0 35.935 63.520006 94.255008 121.840007 138.52501 152.61002 180.19503', y='-1699', n=8)
    x14 = E(g8, 'text', {'fill': P['c06'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 141.70975 247.91515)', 'font-size': '25', 'font-family': F['f05'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x14, 't0005', x='0 18.230002 33.335004 43.240007 53.145006 67.200008 81.255008 89.585 96.365 103.145 117.2 132.305 146.36 153.14 161.47 168.25 186.48 200.535 215.64 229.695 238.02501 244.80501 258.86003', y='-1699', n=23)
    x15 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 140.99802 257.97743)', 'font-size': '50', 'font-family': F['f03']})
    S(x15, 't0006', x='0', y='-1699', n=1)
    x16 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 147.98572 257.97743)', 'font-size': '50', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x16, 't0007', x='0 33.335004 64.07 91.65501 105.740009 122.42501 136.51001 164.09502', y='-1699', n=8)
    x17 = E(g8, 'text', {'fill': P['c06'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 143.97428 262.69798)', 'font-size': '25', 'font-family': F['f05'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x17, 't0008', x='0 18.230002 33.335004 43.240007 53.145006 67.200008 81.255008 89.585 96.365 103.145 117.2 132.305 146.36 153.14 161.47 168.25 186.48 200.535 215.64 223.97 233.875 247.93001', y='-1699', n=22)
    x18 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 140.99802 228.66022)', 'font-size': '50', 'font-family': F['f03']})
    S(x18, 't0009', x='0', y='-1699', n=1)
    x19 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 147.98572 228.66022)', 'font-size': '50', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x19, 't0010', x='0 33.335004 64.07 91.65501 105.740009 122.42501 136.51001 164.09502', y='-1699', n=8)
    x20 = E(g8, 'text', {'fill': P['c06'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 142.80966 233.25655)', 'font-size': '25', 'font-family': F['f05'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x20, 't0011', x='0 18.230002 33.335004 43.240007 53.145006 67.200008 81.255008 89.585 96.365 103.145 117.2 132.305 146.36 153.14 161.47 168.25 184.905 200.01 214.065 220.845 229.175 235.955 250.01001', y='-1699', n=23)
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,292.06874,2.4131013)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 108749.6C0 48688.86 48688.83 0 108749.5 0H3355959C3416019 0 3464708 48688.86 3464708 108749.6V1530296C3464708 1590357 3416019 1639046 3355959 1639046H108749.5C48688.83 1639046 0 1590357 0 1530296Z'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M619.1867 275.0787H793.3679V254.4795H619.1867Z', 'fill': P['c01']})
    x21 = E(g8, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 324.4997 282.3256)', 'font-size': '45.83333', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x21, 't0012', x='0 12.498751 40.626665 66.14208 81.253337 106.76875 134.89667 160.41208 185.92749', y='-1699', n=9)
    x22 = E(g8, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 350.7682 282.3256)', 'font-size': '45.83333', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x22, 't0013', x='0', y='-1699', n=1)
    x23 = E(g8, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 352.321 282.3256)', 'font-size': '45.83333', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x23, 't0014', x='0 25.52 40.635835 55.751665 81.27167 99 111.503337 142.24834 157.36417 175.0925 200.6125 215.72834 228.23168 243.3475 255.85083 281.37083 306.8908 322.00666 334.50999 362.6425 390.775', y='-1699', n=21)
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,298.4804,7.9379274)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-dasharray': '25400,19050', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 60002.01C0 26863.82 26863.7 0 60001.75 0H2150716C2183854 0 2210718 26863.82 2210718 60002.01V299998C2210718 333136.2 2183854 360000 2150716 360000H60001.75C26863.7 360000 0 333136.2 0 299998Z'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M589.7839 393.3854H626.0841V374.9377H589.7839Z', 'fill': P['c01']})
    x24 = E(g8, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 303.84269 220.70978)', 'font-size': '45.83333', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x24, 't0015', x='0 29.168334 60.949167 90.1175', y='-1699', n=4)
    x25 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 306.03163 226.92105)', 'font-size': '50', 'font-family': F['f06']})
    S(x25, 't0016', x='0 30.73 58.335004 69.270008 94.270008 108.33501 119.270008 144.27 158.335 185.94 213.545 241.15 255.21498 282.81999 296.88499 310.94999 325.01499 352.62 380.22499 394.28999 421.89497 449.49995 474.49995 488.56495 502.62995 516.69497 527.62997 538.56497 580.23 605.23', y='-1699', n=30)
    x26 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 306.44389 231.5174)', 'font-size': '66.66666', 'font-family': F['f01']})
    S(x26, 't0017', x='0', y='-1699', n=1)
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,298.1793,28.73201)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-dasharray': '25400,19050', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 60001C0 26863.36 26863.25 0 60000.76 0H2682411C2715549 0 2742412 26863.36 2742412 60001V299999C2742412 333136.6 2715549 360000 2682411 360000H60000.76C26863.25 360000 0 333136.6 0 299999Z'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M588.2157 354.2477H628.4866V335.8H588.2157Z', 'fill': P['c01']})
    x27 = E(g8, 'text', {'fill': P['c09'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 303.03105 240.95853)', 'font-size': '45.83333', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x27, 't0018', x='0 31.771666 63.54333 95.314998', y='-1699', n=4)
    x28 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 305.4121 247.6667)', 'font-size': '50', 'font-family': F['f06']})
    S(x28, 't0019', x='0 25 52.605005 77.605 91.670009 105.73501 119.80001 147.405 161.46999 189.07498 200.01 225.01 239.075 255.73999 283.34498 308.34498 322.40998 336.47499 350.53999 378.14497 405.74995 419.81495 444.81495 455.74995 483.35493 508.35493 522.4199 536.4849 564.0899 589.0899 603.1549 614.0899 628.1549 642.2199 667.2199 678.1549 705.7599 716.6949 758.3599 783.3599', y='-1699', n=40)
    x29 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 306.01136 252.26303)', 'font-size': '66.66666', 'font-family': F['f01']})
    S(x29, 't0020', x='0', y='-1699', n=1)
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,298.1792,49.830568)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-dasharray': '25400,19050', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 60002.81C0 26864.17 26863.96 0 60002.34 0H3019079C3052217 0 3079081 26864.17 3079081 60002.81V299997.2C3079081 333135.8 3052217 360000 3019079 360000H60002.34C26863.96 360000 0 333135.8 0 299997.2Z'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M588.2158 314.2783H664.2452V294.285H588.2158Z', 'fill': P['c01']})
    x30 = E(g8, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 303.03105 262.07685)', 'font-size': '45.83333', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x30, 't0021', x='0 36.460416 48.44583 77.618747 104.17916 133.35208 165.1375 196.92292 208.90833 240.69374', y='-1699', n=10)
    x31 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 305.99018 268.41236)', 'font-size': '50', 'font-family': F['f06']})
    S(x31, 't0022', x='0 30.73 58.335004 85.94001 100.00501 125.00501 152.61002 180.21501 191.15003 218.75502 243.75502 257.81504 271.88005 313.54505 341.15003 355.21504 369.28004 396.885 413.55003 427.61503 455.22004 469.28504 483.35005 497.41505 525.02 535.955 560.955 575.02 589.085 600.02 610.955 652.62008 666.68508 677.62008 702.62008 716.68508 744.29006 771.895 799.5 824.5 852.105 879.70999 890.64498', y='-1699', n=43)
    x32 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 306.01136 272.63603)', 'font-size': '66.66666', 'font-family': F['f01']})
    S(x32, 't0023', x='0', y='-1699', n=1)
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M288.6364 86.80568V91.80568H289.8864V86.80568ZM288.6364 95.55568V100.5557H289.8864V95.55568ZM288.6364 104.3057V109.3057H289.8864V104.3057ZM288.6364 113.0557V118.5581H289.384V117.3081H289.2614L289.8864 117.9331V113.0557ZM293.134 118.5581H298.134V117.3081H293.134ZM301.884 118.5581H306.884V117.3081H301.884ZM310.634 118.5581H315.634V117.3081H310.634ZM319.384 118.5581H324.384V117.3081H319.384ZM328.134 118.5581H333.134V117.3081H328.134ZM336.884 118.5581H341.884V117.3081H336.884ZM345.634 118.5581H350.634V117.3081H345.634ZM354.384 118.5581H359.384V117.3081H354.384ZM363.134 118.5581H368.134V117.3081H363.134ZM371.884 118.5581H376.884V117.3081H371.884ZM380.634 118.5581H385.634V117.3081H380.634ZM389.384 118.5581H394.384V117.3081H389.384ZM395.1312 120.3109V125.3109H396.3812V120.3109ZM395.1312 129.0609V134.0609H396.3812V129.0609ZM395.1312 137.8109V142.8109H396.3812V137.8109ZM395.7562 145.0603 392.7562 143.0603 395.7562 149.0603 398.7562 143.0603Z', 'fill': P['c11']})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M587.3781 182.4222 592.3781 182.4223V183.6723L587.3781 183.6722ZM596.1281 182.4223H601.1281V183.6723H596.1281ZM604.8781 182.4223H609.8781V183.6723H604.8781ZM613.6281 182.4223H618.6281V183.6723H613.6281ZM620.2285 183.0473 618.2285 180.0473 624.2285 183.0473 618.2285 186.0473Z', 'fill': P['c08']})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M587.2349 169.7181H592.2349V168.4681H587.2349ZM595.9849 169.7181 600.9849 169.718V168.468L595.9849 168.4681ZM604.7349 169.718H609.7349V168.468H604.7349ZM613.4849 169.718H618.4849V168.468H613.4849ZM620.0853 169.093 618.0853 172.093 624.0853 169.093 618.0853 166.093Z', 'fill': P['c11']})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,320.90019,99.62941)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-dasharray': '101600,38100,12700,38100', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H2757301V727607H0Z'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,1.898449,153.20116)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 47944.63C0 21465.54 21465.43 0 47944.37 0H10536395C10562874 0 10584339 21465.54 10584339 47944.63V674697.4C10584339 701176.5 10562874 722642 10536395 722642H47944.37C21465.43 722642 0 701176.5 0 674697.4Z'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M17.7915 87.22457C17.7915 89.57287 19.69515 91.47654 22.04343 91.47654H348.0463C350.3945 91.47654 352.2982 89.57287 352.2982 87.22457V70.2167C352.2982 67.8684 350.3945 65.96473 348.0463 65.96473H22.04343C19.69515 65.96473 17.7915 67.8684 17.7915 70.2167Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,6.308861,159.19931)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-dasharray': '25400,19050', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 54000C0 24176.62 24176.45 0 53999.6 0H4194236C4224059 0 4248235 24176.62 4248235 54000V270000C4248235 299823.4 4224059 324000 4194236 324000H53999.6C24176.45 324000 0 299823.4 0 270000Z'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M21.64039 114.2961H64.16008V94.3027H21.64039Z', 'fill': P['c01']})
    x33 = E(g8, 'text', {'fill': P['c09'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 9.7683 365.5566)', 'font-size': '50', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x33, 't0024', x='0 39.065004 74.98 110.89501', y='-1699', n=4)
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M360.8767 87.2245C360.8767 89.57284 362.7804 91.47654 365.1287 91.47654H540.604C542.9523 91.47654 544.856 89.57284 544.856 87.2245V70.21677C544.856 67.86843 542.9523 65.96473 540.604 65.96473H365.1287C362.7804 65.96473 360.8767 67.86843 360.8767 70.21677Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,183.89176,159.19931)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 54000.85C0 24177.01 24176.84 0 54000.48 0H2282537C2312360 0 2336537 24177.01 2336537 54000.85V269999.2C2336537 299823 2312360 324000 2282537 324000H54000.48C24176.84 324000 0 299823 0 269999.2Z'})
    x34 = E(g8, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 194.0444 378.84873)', 'font-size': '50', 'font-family': F['f06']})
    S(x34, 't0025', x='0', y='-1699', n=1)
    x35 = E(g8, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 198.18524 379.84254)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x35, 't0026', x='0', y='-1699', n=1)
    x36 = E(g8, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 200.51447 378.84873)', 'font-size': '50', 'font-family': F['f06']})
    S(x36, 't0027', x='0 14.060001', y='-1699', n=2)
    x37 = E(g8, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 204.0083 378.84873)', 'font-size': '50', 'font-family': F['f09'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x37, 't0028', x='0 19.27 33.335004 45.835004 59.900007 79.170009 91.670009 104.170009 118.23501 145.84 165.11 179.175 191.675 216.675 241.675 260.945 280.21504 305.21504 330.21504 344.28004', y='-1699', n=20)
    x38 = E(g8, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 249.55762 378.84873)', 'font-size': '50', 'font-family': F['f06']})
    S(x38, 't0029', x='0 14.060001 28.120003 42.180006 75.490009 108.80001 142.11002', y='-1699', n=7)
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M574.3514 87.04061C574.3514 89.38896 576.2551 91.29267 578.6035 91.29267H598.4458C600.7941 91.29267 602.6978 89.38896 602.6978 87.04061V70.03293C602.6978 67.68458 600.7941 65.78086 598.4458 65.78086H578.6035C576.2551 65.78086 574.3514 67.68458 574.3514 70.03293Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,294.3875,159.29448)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 54001.25C0 24177.18 24177.15 0 54001.18 0H305998.8C335822.9 0 360000 24177.18 360000 54001.25V269998.7C360000 299822.8 335822.9 324000 305998.8 324000H54001.18C24177.15 324000 0 299822.8 0 269998.7Z'})
    x39 = E(g8, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 299.20033 378.97297)', 'font-size': '50', 'font-family': F['f06']})
    S(x39, 't0030', x='0', y='-1699', n=1)
    x40 = E(g8, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 303.3412 379.96678)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x40, 't0031', x='0', y='-1699', n=1)
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M615.7724 87.65395C615.7724 90.00224 617.676 91.90592 620.0243 91.90592H781.9785C784.3268 91.90592 786.2305 90.00224 786.2305 87.65395V70.64607C786.2305 68.29778 784.3268 66.39411 781.9785 66.39411H620.0243C617.676 66.39411 615.7724 68.29778 615.7724 70.64607Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,315.82728,158.97705)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M0 54000C0 24176.62 24176.49 0 53999.71 0H2110818C2140642 0 2164818 24176.62 2164818 54000V270000C2164818 299823.4 2140642 324000 2110818 324000H53999.71C24176.49 324000 0 299823.4 0 270000Z'})
    x41 = E(g8, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 322.73939 378.60029)', 'font-size': '50', 'font-family': F['f06']})
    S(x41, 't0032', x='0', y='-1699', n=1)
    x42 = E(g8, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 327.20375 379.5941)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x42, 't0033', x='0', y='-1699', n=1)
    x43 = E(g8, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 329.53297 378.60029)', 'font-size': '50', 'font-family': F['f06']})
    S(x43, 't0034', x='0 14.060001', y='-1699', n=2)
    x44 = E(g8, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 333.0268 378.60029)', 'font-size': '50', 'font-family': F['f09'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x44, 't0035', x='0 19.27 33.335004 47.400007 66.670009 79.170009 104.170009 118.23501 137.50502 162.50502 187.50502 212.50502 237.50502 251.57003 279.17503 293.24003 307.30503 334.91004', y='-1699', n=18)
    x45 = E(g8, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 377.73503 378.60029)', 'font-size': '50', 'font-family': F['f06']})
    S(x45, 't0036', x='0 14.060001 28.120003 42.180006 75.490009 108.80001 142.11002', y='-1699', n=7)
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M803.7893 87.88904C803.7893 90.2374 805.6931 92.14111 808.0414 92.14111H827.6239C829.9722 92.14111 831.876 90.2374 831.876 87.88904V70.88137C831.876 68.53302 829.9722 66.6293 827.6239 66.6293H808.0414C805.6931 66.6293 803.7893 68.53302 803.7893 70.88137Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,413.14595,158.85532)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M0 54001.23C0 24177.18 24177.16 0 54001.2 0H302698.8C332522.8 0 356700 24177.18 356700 54001.23V269998.8C356700 299822.8 332522.8 324000 302698.8 324000H54001.2C24177.16 324000 0 299822.8 0 269998.8Z'})
    x46 = E(g8, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 417.72975 378.47608)', 'font-size': '50', 'font-family': F['f06']})
    S(x46, 't0037', x='0', y='-1699', n=1)
    x47 = E(g8, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 422.19407 379.46986)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x47, 't0038', x='0', y='-1699', n=1)
    x48 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 284.8238 378.1034)', 'font-size': '45.83333', 'font-family': F['f10'], 'font-weight': 'bold'})
    S(x48, 't0039', x='0', y='-1699', n=1)
    x49 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 405.90995 376.61268)', 'font-size': '45.83333', 'font-family': F['f10'], 'font-weight': 'bold'})
    S(x49, 't0040', x='0', y='-1699', n=1)
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,183.77661,175.08878)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0 1 108000'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,308.4911,175.08878)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0 1 108000'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,183.77661,177.28963)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0 3060000 1'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M427.6312 64.41056H541.017V50.23734H427.6312Z', 'fill': P['c01']})
    x50 = E(g8, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 223.20255 389.9048)', 'font-size': '45.83333', 'font-family': F['f11'], 'font-weight': 'bold'})
    S(x50, 't0041', x='0 29.168334 53.661668 72.92999 83.85666 110.41249 132.29332 149.49915 161.47998 176.07332 188.05416 209.93498', y='-1699', n=12)
    x51 = E(g8, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 251.67087 389.9048)', 'font-size': '45.83333', 'font-family': F['f11'], 'font-weight': 'bold'})
    S(x51, 't0042', x='0', y='-1699', n=1)
    x52 = E(g8, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 253.02957 389.9048)', 'font-size': '45.83333', 'font-family': F['f11'], 'font-weight': 'bold'})
    S(x52, 't0043', x='0 24.479584 46.346666 82.78875 107.26833 119.23541 138.49', y='-1699', n=7)
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,316.29609,174.7419)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c18'], 'd': 'M0 0 1 108000'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,427.8055,174.7419)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c18'], 'd': 'M0 0 1 108000'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,316.29609,176.94275)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c18'], 'd': 'M0 0 2736000 1'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M664.2453 64.39694H784.5442V50.22371H664.2453Z', 'fill': P['c01']})
    x53 = E(g8, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 346.39698 389.9048)', 'font-size': '45.83333', 'font-family': F['f11'], 'font-weight': 'bold'})
    S(x53, 't0044', x='0 29.168334 53.661668 72.92999 83.85666 115.63749 134.90583 156.78665 178.66748 193.26082 205.24166 227.12248', y='-1699', n=12)
    x54 = E(g8, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 377.00044 389.9048)', 'font-size': '45.83333', 'font-family': F['f11'], 'font-weight': 'bold'})
    S(x54, 't0045', x='0', y='-1699', n=1)
    x55 = E(g8, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 378.35914 389.9048)', 'font-size': '45.83333', 'font-family': F['f11'], 'font-weight': 'bold'})
    S(x55, 't0046', x='0 24.479584 46.346666 82.78875 107.26833 119.23541 138.49', y='-1699', n=7)
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,25.403992,174.98433)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 1 96410'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,123.708339,174.98433)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 1 96410'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,-.000040756369,25.403992,176.94898)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 2412000 2293'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M100.095 64.41039H198.9142V50.23724H100.095Z', 'fill': P['c01']})
    x56 = E(g8, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 53.9742 389.9048)', 'font-size': '45.83333', 'font-family': F['f11'], 'font-weight': 'bold'})
    S(x56, 't0047', x='0 17.1875 41.662504 66.1375 90.612499 105.1875 116.14166 152.57917', y='-1699', n=8)
    x57 = E(g8, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 74.29022 389.9048)', 'font-size': '45.83333', 'font-family': F['f12'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x57, 't0048', x='0 26.560416 45.83333 79.681247 101.56666 113.55208 135.4375 147.42292', y='-1699', n=8)
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,2.1259108,99.8436)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 47770.32C0 21387.5 21387.4 0 47770.09 0H3865594C3891977 0 3913364 21387.5 3913364 47770.32V672229.7C3913364 698612.6 3891977 720000 3865594 720000H47770.09C21387.4 720000 0 698612.6 0 672229.7Z'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M21.14008 218.7611H60.82512V196.9502H21.14008Z', 'fill': P['c01']})
    x58 = E(g8, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 9.509332 312.01545)', 'font-size': '50', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x58, 't0049', x='0 33.335004 69.270008 96.85501', y='-1699', n=4)
    x59 = E(g8, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 26.008019 312.01545)', 'font-size': '50', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x59, 't0050', x='0', y='-1699', n=1)
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M20.32157 190.3225C20.32157 192.6709 22.22533 194.5746 24.57372 194.5746H304.8518C307.2002 194.5746 309.1039 192.6709 309.1039 190.3225V173.315C309.1039 170.9666 307.2002 169.0628 304.8518 169.0628H24.57372C22.22533 169.0628 20.32157 170.9666 20.32157 173.315Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,7.6184399,105.835147)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-dasharray': '25400,19050', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 54002.67C0 24177.82 24177.65 0 54002.3 0H3613534C3643358 0 3667536 24177.82 3667536 54002.67V269997.3C3667536 299822.2 3643358 324000 3613534 324000H54002.3C24177.65 324000 0 299822.2 0 269997.3Z'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,26.690098,120.98422)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 1 96410'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,105.92045,120.98422)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 1 96410'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,26.690098,122.9489)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 1944000 1'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M82.11693 167.955H189.7504V153.8237H82.11693Z', 'fill': P['c01']})
    x60 = E(g8, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 46.94978 336.2394)', 'font-size': '45.83333', 'font-family': F['f11'], 'font-weight': 'bold'})
    S(x60, 't0051', x='0 17.1875 41.662504 66.1375 90.612499 105.1875 116.14166 152.57917', y='-1699', n=8)
    x61 = E(g8, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 67.26579 336.2394)', 'font-size': '45.83333', 'font-family': F['f12'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x61, 't0052', x='0 26.560416 45.83333 79.681247 101.56666 113.55208 135.4375 147.42292', y='-1699', n=8)
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M230.3676 187.7721C230.3676 189.0768 231.4253 190.1344 232.7299 190.1344H267.6904C268.9951 190.1344 270.0527 189.0768 270.0527 187.7721V178.3235C270.0527 177.0188 268.9951 175.9612 267.6904 175.9612H232.7299C231.4253 175.9612 230.3676 177.0188 230.3676 178.3235Z', 'fill': P['c20'], 'fill-opacity': '.5098', 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,116.33949,108.13342)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'd': 'M0 30000.83C0 13431.83 13431.81 0 30000.79 0H473999.2C490568.2 0 504000 13431.83 504000 30000.83V149999.2C504000 166568.2 490568.2 180000 473999.2 180000H30000.79C13431.81 180000 0 166568.2 0 149999.2Z'})
    x62 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 209.37662 294.25123)', 'font-size': '75', 'font-family': F['f13']})
    S(x62, 't0053', x='0 24.9975 58.32', y='-1699', n=3)
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M269.4189 84.44341C269.4189 85.74806 270.4765 86.80568 271.7812 86.80568H306.7417C308.0463 86.80568 309.1039 85.74806 309.1039 84.44341V74.99472C309.1039 73.69008 308.0463 72.63245 306.7417 72.63245H271.7812C270.4765 72.63245 269.4189 73.69008 269.4189 74.99472Z', 'fill': P['c20'], 'fill-opacity': '.5098', 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,136.55268,161.61698)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'd': 'M0 30000.83C0 13431.83 13431.81 0 30000.79 0H473999.2C490568.2 0 504000 13431.83 504000 30000.83V149999.2C504000 166568.2 490568.2 180000 473999.2 180000H30000.79C13431.81 180000 0 166568.2 0 149999.2Z'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M249.5855 190.134V195.134H250.8355V190.134ZM249.5855 198.884V203.884H250.8355V198.884ZM249.5855 207.634V212.634H250.8355V207.634ZM249.5855 216.384V220.2888H251.9307V219.0388H250.2105L250.8355 219.6638V216.384ZM255.6807 220.2888H260.6807V219.0388H255.6807ZM264.4307 220.2888H269.4307V219.0388H264.4307ZM273.1807 220.2888H278.1807V219.0388H273.1807ZM281.9307 220.2888H286.9307V219.0388H281.9307ZM290.6807 220.2888H295.6807V219.0388H290.6807ZM299.4307 220.2888H304.4307V219.0388H299.4307ZM308.1807 220.2888H313.1807V219.0388H308.1807ZM316.9307 220.2888H321.9307V219.0388H316.9307ZM325.6807 220.2888H330.6807V219.0388H325.6807ZM334.4307 220.2888H339.4307V219.0388H334.4307ZM343.1807 220.2888H348.1807V219.0388H343.1807ZM351.9307 220.2888H356.9307V219.0388H351.9307ZM360.6807 220.2888H365.6807V219.0388H360.6807ZM369.4307 220.2888H374.4307V219.0388H369.4307ZM378.1807 220.2888H383.1807V219.0388H378.1807ZM386.9307 220.2888H391.9307V219.0388H386.9307ZM395.1362 218.4943V213.4943H393.8862V218.4943ZM395.1362 209.7443V205.6637H393.8862V209.7443ZM394.5112 205.6637 397.5112 207.6637 394.5112 201.6637 391.5112 207.6637Z', 'fill': P['c08']})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M633.7056 220.2654H713.0757V198.4545H633.7056Z', 'fill': P['c01']})
    x63 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 326.57685 311.2701)', 'font-size': '50', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x63, 't0054', x='0 29.625002 52.020006 77.020008 91.08501 118.69001 132.75002 160.35501', y='-1699', n=8)
    x64 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 349.60258 311.2701)', 'font-size': '50', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x64, 't0055', x='0', y='-1699', n=1)
    x65 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 351.1554 311.2701)', 'font-size': '50', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x65, 't0056', x='0 33.335004 58.335004 77.605', y='-1699', n=4)
    x66 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 363.18974 311.2701)', 'font-size': '50', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x66, 't0057', x='0', y='-1699', n=1)
    x67 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 209.37644 410.89888)', 'font-size': '75', 'font-family': F['f13']})
    S(x67, 't0058', x='0 24.9975 62.497499', y='-1699', n=3)
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,173.85105,102.16558)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M1347033 102000C1347033 158333 1045489 204000 673516.5 204000 301543.6 204000 0 158333 0 102000'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,173.85105,102.16558)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 102000C0 45666.95 301543.6 0 673516.5 0 1045489 0 1347033 45666.95 1347033 102000V510000C1347033 566333 1045489 612000 673516.5 612000 301543.6 612000 0 566333 0 510000Z'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,249.11713,102.11506)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M1269717 102000C1269717 158333 985481.1 204000 634858.5 204000 284235.8 204000 0 158333 0 102000'})
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,249.11713,102.11506)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 102000C0 45666.95 284235.8 0 634858.5 0 985481.1 0 1269717 45666.95 1269717 102000V510000C1269717 566333 985481.1 612000 634858.5 612000 284235.8 612000 0 566333 0 510000Z'})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M448.5283 184.2395H453.5283V182.9895H448.5283ZM457.2783 184.2395H462.2783V182.9895H457.2783ZM466.0283 184.2395 471.0283 184.2394V182.9894L466.0283 182.9895ZM474.7783 184.2394H479.7783V182.9894H474.7783ZM481.3787 183.6144 479.3787 186.6144 485.3787 183.6144 479.3786 180.6144Z', 'fill': P['c08']})
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M448.5283 170.0543H453.5283V168.8043H448.5283ZM457.2783 170.0543H462.2783V168.8043H457.2783ZM466.0283 170.0543 471.0283 170.0542V168.8042L466.0283 168.8043ZM474.7783 170.0542H479.7783V168.8042H474.7783ZM481.3787 169.4292 479.3787 172.4292 485.3787 169.4292 479.3786 166.4292Z', 'fill': P['c11']})
    x68 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 185.2528 328.4132)', 'font-size': '54.16666', 'font-family': F['f14']})
    S(x68, 't0059', x='0 35.939584 54.166666', y='-1699', n=3)
    x69 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 195.73432 328.4132)', 'font-size': '54.16666', 'font-family': F['f14']})
    S(x69, 't0060', x='0', y='-1699', n=1)
    x70 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 197.99884 328.4132)', 'font-size': '54.16666', 'font-family': F['f14']})
    S(x70, 't0061', x='0 15.101667 33.344999 63.559164 75.519168 105.73334 135.94751 166.16168', y='-1699', n=8)
    x71 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 189.39365 336.73634)', 'font-size': '54.16666', 'font-family': F['f14']})
    S(x71, 't0062', x='0 35.939584 66.14834 93.23167 123.44042 153.64917 183.85793', y='-1699', n=7)
    x72 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 335.38508 327.91633)', 'font-size': '58.33333', 'font-family': F['f15']})
    S(x72, 't0063', x='0 39.06 71.35333 103.64667 135.94 152.08667 165.10668 194.27335 226.56668 242.71335 284.90003 317.19337 349.4867 365.63337 384.90669 417.2 446.36668 462.51335 475.53337 504.7 536.99337 553.14 585.43338 617.7267 646.8934', y='-1699', n=25)
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,2.224215,2.2731324)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 108752.2C0 48690.03 48690.01 0 108752.2 0H3065298C3125360 0 3174050 48690.03 3174050 108752.2V1530293C3174050 1590355 3125360 1639045 3065298 1639045H108752.2C48690.01 1639045 0 1590355 0 1530293Z'})
    x73 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 15.001421 269.6546)', 'font-size': '66.66666', 'font-family': F['f01']})
    S(x73, 't0064', x='0', y='-1699', n=1)
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M64.21449 275.8945H205.5111V255.2953H64.21449Z', 'fill': P['c01']})
    x74 = E(g8, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 39.40784 281.9529)', 'font-size': '45.83333', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x74, 't0065', x='0 12.498751 40.626665 66.14208 81.253337 106.76875 134.89667 160.41208 185.92749 211.4429 223.94165 236.4404 264.56834 277.06709 310.42 335.93544 351.0467 376.5621 402.0775 427.59294', y='-1699', n=20)
    x75 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 5.8304998 243.31882)', 'font-size': '50', 'font-family': F['f03']})
    S(x75, 't0066', x='0', y='-1699', n=1)
    x76 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 12.818178 243.31882)', 'font-size': '50', 'font-family': F['f06']})
    S(x76, 't0067', x='0 25 52.605005 77.605 91.670009 105.73501 119.80001 147.405 161.46999 189.07498 200.01 225.01 239.075 255.73999 283.34498 308.34498 322.40998 336.47499 350.53999 378.14497 405.74995 419.81495 444.81495 455.74995 483.35493 508.35493 522.4199 536.4849 564.0899 589.0899 603.1549 614.0899 628.1549 642.2199 667.2199 678.1549 705.7599 716.6949 758.3599', y='-1699', n=39)
    x77 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 5.8304998 257.97743)', 'font-size': '50', 'font-family': F['f03']})
    S(x77, 't0068', x='0', y='-1699', n=1)
    x78 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 12.818178 257.97743)', 'font-size': '50', 'font-family': F['f06']})
    S(x78, 't0069', x='0 30.73 58.335004 85.94001 100.00501 125.00501 152.61002 180.21501 191.15003 218.75502 243.75502 257.81504 271.88005 313.54505 341.15003 355.21504 369.28004 396.885 413.55003 427.61503 455.22004 469.28504 483.35005 497.41505 525.02 535.955 560.955 575.02 589.085 600.02 610.955 652.62008 666.68508 677.62008 702.62008 716.68508 744.29006 771.895 799.5 824.5 852.105 879.70999 890.64498', y='-1699', n=43)
    x79 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 5.8304998 228.66022)', 'font-size': '50', 'font-family': F['f03']})
    S(x79, 't0070', x='0', y='-1699', n=1)
    x80 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 12.818178 228.66022)', 'font-size': '50', 'font-family': F['f06']})
    S(x80, 't0071', x='0 30.73 58.335004 69.270008 94.270008 108.33501 119.270008 144.27 158.335 185.94 213.545 241.15 255.21498 282.81999 296.88499 310.94999 325.01499 352.62 380.22499 394.28999 421.89497 449.49995 474.49995 488.56495 502.62995 516.69497 527.62997 538.56497 580.23 605.23', y='-1699', n=30)
    E(g8, 'path', {'transform': 'matrix(.000040756369,0,0,.000040756369,214.27979,2.2733002)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 76270.08C0 34147.28 34147.3 0 76270.13 0H1073240C1115363 0 1149510 34147.28 1149510 76270.08V1562775C1149510 1604898 1115363 1639045 1073240 1639045H76270.13C34147.3 1639045 0 1604898 0 1562775Z'})
    x81 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 222.41059 269.03349)', 'font-size': '66.66666', 'font-family': F['f01']})
    S(x81, 't0072', x='0', y='-1699', n=1)
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M429.6487 275.8941H502.8459V255.2949H429.6487Z', 'fill': P['c01']})
    x82 = E(g8, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 224.52155 281.9529)', 'font-size': '45.83333', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x82, 't0073', x='0 30.731249 48.44583 73.95209 102.07084 114.560428 140.06668 155.16876 167.65834 195.77709', y='-1699', n=10)
    x83 = E(g8, 'text', {'fill': P['c09'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 220.17023 243.19458)', 'font-size': '50', 'font-family': F['f03']})
    S(x83, 't0074', x='0', y='-1699', n=1)
    x84 = E(g8, 'text', {'fill': P['c09'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 227.15793 243.19458)', 'font-size': '50', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x84, 't0075', x='0 33.335004 64.07 91.65501 105.740009 122.42501 136.51001 164.09502', y='-1699', n=8)
    x85 = E(g8, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 220.17023 257.97743)', 'font-size': '50', 'font-family': F['f03']})
    S(x85, 't0076', x='0', y='-1699', n=1)
    x86 = E(g8, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 227.15793 257.97743)', 'font-size': '50', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x86, 't0077', x='0 35.935 63.520006 94.255008 121.840007 138.52501 152.61002 180.19503', y='-1699', n=8)
    x87 = E(g8, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 220.17023 228.66022)', 'font-size': '50', 'font-family': F['f03']})
    S(x87, 't0078', x='0', y='-1699', n=1)
    x88 = E(g8, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 227.15793 228.66022)', 'font-size': '50', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x88, 't0079', x='0 33.335004 64.07 91.65501 105.740009 122.42501 136.51001 164.09502', y='-1699', n=8)
    x89 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 10.757129 325.4318)', 'font-size': '50', 'font-family': F['f06']})
    S(x89, 't0080', x='0 14.060001 50.020006 77.63001 110.94002 125.000019', y='-1699', n=6)
    x90 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 27.923527 325.4318)', 'font-size': '50', 'font-family': F['f06']})
    S(x90, 't0081', x='0 30.73 58.335004 69.270008 94.270008 108.33501 119.270008 144.27 158.335 185.94 213.545 241.15 255.21498 282.81999 296.88499 310.94999 325.01499 352.62 380.22499 394.28999 421.89497 449.49995 474.49995 488.56495 502.62995 516.69497 527.62997 538.56497 580.23', y='-1699', n=29)
    x91 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 103.10576 325.4318)', 'font-size': '50', 'font-family': F['f06']})
    S(x91, 't0082', x='0 14.060001', y='-1699', n=2)
    x92 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 106.5996 325.4318)', 'font-size': '50', 'font-family': F['f16'], 'font-style': 'italic'})
    S(x92, 't0083', x='0 16.664999 30.725 43.225 57.29 76.560009', y='-1699', n=6)
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M211.3854 175.1443H271.3854V176.1443H211.3854Z', 'fill-rule': 'evenodd'})
    x93 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 117.66342 325.4318)', 'font-size': '50', 'font-family': F['f06']})
    S(x93, 't0084', x='0 14.060001 55.725004 83.33001 108.33001 133.33002 147.395', y='-1699', n=7)
    x94 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 139.46759 325.4318)', 'font-size': '50', 'font-family': F['f06']})
    S(x94, 't0085', x='0 14.060001 47.370004 80.68001 113.99001 128.05002', y='-1699', n=6)
    x95 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 8.384497 378.72453)', 'font-size': '50', 'font-family': F['f06']})
    S(x95, 't0086', x='0 14.060001 50.000005 77.605 110.94 125.005008 139.06999 164.06999 191.67499 216.67499 230.73998 244.80498 258.865 286.46998 300.53498 328.13996 339.07496 364.07496 378.13996 394.80497 422.40998 447.40998 461.47499 475.53999 489.60499 517.20999 544.81497 558.87997 583.87997 594.81497 622.4199 647.4199 661.4849 675.5499 703.1549 728.1549 742.2199 753.1549 767.2199 781.2849 806.2849 817.2199 844.8249 855.7599 897.4249 922.4249', y='-1699', n=46)
    x96 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 124.71643 378.72453)', 'font-size': '50', 'font-family': F['f06']})
    S(x96, 't0087', x='0', y='-1699', n=1)
    x97 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 126.46334 378.72453)', 'font-size': '50', 'font-family': F['f17'], 'font-style': 'italic'})
    S(x97, 't0088', x='0 14.060001 28.120003 42.180006 53.115007 78.115009', y='-1699', n=6)
    E(g8, 'path', {'transform': 'matrix(.51760587,0,0,-.51760587,-2.9001237,206.5481)', 'd': 'M249.8016 72.00386H310.8016V73.00386H249.8016Z', 'fill-rule': 'evenodd'})
    x98 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 137.91538 378.72453)', 'font-size': '50', 'font-family': F['f06']})
    S(x98, 't0089', x='0 14.060001 55.725004 83.33001 108.33001 133.33002 147.395', y='-1699', n=7)
    x99 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 159.71952 378.72453)', 'font-size': '50', 'font-family': F['f06']})
    S(x99, 't0090', x='0 14.060001 47.370004 80.68001 113.99001 128.05002', y='-1699', n=6)
    x100 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 257.9192 331.51887)', 'font-size': '58.33333', 'font-family': F['f15']})
    S(x100, 't0091', x='0 48.44 80.721668', y='-1699', n=3)
    x101 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 273.965 331.51887)', 'font-size': '58.33333', 'font-family': F['f15']})
    S(x101, 't0092', x='0', y='-1699', n=1)
    x102 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1242254 0 -0 .1242254 275.9707 331.51887)', 'font-size': '58.33333', 'font-family': F['f15']})
    S(x102, 't0093', x='0 42.18667 74.45667 106.72668', y='-1699', n=4)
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
