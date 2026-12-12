"""Dựng lại hình iclr25-0166_fig1 dưới dạng SVG có thể chỉnh sửa.

Preference Optimization for Reasoning with Pseudo Feedback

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
    'width': '376.8',
    'height': '106.08002',
    'viewBox': '0 0 376.8 106.08002',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#b9fac3',
    'c03': '#3b7d23',
    'c04': '#4ea72e',
    'c05': '#156082',
    'c06': '#bfd9e5',
    'c07': '#128deb',
    'c08': '#0f9ed5',
    'c09': '#000000',
    'c10': '#c1e5f5',
    'c11': '#215f9a',
    'c12': '#0b76a0',
    'c13': '#4e95d9',
}
P = PALETTE

FONTS = {
    'f01': "Maku-Regular, Maku, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: Maku-Regular, sans-serif
    'f02': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAD+CambriaMath, sans-serif
    'f03': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAF+CambriaMath, sans-serif
    'f04': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAI+CambriaMath, sans-serif
    'f05': "Maku-Bold, Maku, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: Maku-Bold, sans-serif
    'f06': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAL+TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f07': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAN+TimesNewRomanPSMT, 'Times New Roman', Times, serif
    'f08': "Calibri-Bold, Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAP+Calibri-Bold, Calibri, 'Segoe UI', sans-serif
    'f09': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAR+TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f10': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAT+Calibri, Calibri, 'Segoe UI', sans-serif
    'f11': "Calibri-BoldItalic, Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAV+Calibri-BoldItalic, Calibri, 'Segoe UI', sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Policy',
    't0002': ' ',
    't0003': 'Model',
    't0004': ' ',
    't0005': '𝜋',
    't0006': '𝜃',
    't0007': 'Solution',
    't0008': ' ',
    't0009': '𝑠',
    't0010': '1',
    't0011': ':',
    't0012': ' ',
    't0013': 'CoT',
    't0014': ' ',
    't0015': '+',
    't0016': ' ',
    't0017': 'Program',
    't0018': 'Solution',
    't0019': ' ',
    't0020': '𝑠',
    't0021': '2',
    't0022': ':',
    't0023': ' ',
    't0024': 'CoT',
    't0025': ' ',
    't0026': '+',
    't0027': ' ',
    't0028': 'Program',
    't0029': 'Solution',
    't0030': ' ',
    't0031': '𝑠',
    't0032': '3',
    't0033': ':',
    't0034': ' ',
    't0035': 'CoT',
    't0036': ' ',
    't0037': '+',
    't0038': ' ',
    't0039': 'Program',
    't0040': 'Solution',
    't0041': ' ',
    't0042': '𝑠',
    't0043': '𝑘',
    't0044': ':',
    't0045': ' ',
    't0046': 'CoT',
    't0047': ' ',
    't0048': '+',
    't0049': ' ',
    't0050': 'Program',
    't0051': '⋯',
    't0052': 'Question:',
    't0053': 'Please',
    't0054': ' ',
    't0055': 'complete',
    't0056': ' ',
    't0057': 'the',
    't0058': ' ',
    't0059': 'following',
    't0060': ' ',
    't0061': 'P',
    't0062': 'ython',
    't0063': ' ',
    't0064': 'function',
    't0065': ' ',
    't0066': 'to',
    't0067': ' ',
    't0068': 'implement',
    't0069': ' ',
    't0070': 'the',
    't0071': ' ',
    't0072': 'addition',
    't0073': ' ',
    't0074': 'algorithm',
    't0075': ' ',
    't0076': 'for',
    't0077': ' ',
    't0078': 'vectors.',
    't0079': 'def',
    't0080': ' ',
    't0081': 'vector_add',
    't0082': '(a:',
    't0083': ' ',
    't0084': 'List[float],',
    't0085': ' ',
    't0086': 'b:',
    't0087': ' ',
    't0088': 'List[float',
    't0089': ']):',
    't0090': 'a=[1,2,3],',
    't0091': ' ',
    't0092': 'b=[3,4,5]',
    't0093': 'General',
    't0094': ' ',
    't0095': 'LLM',
    't0096': 'a=[7,7,7], b=[1,1,1]',
    't0097': 'O',
    't0098': 'utputs',
    't0099': 'Fre',
    't0100': 'quency',
    't0101': '[',
    't0102': '4,',
    't0103': ' ',
    't0104': '5,',
    't0105': ' ',
    't0106': '8]',
    't0107': '2',
    't0108': '[',
    't0109': '4,',
    't0110': ' ',
    't0111': '6,',
    't0112': ' ',
    't0113': '8]',
    't0114': '3',
    't0115': '[',
    't0116': '4,',
    't0117': ' ',
    't0118': '7,',
    't0119': ' ',
    't0120': '8]',
    't0121': '1',
    't0122': 'O',
    't0123': 'utputs',
    't0124': 'Fre',
    't0125': 'quency',
    't0126': '[',
    't0127': '8,',
    't0128': ' ',
    't0129': '8,',
    't0130': ' ',
    't0131': '9]',
    't0132': '2',
    't0133': '[',
    't0134': '8,',
    't0135': ' ',
    't0136': '7,',
    't0137': ' ',
    't0138': '8]',
    't0139': '1',
    't0140': '[',
    't0141': '8,',
    't0142': ' ',
    't0143': '8,',
    't0144': ' ',
    't0145': '8]',
    't0146': '3',
    't0147': 'I',
    't0148': 'nput',
    't0149': 'a=[1,',
    't0150': ' ',
    't0151': '2,',
    't0152': ' ',
    't0153': '3]',
    't0154': 'b=[3,',
    't0155': ' ',
    't0156': '4,',
    't0157': ' ',
    't0158': '5',
    't0159': ']',
    't0160': 'Output',
    't0161': '[',
    't0162': '4,',
    't0163': ' ',
    't0164': '6,',
    't0165': ' ',
    't0166': '8]',
    't0167': 'I',
    't0168': 'nput',
    't0169': 'a=[7,',
    't0170': ' ',
    't0171': '7,',
    't0172': ' ',
    't0173': '7]',
    't0174': 'b=[1,',
    't0175': ' ',
    't0176': '1,',
    't0177': ' ',
    't0178': '1]',
    't0179': 'Output',
    't0180': '[',
    't0181': '8,',
    't0182': ' ',
    't0183': '8,',
    't0184': ' ',
    't0185': '8]',
    't0186': 'Test',
    't0187': ' ',
    't0188': 'Case',
    't0189': ' ',
    't0190': 'Inputs',
    't0191': 'Execute',
    't0192': 'Verify',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-118.44,710.32)', 'd': 'M118.44 604.24H495.24V710.32H118.44Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M25.606 163.74H826.132V386.782H25.606Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M12 68H829.92V528H12Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M12 68H830V528H12Z'})
    g6 = E(root, 'g', {'clip-path': 'url(#clip_1)'})
    g7 = E(g6, 'g', {'clip-path': 'url(#clip_2)'})
    g8 = E(g7, 'g', {'clip-path': 'url(#clip_3)'})
    E(g8, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M12 528H829.92V68H12Z', 'fill': P['c01']})
    g9 = E(g7, 'g', {'clip-path': 'url(#clip_4)'})
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M12 528H830V68H12Z', 'fill': P['c01']})
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M569.5703 260.3208C569.5703 268.3398 576.0728 274.8404 584.0939 274.8404H689.5753C697.5965 274.8404 704.0989 268.3398 704.0989 260.3208V202.2438C704.0989 194.2248 697.5965 187.7241 689.5753 187.7241H584.0939C576.0728 187.7241 569.5703 194.2248 569.5703 202.2438Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,255.10247,52.788286)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 216469.5C0 96916.72 96916.62 0 216469.3 0H1788632C1908184 0 2005101 96916.72 2005101 216469.5V1082321C2005101 1201874 1908184 1298791 1788632 1298791H216469.3C96916.62 1298791 0 1201874 0 1082321Z'})
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M60.17478 239.7812C60.17478 243.3739 63.08807 246.2864 66.68179 246.2864H172.4637C176.0574 246.2864 178.9707 243.3739 178.9707 239.7812V213.7614C178.9707 210.1686 176.0574 207.2561 172.4637 207.2561H66.68179C63.08807 207.2561 60.17478 210.1686 60.17478 213.7614Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,15.706942,66.20751)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 96984.74C0 43421.54 43421.53 0 96984.71 0H1673626C1727189 0 1770611 43421.54 1770611 96984.74V484906.3C1770611 538469.4 1727189 581891 1673626 581891H96984.71C43421.53 581891 0 538469.4 0 484906.3Z'})
    x10 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 25.100007 345.87663)', 'font-size': '58.33333', 'font-family': F['f01']})
    S(x10, 't0001', x='0 25.293332 47.494997 57.679994 68.33166 90.53332', y='-2379', n=6)
    x11 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 37.964303 345.87663)', 'font-size': '58.33333', 'font-family': F['f01']})
    S(x11, 't0002', x='0', y='-2379', n=1)
    x12 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 39.666219 345.87663)', 'font-size': '58.33333', 'font-family': F['f01']})
    S(x12, 't0003', x='0 36.837499 59.03333 87.879169 110.541667', y='-2379', n=5)
    x13 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 53.281335 345.87663)', 'font-size': '58.33333', 'font-family': F['f01']})
    S(x13, 't0004', x='0', y='-2379', n=1)
    x14 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 54.983247 345.87663)', 'font-size': '58.33333', 'font-family': F['f02']})
    S(x14, 't0005', x='0', y='-2379', n=1)
    x15 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 58.78743 347.2301)', 'font-size': '41.66666', 'font-family': F['f03']})
    S(x15, 't0006', x='0', y='-2379', n=1)
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M178.9731 226.3453 210.0329 226.5181 210.0282 227.37 178.9683 227.1972ZM209.1927 224.3838 214.2909 226.9678 209.1642 229.4948Z', 'fill': P['c05']})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,88.13535,18.848328)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M357447 2149555C258740.7 2149555 178723.5 2136219 178723.5 2119768V1820194C178723.5 1803743 98706.26 1790407 0 1790407 98706.26 1790407 178723.5 1777071 178723.5 1760620V29786.76C178723.5 13335.99 258740.7 0 357447 0'})
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M247.0877 354.8652C247.0877 357.0208 248.8357 358.7683 250.9919 358.7683H365.2011C367.3573 358.7683 369.1053 357.0208 369.1053 354.8652V339.2533C369.1053 337.0977 367.3573 335.3502 365.2011 335.3502H250.9919C248.8357 335.3502 247.0877 337.0977 247.0877 339.2533Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,103.54854,13.34552)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 58190.66C0 26052.85 26052.8 0 58190.56 0H1760438C1792576 0 1818629 26052.85 1818629 58190.66V290943.4C1818629 323081.2 1792576 349134 1760438 349134H58190.56C26052.8 349134 0 323081.2 0 290943.4Z'})
    x16 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 107.85817 288.4663)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x16, 't0007', x='0 20.412499 37.28333 45.279165 63.48333 79.02083 87.016658 103.88748', y='-2379', n=8)
    x17 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 121.67348 288.4663)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x17, 't0008', x='0', y='-2379', n=1)
    x18 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 122.9249 288.4663)', 'font-size': '41.66666', 'font-family': F['f03']})
    S(x18, 't0009', x='0', y='-2379', n=1)
    x19 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 124.89708 289.4814)', 'font-size': '29.16667', 'font-family': F['f04']})
    S(x19, 't0010', x='0', y='-2379', n=1)
    x20 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 127.1496 288.4663)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x20, 't0011', x='0', y='-2379', n=1)
    x21 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 128.65126 288.4663)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x21, 't0012', x='0', y='-2379', n=1)
    x22 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 129.90268 288.4663)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x22, 't0013', x='0 21.304165 38.149999', y='-2379', n=3)
    x23 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 136.76027 288.4663)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x23, 't0014', x='0', y='-2379', n=1)
    x24 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 138.01165 288.4663)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x24, 't0015', x='0', y='-2379', n=1)
    x25 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 140.71466 288.4663)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x25, 't0016', x='0', y='-2379', n=1)
    x26 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 141.96608 288.4663)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x26, 't0017', x='0 19.08333 34.16666 51.041658 69.249988 84.33331 102.08331', y='-2379', n=7)
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M247.0877 313.3251C247.0877 315.4808 248.8357 317.2283 250.9919 317.2283H365.2011C367.3573 317.2283 369.1053 315.4808 369.1053 313.3251V297.7132C369.1053 295.5576 367.3573 293.8101 365.2011 293.8101H250.9919C248.8357 293.8101 247.0877 295.5576 247.0877 297.7132Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,103.54854,32.86766)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 58190.66C0 26052.85 26052.8 0 58190.56 0H1760438C1792576 0 1818629 26052.85 1818629 58190.66V290943.4C1818629 323081.2 1792576 349134 1760438 349134H58190.56C26052.8 349134 0 323081.2 0 290943.4Z'})
    x27 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 107.8021 307.97904)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x27, 't0018', x='0 20.412499 37.28333 45.279165 63.48333 79.02083 87.016658 103.88748', y='-2379', n=8)
    x28 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 121.61746 307.97904)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x28, 't0019', x='0', y='-2379', n=1)
    x29 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 122.868839 307.97904)', 'font-size': '41.66666', 'font-family': F['f03']})
    S(x29, 't0020', x='0', y='-2379', n=1)
    x30 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 124.95314 308.99415)', 'font-size': '29.16667', 'font-family': F['f04']})
    S(x30, 't0021', x='0', y='-2379', n=1)
    x31 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 127.20566 307.97904)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x31, 't0022', x='0', y='-2379', n=1)
    x32 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 128.70734 307.97904)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x32, 't0023', x='0', y='-2379', n=1)
    x33 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 129.9587 307.97904)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x33, 't0024', x='0 21.304165 38.149999', y='-2379', n=3)
    x34 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 136.81636 307.97904)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x34, 't0025', x='0', y='-2379', n=1)
    x35 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 138.0677 307.97904)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x35, 't0026', x='0', y='-2379', n=1)
    x36 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 140.77072 307.97904)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x36, 't0027', x='0', y='-2379', n=1)
    x37 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 142.02214 307.97904)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x37, 't0028', x='0 19.08333 34.16666 51.041658 69.249988 84.33331 102.08331', y='-2379', n=7)
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M247.0877 270.1137C247.0877 272.2693 248.8357 274.0168 250.9919 274.0168H365.2011C367.3573 274.0168 369.1053 272.2693 369.1053 270.1137V254.5018C369.1053 252.3462 367.3573 250.5987 365.2011 250.5987H250.9919C248.8357 250.5987 247.0877 252.3462 247.0877 254.5018Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,103.54854,53.175325)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 58190.66C0 26052.85 26052.8 0 58190.56 0H1760438C1792576 0 1818629 26052.85 1818629 58190.66V290943.4C1818629 323081.2 1792576 349134 1760438 349134H58190.56C26052.8 349134 0 323081.2 0 290943.4Z'})
    x38 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 107.8021 328.2813)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x38, 't0029', x='0 20.412499 37.28333 45.279165 63.48333 79.02083 87.016658 103.88748', y='-2379', n=8)
    x39 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 121.61746 328.2813)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x39, 't0030', x='0', y='-2379', n=1)
    x40 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 122.868839 328.2813)', 'font-size': '41.66666', 'font-family': F['f03']})
    S(x40, 't0031', x='0', y='-2379', n=1)
    x41 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 124.95314 329.29646)', 'font-size': '29.16667', 'font-family': F['f04']})
    S(x41, 't0032', x='0', y='-2379', n=1)
    x42 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 127.20566 328.2813)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x42, 't0033', x='0', y='-2379', n=1)
    x43 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 128.70734 328.2813)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x43, 't0034', x='0', y='-2379', n=1)
    x44 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 129.9587 328.2813)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x44, 't0035', x='0 21.304165 38.149999', y='-2379', n=3)
    x45 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 136.81636 328.2813)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x45, 't0036', x='0', y='-2379', n=1)
    x46 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 138.0677 328.2813)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x46, 't0037', x='0', y='-2379', n=1)
    x47 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 140.77072 328.2813)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x47, 't0038', x='0', y='-2379', n=1)
    x48 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 142.02214 328.2813)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x48, 't0039', x='0 19.08333 34.16666 51.041658 69.249988 84.33331 102.08331', y='-2379', n=7)
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M247.0877 216.2823C247.0877 218.4379 248.8357 220.1854 250.9919 220.1854H365.2011C367.3573 220.1854 369.1053 218.4379 369.1053 216.2823V200.6704C369.1053 198.5148 367.3573 196.7673 365.2011 196.7673H250.9919C248.8357 196.7673 247.0877 198.5148 247.0877 200.6704Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,103.54854,78.47394)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 58190.66C0 26052.85 26052.8 0 58190.56 0H1760438C1792576 0 1818629 26052.85 1818629 58190.66V290943.4C1818629 323081.2 1792576 349134 1760438 349134H58190.56C26052.8 349134 0 323081.2 0 290943.4Z'})
    x49 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 107.8021 353.5464)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x49, 't0040', x='0 20.412499 37.28333 45.279165 63.48333 79.02083 87.016658 103.88748', y='-2379', n=8)
    x50 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 121.61746 353.5464)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x50, 't0041', x='0', y='-2379', n=1)
    x51 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 122.868839 353.5464)', 'font-size': '41.66666', 'font-family': F['f03']})
    S(x51, 't0042', x='0', y='-2379', n=1)
    x52 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 124.95314 354.5615)', 'font-size': '29.16667', 'font-family': F['f04']})
    S(x52, 't0043', x='0', y='-2379', n=1)
    x53 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 127.20566 353.5464)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x53, 't0044', x='0', y='-2379', n=1)
    x54 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 128.70734 353.5464)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x54, 't0045', x='0', y='-2379', n=1)
    x55 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 129.9587 353.5464)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x55, 't0046', x='0 21.304165 38.149999', y='-2379', n=3)
    x56 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 136.81636 353.5464)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x56, 't0047', x='0', y='-2379', n=1)
    x57 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 138.0677 353.5464)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x57, 't0048', x='0', y='-2379', n=1)
    x58 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 140.77072 353.5464)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x58, 't0049', x='0', y='-2379', n=1)
    x59 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 142.02214 353.5464)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x59, 't0050', x='0 19.08333 34.16666 51.041658 69.249988 84.33331 102.08331', y='-2379', n=7)
    x60 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 135.27489 341.2522)', 'font-size': '41.66666', 'font-family': F['f03']})
    S(x60, 't0051', x='0', y='-2379', n=1)
    x61 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 1.6628904 289.707)', 'font-size': '41.66666', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x61, 't0052', x='0 24.854165 43.499998 60.812494 78.12499 94.56249 103.41666 122.062488 141.12499', y='-2379', n=9)
    x62 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 1.6628904 295.79768)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x62, 't0053', x='0 26.18333 38.15833 57.258329 78.56666 94.99999', y='-2379', n=6)
    x63 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 14.527185 295.79768)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x63, 't0054', x='0', y='-2379', n=1)
    x64 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 15.728521 295.79768)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x64, 't0055', x='0 19.083333 40.374998 75.87499 99.37499 111.37499 130.45833 144.66666', y='-2379', n=8)
    x65 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 34.199048 295.79768)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x65, 't0056', x='0', y='-2379', n=1)
    x66 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 35.400388 295.79768)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x66, 't0057', x='0 14.199999 37.733335', y='-2379', n=3)
    x67 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 41.807497 295.79768)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x67, 't0058', x='0', y='-2379', n=1)
    x68 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 43.008855 295.79768)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x68, 't0059', x='0 14.199999 35.524999 47.516664 59.508329 80.83332 111.44999 123.44166 146.97499', y='-2379', n=9)
    x69 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 61.97992 295.79768)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x69, 't0060', x='0', y='-2379', n=1)
    x70 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 63.181276 295.79768)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x70, 't0061', x='0', y='-2379', n=1)
    x71 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 66.13455 295.79768)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x71, 't0062', x='0 21.304165 35.483327 58.995828 80.29999', y='-2379', n=5)
    x72 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 77.84755 295.79768)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x72, 't0063', x='0', y='-2379', n=1)
    x73 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 1.6628904 301.4372)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x73, 't0064', x='0 14.199999 37.733335 61.266668 80.34167 94.541667 106.53333 127.85833', y='-2379', n=8)
    x74 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 18.731862 301.4372)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x74, 't0065', x='0', y='-2379', n=1)
    x75 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 19.933197 301.4372)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x75, 't0066', x='0 14.199999', y='-2379', n=2)
    x76 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 23.937645 301.4372)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x76, 't0067', x='0', y='-2379', n=1)
    x77 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 25.13898 301.4372)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x77, 't0068', x='0 11.983334 47.50833 71.03333 83.01666 102.08333 137.60832 156.67499 180.19998', y='-2379', n=9)
    x78 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 47.06334 301.4372)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x78, 't0069', x='0', y='-2379', n=1)
    x79 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 48.264699 301.4372)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x79, 't0070', x='0 14.199999 37.733335', y='-2379', n=3)
    x80 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 54.671808 301.4372)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x80, 't0071', x='0', y='-2379', n=1)
    x81 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 55.87316 301.4372)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x81, 't0072', x='0 21.304165 44.816667 68.32916 80.299999 94.479167 106.45 127.754169', y='-2379', n=8)
    x82 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 72.94211 301.4372)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x82, 't0073', x='0', y='-2379', n=1)
    x83 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 1.6628904 307.07673)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x83, 't0074', x='0 21.304165 33.274999 54.579164 75.88333 94.979167 106.95 121.129169 144.64167', y='-2379', n=9)
    x84 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 21.985474 307.07673)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x84, 't0075', x='0', y='-2379', n=1)
    x85 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 23.186814 307.07673)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x85, 't0076', x='0 14.199999 35.524999', y='-2379', n=3)
    x86 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 29.25756 307.07673)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x86, 't0077', x='0', y='-2379', n=1)
    x87 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 30.458897 307.07673)', 'font-size': '41.66666', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x87, 't0078', x='0 21.304165 40.399995 59.495828 73.674999 94.97916 114.07499 130.50415', y='-2379', n=8)
    x88 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 1.6628904 318.80696)', 'font-size': '41.66666', 'font-family': F['f07']})
    S(x88, 't0079', x='0 21.304165 40.399995', y='-2379', n=3)
    x89 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 7.8197329 318.80696)', 'font-size': '41.66666', 'font-family': F['f07']})
    S(x89, 't0080', x='0', y='-2379', n=1)
    x90 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 9.021069 318.80696)', 'font-size': '41.66666', 'font-family': F['f07']})
    S(x90, 't0081', x='0 21.304165 40.399995 59.495828 71.46666 92.77083 106.95 128.25417 147.34999 168.65416', y='-2379', n=10)
    x91 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 30.444882 318.80696)', 'font-size': '41.66666', 'font-family': F['f07']})
    S(x91, 't0082', x='0 14.199999 33.274999', y='-2379', n=3)
    x92 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 35.55054 318.80696)', 'font-size': '41.66666', 'font-family': F['f07']})
    S(x92, 't0083', x='0', y='-2379', n=1)
    x93 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 36.7519 318.80696)', 'font-size': '41.66666', 'font-family': F['f07']})
    S(x93, 't0084', x='0 26.18333 38.15833 54.59166 66.56666 80.74999 94.93333 106.908329 128.21666 147.31665 159.29166 173.47498', y='-2379', n=12)
    x94 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 57.52498 318.80696)', 'font-size': '41.66666', 'font-family': F['f07']})
    S(x94, 't0085', x='0', y='-2379', n=1)
    x95 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 58.726289 318.80696)', 'font-size': '41.66666', 'font-family': F['f07']})
    S(x95, 't0086', x='0 21.304165', y='-2379', n=2)
    x96 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 62.48047 318.80696)', 'font-size': '41.66666', 'font-family': F['f07']})
    S(x96, 't0087', x='0', y='-2379', n=1)
    x97 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 63.68183 318.80696)', 'font-size': '41.66666', 'font-family': F['f07']})
    S(x97, 't0088', x='0 26.18333 38.15833 54.59166 66.56666 80.74999 94.93333 106.908329 128.21666 147.31665', y='-2379', n=10)
    x98 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 81.65179 318.80696)', 'font-size': '41.66666', 'font-family': F['f07']})
    S(x98, 't0089', x='0 14.199999 28.399998', y='-2379', n=3)
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M429.3478 302.538H517.3712V279.1198H429.3478Z', 'fill': P['c01']})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,189.20349,39.771516)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H1311957V349134H0Z'})
    x99 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 192.39278 315.08485)', 'font-size': '37.5', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x99, 't0090', x='0 19.083752 38.617506 51.476255 71.46001 81.65626 101.64001 111.83626 131.82003 144.67877', y='-2379', n=10)
    x100 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 209.8622 315.08485)', 'font-size': '37.5', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x100, 't0091', x='0', y='-2379', n=1)
    x101 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 210.8633 315.08485)', 'font-size': '37.5', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x101, 't0092', x='0 20.857502 40.402505 53.272508 73.23 83.4375 103.395 113.60249 133.56', y='-2379', n=9)
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M413.6246 377.1841C413.6246 380.1058 415.9937 382.4743 418.9162 382.4743H527.1288C530.0513 382.4743 532.4205 380.1058 532.4205 377.1841V356.0238C532.4205 353.1021 530.0513 350.7336 527.1288 350.7336H418.9162C415.9937 350.7336 413.6246 353.1021 413.6246 356.0238Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,181.81423,2.2046509)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 78870.12C0 35311.36 35311.32 0 78870.03 0H1691741C1735300 0 1770611 35311.36 1770611 78870.12V394342.9C1770611 437901.6 1735300 473213 1691741 473213H78870.03C35311.32 473213 0 437901.6 0 394342.9Z'})
    x102 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 195.41294 280.2326)', 'font-size': '58.33333', 'font-family': F['f01']})
    S(x102, 't0093', x='0 28.84583 51.449998 76.27083 98.87499 118.85416 142.79999', y='-2379', n=7)
    x103 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 212.68215 280.2326)', 'font-size': '58.33333', 'font-family': F['f01']})
    S(x103, 't0094', x='0', y='-2379', n=1)
    x104 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 214.38405 280.2326)', 'font-size': '58.33333', 'font-family': F['f01']})
    S(x104, 't0095', x='0 24.406666 48.81333', y='-2379', n=3)
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M429.3478 244.6768H517.3712V221.2586H429.3478Z', 'fill': P['c01']})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,189.20349,66.96396)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H1311957V349134H0Z'})
    x105 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 192.39278 342.26734)', 'font-size': '37.5', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x105, 't0096', x='0 19.083752 38.617506 51.476255 71.46001 81.65626 101.64001 111.83626 131.82003 144.67877 154.87502 163.75878 184.60501 204.13877 216.99752 236.98128 247.17752 267.1613 277.35755 297.3413', y='-2379', n=20)
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M567.8268 360.6294C567.8268 368.6484 574.3292 375.1491 582.3504 375.1491H689.5753C697.5964 375.1491 704.0989 368.6484 704.0989 360.6294V302.5524C704.0989 294.5334 697.5964 288.0327 689.5753 288.0327H582.3504C574.3292 288.0327 567.8268 294.5334 567.8268 302.5524Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,254.28307,5.6471865)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 216469.6C0 96916.74 96916.64 0 216469.4 0H1814618C1934170 0 2031087 96916.74 2031087 216469.6V1082321C2031087 1201874 1934170 1298791 1814618 1298791H216469.4C96916.64 1298791 0 1201874 0 1082321Z'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,261.01,9.663101)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 259080H1623186'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,261.01,9.663101)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 518160H1623186'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,261.01,9.663101)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 777240H1623186'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,261.01,9.663101)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H1623186'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,261.01,9.663101)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 1036320H1623186'})
    x106 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 264.19184 283.61634)', 'font-size': '37.5', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x106, 't0097', x='0', y='-2379', n=1)
    x107 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 267.59565 283.61634)', 'font-size': '37.5', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x107, 't0098', x='0 21.74625 34.605 56.35125 78.0975 90.95625', y='-2379', n=6)
    x108 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 287.42964 283.61634)', 'font-size': '37.5', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x108, 't0099', x='0 23.966252 41.257509', y='-2379', n=3)
    x109 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 294.037 283.61634)', 'font-size': '37.5', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x109, 't0100', x='0 21.74625 43.4925 60.81375 82.56 99.88125', y='-2379', n=6)
    x110 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 265.0428 291.73725)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x110, 't0101', x='0', y='-2379', n=1)
    x111 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 266.3943 291.73725)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x111, 't0102', x='0 19.972502', y='-2379', n=2)
    x112 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 269.748 291.73725)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x112, 't0103', x='0', y='-2379', n=1)
    x113 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 270.74916 291.73725)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x113, 't0104', x='0 19.972502', y='-2379', n=2)
    x114 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 274.10285 291.73725)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x114, 't0105', x='0', y='-2379', n=1)
    x115 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 275.104 291.73725)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x115, 't0106', x='0 19.972502', y='-2379', n=2)
    x116 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 296.33955 291.73725)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x116, 't0107', x='0', y='-2379', n=1)
    x117 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 265.0428 299.97093)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x117, 't0108', x='0', y='-2379', n=1)
    x118 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 266.3943 299.97093)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x118, 't0109', x='0 19.972502', y='-2379', n=2)
    x119 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 269.748 299.97093)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x119, 't0110', x='0', y='-2379', n=1)
    x120 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 270.74916 299.97093)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x120, 't0111', x='0 19.972502', y='-2379', n=2)
    x121 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 274.10285 299.97093)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x121, 't0112', x='0', y='-2379', n=1)
    x122 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 275.104 299.97093)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x122, 't0113', x='0 19.972502', y='-2379', n=2)
    x123 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 296.33955 299.97093)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x123, 't0114', x='0', y='-2379', n=1)
    x124 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 265.0428 308.09187)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x124, 't0115', x='0', y='-2379', n=1)
    x125 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 266.3943 308.09187)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x125, 't0116', x='0 19.972502', y='-2379', n=2)
    x126 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 269.748 308.09187)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x126, 't0117', x='0', y='-2379', n=1)
    x127 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 270.74916 308.09187)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x127, 't0118', x='0 19.972502', y='-2379', n=2)
    x128 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 274.10285 308.09187)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x128, 't0119', x='0', y='-2379', n=1)
    x129 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 275.104 308.09187)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x129, 't0120', x='0 19.972502', y='-2379', n=2)
    x130 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 296.33955 308.09187)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x130, 't0121', x='0', y='-2379', n=1)
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,261.53327,57.11477)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 259080H1623186'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,261.53327,57.11477)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 518160H1623186'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,261.53327,57.11477)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 777240H1623186'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,261.53327,57.11477)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H1623186'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,261.53327,57.11477)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 1036320H1623186'})
    x131 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 264.7151 330.98829)', 'font-size': '37.5', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x131, 't0122', x='0', y='-2379', n=1)
    x132 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 268.1189 330.98829)', 'font-size': '37.5', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x132, 't0123', x='0 21.74625 34.605 56.35125 78.0975 90.95625', y='-2379', n=6)
    x133 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 287.95295 330.98829)', 'font-size': '37.5', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x133, 't0124', x='0 23.966252 41.257509', y='-2379', n=3)
    x134 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 294.56025 330.98829)', 'font-size': '37.5', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x134, 't0125', x='0 21.74625 43.4925 60.81375 82.56 99.88125', y='-2379', n=6)
    x135 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 265.56605 339.222)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x135, 't0126', x='0', y='-2379', n=1)
    x136 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 266.91755 339.222)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x136, 't0127', x='0 19.972502', y='-2379', n=2)
    x137 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 270.2713 339.222)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x137, 't0128', x='0', y='-2379', n=1)
    x138 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 271.2724 339.222)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x138, 't0129', x='0 19.972502', y='-2379', n=2)
    x139 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 274.6261 339.222)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x139, 't0130', x='0', y='-2379', n=1)
    x140 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 275.62727 339.222)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x140, 't0131', x='0 19.972502', y='-2379', n=2)
    x141 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 296.8628 339.222)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x141, 't0132', x='0', y='-2379', n=1)
    x142 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 265.56605 347.3429)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x142, 't0133', x='0', y='-2379', n=1)
    x143 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 266.91755 347.3429)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x143, 't0134', x='0 19.972502', y='-2379', n=2)
    x144 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 270.2713 347.3429)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x144, 't0135', x='0', y='-2379', n=1)
    x145 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 271.2724 347.3429)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x145, 't0136', x='0 19.972502', y='-2379', n=2)
    x146 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 274.6261 347.3429)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x146, 't0137', x='0', y='-2379', n=1)
    x147 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 275.62727 347.3429)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x147, 't0138', x='0 19.972502', y='-2379', n=2)
    x148 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 296.8628 347.3429)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x148, 't0139', x='0', y='-2379', n=1)
    x149 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 265.56605 355.5766)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x149, 't0140', x='0', y='-2379', n=1)
    x150 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 266.91755 355.5766)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x150, 't0141', x='0 19.972502', y='-2379', n=2)
    x151 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 270.2713 355.5766)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x151, 't0142', x='0', y='-2379', n=1)
    x152 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 271.2724 355.5766)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x152, 't0143', x='0 19.972502', y='-2379', n=2)
    x153 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 274.6261 355.5766)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x153, 't0144', x='0', y='-2379', n=1)
    x154 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 275.62727 355.5766)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x154, 't0145', x='0 19.972502', y='-2379', n=2)
    x155 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 296.8628 355.5766)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x155, 't0146', x='0', y='-2379', n=1)
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M753.5347 375.1491H817.552V286.5051H753.5347Z', 'fill': P['c10']})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,341.5584,5.6471865)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0H954155V1321566H0Z'})
    x156 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 344.4416 283.16517)', 'font-size': '37.5', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x156, 't0147', x='0', y='-2379', n=1)
    x157 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 345.5929 283.16517)', 'font-size': '37.5', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x157, 't0148', x='0 20.857502 41.715005 62.572507', y='-2379', n=4)
    x158 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 344.4416 288.24073)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x158, 't0149', x='0 18.6375 38.175004 50.137506 70.12501', y='-2379', n=5)
    x159 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 353.4516 288.24073)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x159, 't0150', x='0', y='-2379', n=1)
    x160 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 354.4527 288.24073)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x160, 't0151', x='0 19.972502', y='-2379', n=2)
    x161 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 357.8064 288.24073)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x161, 't0152', x='0', y='-2379', n=1)
    x162 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 358.80757 288.24073)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x162, 't0153', x='0 19.972502', y='-2379', n=2)
    x163 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 344.4416 293.42909)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x163, 't0154', x='0 20.415 39.93 51.9075 71.872509', y='-2379', n=5)
    x164 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 353.6518 293.42909)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x164, 't0155', x='0', y='-2379', n=1)
    x165 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 354.65296 293.42909)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x165, 't0156', x='0 19.972502', y='-2379', n=2)
    x166 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 358.00666 293.42909)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x166, 't0157', x='0', y='-2379', n=1)
    x167 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 359.00776 293.42909)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x167, 't0158', x='0', y='-2379', n=1)
    x168 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 361.26026 293.42909)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x168, 't0159', x='0', y='-2379', n=1)
    x169 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 344.4416 303.80583)', 'font-size': '37.5', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x169, 't0160', x='0 26.628752 47.482503 61.24875 82.1025 102.95625', y='-2379', n=6)
    x170 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 344.4416 309.4453)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x170, 't0161', x='0', y='-2379', n=1)
    x171 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 345.7931 309.4453)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x171, 't0162', x='0 19.972502', y='-2379', n=2)
    x172 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 349.1468 309.4453)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x172, 't0163', x='0', y='-2379', n=1)
    x173 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 350.14796 309.4453)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x173, 't0164', x='0 19.972502', y='-2379', n=2)
    x174 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 353.50166 309.4453)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x174, 't0165', x='0', y='-2379', n=1)
    x175 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 354.50276 309.4453)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x175, 't0166', x='0 19.972502', y='-2379', n=2)
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M753.5348 274.8404H817.552V187.7242H753.5348Z', 'fill': P['c10']})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,341.5584,52.788286)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0H954154V1298790H0Z'})
    x176 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 344.44166 329.8604)', 'font-size': '37.5', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x176, 't0167', x='0', y='-2379', n=1)
    x177 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 345.5929 329.8604)', 'font-size': '37.5', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x177, 't0168', x='0 20.857502 41.715005 62.572507', y='-2379', n=4)
    x178 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 344.44166 335.04875)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x178, 't0169', x='0 18.6375 38.175004 50.137506 70.12501', y='-2379', n=5)
    x179 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 353.4516 335.04875)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x179, 't0170', x='0', y='-2379', n=1)
    x180 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 354.4527 335.04875)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x180, 't0171', x='0 19.972502', y='-2379', n=2)
    x181 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 357.80647 335.04875)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x181, 't0172', x='0', y='-2379', n=1)
    x182 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 358.80757 335.04875)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x182, 't0173', x='0 19.972502', y='-2379', n=2)
    x183 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 344.44166 340.23713)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x183, 't0174', x='0 20.415 39.93 51.9075 71.872509', y='-2379', n=5)
    x184 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 353.65187 340.23713)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x184, 't0175', x='0', y='-2379', n=1)
    x185 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 354.65296 340.23713)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x185, 't0176', x='0 19.972502', y='-2379', n=2)
    x186 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 358.0067 340.23713)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x186, 't0177', x='0', y='-2379', n=1)
    x187 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 359.0078 340.23713)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x187, 't0178', x='0 19.972502', y='-2379', n=2)
    x188 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 344.44166 350.50105)', 'font-size': '37.5', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x188, 't0179', x='0 26.628752 47.482503 61.24875 82.1025 102.95625', y='-2379', n=6)
    x189 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 344.44166 356.14057)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x189, 't0180', x='0', y='-2379', n=1)
    x190 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 345.7931 356.14057)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x190, 't0181', x='0 19.972502', y='-2379', n=2)
    x191 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 349.1468 356.14057)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x191, 't0182', x='0', y='-2379', n=1)
    x192 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 350.14796 356.14057)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x192, 't0183', x='0 19.972502', y='-2379', n=2)
    x193 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 353.5017 356.14057)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x193, 't0184', x='0', y='-2379', n=1)
    x194 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 354.50276 356.14057)', 'font-size': '37.5', 'font-family': F['f10']})
    S(x194, 't0185', x='0 19.972502', y='-2379', n=2)
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,182.14649,35.638124)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0H1749537V1462203H0Z'})
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M465.6653 325.5648 473.2297 318.0025 480.7941 325.5648H477.0119V344.443H469.4475V325.5648Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,-.000031522546,206.27127,32.503816)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 112744.6 112744.7 0 225489 112744.6H169116.9V394193H56372.14V112744.6Z'})
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M556.4671 297.4088 559.4376 307.683 549.1606 310.6527 550.9873 307.3417 534.4522 298.2245 538.1054 291.6025 554.6405 300.7198Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g9, 'path', {'transform': 'matrix(-.000015228006,-.000027602617,-.000027610119,.000015223871,252.05736,40.465639)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 112744.6 112744.7 0 225489 112744.6H169116.9V394193H56372.14V112744.6Z'})
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M554.0615 222.2947 563.4355 227.4477 558.2812 236.8191 557.2263 233.188 539.0924 238.4534 536.9825 231.1912 555.1164 225.9258Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g9, 'path', {'transform': 'matrix(.000008794545,-.00003027158,-.00003027981,-.000008792157,251.22783,78.47394)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 112744.6 112744.7 0 225489 112744.6H169116.9V394193H56372.14V112744.6Z'})
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M734.2952 274.8404 741.8596 282.4028 734.2952 289.9651V286.1839H715.412V278.6216H734.2952Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g9, 'path', {'transform': 'matrix(0,-.000031522546,-.000031531106,-0,336.07154,52.788286)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 112744.6 112744.7 0 225489 112744.6H169116.9V394193H56372.14V112744.6Z'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,252.37078,3.4632416)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 209511.4C0 93801.44 93801.46 0 209511.4 0H1951521C2067231 0 2161032 93801.44 2161032 209511.4V2739373C2161032 2855083 2067231 2948884 1951521 2948884H209511.4C93801.46 2948884 0 2855083 0 2739373Z'})
    E(g9, 'path', {'transform': 'matrix(.000031531106,0,0,.000031522546,339.05128,3.4632416)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0H1113184V2948884H0Z'})
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M396.0349 264.4401 403.5993 272.0025 396.0349 279.5648V275.7836H377.1516V268.2213H396.0349Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g9, 'path', {'transform': 'matrix(0,-.000031522546,-.000031531106,-0,177.10274,57.676004)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 112744.6 112744.7 0 225489 112744.6H169116.9V394193H56372.14V112744.6Z'})
    x195 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 194.96323 329.29646)', 'font-size': '41.66666', 'font-family': F['f11'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x195, 't0186', x='0 18.108332 38.966665 55.324995', y='-2379', n=4)
    x196 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 202.85602 329.29646)', 'font-size': '41.66666', 'font-family': F['f11'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x196, 't0187', x='0', y='-2379', n=1)
    x197 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 203.95723 329.29646)', 'font-size': '41.66666', 'font-family': F['f11'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x197, 't0188', x='0 22.191666 44.84166 61.69999', y='-2379', n=4)
    x198 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 213.26761 329.29646)', 'font-size': '41.66666', 'font-family': F['f11'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x198, 't0189', x='0', y='-2379', n=1)
    x199 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 214.36882 329.29646)', 'font-size': '41.66666', 'font-family': F['f11'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x199, 't0190', x='0 11.537499 34.15833 56.779157 79.39999 94.062488', y='-2379', n=6)
    x200 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 163.2235 334.14643)', 'font-size': '41.66666', 'font-family': F['f11'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x200, 't0191', x='0 20.858332 39.55 60.40833 78.141658 100.79165 115.06664', y='-2379', n=7)
    E(g9, 'path', {'transform': 'matrix(.46996,0,0,-.46996,-12.5728,181.95227)', 'd': 'M784.9044 181.9998V166.6665L785.5435 167.3054H308.7553L309.3944 166.6711 309.2846 181.8298 308.0064 181.8206 308.1208 166.0276H786.1825V181.9998ZM311.2903 181.3098 308.0965 186.049 306.2204 180.6511Z', 'fill': P['c05']})
    x201 = E(g9, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1127904 0 -0 .11275976 162.60747 367.64518)', 'font-size': '41.66666', 'font-family': F['f11'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x201, 't0192', x='0 23.112498 43.974996 59.045827 69.69999 83.35416', y='-2379', n=6)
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
