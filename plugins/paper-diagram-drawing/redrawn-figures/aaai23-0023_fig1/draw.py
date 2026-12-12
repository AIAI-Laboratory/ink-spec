"""Dựng lại hình aaai23-0023_fig1 dưới dạng SVG có thể chỉnh sửa.

FinalMLP: An Enhanced Two-Stream MLP Model for CTR Prediction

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
    'width': '504.96003',
    'height': '185.27997',
    'viewBox': '0 0 504.96003 185.27997',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#f9c499',
    'c03': '#d7e3bf',
    'c04': '#000000',
    'c05': '#d9d9d9',
    'c06': '#f2f2f2',
    'c07': '#ddd6e5',
    'c08': '#c9dbf8',
    'c09': '#b7dde8',
    'c10': '#fff2cc',
    'c11': '#fef7f3',
    'c12': '#a6a6a6',
    'c13': '#a9d18e',
    'c14': '#e2f0d9',
    'c15': '#c5e0b4',
    'c16': '#ffd966',
    'c17': '#bf9000',
    'c18': '#ffe699',
    'c19': '#d9e2f3',
    'c20': '#aabfe4',
    'c21': '#8faadc',
    'c22': '#00b0f0',
}
P = PALETTE

FONTS = {
    'f01': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: Calibri, Calibri, 'Segoe UI', sans-serif
    'f02': "TimesNewRomanPSMT3, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: TimesNewRomanPSMT3, 'Times New Roman', Times, serif
    'f03': "TimesNewRomanPSMT4, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: TimesNewRomanPSMT4, 'Times New Roman', Times, serif
    'f04': "CambriaMath3, CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath3, sans-serif
    'f05': "Calibri-Bold, Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: Calibri-Bold, Calibri, 'Segoe UI', sans-serif
    'f06': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: TimesNewRomanPSMT, 'Times New Roman', Times, serif
    'f07': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f08': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath, sans-serif
    'f09': "CambriaMath2, CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath2, sans-serif
    'f10': "TimesNewRomanPSMT2, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: TimesNewRomanPSMT2, 'Times New Roman', Times, serif
}
F = FONTS

LABELS = {
    't0001': '…',
    't0002': '…',
    't0003': '0.7',
    't0004': '1',
    't0005': '……',
    't0006': '……',
    't0007': 'pCTR',
    't0008': '0',
    't0009': '0',
    't0010': 'Output 1',
    't0011': 'Output 2',
    't0012': 'Network 1',
    't0013': 'Network 2',
    't0014': '0',
    't0015': '1',
    't0016': '1',
    't0017': 'Fusion',
    't0018': 'Feature Selection',
    't0019': '…',
    't0020': '𝜎',
    't0021': '.',
    't0022': '…',
    't0023': '…',
    't0024': 'MLP',
    't0025': '𝜎',
    't0026': '.',
    't0027': 'Stream 1',
    't0028': 'Stream 2',
    't0029': 'user',
    't0030': 'features',
    't0031': 'item features',
    't0032': 'Stream',
    't0033': '-',
    't0034': 'Specific',
    't0035': 'Feature Selection ',
    't0036': 'Input',
    't0037': 'Embedding',
    't0038': 'Feature',
    't0039': 'Selection',
    't0040': 'Two',
    't0041': '-',
    't0042': 'Stream',
    't0043': 'Feature',
    't0044': 'Interaction',
    't0045': 'Fusion',
    't0046': 'Output',
    't0047': 'MLP',
    't0048': 'BF',
    't0049': 'BF',
    't0050': 'BF',
    't0051': '…',
    't0052': '…',
    't0053': '…',
    't0054': 'o',
    't0055': '1',
    't0056': 'o',
    't0057': '11',
    't0058': 'o',
    't0059': '12',
    't0060': 'o',
    't0061': '1k',
    't0062': 'o',
    't0063': '21',
    't0064': 'o',
    't0065': '22',
    't0066': 'o',
    't0067': '2k',
    't0068': 'Chunking',
    't0069': 'o',
    't0070': '2',
    't0071': 'Chunking',
    't0072': 'Multi',
    't0073': '-',
    't0074': 'Head Bilinear Fusion',
    't0075': 'o',
    't0076': '1',
    't0077': 'o',
    't0078': '2',
    't0079': 'w',
    't0080': '1',
    't0081': 'W',
    't0082': '3',
    't0083': '∑',
    't0084': '∑',
    't0085': 'w',
    't0086': '2',
    't0087': '∑',
    't0088': 'Bilinear Fusion (BF)',
    't0089': '(b)',
    't0090': '(a)',
    't0091': '∑',
    't0092': '(c)',
    't0093': '2x',
    't0094': '2x',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-54.12,738.72)', 'd': 'M54.12 553.44H559.08V738.72H54.12Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M51.11125 158.7588H1314.474V621.3153H51.11125Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M0 .160019H1416.96V850.00009H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M0 0H1417V850H0Z'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(1,0,0,-1,-54.12,738.72)', 'd': 'M0 0H612V792H0Z'})
    g7 = E(root, 'g', {'clip-path': 'url(#clip_1)'})
    g8 = E(g7, 'g', {'clip-path': 'url(#clip_2)'})
    g9 = E(g8, 'g', {'clip-path': 'url(#clip_3)'})
    E(g9, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M0 .160019H1416.96V850.00009H0Z', 'fill': P['c01']})
    g10 = E(g8, 'g', {'clip-path': 'url(#clip_4)'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M0-.3750172H1417.375V850H0Z', 'fill': P['c01']})
    E(g10, 'path', {'transform': 'matrix(-.00003141175,-0,0,-.00003141175,375.93519,46.05414)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-dasharray': '38100,28575', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0 2660645 468454'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M559.9906 243.0179H911.9591V282.997H559.9906Z', 'fill': P['c03']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,202.88736,135.68274)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H4470000V507735H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M823.4707 249.5618H895.7222V276.3677H823.4707Z', 'fill': P['c01']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,307.99748,138.32736)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H917593V340434H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M698.7837 250.1836H771.0351V276.98939H698.7837Z', 'fill': P['c01']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,258.25608,138.07935)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H917593V340434H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M577.9667 249.9546H650.2182V276.7604H577.9667Z', 'fill': P['c01']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,210.05855,138.1707)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H917593V340434H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M565.2035 214.9855C565.2035 220.3834 569.6523 224.7593 575.1402 224.7593 580.628 224.7593 585.0768 220.3834 585.0768 214.9855 585.0768 209.5876 580.628 205.2117 575.1402 205.2117 569.6523 205.2117 565.2035 209.5876 565.2035 214.9855Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,204.96694,158.9155)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 124127C0 55573.55 56499.65 0 126195.5 0 195891.3 0 252391 55573.55 252391 124127 252391 192680.4 195891.3 248254 126195.5 248254 56499.65 248254 0 192680.4 0 124127Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M589.1491 214.9855C589.1491 220.3834 593.5979 224.7593 599.0857 224.7593 604.5736 224.7593 609.0224 220.3834 609.0224 214.9855 609.0224 209.5876 604.5736 205.2117 599.0857 205.2117 593.5979 205.2117 589.1491 209.5876 589.1491 214.9855Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,214.51956,158.9155)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 124127C0 55573.55 56499.65 0 126195.5 0 195891.3 0 252391 55573.55 252391 124127 252391 192680.4 195891.3 248254 126195.5 248254 56499.65 248254 0 192680.4 0 124127Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M643.6649 214.6597C643.6649 220.0576 648.1137 224.4335 653.6015 224.4335 659.0894 224.4335 663.5382 220.0576 663.5382 214.6597 663.5382 209.2618 659.0894 204.8859 653.6015 204.8859 648.1137 204.8859 643.6649 209.2618 643.6649 214.6597Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,236.26755,159.04547)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 124127C0 55573.55 56499.65 0 126195.5 0 195891.3 0 252391 55573.55 252391 124127 252391 192680.4 195891.3 248254 126195.5 248254 56499.65 248254 0 192680.4 0 124127Z'})
    x11 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 226.94432 502.33015)', 'font-size': '75', 'font-family': F['f01']})
    S(x11, 't0001', x='0', y='-3541', n=1)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M684.6964 214.9855C684.6964 220.3834 689.1452 224.7593 694.633 224.7593 700.1209 224.7593 704.5697 220.3834 704.5697 214.9855 704.5697 209.5876 700.1209 205.2117 694.633 205.2117 689.1452 205.2117 684.6964 209.5876 684.6964 214.9855Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,252.63623,158.9155)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 124127C0 55573.55 56499.65 0 126195.5 0 195891.3 0 252391 55573.55 252391 124127 252391 192680.4 195891.3 248254 126195.5 248254 56499.65 248254 0 192680.4 0 124127Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M708.6419 214.9855C708.6419 220.3834 713.0907 224.7593 718.5785 224.7593 724.0664 224.7593 728.5152 220.3834 728.5152 214.9855 728.5152 209.5876 724.0664 205.2117 718.5785 205.2117 713.0907 205.2117 708.6419 209.5876 708.6419 214.9855Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,262.1888,158.9155)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 124127C0 55573.55 56499.65 0 126195.5 0 195891.3 0 252391 55573.55 252391 124127 252391 192680.4 195891.3 248254 126195.5 248254 56499.65 248254 0 192680.4 0 124127Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M763.1578 214.6597C763.1578 220.0576 767.6066 224.4335 773.0944 224.4335 778.5823 224.4335 783.0311 220.0576 783.0311 214.6597 783.0311 209.2618 778.5823 204.8859 773.0944 204.8859 767.6066 204.8859 763.1578 209.2618 763.1578 214.6597Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,283.93684,159.04547)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 124127C0 55573.55 56499.65 0 126195.5 0 195891.3 0 252391 55573.55 252391 124127 252391 192680.4 195891.3 248254 126195.5 248254 56499.65 248254 0 192680.4 0 124127Z'})
    x12 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 274.6136 502.33015)', 'font-size': '75', 'font-family': F['f01']})
    S(x12, 't0002', x='0', y='-3541', n=1)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M848.699 214.254C848.699 220.6281 854.1111 225.7953 860.7873 225.7953 867.4635 225.7953 872.8756 220.6281 872.8756 214.254 872.8756 207.88 867.4635 202.7127 860.7873 202.7127 854.1111 202.7127 848.699 207.88 848.699 214.254Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,318.0618,158.50222)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 146574.5C0 65623.64 68733.69 0 153521 0 238308.3 0 307042 65623.64 307042 146574.5 307042 227525.4 238308.3 293149 153521 293149 68733.69 293149 0 227525.4 0 146574.5Z'})
    x13 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 318.63435 504.72373)', 'font-size': '75', 'font-family': F['f02']})
    S(x13, 't0003', x='0 37.5 56.25', y='-3541', n=3)
    x14 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 216.87982 504.72373)', 'font-size': '75', 'font-family': F['f02']})
    S(x14, 't0004', x='0', y='-3541', n=1)
    x15 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 299.8208 503.28758)', 'font-size': '75', 'font-family': F['f01']})
    S(x15, 't0005', x='0 51.562505', y='-3541', n=2)
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,202.88748,157.01389)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H1369531V369332H0Z'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,251.14377,157.12204)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H1369531V369332H0Z'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,314.02073,157.30564)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H539781V369332H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M581.8869 263.4805C581.8869 268.8784 586.3357 273.2543 591.8236 273.2543 597.3114 273.2543 601.7602 268.8784 601.7602 263.4805 601.7602 258.0826 597.3114 253.7067 591.8236 253.7067 586.3357 253.7067 581.8869 258.0826 581.8869 263.4805Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,211.62245,139.5694)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 124127C0 55573.55 56499.65 0 126195.5 0 195891.3 0 252391 55573.55 252391 124127 252391 192680.4 195891.3 248254 126195.5 248254 56499.65 248254 0 192680.4 0 124127Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M604.3664 263.4649C604.3664 268.8628 608.8152 273.2386 614.303 273.2386 619.7909 273.2386 624.2397 268.8628 624.2397 263.4649 624.2397 258.067 619.7909 253.6911 614.303 253.6911 608.8152 253.6911 604.3664 258.067 604.3664 263.4649Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,220.5902,139.57566)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 124127C0 55573.55 56499.65 0 126195.5 0 195891.3 0 252391 55573.55 252391 124127 252391 192680.4 195891.3 248254 126195.5 248254 56499.65 248254 0 192680.4 0 124127Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M626.8457 262.9647C626.8457 268.3626 631.2945 272.7385 636.7824 272.7385 642.2702 272.7385 646.719 268.3626 646.719 262.9647 646.719 257.5668 642.2702 253.1909 636.7824 253.1909 631.2945 253.1909 626.8457 257.5668 626.8457 262.9647Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,229.55786,139.77516)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 124127C0 55573.55 56499.65 0 126195.5 0 195891.3 0 252391 55573.55 252391 124127 252391 192680.4 195891.3 248254 126195.5 248254 56499.65 248254 0 192680.4 0 124127Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M702.8298 263.4805C702.8298 268.8784 707.2786 273.2543 712.7665 273.2543 718.2544 273.2543 722.7032 268.8784 722.7032 263.4805 722.7032 258.0826 718.2544 253.7067 712.7665 253.7067 707.2786 253.7067 702.8298 258.0826 702.8298 263.4805Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,259.87019,139.5694)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 124127C0 55573.55 56499.65 0 126195.5 0 195891.3 0 252391 55573.55 252391 124127 252391 192680.4 195891.3 248254 126195.5 248254 56499.65 248254 0 192680.4 0 124127Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M725.3093 263.4649C725.3093 268.8628 729.7581 273.2386 735.2459 273.2386 740.7338 273.2386 745.1826 268.8628 745.1826 263.4649 745.1826 258.067 740.7338 253.6911 735.2459 253.6911 729.7581 253.6911 725.3093 258.067 725.3093 263.4649Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,268.83796,139.57566)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 124127C0 55573.55 56499.65 0 126195.5 0 195891.3 0 252391 55573.55 252391 124127 252391 192680.4 195891.3 248254 126195.5 248254 56499.65 248254 0 192680.4 0 124127Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M747.7888 262.9647C747.7888 268.3626 752.2376 272.7385 757.7255 272.7385 763.2133 272.7385 767.6621 268.3626 767.6621 262.9647 767.6621 257.5668 763.2133 253.1909 757.7255 253.1909 752.2376 253.1909 747.7888 257.5668 747.7888 262.9647Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,277.8057,139.77516)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 124127C0 55573.55 56499.65 0 126195.5 0 195891.3 0 252391 55573.55 252391 124127 252391 192680.4 195891.3 248254 126195.5 248254 56499.65 248254 0 192680.4 0 124127Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M827.4071 263.4805C827.4071 268.8784 831.8559 273.2543 837.3438 273.2543 842.8316 273.2543 847.2804 268.8784 847.2804 263.4805 847.2804 258.0826 842.8316 253.7067 837.3438 253.7067 831.8559 253.7067 827.4071 258.0826 827.4071 263.4805Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,309.5678,139.5694)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 124127C0 55573.55 56499.65 0 126195.5 0 195891.3 0 252391 55573.55 252391 124127 252391 192680.4 195891.3 248254 126195.5 248254 56499.65 248254 0 192680.4 0 124127Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M849.8866 263.4649C849.8866 268.8628 854.3354 273.2386 859.8233 273.2386 865.3111 273.2386 869.7599 268.8628 869.7599 263.4649 869.7599 258.067 865.3111 253.6911 859.8233 253.6911 854.3354 253.6911 849.8866 258.067 849.8866 263.4649Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,318.53556,139.57566)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 124127C0 55573.55 56499.65 0 126195.5 0 195891.3 0 252391 55573.55 252391 124127 252391 192680.4 195891.3 248254 126195.5 248254 56499.65 248254 0 192680.4 0 124127Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M872.3661 262.9647C872.3661 268.3626 876.8148 272.7385 882.3027 272.7385 887.7906 272.7385 892.2394 268.3626 892.2394 262.9647 892.2394 257.5668 887.7906 253.1909 882.3027 253.1909 876.8148 253.1909 872.3661 257.5668 872.3661 262.9647Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,327.5033,139.77516)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 124127C0 55573.55 56499.65 0 126195.5 0 195891.3 0 252391 55573.55 252391 124127 252391 192680.4 195891.3 248254 126195.5 248254 56499.65 248254 0 192680.4 0 124127Z'})
    x16 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 292.78147 483.08576)', 'font-size': '75', 'font-family': F['f01']})
    S(x16, 't0006', x='0 51.562505', y='-3541', n=2)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M645.1602 457.3371 645.8335 484.9288 644.8338 484.9532 644.1605 457.3615ZM648.3083 483.8681 645.4556 489.9395 642.3101 484.0145Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M830.5789 457.7497 830.7276 482.4385 829.7277 482.4445 829.5789 457.7558ZM833.2216 481.4235 830.2578 487.4414 827.2217 481.4596Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M608.4473 490.111H681.04476V516.5001H608.4473Z', 'fill': P['c08']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,222.2182,42.53134)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H921986V335142H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M793.9591 487.4414H866.5564V513.8306H793.9591Z', 'fill': P['c08']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,296.22444,43.596284)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H921986V335142H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M644.5979 516.5415 730.8288 542.1525 730.5441 543.1111 644.3132 517.5001ZM730.582 539.4713 735.4795 544.0554 728.8737 545.2229Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M830.2516 513.4331 740.0935 542.0654 740.3962 543.0185 830.5543 514.3862ZM740.29 539.38 735.4795 544.0554 742.1061 545.0986Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M735.9795 569.4813 735.9796 591.1391H734.9796L734.9795 569.4813ZM738.4796 590.1391 735.4796 596.1391 732.4796 590.1391Z'})
    x17 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 263.1379 346.9389)', 'font-size': '83.33333', 'font-family': F['f03']})
    S(x17, 't0007', x='0 41.666666 97.4 148.44167', y='-3541', n=4)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M614.4095 229.5214 614.5477 244.95 613.5478 244.959 613.4095 229.5304ZM617.0387 243.9277 614.0926 249.9543 611.0389 243.9814Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M735.3738 229.2539 735.401 245.1825 734.401 245.1842 734.3738 229.2556ZM737.8993 244.1782 734.9095 250.1833 731.8993 244.1884Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M859.3203 228.7892 859.1503 244.5565 860.1503 244.5673 860.3203 228.8ZM856.6612 243.5296 859.5964 249.5616 862.6609 243.5943Z'})
    x18 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 206.97097 504.245)', 'font-size': '75', 'font-family': F['f02']})
    S(x18, 't0008', x='0', y='-3541', n=1)
    x19 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 238.45618 504.34077)', 'font-size': '75', 'font-family': F['f02']})
    S(x19, 't0009', x='0', y='-3541', n=1)
    x20 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 223.43264 388.7787)', 'font-size': '75', 'font-family': F['f02']})
    S(x20, 't0010', x='0 54.165006 91.66501 112.500019 150.00002 187.50002 208.33502 227.08502', y='-3541', n=8)
    x21 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 297.99623 389.54463)', 'font-size': '75', 'font-family': F['f02']})
    S(x21, 't0011', x='0 54.165006 91.66501 112.500019 150.00002 187.50002 208.33502 227.08502', y='-3541', n=8)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M734.3543 338.1125 649.2093 368.1493 649.542 369.0924 734.687 339.0556ZM649.3205 365.4591 644.6603 370.2843 651.3166 371.1173Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M734.6799 338.1101 825.4985 368.6215 825.1801 369.5694 734.3614 339.058ZM825.3467 365.9331 830.0789 370.6877 823.4359 371.6207Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M580.7009 370.2842 602.4672 457.3493H686.8534L708.6196 370.2842Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,211.14933,66.12837)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 1105726 276432.4 0H1348137L1624568 1105726Z'})
    x22 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 221.40557 426.98023)', 'font-size': '75', 'font-family': F['f02']})
    S(x22, 't0012', x='0 54.165006 87.49501 108.33002 162.49503 199.99503 224.99254 262.49256 281.24256', y='-3541', n=9)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M766.1195 370.6877 787.8859 457.7528H872.2721L894.0383 370.6877Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,285.11836,65.96741)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 1105726 276432.4 0H1348137L1624568 1105726Z'})
    x23 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 295.37458 426.78877)', 'font-size': '75', 'font-family': F['f02']})
    S(x23, 't0013', x='0 54.165006 87.49501 108.33002 162.49503 199.99503 224.99254 262.49256 281.24256', y='-3541', n=9)
    E(g10, 'path', {'transform': 'matrix(-.00003141175,-0,0,.00003141175,241.948,123.18948)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-dasharray': '38100,28575', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0 3531084 441975'})
    x24 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 254.68277 504.245)', 'font-size': '75', 'font-family': F['f02']})
    S(x24, 't0014', x='0', y='-3541', n=1)
    x25 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 264.4683 504.628)', 'font-size': '75', 'font-family': F['f02']})
    S(x25, 't0015', x='0', y='-3541', n=1)
    x26 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 285.98466 504.72373)', 'font-size': '75', 'font-family': F['f02']})
    S(x26, 't0016', x='0', y='-3541', n=1)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M687.6053 565.3269C687.6053 567.6213 689.4653 569.4813 691.7597 569.4813H779.1993C781.4937 569.4813 783.3538 567.6213 783.3538 565.3269V548.7098C783.3538 546.4154 781.4937 544.5554 779.1993 544.5554H691.7597C689.4653 544.5554 687.6053 546.4154 687.6053 548.7098Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,253.79669,21.395539)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 52761.55C0 23622.15 23622.09 0 52761.41 0H1163245C1192384 0 1216006 23622.15 1216006 52761.55V263798.4C1216006 292937.8 1192384 316560 1163245 316560H52761.41C23622.09 316560 0 292937.8 0 263798.4Z'})
    x27 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 263.12138 367.90669)', 'font-size': '75', 'font-family': F['f02']})
    S(x27, 't0017', x='0 41.670007 79.170009 108.33751 129.17252 166.67252', y='-3541', n=6)
    E(g10, 'path', {'transform': 'matrix(-.00003141175,-0,0,-.00003141175,244.19559,113.7832)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-dasharray': '38100,28575', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0 3602637 337549'})
    E(g10, 'path', {'transform': 'matrix(-.00003141175,-0,0,.00003141175,386.52778,6.596298)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-dasharray': '38100,28575', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0 3013606 471137'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M653.2372 334.141C653.2372 336.5948 655.2264 338.584 657.6802 338.584H811.361C813.8149 338.584 815.8041 336.5948 815.8041 334.141V316.3693C815.8041 313.9155 813.8149 311.9262 811.361 311.9262H657.6802C655.2264 311.9262 653.2372 313.9155 653.2372 316.3693Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,240.08621,113.507419)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 56426.8C0 25263.14 25263.02 0 56426.53 0H2008173C2039337 0 2064600 25263.14 2064600 56426.8V282127.2C2064600 313290.9 2039337 338554 2008173 338554H56426.53C25263.02 338554 0 313290.9 0 282127.2Z'})
    x28 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 247.47977 460.29887)', 'font-size': '75', 'font-family': F['f02']})
    S(x28, 't0018', x='0 41.670007 75.00001 108.33001 129.16501 166.66501 191.66252 224.99253 243.74253 285.41255 318.74253 339.5775 372.9075 406.23753 427.0725 447.9075 485.4075', y='-3541', n=17)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M614.2326 276.2805 731.7811 310.6054 731.5008 311.5653 613.9523 277.2404ZM731.2415 308.8852 734.5206 311.9262 730.1203 312.7249Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M734.4095 276.9838 734.0541 308.9209 735.054 308.932 735.4094 276.995ZM732.5653 307.9042 734.5206 311.9263 736.565 307.9488Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M859.4598 275.8867 737.2698 310.6249 737.5432 311.5868 859.7333 276.8486ZM737.8213 308.9086 734.5206 311.9263 738.9151 312.7562Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M56.52984 552.743C56.52984 566.4056 67.60558 577.4814 81.26819 577.4814H355.1276C368.7902 577.4814 379.866 566.4056 379.866 552.743V276.1598C379.866 262.4972 368.7902 251.4214 355.1276 251.4214H81.26819C67.60558 251.4214 56.52984 262.4972 56.52984 276.1598Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,2.0417405,18.204087)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-dasharray': '101600,38100', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 314176.9C0 140661.8 140661.8 0 314177 0H3792192C3965707 0 4106369 140661.8 4106369 314176.9V3826784C4106369 4000299 3965707 4140961 3792192 4140961H314177C140661.8 4140961 0 4000299 0 3826784Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M84.45147 311.3166C81.36295 311.3166 78.85921 313.8204 78.85921 316.9089V339.2765C78.85921 342.365 81.36295 344.8687 84.45147 344.8687H352.529C355.6175 344.8687 358.1212 342.365 358.1212 339.2765V316.9089C358.1212 313.8204 355.6175 311.3166 352.529 311.3166Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(0,-.00003141175,.00003141175,0,10.949596,124.3852)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-dasharray': '76200,28575', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 71021.77C0 31797.53 31797.59 0 71021.9 0H355090.1C394314.4 0 426112 31797.53 426112 71021.77V3475606C426112 3514830 394314.4 3546628 355090.1 3546628H71021.9C31797.59 3546628 0 3514830 0 3475606Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M88.04779 474.5072C88.04779 479.1968 92.18343 482.9986 97.285 482.9986 102.3866 482.9986 106.5222 479.1968 106.5222 474.5072 106.5222 469.8175 102.3866 466.0157 97.285 466.0157 92.18343 466.0157 88.04779 469.8175 88.04779 474.5072Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,14.615196,55.896104)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M119.8857 385.034H203.8681V408.6933H119.8857Z', 'fill': P['c01']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,27.316296,85.53871)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H1066577V300474H0Z'})
    x29 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 45.23563 426.59727)', 'font-size': '75', 'font-family': F['f01']})
    S(x29, 't0019', x='0', y='-3541', n=1)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M124.4111 396.518C124.4111 401.2077 128.5467 405.0095 133.6483 405.0095 138.7499 405.0095 142.8855 401.2077 142.8855 396.518 142.8855 391.8284 138.7499 388.0266 133.6483 388.0266 128.5467 388.0266 124.4111 391.8284 124.4111 396.518Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,29.121613,87.0083)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M145.411 396.518C145.411 401.2077 149.5467 405.0095 154.6482 405.0095 159.7498 405.0095 163.8854 401.2077 163.8854 396.518 163.8854 391.8284 159.7498 388.0266 154.6482 388.0266 149.5467 388.0266 145.411 391.8284 145.411 396.518Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,37.499105,87.0083)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M179.996 396.8636C179.996 401.5533 184.1316 405.355 189.2332 405.355 194.3348 405.355 198.4704 401.5533 198.4704 396.8636 198.4704 392.1739 194.3348 388.3722 189.2332 388.3722 184.1316 388.3722 179.996 392.1739 179.996 396.8636Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,51.2961,86.87045)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M152.8911 474.6707C152.8911 479.3604 157.0267 483.1621 162.1283 483.1621 167.2299 483.1621 171.3655 479.3604 171.3655 474.6707 171.3655 469.9811 167.2299 466.1793 162.1283 466.1793 157.0267 466.1793 152.8911 469.9811 152.8911 474.6707Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,40.48314,55.83087)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    x30 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 42.720659 399.78919)', 'font-size': '66.66666', 'font-family': F['f04']})
    S(x30, 't0020', x='0', y='-3541', n=1)
    x31 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 17.47496 399.11897)', 'font-size': '66.66666', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x31, 't0021', x='0', y='-3541', n=1)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M91.52472 316.2213H159.8581V339.8807H91.52472Z', 'fill': P['c01']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,16.00225,112.99013)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H867834V300474H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M96.05047 327.7054C96.05047 332.3951 100.1861 336.1969 105.2877 336.1969 110.3892 336.1969 114.5249 332.3951 114.5249 327.7054 114.5249 323.0158 110.3892 319.214 105.2877 319.214 100.1861 319.214 96.05047 323.0158 96.05047 327.7054Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,17.807705,114.4597)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M117.0504 327.7054C117.0504 332.3951 121.186 336.1969 126.2876 336.1969 131.3892 336.1969 135.5248 332.3951 135.5248 327.7054 135.5248 323.0158 131.3892 319.214 126.2876 319.214 121.186 319.214 117.0504 323.0158 117.0504 327.7054Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,26.185208,114.4597)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M138.0503 327.7054C138.0503 332.3951 142.186 336.1969 147.2875 336.1969 152.3891 336.1969 156.5247 332.3951 156.5247 327.7054 156.5247 323.0158 152.3891 319.214 147.2875 319.214 142.186 319.214 138.0503 323.0158 138.0503 327.7054Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,34.5627,114.4597)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M164.7401 316.2213H233.07349V339.8807H164.7401Z', 'fill': P['c01']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,45.210065,112.99013)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H867834V300474H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M169.266 327.7054C169.266 332.3951 173.4016 336.1969 178.5032 336.1969 183.6048 336.1969 187.7404 332.3951 187.7404 327.7054 187.7404 323.0158 183.6048 319.214 178.5032 319.214 173.4016 319.214 169.266 323.0158 169.266 327.7054Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,47.015584,114.4597)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M190.2659 327.7054C190.2659 332.3951 194.4015 336.1969 199.5031 336.1969 204.6047 336.1969 208.7403 332.3951 208.7403 327.7054 208.7403 323.0158 204.6047 319.214 199.5031 319.214 194.4015 319.214 190.2659 323.0158 190.2659 327.7054Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,55.39307,114.4597)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M211.2658 327.7054C211.2658 332.3951 215.4015 336.1969 220.503 336.1969 225.6046 336.1969 229.7402 332.3951 229.7402 327.7054 229.7402 323.0158 225.6046 319.214 220.503 319.214 215.4015 319.214 211.2658 323.0158 211.2658 327.7054Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,63.770559,114.4597)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M276.0929 316.2213H344.4263V339.8807H276.0929Z', 'fill': P['c01']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,89.632038,112.99013)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H867834V300474H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M280.6187 327.7054C280.6187 332.3951 284.7544 336.1969 289.8559 336.1969 294.9575 336.1969 299.0931 332.3951 299.0931 327.7054 299.0931 323.0158 294.9575 319.214 289.8559 319.214 284.7544 319.214 280.6187 323.0158 280.6187 327.7054Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,91.437519,114.4597)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M301.6186 327.7054C301.6186 332.3951 305.7543 336.1969 310.8559 336.1969 315.9574 336.1969 320.0931 332.3951 320.0931 327.7054 320.0931 323.0158 315.9574 319.214 310.8559 319.214 305.7543 319.214 301.6186 323.0158 301.6186 327.7054Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,99.815,114.4597)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M322.6186 327.7054C322.6186 332.3951 326.7542 336.1969 331.8558 336.1969 336.9574 336.1969 341.093 332.3951 341.093 327.7054 341.093 323.0158 336.9574 319.214 331.8558 319.214 326.7542 319.214 322.6186 323.0158 322.6186 327.7054Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,108.192539,114.4597)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    x32 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 79.32269 457.61805)', 'font-size': '75', 'font-family': F['f01']})
    S(x32, 't0022', x='0', y='-3541', n=1)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M267.5336 475.1457C267.5336 479.8354 271.6692 483.6371 276.7708 483.6371 281.8724 483.6371 286.008 479.8354 286.008 475.1457 286.008 470.456 281.8724 466.6543 276.7708 466.6543 271.6692 466.6543 267.5336 470.456 267.5336 475.1457Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,86.21747,55.641389)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M235.9575 445.9947C235.9575 447.9499 237.5425 449.5349 239.4977 449.5349H314.1736C316.1288 449.5349 317.7138 447.9499 317.7138 445.9947V431.8345C317.7138 429.8793 316.1288 428.2943 314.1736 428.2943H239.4977C237.5425 428.2943 235.9575 429.8793 235.9575 431.8345Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,73.62082,69.24577)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 44960.47C0 20129.49 20129.41 0 44960.29 0H993344.7C1018176 0 1038305 20129.49 1038305 44960.47V224795.5C1038305 249626.5 1018176 269756 993344.7 269756H44960.29C20129.41 269756 0 249626.5 0 224795.5Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M276.3357 449.533 276.2898 461.6524 277.2898 461.6562 277.3357 449.5368ZM273.7936 460.643 276.7709 466.6543 279.7935 460.6657Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M277.2709 409.1732 277.3187 423.2926 276.3187 423.296 276.2709 409.1766ZM279.8153 422.2841 276.8357 428.2943 273.8153 422.3045Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M234.7796 385.5155H318.762V409.1749H234.7796Z', 'fill': P['c01']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,73.150928,85.34659)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H1066577V300474H0Z'})
    x33 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 91.07025 426.40577)', 'font-size': '75', 'font-family': F['f01']})
    S(x33, 't0023', x='0', y='-3541', n=1)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M239.305 396.9996C239.305 401.6893 243.4407 405.491 248.5422 405.491 253.6438 405.491 257.7794 401.6893 257.7794 396.9996 257.7794 392.3099 253.6438 388.5082 248.5422 388.5082 243.4407 388.5082 239.305 392.3099 239.305 396.9996Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,74.95624,86.81621)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M260.305 396.9996C260.305 401.6893 264.4406 405.491 269.5422 405.491 274.6437 405.491 278.7794 401.6893 278.7794 396.9996 278.7794 392.3099 274.6437 388.5082 269.5422 388.5082 264.4406 388.5082 260.305 392.3099 260.305 396.9996Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,83.33377,86.81621)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M294.8898 397.3452C294.8898 402.0349 299.0255 405.8366 304.127 405.8366 309.2286 405.8366 313.3642 402.0349 313.3642 397.3452 313.3642 392.6555 309.2286 388.8538 304.127 388.8538 299.0255 388.8538 294.8898 392.6555 294.8898 397.3452Z', 'fill': P['c18'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,97.13068,86.67833)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M327.1205 474.8936C327.1205 479.5832 331.2562 483.385 336.3578 483.385 341.4593 483.385 345.595 479.5832 345.595 474.8936 345.595 470.2039 341.4593 466.4021 336.3578 466.4021 331.2562 466.4021 327.1205 470.2039 327.1205 474.8936Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,109.98848,55.741945)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    x34 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 83.22095 414.53364)', 'font-size': '66.66666', 'font-family': F['f06']})
    S(x34, 't0024', x='0 59.37333 100.01333', y='-3541', n=3)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M336.8576 346.399V461.9627H335.8576V346.399ZM339.3576 460.9628 336.3576 466.9628 333.3576 460.9628Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M152.8893 475.1705 111.5204 475.0246 111.5239 474.0246 152.8929 474.1705ZM112.5116 477.5281 106.5222 474.5069 112.5327 471.5281Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M286.0108 475.6457 322.1235 475.4242 322.1174 474.4242 286.0047 474.6457ZM321.1389 477.9303 327.1204 474.8935 321.1021 471.9304Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M97.78488 344.8687 97.78503 461.0157H96.78503L96.78488 344.8687ZM100.285 460.0157 97.28504 466.0157 94.28503 460.0157Z'})
    x35 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 88.24571 399.31047)', 'font-size': '66.66666', 'font-family': F['f04']})
    S(x35, 't0025', x='0', y='-3541', n=1)
    x36 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 112.8488 398.736)', 'font-size': '66.66666', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x36, 't0026', x='0', y='-3541', n=1)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M96.78504 482.9986 96.78484 507.8069H97.78484L97.78504 482.9986ZM94.28485 506.8069 97.2848 512.8069 100.2849 506.807Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M336.8578 483.385 336.8579 506.2485H335.8579L335.8578 483.385ZM339.3579 505.2485 336.3579 511.2485 333.3579 505.2485Z'})
    x37 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 6.459137 378.91716)', 'font-size': '75', 'font-family': F['f02']})
    S(x37, 't0027', x='0 41.670007 62.50501 87.50251 120.83251 154.1625 212.49752 231.24752', y='-3541', n=8)
    x38 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 98.92462 379.97035)', 'font-size': '75', 'font-family': F['f02']})
    S(x38, 't0028', x='0 41.670007 62.50501 87.50251 120.83251 154.1625 212.49752 231.24752', y='-3541', n=8)
    x39 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 26.85661 441.72468)', 'font-size': '75', 'font-family': F['f02']})
    S(x39, 't0029', x='0 37.5 66.6675 99.997509', y='-3541', n=4)
    x40 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 40.619695 441.72468)', 'font-size': '75', 'font-family': F['f02']})
    S(x40, 't0030', x='0 24.9975 58.3275 91.6575 112.49251 149.99251 174.99002 208.32003', y='-3541', n=8)
    x41 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 72.29553 441.82044)', 'font-size': '75', 'font-family': F['f02']})
    S(x41, 't0031', x='0 20.835003 41.670007 75.00001 133.335 152.085 177.08252 210.41252 243.74253 264.5775 302.0775 327.075 360.405', y='-3541', n=13)
    x42 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 15.621395 476.9582)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x42, 't0032', x='0 41.670007 66.6675 98.64751 131.97751 169.47751', y='-3541', n=6)
    x43 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 37.83181 476.9582)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x43, 't0033', x='0', y='-3541', n=1)
    x44 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 40.22539 476.9582)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x44, 't0034', x='0 41.670003 83.340007 116.685 150.03 170.85 195.87001 216.69002', y='-3541', n=8)
    x45 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 65.956378 476.9582)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x45, 't0035', x='0 45.8325 79.162509 116.662509 141.66002 183.33002 215.31002 248.64002 267.39 309.06004 342.39006 363.22505 396.55503 429.88505 454.88255 475.71754 513.2175 554.8875', y='-3541', n=18)
    x46 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 174.90904 504.81947)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x46, 't0036', x='0 29.167504 70.86 112.552509 154.24501', y='-3541', n=5)
    x47 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 164.42053 485.28785)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x47, 't0037', x='0 50.002508 112.530017 154.20752 187.56002 229.23752 270.91505 291.74256 333.42005', y='-3541', n=9)
    x48 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 171.7322 456.75639)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x48, 't0038', x='0 45.8325 79.162509 116.662509 141.66002 183.33002 215.31002', y='-3541', n=7)
    x49 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 169.87319 465.56477)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x49, 't0039', x='0 41.670007 75.00001 95.83501 129.16501 162.49501 187.49253 208.32753 245.82753', y='-3541', n=9)
    x50 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 175.76346 403.6189)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x50, 't0040', x='0 44.437505 98.62501', y='-3541', n=3)
    x51 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 188.79451 403.6189)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x51, 't0041', x='0', y='-3541', n=1)
    x52 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 172.37056 412.33155)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x52, 't0042', x='0 41.670007 66.6675 98.64751 131.97751 169.47751', y='-3541', n=6)
    x53 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 171.5727 421.1399)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x53, 't0043', x='0 45.8325 79.162509 116.662509 141.66002 183.33002 215.31002', y='-3541', n=7)
    x54 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 166.32279 429.46955)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x54, 't0044', x='0 29.167504 70.83751 95.83501 129.16501 162.49501 199.99501 233.32501 258.3225 279.1575 316.6575', y='-3541', n=11)
    x55 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 173.37491 375.37464)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x55, 't0045', x='0 45.8325 87.5025 116.670009 137.505 175.005', y='-3541', n=6)
    x56 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 173.48889 349.42826)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x56, 't0046', x='0 58.335008 100.02001 125.05501 166.74002 208.42502', y='-3541', n=6)
    E(g10, 'path', {'transform': 'matrix(-.00003141175,-0,0,.00003141175,198.3744,154.28832)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-dasharray': '101600,38100', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 1019284 1'})
    E(g10, 'path', {'transform': 'matrix(-.00003141175,-0,0,.00003141175,198.69228,134.48429)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-dasharray': '101600,38100', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 1019284 1'})
    E(g10, 'path', {'transform': 'matrix(-.00003141175,-0,0,.00003141175,199.42647,103.18019)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-dasharray': '101600,38100', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 1019284 1'})
    E(g10, 'path', {'transform': 'matrix(-.00003141175,-0,0,.00003141175,198.99979,47.63629)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-dasharray': '101600,38100', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 1019284 1'})
    E(g10, 'path', {'transform': 'matrix(-.00003141175,-0,0,.00003141175,198.99979,19.931519)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-dasharray': '101600,38100', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 1019284 1'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M121.1002 445.9948C121.1002 447.95 122.6852 449.535 124.6404 449.535H199.3163C201.2715 449.535 202.8565 447.95 202.8565 445.9948V431.8345C202.8565 429.8793 201.2715 428.2943 199.3163 428.2943H124.6404C122.6852 428.2943 121.1002 429.8793 121.1002 431.8345Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,27.800797,69.24573)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 44960.47C0 20129.49 20129.41 0 44960.29 0H993344.7C1018176 0 1038305 20129.49 1038305 44960.47V224795.5C1038305 249626.5 1018176 269756 993344.7 269756H44960.29C20129.41 269756 0 249626.5 0 224795.5Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M162.3769 408.6907 162.4525 423.2918 161.4525 423.297 161.3769 408.6959ZM164.9473 422.2789 161.9784 428.2944 158.9474 422.31Z'})
    x57 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 38.303709 414.7251)', 'font-size': '66.66666', 'font-family': F['f06']})
    S(x57, 't0047', x='0 59.37333 100.01333', y='-3541', n=3)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M162.4784 449.5305 162.5833 461.175 161.5833 461.184 161.4784 449.5395ZM165.0742 460.1525 162.1283 466.1793 159.0744 460.2066Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M993.7705 577.0923C993.7705 594.8566 1008.171 609.2573 1025.936 609.2573H1278.16C1295.924 609.2573 1310.325 594.8566 1310.325 577.0923V267.7082C1310.325 249.9439 1295.924 235.5432 1278.16 235.5432H1025.936C1008.171 235.5432 993.7705 249.9439 993.7705 267.7082Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,375.93519,5.52771)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-dasharray': '101600,38100', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 408495.5C0 182889.7 182889.8 0 408495.7 0H3611741C3837347 0 4020237 182889.7 4020237 408495.5V4337674C4020237 4563280 3837347 4746170 3611741 4746170H408495.7C182889.8 4746170 0 4563280 0 4337674Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1013.13 321.2135H1046.694V344.8728H1013.13Z', 'fill': P['c19']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,383.65827,110.99863)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H426261V300474H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1052.132 321.2135H1085.6959V344.8728H1052.132Z', 'fill': P['c19']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,399.21733,110.99863)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H426261V300474H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1109.828 321.2135H1143.392V344.8728H1109.828Z', 'fill': P['c19']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,422.234,110.99863)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H426261V300474H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1162.971 321.3281H1196.5349V344.9875H1162.971Z', 'fill': P['c20']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,443.4343,110.952869)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H426261V300474H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1201.973 321.3281H1235.537V344.9875H1201.973Z', 'fill': P['c20']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,458.9934,110.952869)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H426261V300474H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1259.669 321.3281H1293.2329V344.9875H1259.669Z', 'fill': P['c20']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,482.01005,110.952869)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H426261V300474H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1030.163 376.5777C1030.163 378.5329 1031.748 380.1179 1033.703 380.1179H1082.132C1084.087 380.1179 1085.672 378.5329 1085.672 376.5777V362.4175C1085.672 360.4623 1084.087 358.8773 1082.132 358.8773H1033.703C1031.748 358.8773 1030.163 360.4623 1030.163 362.4175Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,390.45323,96.93829)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 44960.49C0 20129.5 20129.49 0 44960.47 0H660011.5C684842.5 0 704972 20129.5 704972 44960.49V224795.5C704972 249626.5 684842.5 269756 660011.5 269756H44960.47C20129.49 269756 0 249626.5 0 224795.5Z'})
    x58 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 397.1369 442.68214)', 'font-size': '75', 'font-family': F['f02']})
    S(x58, 't0048', x='0 50.002508', y='-3541', n=2)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1030.08 344.5374 1055.402 357.2001 1055.066 357.8709 1029.745 345.2082ZM1055.234 355.2994 1057.917 358.8773 1053.445 358.877Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1179.71 344.6149 1060.855 358.1649 1060.94 358.9101 1179.795 345.3601ZM1061.665 356.4371 1057.917 358.8773 1062.118 360.4113Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1099.905 376.6947C1099.905 378.6499 1101.489 380.2349 1103.445 380.2349H1154.441C1156.396 380.2349 1157.981 378.6499 1157.981 376.6947V362.5344C1157.981 360.5793 1156.396 358.9943 1154.441 358.9943H1103.445C1101.489 358.9943 1099.905 360.5793 1099.905 362.5344Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,418.27543,96.89162)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 44960.14C0 20129.34 20129.33 0 44960.11 0H692611.9C717442.7 0 737572 20129.34 737572 44960.14V224795.9C737572 249626.7 717442.7 269756 692611.9 269756H44960.11C20129.33 269756 0 249626.7 0 224795.9Z'})
    x59 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 425.4713 442.58638)', 'font-size': '75', 'font-family': F['f02']})
    S(x59, 't0049', x='0 50.002508', y='-3541', n=2)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1069 344.5078 1126.108 357.9423 1125.937 358.6723 1068.828 345.2379ZM1125.507 356.1314 1128.943 358.9943 1124.591 360.0251Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1218.697 344.617 1131.849 358.1615 1131.965 358.9025 1218.812 345.358ZM1132.587 356.4018 1128.943 358.9943 1133.203 360.354Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1215.989 375.2884C1215.989 377.2435 1217.574 378.8285 1219.529 378.8285H1268.78C1270.735 378.8285 1272.32 377.2435 1272.32 375.2884V361.128C1272.32 359.1729 1270.735 357.5879 1268.78 357.5879H1219.529C1217.574 357.5879 1215.989 359.1729 1215.989 361.128Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,464.5848,97.45268)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 44959.86C0 20129.21 20129.17 0 44959.76 0H670453.2C695283.8 0 715413 20129.21 715413 44959.86V224796.2C715413 249626.8 695283.8 269756 670453.2 269756H44959.76C20129.17 269756 0 249626.8 0 224796.2Z'})
    x60 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 471.43247 443.16084)', 'font-size': '75', 'font-family': F['f02']})
    S(x60, 't0050', x='0 50.002508', y='-3541', n=2)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1126.651 344.5 1241.212 356.8924 1241.132 357.6381 1126.57 345.2457ZM1240.393 355.1693 1244.154 357.5879 1239.963 359.1461Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1276.315 344.6382 1246.813 356.1481 1247.086 356.8468 1276.587 345.3369ZM1247.154 354.2708 1244.155 357.5879 1248.608 357.9973Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1057.963 379.7457 1149.138 390.9474 1149.047 391.6918 1057.872 380.4901ZM1148.344 389.2126 1152.07 391.6855 1147.856 393.1828Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1129.109 379.8988 1149.548 390.0183 1149.215 390.6904 1128.776 380.571ZM1149.373 388.1183 1152.07 391.6855 1147.598 391.703Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1244.108 379.8628 1155.001 390.9431 1155.093 391.6874 1244.201 380.607ZM1155.793 389.2071 1152.07 391.6855 1156.286 393.1766Z'})
    x61 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 414.46287 455.79896)', 'font-size': '66.66666', 'font-family': F['f06']})
    S(x61, 't0051', x='0', y='-3541', n=1)
    x62 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 474.27763 454.74577)', 'font-size': '66.66666', 'font-family': F['f06']})
    S(x62, 't0052', x='0', y='-3541', n=1)
    x63 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 448.3304 440.6715)', 'font-size': '66.66666', 'font-family': F['f06']})
    S(x63, 't0053', x='0', y='-3541', n=1)
    x64 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 408.1003 475.13908)', 'font-size': '100', 'font-family': F['f08']})
    S(x64, 't0054', x='0', y='-3541', n=1)
    x65 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 412.96525 477.1497)', 'font-size': '75', 'font-family': F['f09']})
    S(x65, 't0055', x='0', y='-3541', n=1)
    x66 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 384.0604 456.3734)', 'font-size': '100', 'font-family': F['f08']})
    S(x66, 't0056', x='0', y='-3541', n=1)
    x67 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 388.92533 458.28828)', 'font-size': '75', 'font-family': F['f09']})
    S(x67, 't0057', x='0 42.187505', y='-3541', n=2)
    x68 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 399.48899 456.3734)', 'font-size': '100', 'font-family': F['f08']})
    S(x68, 't0058', x='0', y='-3541', n=1)
    x69 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 404.35398 458.28828)', 'font-size': '75', 'font-family': F['f09']})
    S(x69, 't0059', x='0 42.187505', y='-3541', n=2)
    x70 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 422.57786 456.94789)', 'font-size': '100', 'font-family': F['f08']})
    S(x70, 't0060', x='0', y='-3541', n=1)
    x71 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 427.44285 458.86274)', 'font-size': '75', 'font-family': F['f09']})
    S(x71, 't0061', x='0 42.187505', y='-3541', n=2)
    x72 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 443.98927 456.75639)', 'font-size': '100', 'font-family': F['f08']})
    S(x72, 't0062', x='0', y='-3541', n=1)
    x73 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 449.07563 458.67127)', 'font-size': '75', 'font-family': F['f09']})
    S(x73, 't0063', x='0 42.187505', y='-3541', n=2)
    x74 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 459.34886 456.8521)', 'font-size': '100', 'font-family': F['f08']})
    S(x74, 't0064', x='0', y='-3541', n=1)
    x75 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 464.4352 458.76698)', 'font-size': '75', 'font-family': F['f09']})
    S(x75, 't0065', x='0 42.187505', y='-3541', n=2)
    x76 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 481.9734 456.8521)', 'font-size': '100', 'font-family': F['f08']})
    S(x76, 't0066', x='0', y='-3541', n=1)
    x77 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 487.05973 458.76698)', 'font-size': '75', 'font-family': F['f09']})
    S(x77, 't0067', x='0 42.187505', y='-3541', n=2)
    E(g10, 'path', {'transform': 'matrix(0,-.00003141175,.00003141175,0,390.59767,123.60837)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M98557 1274743C71340.85 1274743 49277.8 1203572 49277.8 1115778L49279.2 825872.9C49279.2 738078.8 27216.15 666907.8 0 666907.8 27216.15 666907.8 49279.2 595736.7 49279.2 507942.7V158965.1C49279.2 71171.09 71342.24 0 98558.39 0'})
    x78 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 413.37696 467.9583)', 'font-size': '75', 'font-family': F['f02']})
    S(x78, 't0068', x='0 50.002508 87.5025 125.0025 162.5025 200.0025 220.83751 258.33753', y='-3541', n=8)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1083.295 299.5157 1083.387 310.689 1082.637 310.6953 1082.545 299.5219ZM1085.004 309.6756 1083.037 313.692 1081.004 309.7088Z'})
    x79 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 466.80207 475.33058)', 'font-size': '100', 'font-family': F['f08']})
    S(x79, 't0069', x='0', y='-3541', n=1)
    x80 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 471.88844 477.24543)', 'font-size': '75', 'font-family': F['f09']})
    S(x80, 't0070', x='0', y='-3541', n=1)
    E(g10, 'path', {'transform': 'matrix(0,-.00003141175,.00003141175,0,449.40989,123.76251)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M98557 1274743C71340.85 1274743 49277.8 1203572 49277.8 1115778L49279.2 825872.9C49279.2 738078.8 27216.15 666907.8 0 666907.8 27216.15 666907.8 49279.2 595736.7 49279.2 507942.7V158965.1C49279.2 71171.09 71342.24 0 98558.39 0'})
    x81 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 471.8888 468.7243)', 'font-size': '75', 'font-family': F['f02']})
    S(x81, 't0071', x='0 50.002508 87.5025 125.0025 162.5025 200.0025 220.83751 258.33753', y='-3541', n=8)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1230.72 298.7011 1230.813 309.8745 1230.063 309.8807 1229.97 298.7074ZM1232.43 308.861 1230.463 312.8775 1228.43 308.8942Z'})
    x82 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 398.30143 486.43678)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x82, 't0072', x='0 70.83 112.48501 133.29001 158.29502', y='-3541', n=5)
    x83 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 415.4554 486.43678)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x83, 't0073', x='0', y='-3541', n=1)
    x84 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 417.84898 486.43678)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x84, 't0074', x='0 58.335008 91.66501 129.16501 170.83502 189.58502 239.58753 260.42253 281.2575 302.0925 343.7625 377.0925 414.5925 446.5725 465.3225 511.15504 552.825 581.9925 602.82748 640.32748', y='-3541', n=20)
    x85 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 411.54948 393.1829)', 'font-size': '100', 'font-family': F['f08']})
    S(x85, 't0075', x='0', y='-3541', n=1)
    x86 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 416.4144 395.09776)', 'font-size': '75', 'font-family': F['f09']})
    S(x86, 't0076', x='0', y='-3541', n=1)
    x87 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 460.57316 393.08717)', 'font-size': '100', 'font-family': F['f08']})
    S(x87, 't0077', x='0', y='-3541', n=1)
    x88 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 465.65953 395.002)', 'font-size': '75', 'font-family': F['f09']})
    S(x88, 't0078', x='0', y='-3541', n=1)
    x89 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 399.01747 372.02363)', 'font-size': '100', 'font-family': F['f08']})
    S(x89, 't0079', x='0', y='-3541', n=1)
    x90 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 406.22615 374.03425)', 'font-size': '75', 'font-family': F['f09']})
    S(x90, 't0080', x='0', y='-3541', n=1)
    x91 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 444.32038 369.5343)', 'font-size': '100', 'font-family': F['f08']})
    S(x91, 't0081', x='0', y='-3541', n=1)
    x92 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 452.30497 371.54493)', 'font-size': '75', 'font-family': F['f09']})
    S(x92, 't0082', x='0', y='-3541', n=1)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1070.544 507.6692H1118.8309V531.3286H1070.544Z', 'fill': P['c01']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,406.5624,36.6158)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H613237V300474H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1075.07 519.1533C1075.07 523.843 1079.206 527.6447 1084.307 527.6447 1089.409 527.6447 1093.545 523.843 1093.545 519.1533 1093.545 514.4636 1089.409 510.6619 1084.307 510.6619 1079.206 510.6619 1075.07 514.4636 1075.07 519.1533Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,408.36796,38.08542)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1096.07 519.1533C1096.07 523.843 1100.206 527.6447 1105.307 527.6447 1110.409 527.6447 1114.544 523.843 1114.544 519.1533 1114.544 514.4636 1110.409 510.6619 1105.307 510.6619 1100.206 510.6619 1096.07 514.4636 1096.07 519.1533Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,416.74549,38.08542)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1189.345 507.6694H1237.132V531.3288H1189.345Z', 'fill': P['c01']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,453.9557,36.615739)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H606891V300474H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1193.871 519.1536C1193.871 523.8432 1198.006 527.645 1203.108 527.645 1208.21 527.645 1212.345 523.8432 1212.345 519.1536 1212.345 514.4639 1208.21 510.6621 1203.108 510.6621 1198.006 510.6621 1193.871 514.4639 1193.871 519.1536Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,455.76127,38.085298)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1214.871 519.1536C1214.871 523.8432 1219.006 527.645 1224.108 527.645 1229.209 527.645 1233.345 523.8432 1233.345 519.1536 1233.345 514.4639 1229.209 510.6621 1224.108 510.6621 1219.006 510.6621 1214.871 514.4639 1214.871 519.1536Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,464.1388,38.085298)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 107841C0 48282.06 52522.59 0 117312.5 0 182102.4 0 234625 48282.06 234625 107841 234625 167399.9 182102.4 215682 117312.5 215682 52522.59 215682 0 167399.9 0 107841Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1134.184 509.2279H1176.2579V545.679H1134.184Z', 'fill': P['c01']})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,431.95033,30.890992)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H534343V462929H0Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1137.822 535.5239C1137.822 539.3788 1141.287 542.5038 1145.561 542.5038 1149.836 542.5038 1153.301 539.3788 1153.301 535.5239 1153.301 531.669 1149.836 528.5439 1145.561 528.5439 1141.287 528.5439 1137.822 531.669 1137.822 535.5239Z', 'fill': P['c22'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,433.40165,32.1577)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 88645C0 39687.72 44005.48 0 98289 0 152572.5 0 196578 39687.72 196578 88645 196578 137602.3 152572.5 177290 98289 177290 44005.48 177290 0 137602.3 0 88645Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1156.204 535.5239C1156.204 539.3788 1159.669 542.5038 1163.943 542.5038 1168.218 542.5038 1171.683 539.3788 1171.683 535.5239 1171.683 531.669 1168.218 528.5439 1163.943 528.5439 1159.669 528.5439 1156.204 531.669 1156.204 535.5239Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,440.73478,32.1577)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 88645C0 39687.72 44005.48 0 98289 0 152572.5 0 196578 39687.72 196578 88645 196578 137602.3 152572.5 177290 98289 177290 44005.48 177290 0 137602.3 0 88645Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1137.791 519.2308C1137.791 523.0857 1141.256 526.2107 1145.531 526.2107 1149.805 526.2107 1153.27 523.0857 1153.27 519.2308 1153.27 515.3759 1149.805 512.2509 1145.531 512.2509 1141.256 512.2509 1137.791 515.3759 1137.791 519.2308Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,433.38929,38.6575)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 88645C0 39687.72 44005.48 0 98289 0 152572.5 0 196578 39687.72 196578 88645 196578 137602.3 152572.5 177290 98289 177290 44005.48 177290 0 137602.3 0 88645Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1156.173 519.2308C1156.173 523.0857 1159.638 526.2107 1163.913 526.2107 1168.187 526.2107 1171.652 523.0857 1171.652 519.2308 1171.652 515.3759 1168.187 512.2509 1163.913 512.2509 1159.638 512.2509 1156.173 515.3759 1156.173 519.2308Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,440.72239,38.6575)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 88645C0 39687.72 44005.48 0 98289 0 152572.5 0 196578 39687.72 196578 88645 196578 137602.3 152572.5 177290 98289 177290 44005.48 177290 0 137602.3 0 88645Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1143.451 574.0016C1143.451 580.3837 1148.202 585.5574 1154.061 585.5574 1159.921 585.5574 1164.671 580.3837 1164.671 574.0016 1164.671 567.6195 1159.921 562.4458 1154.061 562.4458 1148.202 562.4458 1143.451 567.6195 1143.451 574.0016Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,435.64726,14.98233)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 146758.5C0 65706.02 60327.39 0 134745 0 209162.6 0 269490 65706.02 269490 146758.5 269490 227811 209162.6 293517 134745 293517 60327.39 293517 0 227811 0 146758.5Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1083.435 552.7807C1083.435 559.0288 1088.699 564.0939 1095.191 564.0939 1101.684 564.0939 1106.947 559.0288 1106.947 552.7807 1106.947 546.5327 1101.684 541.4676 1095.191 541.4676 1088.699 541.4676 1083.435 546.5327 1083.435 552.7807Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,411.70506,23.544754)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 143676.5C0 64326.16 66843.66 0 149299.5 0 231755.3 0 298599 64326.16 298599 143676.5 298599 223026.8 231755.3 287353 149299.5 287353 66843.66 287353 0 223026.8 0 143676.5Z'})
    x93 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 413.99369 368.8641)', 'font-size': '75', 'font-family': F['f09']})
    S(x93, 't0083', x='0', y='-3541', n=1)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1203.849 554.0262C1203.849 559.9757 1208.667 564.7987 1214.61 564.7987 1220.552 564.7987 1225.37 559.9757 1225.37 554.0262 1225.37 548.0767 1220.552 543.2537 1214.61 543.2537 1208.667 543.2537 1203.849 548.0767 1203.849 554.0262Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,459.7418,23.26358)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 136811C0 61252.37 61183.65 0 136657.5 0 212131.4 0 273315 61252.37 273315 136811 273315 212369.6 212131.4 273622 136657.5 273622 61183.65 273622 0 212369.6 0 136811Z'})
    x94 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 437.6263 360.72596)', 'font-size': '75', 'font-family': F['f09']})
    S(x94, 't0084', x='0', y='-3541', n=1)
    x95 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 469.56147 374.03425)', 'font-size': '100', 'font-family': F['f08']})
    S(x95, 't0085', x='0', y='-3541', n=1)
    x96 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 476.99153 375.9491)', 'font-size': '75', 'font-family': F['f09']})
    S(x96, 't0086', x='0', y='-3541', n=1)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1214.542 564.4299 1167.554 573.0891 1167.689 573.8267 1214.678 565.1675ZM1168.242 571.3098 1164.671 574.0016 1168.967 575.2435Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1095.267 563.7265 1140.588 573.0309 1140.437 573.7656 1095.116 564.4612ZM1139.936 571.238 1143.452 574.0016 1139.131 575.1563Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1084.504 527.4901 1093.532 538.9559 1093.139 539.2653 1084.111 527.7994ZM1094.288 537.0877 1095.191 541.4676 1091.145 539.5622Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1105.106 527.4971 1096.761 538.899 1097.165 539.1943 1105.509 527.7924ZM1095.94 537.0586 1095.191 541.4676 1099.168 539.4209Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1223.894 527.515 1215.956 540.561 1216.383 540.8209 1224.322 527.7749ZM1214.981 538.797 1214.61 543.2537 1218.398 540.8763Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1203.309 527.4967 1213.031 540.6903 1212.629 540.9869 1202.907 527.7933ZM1213.847 538.8471 1214.61 543.2537 1210.627 541.2199Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1145.791 542.4058 1153.115 559.588 1152.655 559.7841 1145.331 542.6018ZM1154.333 557.9819 1154.061 562.4458 1150.653 559.5504Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1145.774 526.1534 1153.617 559.4684 1153.131 559.583 1145.287 526.268ZM1155.091 558.094 1154.061 562.4458 1151.198 559.0106Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1163.719 542.3928 1155.169 559.6468 1155.617 559.8688 1164.167 542.6148ZM1154.045 557.9737 1154.061 562.4458 1157.629 559.7498Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1163.672 526.1451 1154.607 559.4853 1155.09 559.6165 1164.154 526.2763ZM1153.181 558.0612 1154.061 562.4458 1157.041 559.1106Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1119.003 519.1659 1131.693 525.7404 1131.348 526.4063 1118.658 519.8319ZM1131.552 523.8375 1134.184 527.4534 1129.712 527.3891Z'})
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1189.15 519.1787 1178.627 525.5748 1179.017 526.2157 1189.54 519.8196ZM1178.637 523.6667 1176.258 527.4534 1180.715 527.0849Z'})
    x97 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 461.53498 368.28965)', 'font-size': '75', 'font-family': F['f09']})
    S(x97, 't0087', x='0', y='-3541', n=1)
    E(g10, 'path', {'transform': 'matrix(-.00003141175,-0,0,-.00003141175,501.7256,75.45552)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-dasharray': '101600,38100', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0 3977897 8486'})
    x98 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 409.7443 405.62953)', 'font-size': '75', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x98, 't0088', x='0 50.002508 70.83751 91.672519 112.50752 154.17752 187.50753 225.00753 256.98753 275.73753 321.57005 363.24006 392.40754 413.24253 450.74253 492.41255 511.16255 536.16006 586.16256 631.99508', y='-3541', n=20)
    x99 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 267.63157 520.13839)', 'font-size': '100', 'font-family': F['f10']})
    S(x99, 't0089', x='0 33.329999 83.33', y='-3541', n=3)
    x100 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 62.144765 505.20246)', 'font-size': '100', 'font-family': F['f10']})
    S(x100, 't0090', x='0 33.329999 77.560009', y='-3541', n=3)
    E(g10, 'path', {'transform': 'matrix(.39893,0,0,-.39893,-20.509709,248.57874)', 'd': 'M1141.526 406.8701C1141.526 413.6235 1147.324 419.0982 1154.477 419.0982 1161.63 419.0982 1167.429 413.6235 1167.429 406.8701 1167.429 400.1166 1161.63 394.6419 1154.477 394.6419 1147.324 394.6419 1141.526 400.1166 1141.526 406.8701Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g10, 'path', {'transform': 'matrix(.00003141175,0,0,.00003141175,434.87928,81.38788)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 155297.5C0 69529.06 73642.22 0 164484.5 0 255326.8 0 328969 69529.06 328969 155297.5 328969 241065.9 255326.8 310595 164484.5 310595 73642.22 310595 0 241065.9 0 155297.5Z'})
    x101 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 437.41249 427.17173)', 'font-size': '75', 'font-family': F['f09']})
    S(x101, 't0091', x='0', y='-3541', n=1)
    x102 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 434.5693 506.54286)', 'font-size': '100', 'font-family': F['f10']})
    S(x102, 't0092', x='0 33.329999 77.560009', y='-3541', n=3)
    x103 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 29.143956 396.72538)', 'font-size': '75', 'font-family': F['f02']})
    S(x103, 't0093', x='0 37.5', y='-3541', n=2)
    x104 = E(g10, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.0957432 0 -0 .0957432 97.30812 396.72538)', 'font-size': '75', 'font-family': F['f02']})
    S(x104, 't0094', x='0 37.5', y='-3541', n=2)
    E(g7, 'g', {'clip-path': 'url(#clip_5)'})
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
