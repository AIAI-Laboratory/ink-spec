"""Dựng lại hình acl23-0032_fig1 dưới dạng SVG có thể chỉnh sửa.

CTC-based Non-autoregressive Speech Translation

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
    'width': '443.04',
    'height': '217.91999',
    'viewBox': '0 0 443.04 217.91999',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#aed0ee',
    'c02': '#c6def3',
    'c03': '#fedea7',
    'c04': '#fed081',
    'c05': '#f3a694',
    'c06': '#f7c1b4',
    'c07': '#c8e2d9',
    'c08': '#b1d5c8',
    'c09': '#000000',
    'c10': '#f2f2f2',
    'c11': '#d6e8f6',
    'c12': '#ffffff',
    'c13': '#cfbddb',
    'c14': '#fce3e7',
    'c15': '#ff0000',
    'c16': '#f9d3c9',
    'c17': '#7f807f',
}
P = PALETTE

FONTS = {
    'f01': "'Nimbus Roman No9 L', 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: Nimbus Roman No9 L, sans-serif
    'f02': "'Computer Modern', 'CMU Serif', 'Latin Modern Roman', 'LM Roman 10', serif",  # PDF gốc: Computer Modern, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'SpeechFeatures',
    't0002': 'AcousticEncoder',
    't0003': 'SourceCTC',
    't0004': 'SourceSequence:',
    't0005': 'Isayhelloworld',
    't0006': '⇕',
    't0007': 'CTCLoss',
    't0008': 'TextualEncoder',
    't0009': 'TargetCTC',
    't0010': 'TargetSequence:',
    't0011': 'Ichsagehallowelt',
    't0012': '⇕',
    't0013': 'XCTCLoss',
    't0014': '(a)',
    't0015': 'Self-Attn',
    't0016': 'FFN',
    't0017': 'Layer',
    't0018': 'k',
    't0019': '...',
    't0020': 'Self-Attn',
    't0021': 'Cross-LayerAttn',
    't0022': 'FFN',
    't0023': 'Layer',
    't0024': 'j',
    't0025': '(b)',
    't0026': '0.8',
    't0027': '0.7',
    't0028': '0.6',
    't0029': '0.7',
    't0030': '×',
    't0031': 'ϕ',
    't0032': 'Ich',
    't0033': 'Sage',
    't0034': 'Hallo',
    't0035': 'Welt',
    't0036': '1',
    't0037': '0.9',
    't0038': '0.9',
    't0039': '0.9',
    't0040': '0.9',
    't0041': '×',
    't0042': 'ϕ',
    't0043': 'Ich',
    't0044': 'Sage',
    't0045': 'Hallo',
    't0046': 'Welt',
    't0047': '2',
    't0048': 'LayerNorm',
    't0049': 'Softmax',
    't0050': '1',
    't0051': 'or',
    't0052': '2',
    't0053': 'Wordembedding',
    't0054': 'CTCPredictedDistribution',
    't0055': 'ReferenceDistribution',
    't0056': '∑',
    't0057': '(',
    't0058': '×',
    't0059': ')',
    't0060': '∑',
    't0061': '(',
    't0062': '×',
    't0063': ')',
    't0064': '1',
    't0065': '2',
    't0066': 'PredictedRepresentation',
    't0067': 'MixedRepresentation',
    't0068': '(c)',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-75.66,760.33)', 'd': 'M75.66 542.41006H518.7V760.33H75.66Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,-75.673007,760.348)', 'd': 'M0 0H595.276V841.89H0Z'})
    g4 = E(root, 'g', {'clip-path': 'url(#clip_1)'})
    g5 = E(g4, 'g', {'clip-path': 'url(#clip_2)'})
    x6 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x6, 't0001', x='104.903 108.78043 112.267337 115.3637 118.46007 121.556438 126.78679 130.66422 133.76059 136.85697 138.79569 142.28258 144.60486 147.70124', y='-565.252', n=14)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,51.99237,193.45868)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M46.61809 97.09694H-46.61809C-48.2688 97.09694-49.60692 95.75882-49.60692 94.10811V15.04533C-49.60692 13.39462-48.2688 12.0565-46.61809 12.0565H46.61809C48.2688 12.0565 49.60692 13.39462 49.60692 15.04533V94.10811C49.60692 95.75882 48.2688 97.09694 46.61809 97.09694ZM-49.60692 12.0565'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,51.99237,193.45868)', 'd': 'M25.35797 32.46622H-25.35797C-27.00868 32.46622-28.3468 31.1281-28.3468 29.47739V21.28166C-28.3468 19.63097-27.00868 18.29283-25.35797 18.29283H25.35797C27.00868 18.29283 28.3468 19.63097 28.3468 21.28166V29.47739C28.3468 31.1281 27.00868 32.46622 25.35797 32.46622ZM-28.3468 18.29283', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,51.99237,193.45868)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M25.35797 32.46622H-25.35797C-27.00868 32.46622-28.3468 31.1281-28.3468 29.47739V21.28166C-28.3468 19.63097-27.00868 18.29283-25.35797 18.29283H25.35797C27.00868 18.29283 28.3468 19.63097 28.3468 21.28166V29.47739C28.3468 31.1281 27.00868 32.46622 25.35797 32.46622ZM-28.3468 18.29283'})
    x7 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.67301 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x7, 't0002', x='102.773 107.80809 110.90446 114.39136 117.87826 120.591068 122.52978 124.46849 129.3083 133.56929 137.05619 140.15256 143.63945 147.12635 150.22272', y='-589.911', n=15)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,51.99237,193.45868)', 'd': 'M25.35797 58.37666H-25.35797C-27.00868 58.37666-28.3468 57.03854-28.3468 55.38783V47.19212C-28.3468 45.54141-27.00868 44.2033-25.35797 44.2033H25.35797C27.00868 44.2033 28.3468 45.54141 28.3468 47.19212V55.38783C28.3468 57.03854 27.00868 58.37666 25.35797 58.37666ZM-28.3468 44.2033', 'fill': P['c03']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,51.99237,193.45868)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M25.35797 58.37666H-25.35797C-27.00868 58.37666-28.3468 57.03854-28.3468 55.38783V47.19212C-28.3468 45.54141-27.00868 44.2033-25.35797 44.2033H25.35797C27.00868 44.2033 28.3468 45.54141 28.3468 47.19212V55.38783C28.3468 57.03854 27.00868 58.37666 25.35797 58.37666ZM-28.3468 44.2033'})
    x8 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x8, 't0003', x='110.322 114.19943 117.68633 121.17323 123.49551 126.59187 131.4317 136.08322 140.34421', y='-615.821', n=9)
    x9 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.67301 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x9, 't0004', x='102.773 106.65044 110.13734 113.62424 115.94651 119.04288 123.8827 127.76013 130.8565 134.3434 137.83029 140.92667 144.41356 147.50994 150.60631', y='-654.94', n=15)
    x10 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.67301 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x10, 't0005', x='104.16 108.22573 110.93854 114.034908 119.26526 122.75216 125.848529 127.78724 129.72595 134.9563 139.92165 143.40854 145.73082 147.66954', y='-646.97006', n=14)
    x11 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.67301 760.34799)', 'font-size': '14.3462', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x11, 't0006', x='123.275', y='-632.253', n=1)
    x12 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x12, 't0007', x='139.397 144.04853 148.30951 154.70449 158.96547 162.45236 165.16518', y='-633.511', n=7)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,51.99237,193.45868)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M46.61809 188.7711H-46.61809C-48.2688 188.7711-49.60692 187.43299-49.60692 185.78227V106.7195C-49.60692 105.06879-48.2688 103.73067-46.61809 103.73067H46.61809C48.2688 103.73067 49.60692 105.06879 49.60692 106.7195V185.78227C49.60692 187.43299 48.2688 188.7711 46.61809 188.7711ZM-49.60692 103.73067'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,51.99237,193.45868)', 'd': 'M25.35797 123.57333H-25.35797C-27.00868 123.57333-28.3468 122.23521-28.3468 120.5845V112.38878C-28.3468 110.73807-27.00868 109.39995-25.35797 109.39995H25.35797C27.00868 109.39995 28.3468 110.73807 28.3468 112.38878V120.5845C28.3468 122.23521 27.00868 123.57333 25.35797 123.57333ZM-28.3468 109.39995', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,51.99237,193.45868)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M25.35797 123.57333H-25.35797C-27.00868 123.57333-28.3468 122.23521-28.3468 120.5845V112.38878C-28.3468 110.73807-27.00868 109.39995-25.35797 109.39995H25.35797C27.00868 109.39995 28.3468 110.73807 28.3468 112.38878V120.5845C28.3468 122.23521 27.00868 123.57333 25.35797 123.57333ZM-28.3468 109.39995'})
    x13 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x13, 't0008', x='104.812 108.58482 111.576587 115.063488 117.0022 120.4891 123.585468 127.26763 131.52863 135.01552 138.1119 141.59879 145.08568 148.18206', y='-681.017', n=14)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,51.99237,193.45868)', 'd': 'M25.35797 149.48378H-25.35797C-27.00868 149.48378-28.3468 148.14566-28.3468 146.49495V138.29923C-28.3468 136.64853-27.00868 135.3104-25.35797 135.3104H25.35797C27.00868 135.3104 28.3468 136.64853 28.3468 138.29923V146.49495C28.3468 148.14566 27.00868 149.48378 25.35797 149.48378ZM-28.3468 135.3104', 'fill': P['c07']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,51.99237,193.45868)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M25.35797 149.48378H-25.35797C-27.00868 149.48378-28.3468 148.14566-28.3468 146.49495V138.29923C-28.3468 136.64853-27.00868 135.3104-25.35797 135.3104H25.35797C27.00868 135.3104 28.3468 136.64853 28.3468 138.29923V146.49495C28.3468 148.14566 27.00868 149.48378 25.35797 149.48378ZM-28.3468 135.3104'})
    x14 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.67301 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x14, 't0009', x='111.246 114.94909 118.045459 120.2422 123.7291 126.82547 130.50765 135.15917 139.42015', y='-707.647', n=9)
    x15 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x15, 't0010', x='103.697 107.400089 110.49645 112.6932 116.1801 119.27647 122.95863 126.83607 129.93244 133.41933 136.90622 140.0026 143.48949 146.58586 149.68224', y='-746.046', n=15)
    x16 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x16, 't0011', x='101.416 103.73827 106.83464 112.064998 114.7778 117.87417 121.36107 126.20089 129.68779 132.78417 134.72289 136.6616 141.89196 146.92704 150.0234 151.96213', y='-738.07608', n=16)
    x17 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.67301 760.348)', 'font-size': '14.3462', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x17, 't0012', x='123.275', y='-723.359', n=1)
    x18 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x18, 't0013', x='136.879 141.91408 146.5656 150.82659 157.22156 161.48255 164.96944 167.68225', y='-724.617', n=8)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,51.99237,193.45868)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 6.95427V17.18697'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,51.99237,176.27085)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,51.99237,193.45868)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 32.86473V43.09741'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,51.99237,150.35912)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,51.99237,193.45868)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 97.49545V108.29408'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,51.99237,85.15919)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,51.99237,193.45868)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 123.97183V134.20453'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,51.99237,59.24745)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    x19 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '8.9664', 'font-family': F['f01']})
    S(x19, 't0014', x='119.404 122.38981 126.37089', y='-546.557', n=3)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M43.78345 73.28508H-43.78345C-45.43416 73.28508-46.77228 71.94696-46.77228 70.29625V11.07616C-46.77228 9.42545-45.43416 8.08733-43.78345 8.08733H43.78345C45.43416 8.08733 46.77228 9.42545 46.77228 11.07616V70.29625C46.77228 71.94696 45.43416 73.28508 43.78345 73.28508ZM-46.77228 8.08733'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'd': 'M25.35797 33.59949H-25.35797C-27.00868 33.59949-28.3468 32.26135-28.3468 30.61066V22.41493C-28.3468 20.76422-27.00868 19.4261-25.35797 19.4261H25.35797C27.00868 19.4261 28.3468 20.76422 28.3468 22.41493V30.61066C28.3468 32.26135 27.00868 33.59949 25.35797 33.59949ZM-28.3468 19.4261', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M25.35797 33.59949H-25.35797C-27.00868 33.59949-28.3468 32.26135-28.3468 30.61066V22.41493C-28.3468 20.76422-27.00868 19.4261-25.35797 19.4261H25.35797C27.00868 19.4261 28.3468 20.76422 28.3468 22.41493V30.61066C28.3468 32.26135 27.00868 33.59949 25.35797 33.59949ZM-28.3468 19.4261'})
    x20 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x20, 't0015', x='222.528 226.40543 229.5018 231.44052 233.7628 236.08509 241.12017 243.05889 244.9976', y='-587.925', n=9)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'd': 'M25.35797 60.92737H-25.35797C-27.00868 60.92737-28.3468 59.58923-28.3468 57.93854V49.74281C-28.3468 48.0921-27.00868 46.75398-25.35797 46.75398H25.35797C27.00868 46.75398 28.3468 48.0921 28.3468 49.74281V57.93854C28.3468 59.58923 27.00868 60.92737 25.35797 60.92737ZM-28.3468 46.75398', 'fill': P['c03']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M25.35797 60.92737H-25.35797C-27.00868 60.92737-28.3468 59.58923-28.3468 57.93854V49.74281C-28.3468 48.0921-27.00868 46.75398-25.35797 46.75398H25.35797C27.00868 46.75398 28.3468 48.0921 28.3468 49.74281V57.93854C28.3468 59.58923 27.00868 60.92737 25.35797 60.92737ZM-28.3468 46.75398'})
    x21 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x21, 't0016', x='229.111 232.98842 236.86585', y='-615.347', n=3)
    x22 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x22, 't0017', x='252.708 256.969 260.06538 263.55229 266.64866', y='-630.828', n=5)
    x23 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x23, 't0018', x='270.714', y='-630.828', n=1)
    x24 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.67302 760.348)', 'font-size': '8.9664', 'font-family': F['f01']})
    S(x24, 't0019', x='232.143 234.38462 236.62622', y='-647.336', n=3)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M43.78345 190.38497H-43.78345C-45.43416 190.38497-46.77228 189.04685-46.77228 187.39614V94.15994C-46.77228 92.50923-45.43416 91.17111-43.78345 91.17111H43.78345C45.43416 91.17111 46.77228 92.50923 46.77228 94.15994V187.39614C46.77228 189.04685 45.43416 190.38497 43.78345 190.38497ZM-46.77228 91.17111'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'd': 'M28.19261 119.51768H-28.19261C-29.84332 119.51768-31.18144 118.17957-31.18144 116.52885V99.829C-31.18144 98.17828-29.84332 96.84016-28.19261 96.84016H28.19261C29.84332 96.84016 31.18144 98.17828 31.18144 99.829V116.52885C31.18144 118.17957 29.84332 119.51768 28.19261 119.51768ZM-31.18144 96.84016', 'fill': P['c10']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-dasharray': '.79701,1.99255', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M28.19261 119.51768H-28.19261C-29.84332 119.51768-31.18144 118.17957-31.18144 116.52885V99.829C-31.18144 98.17828-29.84332 96.84016-28.19261 96.84016H28.19261C29.84332 96.84016 31.18144 98.17828 31.18144 99.829V116.52885C31.18144 118.17957 29.84332 119.51768 28.19261 119.51768ZM-31.18144 96.84016'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'd': 'M25.35797 118.10046H-25.35797C-27.00868 118.10046-28.3468 116.76234-28.3468 115.11163V106.91592C-28.3468 105.26521-27.00868 103.9271-25.35797 103.9271H25.35797C27.00868 103.9271 28.3468 105.26521 28.3468 106.91592V115.11163C28.3468 116.76234 27.00868 118.10046 25.35797 118.10046ZM-28.3468 103.9271', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M25.35797 118.10046H-25.35797C-27.00868 118.10046-28.3468 116.76234-28.3468 115.11163V106.91592C-28.3468 105.26521-27.00868 103.9271-25.35797 103.9271H25.35797C27.00868 103.9271 28.3468 105.26521 28.3468 106.91592V115.11163C28.3468 116.76234 27.00868 118.10046 25.35797 118.10046ZM-28.3468 103.9271'})
    x25 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x25, 't0020', x='222.528 226.40543 229.5018 231.44052 233.7628 236.08509 241.12017 243.05889 244.9976', y='-672.425', n=9)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'd': 'M25.35797 148.2632H-25.35797C-27.00868 148.2632-28.3468 146.92508-28.3468 145.27437V137.07865C-28.3468 135.42795-27.00868 134.08982-25.35797 134.08982H25.35797C27.00868 134.08982 28.3468 135.42795 28.3468 137.07865V145.27437C28.3468 146.92508 27.00868 148.2632 25.35797 148.2632ZM-28.3468 134.08982', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M25.35797 148.2632H-25.35797C-27.00868 148.2632-28.3468 146.92508-28.3468 145.27437V137.07865C-28.3468 135.42795-27.00868 134.08982-25.35797 134.08982H25.35797C27.00868 134.08982 28.3468 135.42795 28.3468 137.07865V145.27437C28.3468 146.92508 27.00868 148.2632 25.35797 148.2632ZM-28.3468 134.08982'})
    x26 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x26, 't0021', x='211.199 215.85053 218.1728 221.6597 224.37252 227.08533 229.40761 233.6686 236.76497 240.25186 243.34824 247.41397 252.44905 254.38777 256.32649', y='-703.307', n=15)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'd': 'M25.35797 175.59108H-25.35797C-27.00868 175.59108-28.3468 174.25296-28.3468 172.60225V164.40653C-28.3468 162.75583-27.00868 161.4177-25.35797 161.4177H25.35797C27.00868 161.4177 28.3468 162.75583 28.3468 164.40653V172.60225C28.3468 174.25296 27.00868 175.59108 25.35797 175.59108ZM-28.3468 161.4177', 'fill': P['c03']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M25.35797 175.59108H-25.35797C-27.00868 175.59108-28.3468 174.25296-28.3468 172.60225V164.40653C-28.3468 162.75583-27.00868 161.4177-25.35797 161.4177H25.35797C27.00868 161.4177 28.3468 162.75583 28.3468 164.40653V172.60225C28.3468 174.25296 27.00868 175.59108 25.35797 175.59108ZM-28.3468 161.4177'})
    x27 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x27, 't0022', x='229.111 232.98842 236.86585', y='-730.009', n=3)
    x28 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x28, 't0023', x='253.482 257.74299 260.83937 264.32627 267.42265', y='-747.191', n=5)
    x29 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x29, 't0024', x='271.48899', y='-747.191', n=1)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 3.83525V18.32024'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,159.84476,178.25673)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 33.99799V45.64812'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,159.84476,150.92748)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 61.32587V78.9632'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,159.84476,117.61073)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 88.33624V102.82121'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,159.84476,93.75153)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 148.6617V160.31183'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,159.84476,36.25804)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 175.9896V194.1245'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,159.84476,2.443695)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 10.63864H31.02727C32.67796 10.63864 34.0161 11.97676 34.0161 13.62747V35.261C34.0161 36.9117 32.67796 38.24983 31.02727 38.24983H.70735'})
    E(g5, 'path', {'transform': 'matrix(-1.00005,-0,0,1.00005,160.55214,158.32614)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 12.90645C14.17339 12.90645 17.00826 13.35832 17.00826 18.32024'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,176.85387,178.25673)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 12.90645C-14.17339 12.90645-17.00826 13.35832-17.00826 18.32024'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,142.83565,178.25673)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 41.08467H31.02727C32.67796 41.08467 34.0161 42.4228 34.0161 44.0735V61.17189C34.0161 62.8226 32.67796 64.16072 31.02727 64.16072H.70735'})
    E(g5, 'path', {'transform': 'matrix(-1.00005,-0,0,1.00005,160.55214,132.41396)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 94.85588H31.02727C32.67796 94.85588 34.0161 96.194 34.0161 97.84471V118.6283C34.0161 120.279 32.67796 121.61713 31.02727 121.61713H.70735'})
    E(g5, 'path', {'transform': 'matrix(-1.00005,-0,0,1.00005,160.55214,74.95468)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 97.40742C14.17339 97.40742 17.00826 97.85931 17.00826 102.82121'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,176.85387,93.75153)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 97.40742C-14.17339 97.40742-17.00826 97.85931-17.00826 102.82121'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,142.83565,93.75153)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 75.13498H-34.70398C-37.45515 75.13498-39.68536 77.36519-39.68536 80.11636V121.46126C-39.68536 124.21243-37.45515 126.44264-34.70398 126.44264H-13.60634'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M-28.3468 126.44264C-14.1734 126.44264-14.17339 128.02204-14.17339 132.98395'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,145.67066,63.587297)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 124.73529H31.02727C32.67796 124.73529 34.0161 126.07343 34.0161 127.72412V148.79103C34.0161 150.44174 32.67796 151.77986 31.02727 151.77986H.70735'})
    E(g5, 'path', {'transform': 'matrix(-1.00005,-0,0,1.00005,160.55214,44.790437)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M-14.17339 126.44264C0 126.44264 0 128.02204 0 132.98395'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,159.84476,63.587297)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 118.49898V126.88792'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M-.2833 126.60463C13.89009 126.60463 17.00826 128.02204 17.00826 132.98395'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,176.85387,63.587297)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,159.84476,196.57788)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 155.7484H31.02727C32.67796 155.7484 34.0161 157.08652 34.0161 158.73723V177.2526C34.0161 178.9033 32.67796 180.24143 31.02727 180.24143H.70735'})
    E(g5, 'path', {'transform': 'matrix(-1.00005,-0,0,1.00005,160.55214,16.327454)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    x30 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '8.9664', 'font-family': F['f01']})
    S(x30, 't0025', x='228.478 231.4638 235.947', y='-546.557', n=3)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M56.53943 26.73035H-56.53943C-58.19014 26.73035-59.52826 25.39223-59.52826 23.74152V-43.98271C-59.52826-45.6334-58.19014-46.97154-56.53943-46.97154H56.53943C58.19014-46.97154 59.52826-45.6334 59.52826-43.98271V23.74152C59.52826 25.39223 58.19014 26.73035 56.53943 26.73035ZM-59.52826-46.97154', 'fill': P['c10']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-25.51196-43.93765H56.693639V24.094555H-25.51196Z', 'fill': P['c11']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-21.60101-38.26836H-6.010209V18.425259H-21.60101Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-21.60101-38.26836H-6.010209V18.425259H-21.60101Z'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-2.2678-38.26836H13.323V18.425259H-2.2678Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-2.2678-38.26836H13.323V18.425259H-2.2678Z'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M17.06538-38.26836H32.65618V18.425259H17.06538Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M17.06538-38.26836H32.65618V18.425259H17.06538Z'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M36.39859-38.26836H51.98939V18.425259H36.39859Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M36.39859-38.26836H51.98939V18.425259H36.39859Z'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-15.22302 5.86832H-12.3882V14.372419H-15.22302Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-16.64024-4.25224H-10.97097V4.2518599H-16.64024Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-15.93153-14.37282H-11.6797V-5.86872H-15.93153Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-19.19156-24.49341H-8.419661V-15.98931H-19.19156Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-15.50635-34.61398H-12.10489V-26.109879H-15.50635Z', 'fill': P['c12']})
    x31 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x31, 't0026', x='340.141 343.6279 345.37135', y='-584.507', n=3)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-15.22302 8.70296H-12.3882V11.53778H-15.22302Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-16.64024-2.83482H-10.97097V2.83445H-16.64024Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-15.93153-12.24669H-11.6797V-7.9948599H-15.93153Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-15.50635-32.06267H-12.10489V-28.661211H-15.50635Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M2.69295 5.86832H8.36222V14.372419H2.69295Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M.14163-4.25224H10.91353V4.2518599H.14163Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M2.69295-14.37282H8.36222V-5.86872H2.69295Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M4.11017-24.49341H6.94499V-15.98931H4.11017Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M3.82684-34.61398H7.2283V-26.109879H3.82684Z', 'fill': P['c12']})
    x32 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x32, 't0027', x='359.474 362.9609 364.70436', y='-604.747', n=3)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M2.69295 7.28574H8.36222V12.955009H2.69295Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M2.69295-12.95541H8.36222V-7.28614H2.69295Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M4.11017-21.65877H6.94499V-18.82395H4.11017Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M3.40166-32.48785H7.65349V-28.23602H3.40166Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M23.44337 5.86832H26.27819V14.372419H23.44337Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M21.17578-4.25224H28.54578V4.2518599H21.17578Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M22.593-14.37282H27.12857V-5.86872H22.593Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M23.16005-24.49341H26.56151V-15.98931H23.16005Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M19.47484-34.61398H30.24674V-26.109879H19.47484Z', 'fill': P['c02']})
    x33 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x33, 't0028', x='378.807 382.2939 384.03736', y='-574.386', n=3)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M23.44337 8.70296H26.27819V11.53778H23.44337Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M22.87653-1.98445H26.84507V1.98409H22.87653Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M22.02615-12.95541H27.69542V-7.28614H22.02615Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M23.16005-21.9421H26.56151V-18.54064H23.16005Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M41.92621 5.86832H46.461778V14.372419H41.92621Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M40.65067-4.25224H47.73734V4.2518599H40.65067Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M38.80804-14.37282H49.57994V-5.86872H38.80804Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M42.49326-24.49341H45.89472V-15.98931H42.49326Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M41.35936-34.61398H47.02863V-26.109879H41.35936Z', 'fill': P['c12']})
    x34 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x34, 't0029', x='398.14 401.62693 403.37037', y='-594.627', n=3)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M42.3514 8.27777H46.0366V11.96297H42.3514Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M41.07585-3.11835H47.312154V3.11795H41.07585Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M42.49326-21.9421H45.89472V-18.54064H42.49326Z', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M41.92621-32.62971H46.461778V-28.094141H41.92621Z', 'fill': P['c02']})
    x35 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x35, 't0030', x='326.305', y='-595.412', n=1)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-31.7216 10.12038C-31.7216 12.46875-33.62529 14.37244-35.97366 14.37244-38.32204 14.37244-40.22572 12.46875-40.22572 10.12038-40.22572 7.772-38.32204 5.86832-35.97366 5.86832-33.62529 5.86832-31.7216 7.772-31.7216 10.12038ZM-35.97366 10.12038', 'fill': P['c13']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-31.7216-.00018C-31.7216 2.34816-33.62529 4.25185-35.97366 4.25185-38.32204 4.25185-40.22572 2.34816-40.22572-.00018-40.22572-2.34856-38.32204-4.25224-35.97366-4.25224-33.62529-4.25224-31.7216-2.34856-31.7216-.00018ZM-35.97366-.00018', 'fill': P['c13']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-31.7216-10.12077C-31.7216-7.7724-33.62529-5.86871-35.97366-5.86871-38.32204-5.86871-40.22572-7.7724-40.22572-10.12077-40.22572-12.46915-38.32204-14.37282-35.97366-14.37282-33.62529-14.37282-31.7216-12.46915-31.7216-10.12077ZM-35.97366-10.12077', 'fill': P['c13']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-31.7216-20.24135C-31.7216-17.89297-33.62529-15.9893-35.97366-15.9893-38.32204-15.9893-40.22572-17.89297-40.22572-20.24135-40.22572-22.58972-38.32204-24.49341-35.97366-24.49341-33.62529-24.49341-31.7216-22.58972-31.7216-20.24135ZM-35.97366-20.24135', 'fill': P['c13']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-31.7216-30.36194C-31.7216-28.01357-33.62529-26.10988-35.97366-26.10988-38.32204-26.10988-40.22572-28.01357-40.22572-30.36194-40.22572-32.7103-38.32204-34.61398-35.97366-34.61398-33.62529-34.61398-31.7216-32.7103-31.7216-30.36194ZM-35.97366-30.36194', 'fill': P['c13']})
    x36 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x36, 't0031', x='306.981', y='-615.454', n=1)
    x37 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x37, 't0032', x='304.924 307.24629 310.34266', y='-604.748', n=3)
    x38 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x38, 't0033', x='302.598 306.47544 309.5718 313.05873', y='-595.347', n=4)
    x39 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x39, 't0034', x='301.629 306.6641 309.76048 311.6992 313.6379', y='-584.507', n=5)
    x40 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x40, 't0035', x='302.877 308.9024 311.99879 313.9375', y='-574.386', n=4)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M56.53943 39.03445H-56.53943C-58.19014 39.03445-59.52826 37.69633-59.52826 36.04562V30.68474C-59.52826 29.03404-58.19014 27.6959-56.53943 27.6959H56.53943C58.19014 27.6959 59.52826 29.03404 59.52826 30.68474V36.04562C59.52826 37.69633 58.19014 39.03445 56.53943 39.03445ZM-59.52826 27.6959', 'fill': P['c14']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-49.66454 37.61703C-49.66454 40.35683-51.88551 42.5778-54.6253 42.5778-57.3651 42.5778-59.58607 40.35683-59.58607 37.61703-59.58607 34.87724-57.3651 32.65627-54.6253 32.65627-51.88551 32.65627-49.66454 34.87724-49.66454 37.61703ZM-54.6253 37.61703', 'fill': P['c04']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-49.66454 37.61703C-49.66454 40.35683-51.88551 42.5778-54.6253 42.5778-57.3651 42.5778-59.58607 40.35683-59.58607 37.61703-59.58607 34.87724-57.3651 32.65627-54.6253 32.65627-51.88551 32.65627-49.66454 34.87724-49.66454 37.61703ZM-54.6253 37.61703'})
    x41 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x41, 't0036', x='301.539', y='-642.291', n=1)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-9.55356 32.7979C-9.55356 35.14627-11.45723 37.04996-13.8056 37.04996-16.15398 37.04996-18.05766 35.14627-18.05766 32.7979-18.05766 30.44952-16.15398 28.54584-13.8056 28.54584-11.45723 28.54584-9.55356 30.44952-9.55356 32.7979ZM-13.8056 32.7979', 'fill': P['c01']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M-9.55356 32.7979C-9.55356 35.14627-11.45723 37.04996-13.8056 37.04996-16.15398 37.04996-18.05766 35.14627-18.05766 32.7979-18.05766 30.44952-16.15398 28.54584-13.8056 28.54584-11.45723 28.54584-9.55356 30.44952-9.55356 32.7979ZM-13.8056 32.7979'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M9.77963 32.7979C9.77963 35.14627 7.87596 37.04996 5.52759 37.04996 3.17921 37.04996 1.27553 35.14627 1.27553 32.7979 1.27553 30.44952 3.17921 28.54584 5.52759 28.54584 7.87596 28.54584 9.77963 30.44952 9.77963 32.7979ZM5.52759 32.7979', 'fill': P['c01']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M9.77963 32.7979C9.77963 35.14627 7.87596 37.04996 5.52759 37.04996 3.17921 37.04996 1.27553 35.14627 1.27553 32.7979 1.27553 30.44952 3.17921 28.54584 5.52759 28.54584 7.87596 28.54584 9.77963 30.44952 9.77963 32.7979ZM5.52759 32.7979'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M29.11284 32.7979C29.11284 35.14627 27.20917 37.04996 24.8608 37.04996 22.51242 37.04996 20.60873 35.14627 20.60873 32.7979 20.60873 30.44952 22.51242 28.54584 24.8608 28.54584 27.20917 28.54584 29.11284 30.44952 29.11284 32.7979ZM24.8608 32.7979', 'fill': P['c01']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M29.11284 32.7979C29.11284 35.14627 27.20917 37.04996 24.8608 37.04996 22.51242 37.04996 20.60873 35.14627 20.60873 32.7979 20.60873 30.44952 22.51242 28.54584 24.8608 28.54584 27.20917 28.54584 29.11284 30.44952 29.11284 32.7979ZM24.8608 32.7979'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M48.44604 32.7979C48.44604 35.14627 46.54237 37.04996 44.194 37.04996 41.84563 37.04996 39.94194 35.14627 39.94194 32.7979 39.94194 30.44952 41.84563 28.54584 44.194 28.54584 46.54237 28.54584 48.44604 30.44952 48.44604 32.7979ZM44.194 32.7979', 'fill': P['c01']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M48.44604 32.7979C48.44604 35.14627 46.54237 37.04996 44.194 37.04996 41.84563 37.04996 39.94194 35.14627 39.94194 32.7979 39.94194 30.44952 41.84563 28.54584 44.194 28.54584 46.54237 28.54584 48.44604 30.44952 48.44604 32.7979ZM44.194 32.7979'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-13.8056 18.6245V27.63922'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,268.84358,125.60006)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M5.52759 18.6245V27.63922'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,288.17774,125.60006)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M24.8608 18.6245V27.63922'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,307.5119,125.60006)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M44.194 18.6245V27.63922'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,326.84608,125.60006)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M56.53943 57.17639H-56.53943C-58.19014 57.17639-59.52826 55.83827-59.52826 54.18756V48.82668C-59.52826 47.17598-58.19014 45.83784-56.53943 45.83784H56.53943C58.19014 45.83784 59.52826 47.17598 59.52826 48.82668V54.18756C59.52826 55.83827 58.19014 57.17639 56.53943 57.17639ZM-59.52826 45.83784', 'fill': P['c14']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-9.55356 51.42259C-9.55356 53.77097-11.45723 55.67465-13.8056 55.67465-16.15398 55.67465-18.05766 53.77097-18.05766 51.42259-18.05766 49.07423-16.15398 47.17055-13.8056 47.17055-11.45723 47.17055-9.55356 49.07423-9.55356 51.42259ZM-13.8056 51.42259', 'fill': P['c05']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c15'], 'd': 'M-9.55356 51.42259C-9.55356 53.77097-11.45723 55.67465-13.8056 55.67465-16.15398 55.67465-18.05766 53.77097-18.05766 51.42259-18.05766 49.07423-16.15398 47.17055-13.8056 47.17055-11.45723 47.17055-9.55356 49.07423-9.55356 51.42259ZM-13.8056 51.42259'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M9.77963 51.42259C9.77963 53.77097 7.87596 55.67465 5.52759 55.67465 3.17921 55.67465 1.27553 53.77097 1.27553 51.42259 1.27553 49.07423 3.17921 47.17055 5.52759 47.17055 7.87596 47.17055 9.77963 49.07423 9.77963 51.42259ZM5.52759 51.42259', 'fill': P['c01']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M9.77963 51.42259C9.77963 53.77097 7.87596 55.67465 5.52759 55.67465 3.17921 55.67465 1.27553 53.77097 1.27553 51.42259 1.27553 49.07423 3.17921 47.17055 5.52759 47.17055 7.87596 47.17055 9.77963 49.07423 9.77963 51.42259ZM5.52759 51.42259'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M29.11284 51.42259C29.11284 53.77097 27.20917 55.67465 24.8608 55.67465 22.51242 55.67465 20.60873 53.77097 20.60873 51.42259 20.60873 49.07423 22.51242 47.17055 24.8608 47.17055 27.20917 47.17055 29.11284 49.07423 29.11284 51.42259ZM24.8608 51.42259', 'fill': P['c01']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M29.11284 51.42259C29.11284 53.77097 27.20917 55.67465 24.8608 55.67465 22.51242 55.67465 20.60873 53.77097 20.60873 51.42259 20.60873 49.07423 22.51242 47.17055 24.8608 47.17055 27.20917 47.17055 29.11284 49.07423 29.11284 51.42259ZM24.8608 51.42259'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M48.44604 51.42259C48.44604 53.77097 46.54237 55.67465 44.194 55.67465 41.84563 55.67465 39.94194 53.77097 39.94194 51.42259 39.94194 49.07423 41.84563 47.17055 44.194 47.17055 46.54237 47.17055 48.44604 49.07423 48.44604 51.42259ZM44.194 51.42259', 'fill': P['c05']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c15'], 'd': 'M48.44604 51.42259C48.44604 53.77097 46.54237 55.67465 44.194 55.67465 41.84563 55.67465 39.94194 53.77097 39.94194 51.42259 39.94194 49.07423 41.84563 47.17055 44.194 47.17055 46.54237 47.17055 48.44604 49.07423 48.44604 51.42259ZM44.194 51.42259'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M56.53943 149.02027H-56.53943C-58.19014 149.02027-59.52826 147.68213-59.52826 146.03144V78.30719C-59.52826 76.65648-58.19014 75.31836-56.53943 75.31836H56.53943C58.19014 75.31836 59.52826 76.65648 59.52826 78.30719V146.03144C59.52826 147.68213 58.19014 149.02027 56.53943 149.02027ZM-59.52826 75.31836', 'fill': P['c10']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-25.51196 78.15321H56.693639V146.18543H-25.51196Z', 'fill': P['c16']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-21.60101 83.8225H-6.010209V140.51612H-21.60101Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.98883,2.98883', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c15'], 'd': 'M-21.60101 83.8225H-6.010209V140.51612H-21.60101Z'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-2.06856 83.8225H13.522241V140.51612H-2.06856Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-2.06856 83.8225H13.522241V140.51612H-2.06856Z'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M17.26463 83.8225H32.85543V140.51612H17.26463Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M17.26463 83.8225H32.85543V140.51612H17.26463Z'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M36.59784 83.8225H52.18864V140.51612H36.59784Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.98883,2.98883', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c15'], 'd': 'M36.59784 83.8225H52.18864V140.51612H36.59784Z'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-19.19156 128.15845H-8.419661V136.66255H-19.19156Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-15.22302 118.03787H-12.3882V126.54197H-15.22302Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-15.22302 107.91728H-12.3882V116.42138H-15.22302Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-15.22302 97.7967H-12.3882V106.3008H-15.22302Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-15.22302 87.67613H-12.3882V96.18023H-15.22302Z', 'fill': P['c12']})
    x42 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x42, 't0037', x='340.141 343.6279 345.37135', y='-737.198', n=3)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-15.93153 120.164H-11.6797V124.41583H-15.93153Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-15.93153 110.04343H-11.6797V114.29526H-15.93153Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-15.93153 99.92284H-11.6797V104.17467H-15.93153Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-15.93153 89.80226H-11.6797V94.05409H-15.93153Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M4.30942 127.9592H7.1442406V136.4633H4.30942Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M.34088 117.83861H11.112781V126.342708H.34088Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M4.30942 107.71803H7.1442406V116.22213H4.30942Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M4.30942 97.59746H7.1442406V106.101558H4.30942Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M4.30942 87.47687H7.1442406V95.980968H4.30942Z', 'fill': P['c12']})
    x43 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x43, 't0038', x='359.673 363.1599 364.90336', y='-726.879', n=3)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M3.60092 130.08533H7.85275V134.33716H3.60092Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M3.60092 109.84416H7.85275V114.09599H3.60092Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M3.60092 99.72359H7.85275V103.97542H3.60092Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M3.60092 89.60301H7.85275V93.85484H3.60092Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M23.64262 127.9592H26.47744V136.4633H23.64262Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M23.64262 117.83861H26.47744V126.342708H23.64262Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M23.64262 107.71803H26.47744V116.22213H23.64262Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M23.64262 97.59746H26.47744V106.101558H23.64262Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M19.67409 87.47687H30.44599V95.980968H19.67409Z', 'fill': P['c06']})
    x44 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x44, 't0039', x='379.006 382.49293 384.23637', y='-696.517', n=3)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M22.93413 130.08533H27.185959V134.33716H22.93413Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M22.93413 119.96475H27.185959V124.21658H22.93413Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M22.93413 109.84416H27.185959V114.09599H22.93413Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M22.93413 99.72359H27.185959V103.97542H22.93413Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M42.97583 128.15845H45.81065V136.66255H42.97583Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M42.97583 118.03787H45.81065V126.54197H42.97583Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M42.97583 107.91728H45.81065V116.42138H42.97583Z', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M39.0073 97.7967H49.7792V106.3008H39.0073Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M42.97583 87.67613H45.81065V96.18023H42.97583Z', 'fill': P['c12']})
    x45 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x45, 't0040', x='398.339 401.8259 403.56935', y='-706.837', n=3)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M42.26733 130.28458H46.51916V134.5364H42.26733Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M42.26733 120.164H46.51916V124.41583H42.26733Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M42.26733 110.04343H46.51916V114.29526H42.26733Z', 'fill': P['c06']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M42.26733 89.80226H46.51916V94.05409H42.26733Z', 'fill': P['c06']})
    x46 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x46, 't0041', x='326.106', y='-717.501', n=1)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-31.92087 132.21125C-31.92087 134.55962-33.82454 136.4633-36.17291 136.4633-38.52129 136.4633-40.42497 134.55962-40.42497 132.21125-40.42497 129.86289-38.52129 127.9592-36.17291 127.9592-33.82454 127.9592-31.92087 129.86289-31.92087 132.21125ZM-36.17291 132.21125', 'fill': P['c13']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-31.92087 122.09067C-31.92087 124.43904-33.82454 126.34273-36.17291 126.34273-38.52129 126.34273-40.42497 124.43904-40.42497 122.09067-40.42497 119.7423-38.52129 117.83861-36.17291 117.83861-33.82454 117.83861-31.92087 119.7423-31.92087 122.09067ZM-36.17291 122.09067', 'fill': P['c13']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-31.92087 111.9701C-31.92087 114.31847-33.82454 116.22214-36.17291 116.22214-38.52129 116.22214-40.42497 114.31847-40.42497 111.9701-40.42497 109.62172-38.52129 107.71803-36.17291 107.71803-33.82454 107.71803-31.92087 109.62172-31.92087 111.9701ZM-36.17291 111.9701', 'fill': P['c13']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-31.92087 101.8495C-31.92087 104.19788-33.82454 106.10156-36.17291 106.10156-38.52129 106.10156-40.42497 104.19788-40.42497 101.8495-40.42497 99.50113-38.52129 97.59746-36.17291 97.59746-33.82454 97.59746-31.92087 99.50113-31.92087 101.8495ZM-36.17291 101.8495', 'fill': P['c13']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-31.92087 91.72893C-31.92087 94.0773-33.82454 95.98099-36.17291 95.98099-38.52129 95.98099-40.42497 94.0773-40.42497 91.72893-40.42497 89.38055-38.52129 87.47687-36.17291 87.47687-33.82454 87.47687-31.92087 89.38055-31.92087 91.72893ZM-36.17291 91.72893', 'fill': P['c13']})
    x47 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.348)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x47, 't0042', x='306.782', y='-737.543', n=1)
    x48 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x48, 't0043', x='304.725 307.04728 310.14366', y='-726.837', n=3)
    x49 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x49, 't0044', x='302.399 306.27644 309.3728 312.8597', y='-717.436', n=4)
    x50 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x50, 't0045', x='301.429 306.46409 309.56047 311.49919 313.4379', y='-706.596', n=5)
    x51 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x51, 't0046', x='302.678 308.7034 311.79978 313.7385', y='-696.475', n=4)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-9.55356 69.2506C-9.55356 71.59897-11.45723 73.50266-13.8056 73.50266-16.15398 73.50266-18.05766 71.59897-18.05766 69.2506-18.05766 66.90222-16.15398 64.99855-13.8056 64.99855-11.45723 64.99855-9.55356 66.90222-9.55356 69.2506ZM-13.8056 69.2506', 'fill': P['c05']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c15'], 'd': 'M-9.55356 69.2506C-9.55356 71.59897-11.45723 73.50266-13.8056 73.50266-16.15398 73.50266-18.05766 71.59897-18.05766 69.2506-18.05766 66.90222-16.15398 64.99855-13.8056 64.99855-11.45723 64.99855-9.55356 66.90222-9.55356 69.2506ZM-13.8056 69.2506'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M9.9789 69.44984C9.9789 71.79822 8.07521 73.7019 5.72684 73.7019 3.37846 73.7019 1.47478 71.79822 1.47478 69.44984 1.47478 67.10149 3.37846 65.1978 5.72684 65.1978 8.07521 65.1978 9.9789 67.10149 9.9789 69.44984ZM5.72684 69.44984', 'fill': P['c05']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M9.9789 69.44984C9.9789 71.79822 8.07521 73.7019 5.72684 73.7019 3.37846 73.7019 1.47478 71.79822 1.47478 69.44984 1.47478 67.10149 3.37846 65.1978 5.72684 65.1978 8.07521 65.1978 9.9789 67.10149 9.9789 69.44984ZM5.72684 69.44984'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M29.3121 69.44984C29.3121 71.79822 27.40842 73.7019 25.06004 73.7019 22.71167 73.7019 20.80798 71.79822 20.80798 69.44984 20.80798 67.10149 22.71167 65.1978 25.06004 65.1978 27.40842 65.1978 29.3121 67.10149 29.3121 69.44984ZM25.06004 69.44984', 'fill': P['c05']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M29.3121 69.44984C29.3121 71.79822 27.40842 73.7019 25.06004 73.7019 22.71167 73.7019 20.80798 71.79822 20.80798 69.44984 20.80798 67.10149 22.71167 65.1978 25.06004 65.1978 27.40842 65.1978 29.3121 67.10149 29.3121 69.44984ZM25.06004 69.44984'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M48.64531 69.2506C48.64531 71.59897 46.74162 73.50266 44.39325 73.50266 42.04488 73.50266 40.14119 71.59897 40.14119 69.2506 40.14119 66.90222 42.04488 64.99855 44.39325 64.99855 46.74162 64.99855 48.64531 66.90222 48.64531 69.2506ZM44.39325 69.2506', 'fill': P['c05']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c15'], 'd': 'M48.64531 69.2506C48.64531 71.59897 46.74162 73.50266 44.39325 73.50266 42.04488 73.50266 40.14119 71.59897 40.14119 69.2506 40.14119 66.90222 42.04488 64.99855 44.39325 64.99855 46.74162 64.99855 48.64531 66.90222 48.64531 69.2506ZM44.39325 69.2506'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c15'], 'd': 'M-13.8056 83.424V74.60852'})
    E(g5, 'path', {'transform': 'matrix(0,1.00005,1.00005,0,268.84358,78.62842)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c15'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M5.72684 83.62325V74.60852'})
    E(g5, 'path', {'transform': 'matrix(0,1.00005,1.00005,0,288.37699,78.62842)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M25.06004 83.62325V74.60852'})
    E(g5, 'path', {'transform': 'matrix(0,1.00005,1.00005,0,307.71116,78.62842)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c15'], 'd': 'M44.39325 83.424V74.60852'})
    E(g5, 'path', {'transform': 'matrix(0,1.00005,1.00005,0,327.04536,78.62842)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c15'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '1.19553', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.19553,1.99255', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M24.8608 37.2492V46.77203'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '1.19553', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.19553,1.99255', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M5.52759 37.2492V46.77203'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '1.19553', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.19553,1.99255', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c15'], 'd': 'M-13.8056 64.60004V56.07317'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '1.19553', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.19553,1.99255', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c15'], 'd': 'M44.34132 64.60054 44.24593 56.07266'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.59776', 'stroke-linecap': 'butt', 'stroke-dasharray': '.59776,1.99255', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M56.53943 149.58733H-56.53943C-58.19014 149.58733-59.52826 148.2492-59.52826 146.5985V48.82669C-59.52826 47.176-58.19014 45.83786-56.53943 45.83786H56.53943C58.19014 45.83786 59.52826 47.176 59.52826 48.82669V146.5985C59.52826 148.2492 58.19014 149.58733 56.53943 149.58733ZM-59.52826 45.83786'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M-49.66454 55.75896C-49.66454 58.49875-51.88551 60.71974-54.6253 60.71974-57.3651 60.71974-59.58607 58.49875-59.58607 55.75896-59.58607 53.01917-57.3651 50.79819-54.6253 50.79819-51.88551 50.79819-49.66454 53.01917-49.66454 55.75896ZM-54.6253 55.75896', 'fill': P['c04']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-49.66454 55.75896C-49.66454 58.49875-51.88551 60.71974-54.6253 60.71974-57.3651 60.71974-59.58607 58.49875-59.58607 55.75896-59.58607 53.01917-57.3651 50.79819-54.6253 50.79819-51.88551 50.79819-49.66454 53.01917-49.66454 55.75896ZM-54.6253 55.75896'})
    x52 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x52, 't0047', x='301.539', y='-660.433', n=1)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M140.16268-31.38072H75.2733C73.62259-31.38072 72.28447-32.71884 72.28447-34.36955V-42.56528C72.28447-44.21597 73.62259-45.55411 75.2733-45.55411H140.16268C141.81339-45.55411 143.1515-44.21597 143.1515-42.56528V-34.36955C143.1515-32.71884 141.81339-31.38072 140.16268-31.38072ZM72.28447-45.55411', 'fill': P['c14']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M103.46591-38.4674C103.46591-36.11905 101.56224-34.21536 99.21387-34.21536 96.8655-34.21536 94.9618-36.11905 94.9618-38.4674 94.9618-40.81578 96.8655-42.71947 99.21387-42.71947 101.56224-42.71947 103.46591-40.81578 103.46591-38.4674ZM99.21387-38.4674', 'fill': P['c04']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M103.46591-38.4674C103.46591-36.11905 101.56224-34.21536 99.21387-34.21536 96.8655-34.21536 94.9618-36.11905 94.9618-38.4674 94.9618-40.81578 96.8655-42.71947 99.21387-42.71947 101.56224-42.71947 103.46591-40.81578 103.46591-38.4674ZM99.21387-38.4674'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M87.67607-38.4674C87.67607-36.11905 85.77238-34.21536 83.42401-34.21536 81.07564-34.21536 79.17195-36.11905 79.17195-38.4674 79.17195-40.81578 81.07564-42.71947 83.42401-42.71947 85.77238-42.71947 87.67607-40.81578 87.67607-38.4674ZM83.42401-38.4674', 'fill': P['c04']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M87.67607-38.4674C87.67607-36.11905 85.77238-34.21536 83.42401-34.21536 81.07564-34.21536 79.17195-36.11905 79.17195-38.4674 79.17195-40.81578 81.07564-42.71947 83.42401-42.71947 85.77238-42.71947 87.67607-40.81578 87.67607-38.4674ZM83.42401-38.4674'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M120.47417-38.4674C120.47417-36.11905 118.57048-34.21536 116.2221-34.21536 113.87373-34.21536 111.97006-36.11905 111.97006-38.4674 111.97006-40.81578 113.87373-42.71947 116.2221-42.71947 118.57048-42.71947 120.47417-40.81578 120.47417-38.4674ZM116.2221-38.4674', 'fill': P['c04']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M120.47417-38.4674C120.47417-36.11905 118.57048-34.21536 116.2221-34.21536 113.87373-34.21536 111.97006-36.11905 111.97006-38.4674 111.97006-40.81578 113.87373-42.71947 116.2221-42.71947 118.57048-42.71947 120.47417-40.81578 120.47417-38.4674ZM116.2221-38.4674'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M136.26403-38.4674C136.26403-36.11905 134.36034-34.21536 132.01197-34.21536 129.66359-34.21536 127.75992-36.11905 127.75992-38.4674 127.75992-40.81578 129.66359-42.71947 132.01197-42.71947 134.36034-42.71947 136.26403-40.81578 136.26403-38.4674ZM132.01197-38.4674', 'fill': P['c04']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M136.26403-38.4674C136.26403-36.11905 134.36034-34.21536 132.01197-34.21536 129.66359-34.21536 127.75992-36.11905 127.75992-38.4674 127.75992-40.81578 129.66359-42.71947 132.01197-42.71947 134.36034-42.71947 136.26403-40.81578 136.26403-38.4674ZM132.01197-38.4674'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M140.16268-1.41724H75.2733C73.62259-1.41724 72.28447-2.75537 72.28447-4.40607V-12.60179C72.28447-14.2525 73.62259-15.59062 75.2733-15.59062H140.16268C141.81339-15.59062 143.1515-14.2525 143.1515-12.60179V-4.40607C143.1515-2.75537 141.81339-1.41724 140.16268-1.41724ZM72.28447-15.59062', 'fill': P['c07']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M140.16268-1.41724H75.2733C73.62259-1.41724 72.28447-2.75537 72.28447-4.40607V-12.60179C72.28447-14.2525 73.62259-15.59062 75.2733-15.59062H140.16268C141.81339-15.59062 143.1515-14.2525 143.1515-12.60179V-4.40607C143.1515-2.75537 141.81339-1.41724 140.16268-1.41724ZM72.28447-15.59062'})
    x53 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x53, 't0048', x='448.884 453.145 456.24137 459.72828 462.82466 466.89036 471.92546 475.41236 477.73463', y='-597.058', n=9)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M140.16268 28.74547H75.2733C73.62259 28.74547 72.28447 27.40735 72.28447 25.75664V17.56093C72.28447 15.91022 73.62259 14.5721 75.2733 14.5721H140.16268C141.81339 14.5721 143.1515 15.91022 143.1515 17.56093V25.75664C143.1515 27.40735 141.81339 28.74547 140.16268 28.74547ZM72.28447 14.5721', 'fill': P['c02']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M140.16268 28.74547H75.2733C73.62259 28.74547 72.28447 27.40735 72.28447 25.75664V17.56093C72.28447 15.91022 73.62259 14.5721 75.2733 14.5721H140.16268C141.81339 14.5721 143.1515 15.91022 143.1515 17.56093V25.75664C143.1515 27.40735 141.81339 28.74547 140.16268 28.74547ZM72.28447 14.5721'})
    x54 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x54, 't0049', x='454.205 458.08244 461.56935 463.8916 465.83033 471.25596 474.35234', y='-626.406', n=7)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M78.66266 41.89996C78.66266 44.63976 76.44168 46.86073 73.70189 46.86073 70.9621 46.86073 68.74112 44.63976 68.74112 41.89996 68.74112 39.16017 70.9621 36.9392 73.70189 36.9392 76.44168 36.9392 78.66266 39.16017 78.66266 41.89996ZM73.70189 41.89996', 'fill': P['c04']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M78.66266 41.89996C78.66266 44.63976 76.44168 46.86073 73.70189 46.86073 70.9621 46.86073 68.74112 44.63976 68.74112 41.89996 68.74112 39.16017 70.9621 36.9392 73.70189 36.9392 76.44168 36.9392 78.66266 39.16017 78.66266 41.89996ZM73.70189 41.89996'})
    x55 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x55, 't0050', x='429.865', y='-646.574', n=1)
    x56 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.348)', 'font-size': '6.9738', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x56, 't0051', x='438.325 441.81193', y='-647.39', n=2)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M98.23555 41.89996C98.23555 44.63976 96.01457 46.86073 93.27478 46.86073 90.53499 46.86073 88.31401 44.63976 88.31401 41.89996 88.31401 39.16017 90.53499 36.9392 93.27478 36.9392 96.01457 36.9392 98.23555 39.16017 98.23555 41.89996ZM93.27478 41.89996', 'fill': P['c04']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M98.23555 41.89996C98.23555 44.63976 96.01457 46.86073 93.27478 46.86073 90.53499 46.86073 88.31401 44.63976 88.31401 41.89996 88.31401 39.16017 90.53499 36.9392 93.27478 36.9392 96.01457 36.9392 98.23555 39.16017 98.23555 41.89996ZM93.27478 41.89996'})
    x57 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x57, 't0052', x='449.438', y='-646.574', n=1)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M114.80467 57.49078C114.80467 61.40471 111.63191 64.57748 107.71799 64.57748 103.80408 64.57748 100.6313 61.40471 100.6313 57.49078 100.6313 53.57687 103.80408 50.4041 107.71799 50.4041 111.63191 50.4041 114.80467 53.57687 114.80467 57.49078ZM107.71799 57.49078', 'fill': P['c12']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M114.80467 57.49078C114.80467 61.40471 111.63191 64.57748 107.71799 64.57748 103.80408 64.57748 100.6313 61.40471 100.6313 57.49078 100.6313 53.57687 103.80408 50.4041 107.71799 50.4041 111.63191 50.4041 114.80467 53.57687 114.80467 57.49078ZM107.71799 57.49078'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M107.71799-31.18147V-16.69649'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,390.37324,169.93799)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M107.71799-1.01874V13.46622'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,390.37324,139.77378)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M107.71799 64.97598V50.0056'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M115.20319 57.49078H100.23279'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M107.71799 64.97598V73.18935'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,390.37324,80.04766)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M107.71799 4.65053H154.33609C155.98679 4.65053 157.32492 5.98865 157.32492 7.63936V54.3868C157.32492 56.03749 155.98682 57.37927 154.33618 57.38374L115.91052 57.48888'})
    E(g5, 'path', {'transform': 'matrix(-1.0000199,-.002720136,-.002720136,1.0000199,398.5662,95.74893)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M98.63406 41.89996H104.72916C106.37987 41.89996 107.71799 43.23808 107.71799 44.8888V49.29823'})
    E(g5, 'path', {'transform': 'matrix(0,-1.00005,-1.00005,-0,390.37324,103.93997)', 'stroke-width': '.6376', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M-1.55415 2.0722C-1.42464 1.29512 0 .1295 .38852 0 0-.1295-1.42464-1.29512-1.55415-2.0722'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '1.59404', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M70.18523 21.65878H57.21732'})
    E(g5, 'path', {'transform': 'matrix(-1.00005,-0,0,1.00005,339.87007,131.5808)', 'stroke-width': '1.27522', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c01'], 'd': 'M-2.27148 3.02866C-2.0822 1.8929 0 .18927 .56786 0 0-.18927-2.0822-1.8929-2.27148-3.02866'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-dasharray': '.3985,1.99255', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M153.91089 149.44939H67.7614C66.11069 149.44939 64.77257 148.11125 64.77257 146.46056V84.406C64.77257 82.75531 66.11069 81.41718 67.7614 81.41718H153.91089C155.5616 81.41718 156.89972 82.75531 156.89972 84.406V146.46056C156.89972 148.11125 155.5616 149.44939 153.91089 149.44939ZM64.77257 81.41718'})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M74.12706 142.92972C74.12706 144.88668 72.54066 146.47307 70.58372 146.47307 68.62677 146.47307 67.04039 144.88668 67.04039 142.92972 67.04039 140.97278 68.62677 139.38639 70.58372 139.38639 72.54066 139.38639 74.12706 140.97278 74.12706 142.92972ZM70.58372 142.92972', 'fill': P['c13']})
    x58 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x58, 't0053', x='435.815 441.8404 445.3273 447.64958 452.8799 455.9763 461.40193 464.88883 467.9852 471.4721 474.959 476.89775 480.38465', y='-748.396', n=13)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M67.04039 130.68323H74.12706V136.3525H67.04039Z', 'fill': P['c01']})
    x59 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x59, 't0054', x='435.535 440.18653 444.4475 450.84248 454.7199 457.04219 460.13856 463.62547 465.56419 468.66056 470.59928 473.69566 478.926 483.9611 485.8998 488.6126 490.55134 492.8736 494.81233 498.15977 501.64668 503.5854 505.5241 509.01103', y='-738.264', n=24)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M67.04039 121.98006H74.12706V127.64933H67.04039Z', 'fill': P['c05']})
    x60 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x60, 't0055', x='435.14 439.79154 442.8879 445.21018 448.30656 450.6288 453.7252 457.2121 460.30848 465.1483 470.18339 472.1221 474.8349 476.77363 479.0959 481.0346 484.38206 487.86897 489.80769 491.7464 495.2333', y='-729.561', n=21)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M74.12706 116.11153C74.12706 118.06848 72.54066 119.65488 70.58372 119.65488 68.62677 119.65488 67.04039 118.06848 67.04039 116.11153 67.04039 114.15459 68.62677 112.56819 70.58372 112.56819 72.54066 112.56819 74.12706 114.15459 74.12706 116.11153ZM70.58372 116.11153', 'fill': P['c01']})
    x61 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.34799)', 'font-size': '6.9738', 'font-family': F['f02']})
    S(x61, 't0056', x='434.653', y='-726.674', n=1)
    x62 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x62, 't0057', x='443.02503', y='-721.44406', n=1)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M97.25667 116.11153C97.25667 118.06848 95.67029 119.65488 93.71333 119.65488 91.75638 119.65488 90.17 118.06848 90.17 116.11153 90.17 114.15459 91.75638 112.56819 93.71333 112.56819 95.67029 112.56819 97.25667 114.15459 97.25667 116.11153ZM93.71333 116.11153', 'fill': P['c13']})
    x63 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x63, 't0058', x='455.481', y='-721.444', n=1)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M106.53091 113.2769H113.61758V118.946178H106.53091Z', 'fill': P['c01']})
    x64 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x64, 't0059', x='473.794', y='-721.447', n=1)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M74.12706 106.69966C74.12706 108.65662 72.54066 110.24301 70.58372 110.24301 68.62677 110.24301 67.04039 108.65662 67.04039 106.69966 67.04039 104.74272 68.62677 103.15633 70.58372 103.15633 72.54066 103.15633 74.12706 104.74272 74.12706 106.69966ZM70.58372 106.69966', 'fill': P['c05']})
    x65 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.34799)', 'font-size': '6.9738', 'font-family': F['f02']})
    S(x65, 't0060', x='434.653', y='-717.262', n=1)
    x66 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x66, 't0061', x='443.02503', y='-712.03207', n=1)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M97.25667 106.69966C97.25667 108.65662 95.67029 110.24301 93.71333 110.24301 91.75638 110.24301 90.17 108.65662 90.17 106.69966 90.17 104.74272 91.75638 103.15633 93.71333 103.15633 95.67029 103.15633 97.25667 104.74272 97.25667 106.69966ZM93.71333 106.69966', 'fill': P['c13']})
    x67 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x67, 't0062', x='455.481', y='-712.032', n=1)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M106.53091 103.86504H113.61758V109.53432H106.53091Z', 'fill': P['c05']})
    x68 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x68, 't0063', x='473.794', y='-712.035', n=1)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M73.98541 97.28781C73.98541 99.16652 72.46245 100.68948 70.58372 100.68948 68.705 100.68948 67.18204 99.16652 67.18204 97.28781 67.18204 95.40909 68.705 93.88612 70.58372 93.88612 72.46245 93.88612 73.98541 95.40909 73.98541 97.28781ZM70.58372 97.28781', 'fill': P['c04']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M73.98541 97.28781C73.98541 99.16652 72.46245 100.68948 70.58372 100.68948 68.705 100.68948 67.18204 99.16652 67.18204 97.28781 67.18204 95.40909 68.705 93.88612 70.58372 93.88612 72.46245 93.88612 73.98541 95.40909 73.98541 97.28781ZM70.58372 97.28781'})
    x69 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.348)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x69, 't0064', x='427.053', y='-702.304', n=1)
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'd': 'M73.98541 87.81834C73.98541 89.69707 72.46245 91.22003 70.58372 91.22003 68.705 91.22003 67.18204 89.69707 67.18204 87.81834 67.18204 85.93962 68.705 84.41666 70.58372 84.41666 72.46245 84.41666 73.98541 85.93962 73.98541 87.81834ZM70.58372 87.81834', 'fill': P['c04']})
    E(g5, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,282.64988,153.24066)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M73.98541 87.81834C73.98541 89.69707 72.46245 91.22003 70.58372 91.22003 68.705 91.22003 67.18204 89.69707 67.18204 87.81834 67.18204 85.93962 68.705 84.41666 70.58372 84.41666 72.46245 84.41666 73.98541 85.93962 73.98541 87.81834ZM70.58372 87.81834'})
    x70 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.348)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x70, 't0065', x='427.053', y='-692.835', n=1)
    x71 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673038 760.348)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x71, 't0066', x='434.579 438.45646 440.77873 443.8751 447.362 449.30073 452.3971 454.33583 457.4322 462.66255 467.31407 470.41044 473.89735 476.2196 479.31599 482.02879 485.12516 488.61207 490.55079 493.64717 495.58589 497.5246 501.0115', y='-702.754', n=23)
    x72 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.34799)', 'font-size': '6.9738', 'font-family': F['f01']})
    S(x72, 't0067', x='434.445 440.6447 442.58345 445.96574 449.0621 454.29246 458.94398 462.04035 465.52726 467.84953 470.9459 473.6587 476.75508 480.24198 482.1807 485.27708 487.2158 489.1545 492.64143', y='-693.285', n=19)
    x73 = E(g5, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.00005 0 -0 1.00005 -75.673007 760.348)', 'font-size': '8.9664', 'font-family': F['f01']})
    S(x73, 't0068', x='400.187 403.17283 407.1539', y='-546.557', n=3)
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
