"""Dựng lại hình iclr24-0111_fig1 dưới dạng SVG có thể chỉnh sửa.

Equivariant Matrix Function Neural Networks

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
    'width': '396',
    'height': '162.23999',
    'viewBox': '0 0 396 162.23999',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#f3f3f5',
    'c03': '#000000',
    'c04': '#ffe1bb',
    'c05': '#f3f4c1',
    'c06': '#c2e8f7',
    'c07': '#fce0e1',
    'c08': '#17a2a5',
    'c09': '#cbebeb',
    'c10': '#17a3a5',
    'c11': '#62c1c2',
    'c12': '#c4e8e8',
    'c13': '#72c7c8',
    'c14': '#91d3d4',
    'c15': '#b2e0e1',
    'c16': '#ecf8f8',
    'c17': '#44b5b6',
    'c18': '#c0e6e6',
    'c19': '#46b6b7',
    'c20': '#93d4d5',
    'c21': '#75c8c9',
    'c22': '#ceebec',
    'c23': '#4db8ba',
    'c24': '#d0eced',
    'c25': '#96d5d6',
    'c26': '#87d0d1',
    'c27': '#4bb7b9',
    'c28': '#6bc4c6',
    'c29': '#85cfd0',
    'c30': '#77c9ca',
    'c31': '#6ec5c7',
    'c32': '#a1dadb',
    'c33': '#69c4c5',
    'c34': '#8cd1d2',
    'c35': '#56bcbe',
    'c36': '#52babc',
    'c37': '#98d6d7',
    'c38': '#9dd8d9',
    'c39': '#9ad7d8',
    'c40': '#daf0f0',
    'c41': '#e8f6f6',
    'c42': '#eaf7f7',
    'c43': '#e3f4f4',
    'c44': '#70c6c8',
    'c45': '#48b7b8',
    'c46': '#a6dcdc',
    'c47': '#d7eff0',
    'c48': '#e5f5f5',
    'c49': '#7ccbcc',
    'c50': '#54bbbd',
    'c51': '#b9e3e4',
    'c52': '#b6e2e3',
    'c53': '#67c3c4',
    'c54': '#c2e7e7',
    'c55': '#d2edee',
    'c56': '#a4dbdc',
    'c57': '#c9eaea',
    'c58': '#d5eeef',
    'c59': '#7ecccd',
    'c60': '#afdfe0',
    'c61': '#eff8f9',
    'c62': '#e5e5e5',
    'c63': '#3b3838',
    'c64': '#1d1c1d',
    'c65': '#88cfed',
    'c66': '#e37e81',
    'c67': '#fcccce',
}
P = PALETTE

FONTS = {
    'f01': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAC+Calibri, Calibri, 'Segoe UI', sans-serif
    'f02': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAE+CambriaMath, sans-serif
    'f03': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAG+CambriaMath, sans-serif
    'f04': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAI+CambriaMath, sans-serif
    'f05': "'Computer Modern', 'CMU Serif', 'Latin Modern Roman', 'LM Roman 10', serif",  # PDF gốc: Computer Modern, sans-serif
    'f06': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAO+CambriaMath, sans-serif
    'f07': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAQ+CambriaMath, sans-serif
    'f08': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAS+Calibri, Calibri, 'Segoe UI', sans-serif
    'f09': "DejaVuSans, 'Deja Vu Sans', 'DejaVu Sans', sans-serif",  # PDF gốc: AAAAAT+DejaVuSans, sans-serif
    'f10': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAV+Calibri, Calibri, 'Segoe UI', sans-serif
    'f11': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAX+Calibri, Calibri, 'Segoe UI', sans-serif
    'f12': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAABA+Calibri, Calibri, 'Segoe UI', sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Local Graph ',
    't0002': 'Layer',
    't0003': 'Matrix ',
    't0004': 'Construction',
    't0005': 'Matrix ',
    't0006': 'Function',
    't0007': 'Update',
    't0008': 'MFN Layer',
    't0009': '⊕',
    't0010': '𝒉',
    't0011': '𝑖',
    't0012': '(',
    't0013': '𝑡',
    't0014': ')',
    't0015': '𝒙',
    't0016': '𝑖',
    't0017': 'm',
    't0018': '1',
    't0019': 'm',
    't0020': '2',
    't0021': '𝑓',
    't0022': '𝜃',
    't0023': '(',
    't0024': '𝑡',
    't0025': ')',
    't0026': '𝑯',
    't0027': '𝑡',
    't0028': '=',
    't0029': '∑',
    't0030': '𝑤',
    't0031': '𝑠',
    't0032': '𝑧',
    't0033': '𝑠',
    't0034': '𝑰',
    't0035': '−',
    't0036': '𝑯',
    't0037': '𝑡',
    't0038': '−',
    't0039': '1',
    't0040': '𝝈',
    't0041': '𝑗',
    't0042': '(',
    't0043': '𝑡',
    't0044': ')',
    't0045': '𝝈',
    't0046': '𝑖',
    't0047': '(',
    't0048': '𝑡',
    't0049': ')',
    't0050': '𝑽',
    't0051': '𝑖',
    't0052': '(',
    't0053': '𝑡',
    't0054': ')',
    't0055': '𝑽',
    't0056': '𝑗',
    't0057': '(',
    't0058': '𝒕',
    't0059': ')',
    't0060': '𝝓',
    't0061': '(',
    't0062': '𝑽',
    't0063': '𝑖',
    't0064': '(',
    't0065': '𝑡',
    't0066': ')',
    't0067': ',',
    't0068': '𝑽',
    't0069': '𝑗',
    't0070': '(',
    't0071': '𝑡',
    't0072': ')',
    't0073': ')',
    't0074': '𝑯',
    't0075': '𝑡',
    't0076': 'Create learnable ',
    't0077': 'local embedding ',
    't0078': 'from node ',
    't0079': 'attributes/features ',
    't0080': '(',
    't0081': 'eg.',
    't0082': 'MPNN, MACE, ',
    't0083': 'CGNN...)',
    't0084': 'Construct sparse ',
    't0085': 'equivariant',
    't0086': 'matrix',
    't0087': 'Obtain non',
    't0088': '-',
    't0089': 'locality from  ',
    't0090': 'learnable',
    't0091': 'matrix',
    't0092': 'function',
    't0093': 'learnable',
    't0094': '1',
    't0095': '2',
    't0096': '3',
    't0097': '4',
    't0098': '1',
    't0099': '2',
    't0100': '3',
    't0101': '𝑯',
    't0102': '(',
    't0103': '𝑡',
    't0104': ')',
    't0105': '𝑓',
    't0106': '𝜃',
    't0107': '(',
    't0108': '𝑡',
    't0109': ')',
    't0110': '(',
    't0111': '𝑯',
    't0112': '(',
    't0113': '𝑡',
    't0114': ')',
    't0115': ')',
    't0116': '𝝈',
    't0117': '𝑗',
    't0118': '(',
    't0119': '𝑡',
    't0120': ')',
    't0121': '=',
    't0122': '(',
    't0123': '𝑥',
    't0124': '𝑖',
    't0125': ',',
    't0126': '𝒉',
    't0127': '𝑖',
    't0128': '𝑡',
    't0129': ')',
    't0130': 'Update ',
    't0131': 'using ',
    't0132': 'non',
    't0133': '-',
    't0134': 'local ',
    't0135': 'features',
    't0136': '4',
    't0137': '𝝈',
    't0138': '𝑗',
    't0139': '(',
    't0140': '𝑡',
    't0141': '+',
    't0142': '1',
    't0143': ')',
    't0144': '𝝈',
    't0145': '𝑖',
    't0146': '(',
    't0147': '𝑡',
    't0148': '+',
    't0149': '1',
    't0150': ')',
    't0151': 'MFN Layer',
    't0152': 'MFN Layer',
    't0153': 'MFN Layer',
    't0154': '···',
    't0155': 'Readout',
    't0156': '𝒙',
    't0157': '𝑖',
    't0158': '𝑡𝑎𝑟𝑔𝑒𝑡',
    't0159': 'embed',
    't0160': '𝒉',
    't0161': '𝑖',
    't0162': '0',
    't0163': '𝑖',
    't0164': '𝑗',
    't0165': '𝑖',
    't0166': '𝑗',
    't0167': '𝑽',
    't0168': '𝑖',
    't0169': '(',
    't0170': '𝑡',
    't0171': ')',
    't0172': '𝒉',
    't0173': '𝑖',
    't0174': '(',
    't0175': '𝑡',
    't0176': '+',
    't0177': '1',
    't0178': ')',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-108.84,712.14)', 'd': 'M108.84 549.9H504.84V712.14H108.84Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M0 0H1218V489H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M0 .05454424H1217.891V489.00004H0Z'})
    g5 = E(g1, 'mask', {'id': 'mask_4'})
    g6 = E(g5, 'g', {'transform': 'matrix(.07093528,0,0,.07093529,317.7303,19.593243)'})
    E(g6, 'image', {'id': 'image_5', 'width': '329', 'height': '317', 'xlink:href': IMG('img_943f54680f.png')})
    g7 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g7, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g8 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g8, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g9 = E(g1, 'clipPath', {'id': 'clip_9'})
    E(g9, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g10 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g10, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g11 = E(g1, 'clipPath', {'id': 'clip_11'})
    E(g11, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g12 = E(g1, 'clipPath', {'id': 'clip_12'})
    E(g12, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g13 = E(g1, 'clipPath', {'id': 'clip_13'})
    E(g13, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g14 = E(g1, 'clipPath', {'id': 'clip_14'})
    E(g14, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g15 = E(g1, 'clipPath', {'id': 'clip_15'})
    E(g15, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g16 = E(g1, 'clipPath', {'id': 'clip_16'})
    E(g16, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g17 = E(g1, 'clipPath', {'id': 'clip_17'})
    E(g17, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g18 = E(g1, 'clipPath', {'id': 'clip_18'})
    E(g18, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g19 = E(g1, 'clipPath', {'id': 'clip_19'})
    E(g19, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g20 = E(g1, 'clipPath', {'id': 'clip_20'})
    E(g20, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g21 = E(g1, 'clipPath', {'id': 'clip_21'})
    E(g21, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g22 = E(g1, 'clipPath', {'id': 'clip_22'})
    E(g22, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g23 = E(g1, 'clipPath', {'id': 'clip_23'})
    E(g23, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g24 = E(g1, 'clipPath', {'id': 'clip_24'})
    E(g24, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g25 = E(g1, 'clipPath', {'id': 'clip_25'})
    E(g25, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g26 = E(g1, 'clipPath', {'id': 'clip_26'})
    E(g26, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g27 = E(g1, 'clipPath', {'id': 'clip_27'})
    E(g27, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g28 = E(g1, 'clipPath', {'id': 'clip_28'})
    E(g28, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g29 = E(g1, 'clipPath', {'id': 'clip_29'})
    E(g29, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M546.2118 183.5672H629.7519V265.9237H546.2118Z'})
    g30 = E(g1, 'clipPath', {'id': 'clip_30'})
    E(g30, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M451.9177 183.5672H472.70048V265.9237H451.9177Z'})
    g31 = E(g1, 'clipPath', {'id': 'clip_31'})
    E(g31, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M451.9177 183.5672H472.70048V265.9237H451.9177Z'})
    g32 = E(g1, 'clipPath', {'id': 'clip_32'})
    E(g32, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M451.9177 183.5672H472.70048V265.9237H451.9177Z'})
    g33 = E(g1, 'clipPath', {'id': 'clip_33'})
    E(g33, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M451.9177 183.5672H472.70048V265.9237H451.9177Z'})
    g34 = E(g1, 'clipPath', {'id': 'clip_34'})
    E(g34, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M451.9177 183.5672H472.70048V265.9237H451.9177Z'})
    g35 = E(g1, 'clipPath', {'id': 'clip_35'})
    E(g35, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M451.9177 183.5672H472.70048V265.9237H451.9177Z'})
    g36 = E(g1, 'clipPath', {'id': 'clip_36'})
    E(g36, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M451.9177 183.5672H472.70048V265.9237H451.9177Z'})
    g37 = E(g1, 'clipPath', {'id': 'clip_37'})
    E(g37, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M451.9177 183.5672H472.70048V265.9237H451.9177Z'})
    g38 = E(g1, 'clipPath', {'id': 'clip_38'})
    E(g38, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M409.638 183.5672H430.54383V265.9237H409.638Z'})
    g39 = E(g1, 'clipPath', {'id': 'clip_39'})
    E(g39, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M409.638 183.5672H430.54383V265.9237H409.638Z'})
    g40 = E(g1, 'clipPath', {'id': 'clip_40'})
    E(g40, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M409.638 183.5672H430.54383V265.9237H409.638Z'})
    g41 = E(g1, 'clipPath', {'id': 'clip_41'})
    E(g41, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M409.638 183.5672H430.54383V265.9237H409.638Z'})
    g42 = E(g1, 'clipPath', {'id': 'clip_42'})
    E(g42, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M409.638 183.5672H430.54383V265.9237H409.638Z'})
    g43 = E(g1, 'clipPath', {'id': 'clip_43'})
    E(g43, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M409.638 183.5672H430.54383V265.9237H409.638Z'})
    g44 = E(g1, 'clipPath', {'id': 'clip_44'})
    E(g44, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M409.638 183.5672H430.54383V265.9237H409.638Z'})
    g45 = E(g1, 'clipPath', {'id': 'clip_45'})
    E(g45, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M409.638 183.5672H430.54383V265.9237H409.638Z'})
    g46 = E(g1, 'clipPath', {'id': 'clip_46'})
    E(g46, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g47 = E(g1, 'clipPath', {'id': 'clip_47'})
    E(g47, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g48 = E(g1, 'clipPath', {'id': 'clip_48'})
    E(g48, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g49 = E(g1, 'clipPath', {'id': 'clip_49'})
    E(g49, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g50 = E(g1, 'clipPath', {'id': 'clip_50'})
    E(g50, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g51 = E(g1, 'clipPath', {'id': 'clip_51'})
    E(g51, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g52 = E(g1, 'clipPath', {'id': 'clip_52'})
    E(g52, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g53 = E(g1, 'clipPath', {'id': 'clip_53'})
    E(g53, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g54 = E(g1, 'clipPath', {'id': 'clip_54'})
    E(g54, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g55 = E(g1, 'clipPath', {'id': 'clip_55'})
    E(g55, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g56 = E(g1, 'clipPath', {'id': 'clip_56'})
    E(g56, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g57 = E(g1, 'clipPath', {'id': 'clip_57'})
    E(g57, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g58 = E(g1, 'clipPath', {'id': 'clip_58'})
    E(g58, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g59 = E(g1, 'clipPath', {'id': 'clip_59'})
    E(g59, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g60 = E(g1, 'clipPath', {'id': 'clip_60'})
    E(g60, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g61 = E(g1, 'clipPath', {'id': 'clip_61'})
    E(g61, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g62 = E(g1, 'clipPath', {'id': 'clip_62'})
    E(g62, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g63 = E(g1, 'clipPath', {'id': 'clip_63'})
    E(g63, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g64 = E(g1, 'clipPath', {'id': 'clip_64'})
    E(g64, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g65 = E(g1, 'clipPath', {'id': 'clip_65'})
    E(g65, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g66 = E(g1, 'clipPath', {'id': 'clip_66'})
    E(g66, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g67 = E(g1, 'clipPath', {'id': 'clip_67'})
    E(g67, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g68 = E(g1, 'clipPath', {'id': 'clip_68'})
    E(g68, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g69 = E(g1, 'clipPath', {'id': 'clip_69'})
    E(g69, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g70 = E(g1, 'clipPath', {'id': 'clip_70'})
    E(g70, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g71 = E(g1, 'clipPath', {'id': 'clip_71'})
    E(g71, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g72 = E(g1, 'clipPath', {'id': 'clip_72'})
    E(g72, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g73 = E(g1, 'clipPath', {'id': 'clip_73'})
    E(g73, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g74 = E(g1, 'clipPath', {'id': 'clip_74'})
    E(g74, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g75 = E(g1, 'clipPath', {'id': 'clip_75'})
    E(g75, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g76 = E(g1, 'clipPath', {'id': 'clip_76'})
    E(g76, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g77 = E(g1, 'clipPath', {'id': 'clip_77'})
    E(g77, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g78 = E(g1, 'clipPath', {'id': 'clip_78'})
    E(g78, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g79 = E(g1, 'clipPath', {'id': 'clip_79'})
    E(g79, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g80 = E(g1, 'clipPath', {'id': 'clip_80'})
    E(g80, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g81 = E(g1, 'clipPath', {'id': 'clip_81'})
    E(g81, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g82 = E(g1, 'clipPath', {'id': 'clip_82'})
    E(g82, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g83 = E(g1, 'clipPath', {'id': 'clip_83'})
    E(g83, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g84 = E(g1, 'clipPath', {'id': 'clip_84'})
    E(g84, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g85 = E(g1, 'clipPath', {'id': 'clip_85'})
    E(g85, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g86 = E(g1, 'clipPath', {'id': 'clip_86'})
    E(g86, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g87 = E(g1, 'clipPath', {'id': 'clip_87'})
    E(g87, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g88 = E(g1, 'clipPath', {'id': 'clip_88'})
    E(g88, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g89 = E(g1, 'clipPath', {'id': 'clip_89'})
    E(g89, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g90 = E(g1, 'clipPath', {'id': 'clip_90'})
    E(g90, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g91 = E(g1, 'clipPath', {'id': 'clip_91'})
    E(g91, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g92 = E(g1, 'clipPath', {'id': 'clip_92'})
    E(g92, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g93 = E(g1, 'clipPath', {'id': 'clip_93'})
    E(g93, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g94 = E(g1, 'clipPath', {'id': 'clip_94'})
    E(g94, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M683.1803 65.33475H890.747V271.79255H683.1803Z'})
    g95 = E(g1, 'clipPath', {'id': 'clip_95'})
    E(g95, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g96 = E(g1, 'clipPath', {'id': 'clip_96'})
    E(g96, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g97 = E(g1, 'clipPath', {'id': 'clip_97'})
    E(g97, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g98 = E(g1, 'clipPath', {'id': 'clip_98'})
    E(g98, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g99 = E(g1, 'clipPath', {'id': 'clip_99'})
    E(g99, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g100 = E(g1, 'clipPath', {'id': 'clip_100'})
    E(g100, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g101 = E(g1, 'clipPath', {'id': 'clip_101'})
    E(g101, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g102 = E(g1, 'clipPath', {'id': 'clip_102'})
    E(g102, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g103 = E(g1, 'clipPath', {'id': 'clip_103'})
    E(g103, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g104 = E(g1, 'clipPath', {'id': 'clip_104'})
    E(g104, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g105 = E(g1, 'clipPath', {'id': 'clip_105'})
    E(g105, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g106 = E(g1, 'clipPath', {'id': 'clip_106'})
    E(g106, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g107 = E(g1, 'clipPath', {'id': 'clip_107'})
    E(g107, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g108 = E(g1, 'clipPath', {'id': 'clip_108'})
    E(g108, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g109 = E(g1, 'clipPath', {'id': 'clip_109'})
    E(g109, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g110 = E(g1, 'clipPath', {'id': 'clip_110'})
    E(g110, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g111 = E(g1, 'clipPath', {'id': 'clip_111'})
    E(g111, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g112 = E(g1, 'clipPath', {'id': 'clip_112'})
    E(g112, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g113 = E(g1, 'clipPath', {'id': 'clip_113'})
    E(g113, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g114 = E(g1, 'clipPath', {'id': 'clip_114'})
    E(g114, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g115 = E(g1, 'clipPath', {'id': 'clip_115'})
    E(g115, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g116 = E(g1, 'clipPath', {'id': 'clip_116'})
    E(g116, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g117 = E(g1, 'clipPath', {'id': 'clip_117'})
    E(g117, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g118 = E(g1, 'clipPath', {'id': 'clip_118'})
    E(g118, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g119 = E(g1, 'clipPath', {'id': 'clip_119'})
    E(g119, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g120 = E(g1, 'clipPath', {'id': 'clip_120'})
    E(g120, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g121 = E(g1, 'clipPath', {'id': 'clip_121'})
    E(g121, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g122 = E(g1, 'clipPath', {'id': 'clip_122'})
    E(g122, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g123 = E(g1, 'clipPath', {'id': 'clip_123'})
    E(g123, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g124 = E(g1, 'clipPath', {'id': 'clip_124'})
    E(g124, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g125 = E(g1, 'clipPath', {'id': 'clip_125'})
    E(g125, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g126 = E(g1, 'clipPath', {'id': 'clip_126'})
    E(g126, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g127 = E(g1, 'clipPath', {'id': 'clip_127'})
    E(g127, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g128 = E(g1, 'clipPath', {'id': 'clip_128'})
    E(g128, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g129 = E(g1, 'clipPath', {'id': 'clip_129'})
    E(g129, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g130 = E(g1, 'clipPath', {'id': 'clip_130'})
    E(g130, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g131 = E(g1, 'clipPath', {'id': 'clip_131'})
    E(g131, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g132 = E(g1, 'clipPath', {'id': 'clip_132'})
    E(g132, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g133 = E(g1, 'clipPath', {'id': 'clip_133'})
    E(g133, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g134 = E(g1, 'clipPath', {'id': 'clip_134'})
    E(g134, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g135 = E(g1, 'clipPath', {'id': 'clip_135'})
    E(g135, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g136 = E(g1, 'clipPath', {'id': 'clip_136'})
    E(g136, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g137 = E(g1, 'clipPath', {'id': 'clip_137'})
    E(g137, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g138 = E(g1, 'clipPath', {'id': 'clip_138'})
    E(g138, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g139 = E(g1, 'clipPath', {'id': 'clip_139'})
    E(g139, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g140 = E(g1, 'clipPath', {'id': 'clip_140'})
    E(g140, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g141 = E(g1, 'clipPath', {'id': 'clip_141'})
    E(g141, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g142 = E(g1, 'clipPath', {'id': 'clip_142'})
    E(g142, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g143 = E(g1, 'clipPath', {'id': 'clip_143'})
    E(g143, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g144 = E(g1, 'clipPath', {'id': 'clip_144'})
    E(g144, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g145 = E(g1, 'clipPath', {'id': 'clip_145'})
    E(g145, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g146 = E(g1, 'clipPath', {'id': 'clip_146'})
    E(g146, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g147 = E(g1, 'clipPath', {'id': 'clip_147'})
    E(g147, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g148 = E(g1, 'clipPath', {'id': 'clip_148'})
    E(g148, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g149 = E(g1, 'clipPath', {'id': 'clip_149'})
    E(g149, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g150 = E(g1, 'clipPath', {'id': 'clip_150'})
    E(g150, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g151 = E(g1, 'clipPath', {'id': 'clip_151'})
    E(g151, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g152 = E(g1, 'clipPath', {'id': 'clip_152'})
    E(g152, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g153 = E(g1, 'clipPath', {'id': 'clip_153'})
    E(g153, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g154 = E(g1, 'clipPath', {'id': 'clip_154'})
    E(g154, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g155 = E(g1, 'clipPath', {'id': 'clip_155'})
    E(g155, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g156 = E(g1, 'clipPath', {'id': 'clip_156'})
    E(g156, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g157 = E(g1, 'clipPath', {'id': 'clip_157'})
    E(g157, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g158 = E(g1, 'clipPath', {'id': 'clip_158'})
    E(g158, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g159 = E(g1, 'clipPath', {'id': 'clip_159'})
    E(g159, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g160 = E(g1, 'clipPath', {'id': 'clip_160'})
    E(g160, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g161 = E(g1, 'clipPath', {'id': 'clip_161'})
    E(g161, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g162 = E(g1, 'clipPath', {'id': 'clip_162'})
    E(g162, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g163 = E(g1, 'clipPath', {'id': 'clip_163'})
    E(g163, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g164 = E(g1, 'clipPath', {'id': 'clip_164'})
    E(g164, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g165 = E(g1, 'clipPath', {'id': 'clip_165'})
    E(g165, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g166 = E(g1, 'clipPath', {'id': 'clip_166'})
    E(g166, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g167 = E(g1, 'clipPath', {'id': 'clip_167'})
    E(g167, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g168 = E(g1, 'clipPath', {'id': 'clip_168'})
    E(g168, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g169 = E(g1, 'clipPath', {'id': 'clip_169'})
    E(g169, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g170 = E(g1, 'clipPath', {'id': 'clip_170'})
    E(g170, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g171 = E(g1, 'clipPath', {'id': 'clip_171'})
    E(g171, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g172 = E(g1, 'clipPath', {'id': 'clip_172'})
    E(g172, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g173 = E(g1, 'clipPath', {'id': 'clip_173'})
    E(g173, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g174 = E(g1, 'clipPath', {'id': 'clip_174'})
    E(g174, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g175 = E(g1, 'clipPath', {'id': 'clip_175'})
    E(g175, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g176 = E(g1, 'clipPath', {'id': 'clip_176'})
    E(g176, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g177 = E(g1, 'clipPath', {'id': 'clip_177'})
    E(g177, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g178 = E(g1, 'clipPath', {'id': 'clip_178'})
    E(g178, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g179 = E(g1, 'clipPath', {'id': 'clip_179'})
    E(g179, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g180 = E(g1, 'clipPath', {'id': 'clip_180'})
    E(g180, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g181 = E(g1, 'clipPath', {'id': 'clip_181'})
    E(g181, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g182 = E(g1, 'clipPath', {'id': 'clip_182'})
    E(g182, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g183 = E(g1, 'clipPath', {'id': 'clip_183'})
    E(g183, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g184 = E(g1, 'clipPath', {'id': 'clip_184'})
    E(g184, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g185 = E(g1, 'clipPath', {'id': 'clip_185'})
    E(g185, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g186 = E(g1, 'clipPath', {'id': 'clip_186'})
    E(g186, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g187 = E(g1, 'clipPath', {'id': 'clip_187'})
    E(g187, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g188 = E(g1, 'clipPath', {'id': 'clip_188'})
    E(g188, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g189 = E(g1, 'clipPath', {'id': 'clip_189'})
    E(g189, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g190 = E(g1, 'clipPath', {'id': 'clip_190'})
    E(g190, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g191 = E(g1, 'clipPath', {'id': 'clip_191'})
    E(g191, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g192 = E(g1, 'clipPath', {'id': 'clip_192'})
    E(g192, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g193 = E(g1, 'clipPath', {'id': 'clip_193'})
    E(g193, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g194 = E(g1, 'clipPath', {'id': 'clip_194'})
    E(g194, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g195 = E(g1, 'clipPath', {'id': 'clip_195'})
    E(g195, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g196 = E(g1, 'clipPath', {'id': 'clip_196'})
    E(g196, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g197 = E(g1, 'clipPath', {'id': 'clip_197'})
    E(g197, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g198 = E(g1, 'clipPath', {'id': 'clip_198'})
    E(g198, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g199 = E(g1, 'clipPath', {'id': 'clip_199'})
    E(g199, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g200 = E(g1, 'clipPath', {'id': 'clip_200'})
    E(g200, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g201 = E(g1, 'clipPath', {'id': 'clip_201'})
    E(g201, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g202 = E(g1, 'clipPath', {'id': 'clip_202'})
    E(g202, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g203 = E(g1, 'clipPath', {'id': 'clip_203'})
    E(g203, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g204 = E(g1, 'clipPath', {'id': 'clip_204'})
    E(g204, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g205 = E(g1, 'clipPath', {'id': 'clip_205'})
    E(g205, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g206 = E(g1, 'clipPath', {'id': 'clip_206'})
    E(g206, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g207 = E(g1, 'clipPath', {'id': 'clip_207'})
    E(g207, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g208 = E(g1, 'clipPath', {'id': 'clip_208'})
    E(g208, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g209 = E(g1, 'clipPath', {'id': 'clip_209'})
    E(g209, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g210 = E(g1, 'clipPath', {'id': 'clip_210'})
    E(g210, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g211 = E(g1, 'clipPath', {'id': 'clip_211'})
    E(g211, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g212 = E(g1, 'clipPath', {'id': 'clip_212'})
    E(g212, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g213 = E(g1, 'clipPath', {'id': 'clip_213'})
    E(g213, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M906.8245 65.33475H1114.5938V271.79255H906.8245Z'})
    g214 = E(g1, 'clipPath', {'id': 'clip_214'})
    E(g214, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M514.5637 210.2364H546.2001V238.38182H514.5637Z'})
    g215 = E(g1, 'clipPath', {'id': 'clip_215'})
    E(g215, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M577.1818 159.4H608.60006V185.3636H577.1818Z'})
    g216 = E(g1, 'clipPath', {'id': 'clip_216'})
    E(g216, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M872.8182 21.94542H914.92727V72.7818H872.8182Z'})
    g217 = E(g1, 'mask', {'id': 'mask_217'})
    g218 = E(g217, 'g', {'transform': 'matrix(.070935267,0,0,.070935297,384.33848,123.65529)'})
    E(g218, 'image', {'id': 'image_218', 'width': '123', 'height': '519', 'xlink:href': IMG('img_f88d67cfd3.png')})
    g219 = E(g1, 'mask', {'id': 'mask_220'})
    g220 = E(g219, 'g', {'transform': 'matrix(.07093525,0,0,.070935267,10.084035,76.34146)'})
    E(g220, 'image', {'id': 'image_221', 'width': '542', 'height': '200', 'xlink:href': IMG('img_1269829ce0.png')})
    g221 = E(g1, 'clipPath', {'id': 'clip_223'})
    E(g221, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M92.6 224.4182H117.25457V246.89095H92.6Z'})
    g222 = E(g1, 'clipPath', {'id': 'clip_224'})
    E(g222, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M934.891 243.9454V224.7454H954.3091V243.9454ZM.00001814799 489H1217.891V.05454424H.00001814799Z', 'clip-rule': 'evenodd'})
    g223 = E(g1, 'clipPath', {'id': 'clip_225'})
    E(g223, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M.00001814799 .05453695H1217.891V489.00004H.00001814799Z'})
    g224 = E(g1, 'mask', {'id': 'mask_226'})
    g225 = E(g224, 'g', {'transform': 'matrix(.07093527,0,0,.07093527,301.2024,79.74637)'})
    E(g225, 'image', {'id': 'image_227', 'width': '143', 'height': '142', 'xlink:href': IMG('img_4f70aff395.png')})
    g226 = E(g1, 'clipPath', {'id': 'clip_229'})
    E(g226, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M954.091 224.9636V205.7636H973.5091V224.9636ZM.00001814799 489H1217.891V.05454424H.00001814799Z', 'clip-rule': 'evenodd'})
    g227 = E(g1, 'clipPath', {'id': 'clip_230'})
    E(g227, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M.00001814799 .05453695H1217.891V489.00004H.00001814799Z'})
    g228 = E(g1, 'mask', {'id': 'mask_231'})
    g229 = E(g228, 'g', {'transform': 'matrix(.07093527,0,0,.07093527,307.4447,85.91773)'})
    E(g229, 'use', {'xlink:href': '#image_227', 'x': '0', 'y': '0', 'width': '143', 'height': '142'})
    g230 = E(root, 'g', {})
    g231 = E(g230, 'g', {'clip-path': 'url(#clip_1)'})
    g232 = E(g231, 'g', {'clip-path': 'url(#clip_2)'})
    g233 = E(g232, 'g', {'clip-path': 'url(#clip_3)'})
    E(g233, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M0 489H1217.891V.05454424H0Z', 'fill': P['c01']})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M281.3272 477.7646C281.3272 483.2869 285.8039 487.7636 291.3262 487.7636H1025.146C1030.669 487.7636 1035.145 483.2869 1035.145 477.7646V381.9081C1035.145 376.3858 1030.669 371.9091 1025.146 371.9091H291.3262C285.8039 371.9091 281.3272 376.3858 281.3272 381.9081Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,90.62511,2.4032746)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 126987.3C0 56854.17 56854 0 126987 0H9446504C9516637 0 9573491 56854.17 9573491 126987.3V1344366C9573491 1414499 9516637 1471353 9446504 1471353H126987C56854 1471353 0 1414499 0 1344366Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M297.2546 440.1634C297.2546 445.8471 301.8621 450.4546 307.5457 450.4546H402.1634C407.8471 450.4546 412.4546 445.8471 412.4546 440.1634V399.0002C412.4546 393.3166 407.8471 388.7091 402.1634 388.7091H307.5457C301.8621 388.7091 297.2546 393.3166 297.2546 399.0002Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,95.80342,14.533188)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 130697.6C0 58515.31 58515.31 0 130697.6 0H1332342C1404525 0 1463040 58515.31 1463040 130697.6V653470.4C1463040 725652.7 1404525 784168 1332342 784168H130697.6C58515.31 784168 0 725652.7 0 653470.4Z'})
    x234 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 100.47117 181.96408)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x234, 't0001', x='0 34.951299 78.4516 112.7389 152.2552 171.1875 190.1198 242.25209 269.23539 308.75169 352.25199 395.7523', y='-2241', n=12)
    x235 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 108.15863 188.98668)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x235, 't0002', x='0 34.951299 72.9736 109.16989 150.42919', y='-2241', n=5)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M476.3818 440.1634C476.3818 445.8471 480.9893 450.4546 486.673 450.4546H581.2907C586.9743 450.4546 591.5818 445.8471 591.5818 440.1634V399.0002C591.5818 393.3166 586.9743 388.7091 581.2907 388.7091H486.673C480.9893 388.7091 476.3818 393.3166 476.3818 399.0002Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,154.04126,14.533188)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 130697.6C0 58515.31 58515.31 0 130697.6 0H1332342C1404525 0 1463040 58515.31 1463040 130697.6V653470.4C1463040 725652.7 1404525 784168 1332342 784168H130697.6C58515.31 784168 0 725652.7 0 653470.4Z'})
    x236 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 164.94927 181.96408)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x236, 't0003', x='0 70.466999 109.228 136.70099 165.33599 184.25998 219.78397', y='-2241', n=7)
    x237 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 157.47638 188.98668)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x237, 't0004', x='0 44.1145 87.647998 131.18149 162.34798 189.86248 218.53897 262.07249 297.05699 324.5715 343.454 386.9875', y='-2241', n=12)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M655.5091 440.5998C655.5091 446.2834 660.1166 450.8909 665.8002 450.8909H760.4179C766.1016 450.8909 770.7091 446.2834 770.7091 440.5998V399.4366C770.7091 393.7529 766.1016 389.1454 760.4179 389.1454H665.8002C660.1166 389.1454 655.5091 393.7529 655.5091 399.4366Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,212.27913,14.391342)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 130697.6C0 58515.31 58515.31 0 130697.6 0H1332342C1404525 0 1463040 58515.31 1463040 130697.6V653470.4C1463040 725652.7 1404525 784168 1332342 784168H130697.6C58515.31 784168 0 725652.7 0 653470.4Z'})
    x238 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 223.18424 181.8222)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x238, 't0005', x='0 70.466999 109.228 136.70099 165.33599 184.25998 219.78397', y='-2241', n=7)
    x239 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 220.57677 188.8448)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x239, 't0006', x='0 37.8148 81.3566 124.8984 159.89119 187.41399 206.3048 249.84658', y='-2241', n=8)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M874.5637 440.5998C874.5637 446.2834 879.1712 450.8909 884.8548 450.8909H979.4725C985.1562 450.8909 989.7637 446.2834 989.7637 440.5998V399.4366C989.7637 393.7529 985.1562 389.1454 979.4725 389.1454H884.8548C879.1712 389.1454 874.5637 393.7529 874.5637 399.4366Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,283.49818,14.391342)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 130697.6C0 58515.31 58515.31 0 130697.6 0H1332342C1404525 0 1463040 58515.31 1463040 130697.6V653470.4C1463040 725652.7 1404525 784168 1332342 784168H130697.6C58515.31 784168 0 725652.7 0 653470.4Z'})
    x240 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 293.49949 185.36898)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x240, 't0007', x='0 52.704996 96.27999 139.85498 178.61598 205.25899', y='-2241', n=6)
    x241 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 94.47381 169.26667)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x241, 't0008', x='0 70.466999 108.314998 161.601 180.525 215.46799 253.482 289.67 330.92103', y='-2241', n=9)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M263.7636 436.0409H292.3141V434.5409H263.7636ZM291.3141 438.2909 297.3141 435.2909 291.3141 432.2909Z', 'fill': P['c08']})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M263.7729 402.2735 292.3237 402.6249 292.3053 404.1248 263.7544 403.7734ZM291.3515 400.3628 297.3141 403.4364 291.2776 406.3623Z', 'fill': P['c08']})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M412.7818 403.75 472.1085 403.7499V402.2499L412.7818 402.25ZM471.1085 405.9999 477.1085 402.9999 471.1085 399.9999Z', 'fill': P['c08']})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M592.3454 403.5318 650.8517 403.5317V402.0317L592.3454 402.0318ZM649.8517 405.7817 655.8517 402.7817 649.8517 399.7817Z', 'fill': P['c08']})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M772.7818 403.5318 869.561 403.5317V402.0317L772.7818 402.0318ZM868.5611 405.7817 874.5611 402.7817 868.5611 399.7817Z', 'fill': P['c08']})
    E(g232, 'path', {'transform': 'matrix(0,-.0000256,.0000256,0,150.81369,30.03302)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H836833V3130868'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,230.97057,8.610092)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H3838459V828967'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M989.2181 404.1864 1070.337 404.1863V402.6863L989.2181 402.6864ZM1069.337 406.4363 1075.337 403.4363 1069.337 400.4363Z', 'fill': P['c08']})
    g242 = E(g232, 'g', {'mask': 'url(#mask_4)'})
    g243 = E(g242, 'g', {'transform': 'matrix(.07093528,0,0,.07093529,317.7303,19.593243)'})
    E(g243, 'image', {'id': 'image_6', 'width': '329', 'height': '317', 'xlink:href': IMG('img_824f6b95a8.png')})
    x244 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 324.8457 191.4694)', 'font-size': '128', 'font-family': F['f02']})
    S(x244, 't0009', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M252.4063 418.0963C253.9626 418.0197 255.1519 417.4567 255.9742 416.4075 256.7965 415.3582 257.2077 413.7341 257.2077 411.5353 257.2077 410.7454 257.1178 409.7639 256.938 408.5908 256.7582 407.4178 256.6683 406.6544 256.6683 406.3007 256.6683 405.4754 256.8393 404.8299 257.1812 404.3642 257.5231 403.8985 258.0212 403.6598 258.6755 403.648V402.8875C258.0153 402.8699 257.5157 402.6267 257.1768 402.158 256.8378 401.6894 256.6683 401.0513 256.6683 400.2437 256.6683 399.9195 256.7582 399.1148 256.938 397.8297 257.1178 396.5446 257.2077 395.5631 257.2077 394.8852 257.2077 392.8279 256.8187 391.2481 256.0405 390.1457 255.2624 389.0434 254.051 388.4686 252.4063 388.4215V389.1289C252.9251 389.1642 253.3819 389.2895 253.7769 389.5047 254.1718 389.7198 254.5138 390.0455 254.8026 390.4817 255.0915 390.9062 255.3037 391.4544 255.4393 392.1264 255.5748 392.7984 255.6426 393.606 255.6426 394.5492 255.6426 394.9678 255.563 395.8535 255.4039 397.2063 255.2447 398.5592 255.1651 399.383 255.1651 399.6778 255.1651 400.6917 255.3803 401.4934 255.8106 402.0829 256.241 402.6724 256.6359 403.0379 256.9955 403.1793V403.3562C256.6359 403.4859 256.241 403.8528 255.8106 404.457 255.3803 405.0613 255.1651 405.8674 255.1651 406.8754 255.1651 407.3234 255.2447 408.1325 255.4039 409.3026 255.563 410.4728 255.6426 411.385 255.6426 412.0393 255.6426 412.9766 255.5675 413.7769 255.4171 414.44 255.2668 415.1032 255.0502 415.647 254.7672 416.0714 254.4843 416.4959 254.1439 416.8127 253.7459 417.022 253.348 417.2313 252.9015 417.3536 252.4063 417.389ZM222.135 418.0963V417.389C221.6399 417.3536 221.1918 417.2313 220.791 417.022 220.3901 416.8127 220.0497 416.4959 219.7697 416.0714 219.4897 415.647 219.2745 415.1032 219.1242 414.44 218.9739 413.7769 218.8987 412.9766 218.8987 412.0393 218.8987 411.385 218.9783 410.4728 219.1375 409.3026 219.2966 408.1325 219.3762 407.3234 219.3762 406.8754 219.3762 405.8674 219.1596 405.0613 218.7263 404.457 218.293 403.8528 217.8996 403.4859 217.5459 403.3562V403.1793C217.8996 403.0379 218.293 402.6724 218.7263 402.0829 219.1596 401.4934 219.3762 400.6917 219.3762 399.6778 219.3762 399.383 219.2966 398.5592 219.1375 397.2063 218.9783 395.8535 218.8987 394.9678 218.8987 394.5492 218.8987 393.606 218.9665 392.7984 219.1021 392.1264 219.2377 391.4544 219.447 390.9062 219.7299 390.4817 220.0247 390.0455 220.3695 389.7198 220.7645 389.5047 221.1594 389.2895 221.6163 389.1642 222.135 389.1289V388.4215C220.4845 388.4686 219.2716 389.0434 218.4964 390.1457 217.7212 391.2481 217.3336 392.8279 217.3336 394.8852 217.3336 395.5631 217.4235 396.5446 217.6033 397.8297 217.7831 399.1148 217.873 399.9195 217.873 400.2437 217.873 401.0513 217.7035 401.6894 217.3646 402.158 217.0256 402.6267 216.526 402.8699 215.8658 402.8875V403.648C216.5201 403.6598 217.0183 403.8985 217.3602 404.3642 217.7021 404.8299 217.873 405.4754 217.873 406.3007 217.873 406.6544 217.7831 407.4178 217.6033 408.5908 217.4235 409.7639 217.3336 410.7454 217.3336 411.5353 217.3336 413.7341 217.7433 415.3582 218.5627 416.4075 219.3821 417.4567 220.5729 418.0197 222.135 418.0963Z', 'fill-rule': 'evenodd'})
    x245 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 71.544109 190.54726)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x245, 't0010', x='0', y='-2241', n=1)
    x246 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 75.24235 192.39157)', 'font-size': '61', 'font-family': F['f04']})
    S(x246, 't0011', x='0', y='-2241', n=1)
    x247 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 75.24235 187.4261)', 'font-size': '61', 'font-family': F['f04']})
    S(x247, 't0012', x='0', y='-2241', n=1)
    x248 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 77.0305 187.4261)', 'font-size': '61', 'font-family': F['f04']})
    S(x248, 't0013', x='0', y='-2241', n=1)
    x249 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 79.01373 187.4261)', 'font-size': '61', 'font-family': F['f04']})
    S(x249, 't0014', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M253.4919 444.6095H253.7218C255.1071 444.5859 256.1431 444.2691 256.8299 443.659 257.5166 443.0488 257.86 442.1307 257.86 440.9046 257.86 440.4153 257.7907 439.8582 257.6522 439.2334 257.5137 438.6085 257.4444 438.19 257.4444 437.9778 257.4444 437.571 257.5844 437.2394 257.8644 436.983 258.1444 436.7266 258.5674 436.5895 259.1333 436.5718V435.8468C258.5674 435.8291 258.1444 435.692 257.8644 435.4356 257.5844 435.1792 257.4444 434.8476 257.4444 434.4408 257.4444 434.2286 257.5137 433.8101 257.6522 433.1852 257.7907 432.5604 257.86 432.0033 257.86 431.514 257.86 430.2466 257.5166 429.3079 256.8299 428.6977 256.1431 428.0876 255.1071 427.7708 253.7218 427.7472H253.4919V428.4192H253.6245C254.4793 428.4192 255.1483 428.6417 255.6317 429.0868 256.1151 429.5319 256.3568 430.2879 256.3568 431.3549 256.3568 431.7675 256.2978 432.2774 256.1799 432.8846 256.062 433.4917 256.0031 433.925 256.0031 434.1844 256.0031 434.6855 256.1505 435.0966 256.4452 435.4179 256.74 435.7392 257.0907 435.9764 257.4974 436.1297V436.2889C257.0907 436.4421 256.74 436.6794 256.4452 437.0007 256.1505 437.322 256.0031 437.7331 256.0031 438.2342 256.0031 438.4936 256.062 438.9268 256.1799 439.534 256.2978 440.1412 256.3568 440.6511 256.3568 441.0637 256.3568 442.0894 256.1151 442.8248 255.6317 443.2699 255.1483 443.715 254.4793 443.9375 253.6245 443.9375H253.4919ZM236.0479 444.6095H236.2778V443.9375H236.1451C235.2904 443.9375 234.6213 443.715 234.1379 443.2699 233.6545 442.8248 233.4128 442.0924 233.4128 441.0726 233.4128 440.6599 233.4718 440.15 233.5897 439.5429 233.7076 438.9357 233.7665 438.5024 233.7665 438.243 233.7665 437.742 233.6192 437.3308 233.3244 437.0095 233.0297 436.6883 232.6789 436.451 232.2722 436.2977V436.1386C232.6789 435.9853 233.0297 435.748 233.3244 435.4267 233.6192 435.1055 233.7665 434.6943 233.7665 434.1932 233.7665 433.9339 233.7076 433.5006 233.5897 432.8934 233.4718 432.2862 233.4128 431.7763 233.4128 431.3637 233.4128 430.2908 233.6545 429.5319 234.1379 429.0868 234.6213 428.6417 235.2904 428.4192 236.1451 428.4192H236.2778V427.7472H236.0479C234.6626 427.7708 233.6265 428.0876 232.9398 428.6977 232.253 429.3079 231.9096 430.2496 231.9096 431.5229 231.9096 432.0121 231.9789 432.5692 232.1174 433.1941 232.256 433.8189 232.3252 434.2375 232.3252 434.4497 232.3252 434.8564 232.1852 435.188 231.9052 435.4444 231.6252 435.7009 231.2023 435.8379 230.6364 435.8556V436.5807C231.2023 436.5984 231.6252 436.7354 231.9052 436.9918 232.1852 437.2483 232.3252 437.5799 232.3252 437.9866 232.3252 438.1988 232.256 438.6174 232.1174 439.2422 231.9789 439.8671 231.9096 440.4241 231.9096 440.9134 231.9096 442.1337 232.253 443.0488 232.9398 443.659 233.6265 444.2691 234.6626 444.5859 236.0479 444.6095Z', 'fill-rule': 'evenodd'})
    x250 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 76.13746 179.83603)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x250, 't0015', x='0', y='-2241', n=1)
    x251 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 79.51062 181.04193)', 'font-size': '61', 'font-family': F['f04']})
    S(x251, 't0016', x='0', y='-2241', n=1)
    g252 = E(g232, 'g', {'clip-path': 'url(#clip_7)'})
    E(g252, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M10.58182 60.96H27.49091V77.759998H10.58182Z', 'fill': P['c09']})
    E(g252, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M10.58182 60.96H27.49091V77.759998H10.58182Z'})
    g253 = E(g232, 'g', {'clip-path': 'url(#clip_8)'})
    E(g253, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M27.49091 60.96H44.4V77.759998H27.49091Z', 'fill': P['c11']})
    E(g253, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M27.49091 60.96H44.4V77.759998H27.49091Z'})
    g254 = E(g232, 'g', {'clip-path': 'url(#clip_9)'})
    E(g254, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M44.4 60.96H61.30909V77.759998H44.4Z', 'fill': P['c12']})
    E(g254, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M44.4 60.96H61.30909V77.759998H44.4Z'})
    g255 = E(g232, 'g', {'clip-path': 'url(#clip_10)'})
    E(g255, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M61.30909 60.96H78.21818V77.759998H61.30909Z', 'fill': P['c11']})
    E(g255, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M61.30909 60.96H78.21818V77.759998H61.30909Z'})
    g256 = E(g232, 'g', {'clip-path': 'url(#clip_11)'})
    E(g256, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M10.58182 44.16H27.49091V60.96H10.58182Z', 'fill': P['c11']})
    E(g256, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M10.58182 44.16H27.49091V60.96H10.58182Z'})
    g257 = E(g232, 'g', {'clip-path': 'url(#clip_12)'})
    E(g257, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M27.49091 44.16H44.4V60.96H27.49091Z', 'fill': P['c13']})
    E(g257, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M27.49091 44.16H44.4V60.96H27.49091Z'})
    g258 = E(g232, 'g', {'clip-path': 'url(#clip_13)'})
    E(g258, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M44.4 44.16H61.30909V60.96H44.4Z', 'fill': P['c14']})
    E(g258, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M44.4 44.16H61.30909V60.96H44.4Z'})
    g259 = E(g232, 'g', {'clip-path': 'url(#clip_14)'})
    E(g259, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M61.30909 44.16H78.21818V60.96H61.30909Z', 'fill': P['c15']})
    E(g259, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M61.30909 44.16H78.21818V60.96H61.30909Z'})
    g260 = E(g232, 'g', {'clip-path': 'url(#clip_15)'})
    E(g260, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M10.58182 27.36H27.49091V44.16H10.58182Z', 'fill': P['c12']})
    E(g260, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M10.58182 27.36H27.49091V44.16H10.58182Z'})
    g261 = E(g232, 'g', {'clip-path': 'url(#clip_16)'})
    E(g261, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M27.49091 27.36H44.4V44.16H27.49091Z', 'fill': P['c14']})
    E(g261, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M27.49091 27.36H44.4V44.16H27.49091Z'})
    g262 = E(g232, 'g', {'clip-path': 'url(#clip_17)'})
    E(g262, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M44.4 27.36H61.30909V44.16H44.4Z', 'fill': P['c16']})
    E(g262, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M44.4 27.36H61.30909V44.16H44.4Z'})
    g263 = E(g232, 'g', {'clip-path': 'url(#clip_18)'})
    E(g263, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M61.30909 27.36H78.21818V44.16H61.30909Z', 'fill': P['c17']})
    E(g263, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M61.30909 27.36H78.21818V44.16H61.30909Z'})
    g264 = E(g232, 'g', {'clip-path': 'url(#clip_19)'})
    E(g264, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M10.58182 10.56H27.49091V27.36H10.58182Z', 'fill': P['c11']})
    E(g264, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M10.58182 10.56H27.49091V27.36H10.58182Z'})
    g265 = E(g232, 'g', {'clip-path': 'url(#clip_20)'})
    E(g265, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M27.49091 10.56H44.4V27.36H27.49091Z', 'fill': P['c15']})
    E(g265, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M27.49091 10.56H44.4V27.36H27.49091Z'})
    g266 = E(g232, 'g', {'clip-path': 'url(#clip_21)'})
    E(g266, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M44.4 10.56H61.30909V27.36H44.4Z', 'fill': P['c17']})
    E(g266, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M44.4 10.56H61.30909V27.36H44.4Z'})
    g267 = E(g232, 'g', {'clip-path': 'url(#clip_22)'})
    E(g267, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'd': 'M61.30909 10.56H78.21818V27.36H61.30909Z', 'fill': P['c18']})
    E(g267, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M61.30909 10.56H78.21818V27.36H61.30909Z'})
    g268 = E(g232, 'g', {'clip-path': 'url(#clip_23)'})
    E(g268, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M10.58182 27.36H78.21818'})
    g269 = E(g232, 'g', {'clip-path': 'url(#clip_24)'})
    E(g269, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M10.58182 44.16H78.21818'})
    g270 = E(g232, 'g', {'clip-path': 'url(#clip_25)'})
    E(g270, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M10.58182 60.96H78.21818'})
    g271 = E(g232, 'g', {'clip-path': 'url(#clip_26)'})
    E(g271, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M27.49091 10.56V77.76'})
    g272 = E(g232, 'g', {'clip-path': 'url(#clip_27)'})
    E(g272, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M44.4 10.56V77.76'})
    g273 = E(g232, 'g', {'clip-path': 'url(#clip_28)'})
    E(g273, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M61.30909 10.56V77.76'})
    g274 = E(g232, 'g', {'clip-path': 'url(#clip_29)'})
    E(g274, 'path', {'transform': 'matrix(.3650613,0,0,-.36222596,174.11592,103.91167)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M10.58182 10.56H78.21818V77.759998H10.58182Z'})
    g275 = E(g232, 'g', {'clip-path': 'url(#clip_30)'})
    E(g275, 'path', {'transform': 'matrix(.36327417,0,0,-.36222596,143.47193,103.91167)', 'd': 'M8.045455 60.96H24.954545V77.759998H8.045455Z', 'fill': P['c19']})
    E(g275, 'path', {'transform': 'matrix(.36327417,0,0,-.36222596,143.47193,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 60.96H24.954545V77.759998H8.045455Z'})
    g276 = E(g232, 'g', {'clip-path': 'url(#clip_31)'})
    E(g276, 'path', {'transform': 'matrix(.36327417,0,0,-.36222596,143.47193,103.91167)', 'd': 'M8.045455 44.16H24.954545V60.96H8.045455Z', 'fill': P['c20']})
    E(g276, 'path', {'transform': 'matrix(.36327417,0,0,-.36222596,143.47193,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 44.16H24.954545V60.96H8.045455Z'})
    g277 = E(g232, 'g', {'clip-path': 'url(#clip_32)'})
    E(g277, 'path', {'transform': 'matrix(.36327417,0,0,-.36222596,143.47193,103.91167)', 'd': 'M8.045455 27.36H24.954545V44.16H8.045455Z', 'fill': P['c17']})
    E(g277, 'path', {'transform': 'matrix(.36327417,0,0,-.36222596,143.47193,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 27.36H24.954545V44.16H8.045455Z'})
    g278 = E(g232, 'g', {'clip-path': 'url(#clip_33)'})
    E(g278, 'path', {'transform': 'matrix(.36327417,0,0,-.36222596,143.47193,103.91167)', 'd': 'M8.045455 10.56H24.954545V27.36H8.045455Z', 'fill': P['c21']})
    E(g278, 'path', {'transform': 'matrix(.36327417,0,0,-.36222596,143.47193,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 10.56H24.954545V27.36H8.045455Z'})
    g279 = E(g232, 'g', {'clip-path': 'url(#clip_34)'})
    E(g279, 'path', {'transform': 'matrix(.36327417,0,0,-.36222596,143.47193,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 27.36H24.95454'})
    g280 = E(g232, 'g', {'clip-path': 'url(#clip_35)'})
    E(g280, 'path', {'transform': 'matrix(.36327417,0,0,-.36222596,143.47193,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 44.16H24.95454'})
    g281 = E(g232, 'g', {'clip-path': 'url(#clip_36)'})
    E(g281, 'path', {'transform': 'matrix(.36327417,0,0,-.36222596,143.47193,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 60.96H24.95454'})
    g282 = E(g232, 'g', {'clip-path': 'url(#clip_37)'})
    E(g282, 'path', {'transform': 'matrix(.36327417,0,0,-.36222596,143.47193,103.91167)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 10.56H24.954545V77.759998H8.045455Z'})
    g283 = E(g232, 'g', {'clip-path': 'url(#clip_38)'})
    E(g283, 'path', {'transform': 'matrix(.36542449,0,0,-.36222596,129.71045,103.91167)', 'd': 'M8.045455 60.96H24.954545V77.759998H8.045455Z', 'fill': P['c22']})
    E(g283, 'path', {'transform': 'matrix(.36542449,0,0,-.36222596,129.71045,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 60.96H24.954545V77.759998H8.045455Z'})
    g284 = E(g232, 'g', {'clip-path': 'url(#clip_39)'})
    E(g284, 'path', {'transform': 'matrix(.36542449,0,0,-.36222596,129.71045,103.91167)', 'd': 'M8.045455 44.16H24.954545V60.96H8.045455Z', 'fill': P['c23']})
    E(g284, 'path', {'transform': 'matrix(.36542449,0,0,-.36222596,129.71045,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 44.16H24.954545V60.96H8.045455Z'})
    g285 = E(g232, 'g', {'clip-path': 'url(#clip_40)'})
    E(g285, 'path', {'transform': 'matrix(.36542449,0,0,-.36222596,129.71045,103.91167)', 'd': 'M8.045455 27.36H24.954545V44.16H8.045455Z', 'fill': P['c24']})
    E(g285, 'path', {'transform': 'matrix(.36542449,0,0,-.36222596,129.71045,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 27.36H24.954545V44.16H8.045455Z'})
    g286 = E(g232, 'g', {'clip-path': 'url(#clip_41)'})
    E(g286, 'path', {'transform': 'matrix(.36542449,0,0,-.36222596,129.71045,103.91167)', 'd': 'M8.045455 10.56H24.954545V27.36H8.045455Z', 'fill': P['c17']})
    E(g286, 'path', {'transform': 'matrix(.36542449,0,0,-.36222596,129.71045,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 10.56H24.954545V27.36H8.045455Z'})
    g287 = E(g232, 'g', {'clip-path': 'url(#clip_42)'})
    E(g287, 'path', {'transform': 'matrix(.36542449,0,0,-.36222596,129.71045,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 27.36H24.95454'})
    g288 = E(g232, 'g', {'clip-path': 'url(#clip_43)'})
    E(g288, 'path', {'transform': 'matrix(.36542449,0,0,-.36222596,129.71045,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 44.16H24.95454'})
    g289 = E(g232, 'g', {'clip-path': 'url(#clip_44)'})
    E(g289, 'path', {'transform': 'matrix(.36542449,0,0,-.36222596,129.71045,103.91167)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 60.96H24.95454'})
    g290 = E(g232, 'g', {'clip-path': 'url(#clip_45)'})
    E(g290, 'path', {'transform': 'matrix(.36542449,0,0,-.36222596,129.71045,103.91167)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M8.045455 10.56H24.954545V77.759998H8.045455Z'})
    g291 = E(g232, 'g', {'clip-path': 'url(#clip_46)'})
    E(g291, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M15.65455 166.8H32.56364V183.6H15.65455Z', 'fill': P['c25']})
    E(g291, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65455 166.8H32.56364V183.6H15.65455Z'})
    g292 = E(g232, 'g', {'clip-path': 'url(#clip_47)'})
    E(g292, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M32.56364 166.8H49.472734V183.6H32.56364Z', 'fill': P['c26']})
    E(g292, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 166.8H49.472734V183.6H32.56364Z'})
    g293 = E(g232, 'g', {'clip-path': 'url(#clip_48)'})
    E(g293, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M15.65455 150H32.56364V166.8H15.65455Z', 'fill': P['c26']})
    E(g293, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65455 150H32.56364V166.8H15.65455Z'})
    g294 = E(g232, 'g', {'clip-path': 'url(#clip_49)'})
    E(g294, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M32.56364 150H49.472734V166.8H32.56364Z', 'fill': P['c27']})
    E(g294, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 150H49.472734V166.8H32.56364Z'})
    g295 = E(g232, 'g', {'clip-path': 'url(#clip_50)'})
    E(g295, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M49.47273 150H66.38182V166.8H49.47273Z', 'fill': P['c11']})
    E(g295, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 150H66.38182V166.8H49.47273Z'})
    g296 = E(g232, 'g', {'clip-path': 'url(#clip_51)'})
    E(g296, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M117.1091 150H134.01819V166.8H117.1091Z', 'fill': P['c28']})
    E(g296, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 150H134.01819V166.8H117.1091Z'})
    g297 = E(g232, 'g', {'clip-path': 'url(#clip_52)'})
    E(g297, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M32.56364 133.2H49.472734V150H32.56364Z', 'fill': P['c11']})
    E(g297, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 133.2H49.472734V150H32.56364Z'})
    g298 = E(g232, 'g', {'clip-path': 'url(#clip_53)'})
    E(g298, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M49.47273 133.2H66.38182V150H49.47273Z', 'fill': P['c25']})
    E(g298, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 133.2H66.38182V150H49.47273Z'})
    g299 = E(g232, 'g', {'clip-path': 'url(#clip_54)'})
    E(g299, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M66.38182 133.2H83.29091V150H66.38182Z', 'fill': P['c29']})
    E(g299, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 133.2H83.29091V150H66.38182Z'})
    g300 = E(g232, 'g', {'clip-path': 'url(#clip_55)'})
    E(g300, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M49.47273 116.4H66.38182V133.2H49.47273Z', 'fill': P['c29']})
    E(g300, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 116.4H66.38182V133.2H49.47273Z'})
    g301 = E(g232, 'g', {'clip-path': 'url(#clip_56)'})
    E(g301, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M66.38182 116.4H83.29091V133.2H66.38182Z', 'fill': P['c17']})
    E(g301, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 116.4H83.29091V133.2H66.38182Z'})
    g302 = E(g232, 'g', {'clip-path': 'url(#clip_57)'})
    E(g302, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M83.29091 116.4H100.2V133.2H83.29091Z', 'fill': P['c25']})
    E(g302, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 116.4H100.2V133.2H83.29091Z'})
    g303 = E(g232, 'g', {'clip-path': 'url(#clip_58)'})
    E(g303, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M66.38182 99.6H83.29091V116.399997H66.38182Z', 'fill': P['c25']})
    E(g303, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 99.6H83.29091V116.399997H66.38182Z'})
    g304 = E(g232, 'g', {'clip-path': 'url(#clip_59)'})
    E(g304, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M83.29091 99.6H100.2V116.399997H83.29091Z', 'fill': P['c30']})
    E(g304, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 99.6H100.2V116.399997H83.29091Z'})
    g305 = E(g232, 'g', {'clip-path': 'url(#clip_60)'})
    E(g305, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M100.2 99.6H117.109088V116.399997H100.2Z', 'fill': P['c31']})
    E(g305, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 99.6H117.109088V116.399997H100.2Z'})
    g306 = E(g232, 'g', {'clip-path': 'url(#clip_61)'})
    E(g306, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M134.0182 99.6H150.92729V116.399997H134.0182Z', 'fill': P['c32']})
    E(g306, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 99.6H150.92729V116.399997H134.0182Z'})
    g307 = E(g232, 'g', {'clip-path': 'url(#clip_62)'})
    E(g307, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M83.29091 82.8H100.2V99.600009H83.29091Z', 'fill': P['c31']})
    E(g307, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 82.8H100.2V99.600009H83.29091Z'})
    g308 = E(g232, 'g', {'clip-path': 'url(#clip_63)'})
    E(g308, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M100.2 82.8H117.109088V99.600009H100.2Z', 'fill': P['c33']})
    E(g308, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 82.8H117.109088V99.600009H100.2Z'})
    g309 = E(g232, 'g', {'clip-path': 'url(#clip_64)'})
    E(g309, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M117.1091 82.8H134.01819V99.600009H117.1091Z', 'fill': P['c34']})
    E(g309, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 82.8H134.01819V99.600009H117.1091Z'})
    g310 = E(g232, 'g', {'clip-path': 'url(#clip_65)'})
    E(g310, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M32.56364 66H49.472734V82.8H32.56364Z', 'fill': P['c28']})
    E(g310, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 66H49.472734V82.8H32.56364Z'})
    g311 = E(g232, 'g', {'clip-path': 'url(#clip_66)'})
    E(g311, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M100.2 66H117.109088V82.8H100.2Z', 'fill': P['c34']})
    E(g311, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 66H117.109088V82.8H100.2Z'})
    g312 = E(g232, 'g', {'clip-path': 'url(#clip_67)'})
    E(g312, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M117.1091 66H134.01819V82.8H117.1091Z', 'fill': P['c35']})
    E(g312, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 66H134.01819V82.8H117.1091Z'})
    g313 = E(g232, 'g', {'clip-path': 'url(#clip_68)'})
    E(g313, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M83.29091 49.2H100.2V66H83.29091Z', 'fill': P['c32']})
    E(g313, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 49.2H100.2V66H83.29091Z'})
    g314 = E(g232, 'g', {'clip-path': 'url(#clip_69)'})
    E(g314, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M134.0182 49.2H150.92729V66H134.0182Z', 'fill': P['c13']})
    E(g314, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 49.2H150.92729V66H134.0182Z'})
    g315 = E(g232, 'g', {'clip-path': 'url(#clip_70)'})
    E(g315, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M150.9273 49.2H167.8364V66H150.9273Z', 'fill': P['c20']})
    E(g315, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 49.2H167.8364V66H150.9273Z'})
    g316 = E(g232, 'g', {'clip-path': 'url(#clip_71)'})
    E(g316, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M134.0182 32.4H150.92729V49.2H134.0182Z', 'fill': P['c20']})
    E(g316, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 32.4H150.92729V49.2H134.0182Z'})
    g317 = E(g232, 'g', {'clip-path': 'url(#clip_72)'})
    E(g317, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M150.9273 32.4H167.8364V49.2H150.9273Z', 'fill': P['c34']})
    E(g317, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 32.4H167.8364V49.2H150.9273Z'})
    g318 = E(g232, 'g', {'clip-path': 'url(#clip_73)'})
    E(g318, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M167.8364 32.4H184.74549V49.2H167.8364Z', 'fill': P['c36']})
    E(g318, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M167.8364 32.4H184.74549V49.2H167.8364Z'})
    g319 = E(g232, 'g', {'clip-path': 'url(#clip_74)'})
    E(g319, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M150.9273 15.6H167.8364V32.4H150.9273Z', 'fill': P['c36']})
    E(g319, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 15.6H167.8364V32.4H150.9273Z'})
    g320 = E(g232, 'g', {'clip-path': 'url(#clip_75)'})
    E(g320, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'd': 'M167.8364 15.6H184.74549V32.4H167.8364Z', 'fill': P['c37']})
    E(g320, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M167.8364 15.6H184.74549V32.4H167.8364Z'})
    g321 = E(g232, 'g', {'clip-path': 'url(#clip_76)'})
    E(g321, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65455 32.4H184.7455'})
    g322 = E(g232, 'g', {'clip-path': 'url(#clip_77)'})
    E(g322, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65455 49.2H184.7455'})
    g323 = E(g232, 'g', {'clip-path': 'url(#clip_78)'})
    E(g323, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65455 66H184.7455'})
    g324 = E(g232, 'g', {'clip-path': 'url(#clip_79)'})
    E(g324, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65455 82.8H184.7455'})
    g325 = E(g232, 'g', {'clip-path': 'url(#clip_80)'})
    E(g325, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65455 99.6H184.7455'})
    g326 = E(g232, 'g', {'clip-path': 'url(#clip_81)'})
    E(g326, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65455 116.4H184.7455'})
    g327 = E(g232, 'g', {'clip-path': 'url(#clip_82)'})
    E(g327, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65455 133.2H184.7455'})
    g328 = E(g232, 'g', {'clip-path': 'url(#clip_83)'})
    E(g328, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65455 150H184.7455'})
    g329 = E(g232, 'g', {'clip-path': 'url(#clip_84)'})
    E(g329, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65455 166.8H184.7455'})
    g330 = E(g232, 'g', {'clip-path': 'url(#clip_85)'})
    E(g330, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 15.6V183.6'})
    g331 = E(g232, 'g', {'clip-path': 'url(#clip_86)'})
    E(g331, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 15.6V183.6'})
    g332 = E(g232, 'g', {'clip-path': 'url(#clip_87)'})
    E(g332, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 15.6V183.6'})
    g333 = E(g232, 'g', {'clip-path': 'url(#clip_88)'})
    E(g333, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 15.6V183.6'})
    g334 = E(g232, 'g', {'clip-path': 'url(#clip_89)'})
    E(g334, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 15.6V183.6'})
    g335 = E(g232, 'g', {'clip-path': 'url(#clip_90)'})
    E(g335, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 15.6V183.6'})
    g336 = E(g232, 'g', {'clip-path': 'url(#clip_91)'})
    E(g336, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 15.6V183.6'})
    g337 = E(g232, 'g', {'clip-path': 'url(#clip_92)'})
    E(g337, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 15.6V183.6'})
    g338 = E(g232, 'g', {'clip-path': 'url(#clip_93)'})
    E(g338, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M167.8364 15.6V183.6'})
    g339 = E(g232, 'g', {'clip-path': 'url(#clip_94)'})
    E(g339, 'path', {'transform': 'matrix(.36281768,0,0,-.36322276,218.66327,142.35855)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65455 15.6H184.74546V183.6H15.65455Z'})
    E(g232, 'path', {'transform': 'matrix(-.0000256,-0,0,-.0000256,230.6709,87.89892)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1102199 473169'})
    E(g232, 'path', {'transform': 'matrix(-.0000256,-0,0,.0000256,230.63996,93.80336)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1109303 244763'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,230.61589,87.91576)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H232757V229985H0Z'})
    g340 = E(g232, 'g', {'clip-path': 'url(#clip_95)'})
    E(g340, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M15.65454 166.8H32.56363V183.6H15.65454Z', 'fill': P['c09']})
    E(g340, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65454 166.8H32.56363V183.6H15.65454Z'})
    g341 = E(g232, 'g', {'clip-path': 'url(#clip_96)'})
    E(g341, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M32.56364 166.8H49.472734V183.6H32.56364Z', 'fill': P['c29']})
    E(g341, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 166.8H49.472734V183.6H32.56364Z'})
    g342 = E(g232, 'g', {'clip-path': 'url(#clip_97)'})
    E(g342, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M49.47273 166.8H66.38182V183.6H49.47273Z', 'fill': P['c20']})
    E(g342, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 166.8H66.38182V183.6H49.47273Z'})
    g343 = E(g232, 'g', {'clip-path': 'url(#clip_98)'})
    E(g343, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M66.38182 166.8H83.29091V183.6H66.38182Z', 'fill': P['c38']})
    E(g343, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 166.8H83.29091V183.6H66.38182Z'})
    g344 = E(g232, 'g', {'clip-path': 'url(#clip_99)'})
    E(g344, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M83.29091 166.8H100.2V183.6H83.29091Z', 'fill': P['c39']})
    E(g344, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 166.8H100.2V183.6H83.29091Z'})
    g345 = E(g232, 'g', {'clip-path': 'url(#clip_100)'})
    E(g345, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M100.2 166.8H117.109088V183.6H100.2Z', 'fill': P['c25']})
    E(g345, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 166.8H117.109088V183.6H100.2Z'})
    g346 = E(g232, 'g', {'clip-path': 'url(#clip_101)'})
    E(g346, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M117.1091 166.8H134.01819V183.6H117.1091Z', 'fill': P['c26']})
    E(g346, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 166.8H134.01819V183.6H117.1091Z'})
    g347 = E(g232, 'g', {'clip-path': 'url(#clip_102)'})
    E(g347, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M134.0182 166.8H150.92729V183.6H134.0182Z', 'fill': P['c40']})
    E(g347, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 166.8H150.92729V183.6H134.0182Z'})
    g348 = E(g232, 'g', {'clip-path': 'url(#clip_103)'})
    E(g348, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M150.9273 166.8H167.8364V183.6H150.9273Z', 'fill': P['c41']})
    E(g348, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 166.8H167.8364V183.6H150.9273Z'})
    g349 = E(g232, 'g', {'clip-path': 'url(#clip_104)'})
    E(g349, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M167.8364 166.8H184.74549V183.6H167.8364Z', 'fill': P['c42']})
    E(g349, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M167.8364 166.8H184.74549V183.6H167.8364Z'})
    g350 = E(g232, 'g', {'clip-path': 'url(#clip_105)'})
    E(g350, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M15.65454 150H32.56363V166.8H15.65454Z', 'fill': P['c29']})
    E(g350, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65454 150H32.56363V166.8H15.65454Z'})
    g351 = E(g232, 'g', {'clip-path': 'url(#clip_106)'})
    E(g351, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M32.56364 150H49.472734V166.8H32.56364Z', 'fill': P['c43']})
    E(g351, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 150H49.472734V166.8H32.56364Z'})
    g352 = E(g232, 'g', {'clip-path': 'url(#clip_107)'})
    E(g352, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M49.47273 150H66.38182V166.8H49.47273Z', 'fill': P['c44']})
    E(g352, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 150H66.38182V166.8H49.47273Z'})
    g353 = E(g232, 'g', {'clip-path': 'url(#clip_108)'})
    E(g353, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M66.38182 150H83.29091V166.8H66.38182Z', 'fill': P['c45']})
    E(g353, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 150H83.29091V166.8H66.38182Z'})
    g354 = E(g232, 'g', {'clip-path': 'url(#clip_109)'})
    E(g354, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M83.29091 150H100.2V166.8H83.29091Z', 'fill': P['c17']})
    E(g354, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 150H100.2V166.8H83.29091Z'})
    g355 = E(g232, 'g', {'clip-path': 'url(#clip_110)'})
    E(g355, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M100.2 150H117.109088V166.8H100.2Z', 'fill': P['c19']})
    E(g355, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 150H117.109088V166.8H100.2Z'})
    g356 = E(g232, 'g', {'clip-path': 'url(#clip_111)'})
    E(g356, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M117.1091 150H134.01819V166.8H117.1091Z', 'fill': P['c39']})
    E(g356, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 150H134.01819V166.8H117.1091Z'})
    g357 = E(g232, 'g', {'clip-path': 'url(#clip_112)'})
    E(g357, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M134.0182 150H150.92729V166.8H134.0182Z', 'fill': P['c46']})
    E(g357, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 150H150.92729V166.8H134.0182Z'})
    g358 = E(g232, 'g', {'clip-path': 'url(#clip_113)'})
    E(g358, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M150.9273 150H167.8364V166.8H150.9273Z', 'fill': P['c47']})
    E(g358, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 150H167.8364V166.8H150.9273Z'})
    g359 = E(g232, 'g', {'clip-path': 'url(#clip_114)'})
    E(g359, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M167.8364 150H184.74549V166.8H167.8364Z', 'fill': P['c48']})
    E(g359, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M167.8364 150H184.74549V166.8H167.8364Z'})
    g360 = E(g232, 'g', {'clip-path': 'url(#clip_115)'})
    E(g360, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M15.65454 133.2H32.56363V150H15.65454Z', 'fill': P['c20']})
    E(g360, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65454 133.2H32.56363V150H15.65454Z'})
    g361 = E(g232, 'g', {'clip-path': 'url(#clip_116)'})
    E(g361, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M32.56364 133.2H49.472734V150H32.56364Z', 'fill': P['c44']})
    E(g361, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 133.2H49.472734V150H32.56364Z'})
    g362 = E(g232, 'g', {'clip-path': 'url(#clip_117)'})
    E(g362, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M49.47273 133.2H66.38182V150H49.47273Z', 'fill': P['c49']})
    E(g362, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 133.2H66.38182V150H49.47273Z'})
    g363 = E(g232, 'g', {'clip-path': 'url(#clip_118)'})
    E(g363, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M66.38182 133.2H83.29091V150H66.38182Z', 'fill': P['c34']})
    E(g363, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 133.2H83.29091V150H66.38182Z'})
    g364 = E(g232, 'g', {'clip-path': 'url(#clip_119)'})
    E(g364, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M83.29091 133.2H100.2V150H83.29091Z', 'fill': P['c33']})
    E(g364, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 133.2H100.2V150H83.29091Z'})
    g365 = E(g232, 'g', {'clip-path': 'url(#clip_120)'})
    E(g365, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M100.2 133.2H117.109088V150H100.2Z', 'fill': P['c50']})
    E(g365, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 133.2H117.109088V150H100.2Z'})
    g366 = E(g232, 'g', {'clip-path': 'url(#clip_121)'})
    E(g366, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M117.1091 133.2H134.01819V150H117.1091Z', 'fill': P['c36']})
    E(g366, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 133.2H134.01819V150H117.1091Z'})
    g367 = E(g232, 'g', {'clip-path': 'url(#clip_122)'})
    E(g367, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M134.0182 133.2H150.92729V150H134.0182Z', 'fill': P['c51']})
    E(g367, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 133.2H150.92729V150H134.0182Z'})
    g368 = E(g232, 'g', {'clip-path': 'url(#clip_123)'})
    E(g368, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M150.9273 133.2H167.8364V150H150.9273Z', 'fill': P['c47']})
    E(g368, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 133.2H167.8364V150H150.9273Z'})
    g369 = E(g232, 'g', {'clip-path': 'url(#clip_124)'})
    E(g369, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M167.8364 133.2H184.74549V150H167.8364Z', 'fill': P['c48']})
    E(g369, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M167.8364 133.2H184.74549V150H167.8364Z'})
    g370 = E(g232, 'g', {'clip-path': 'url(#clip_125)'})
    E(g370, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M15.65454 116.4H32.56363V133.2H15.65454Z', 'fill': P['c38']})
    E(g370, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65454 116.4H32.56363V133.2H15.65454Z'})
    g371 = E(g232, 'g', {'clip-path': 'url(#clip_126)'})
    E(g371, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M32.56364 116.4H49.472734V133.2H32.56364Z', 'fill': P['c45']})
    E(g371, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 116.4H49.472734V133.2H32.56364Z'})
    g372 = E(g232, 'g', {'clip-path': 'url(#clip_127)'})
    E(g372, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M49.47273 116.4H66.38182V133.2H49.47273Z', 'fill': P['c34']})
    E(g372, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 116.4H66.38182V133.2H49.47273Z'})
    g373 = E(g232, 'g', {'clip-path': 'url(#clip_128)'})
    E(g373, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M66.38182 116.4H83.29091V133.2H66.38182Z', 'fill': P['c52']})
    E(g373, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 116.4H83.29091V133.2H66.38182Z'})
    g374 = E(g232, 'g', {'clip-path': 'url(#clip_129)'})
    E(g374, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M83.29091 116.4H100.2V133.2H83.29091Z', 'fill': P['c14']})
    E(g374, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 116.4H100.2V133.2H83.29091Z'})
    g375 = E(g232, 'g', {'clip-path': 'url(#clip_130)'})
    E(g375, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M100.2 116.4H117.109088V133.2H100.2Z', 'fill': P['c53']})
    E(g375, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 116.4H117.109088V133.2H100.2Z'})
    g376 = E(g232, 'g', {'clip-path': 'url(#clip_131)'})
    E(g376, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M117.1091 116.4H134.01819V133.2H117.1091Z', 'fill': P['c19']})
    E(g376, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 116.4H134.01819V133.2H117.1091Z'})
    g377 = E(g232, 'g', {'clip-path': 'url(#clip_132)'})
    E(g377, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M134.0182 116.4H150.92729V133.2H134.0182Z', 'fill': P['c51']})
    E(g377, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 116.4H150.92729V133.2H134.0182Z'})
    g378 = E(g232, 'g', {'clip-path': 'url(#clip_133)'})
    E(g378, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M150.9273 116.4H167.8364V133.2H150.9273Z', 'fill': P['c22']})
    E(g378, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 116.4H167.8364V133.2H150.9273Z'})
    g379 = E(g232, 'g', {'clip-path': 'url(#clip_134)'})
    E(g379, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M167.8364 116.4H184.74549V133.2H167.8364Z', 'fill': P['c40']})
    E(g379, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M167.8364 116.4H184.74549V133.2H167.8364Z'})
    g380 = E(g232, 'g', {'clip-path': 'url(#clip_135)'})
    E(g380, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M15.65454 99.6H32.56363V116.399997H15.65454Z', 'fill': P['c39']})
    E(g380, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65454 99.6H32.56363V116.399997H15.65454Z'})
    g381 = E(g232, 'g', {'clip-path': 'url(#clip_136)'})
    E(g381, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M32.56364 99.6H49.472734V116.399997H32.56364Z', 'fill': P['c17']})
    E(g381, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 99.6H49.472734V116.399997H32.56364Z'})
    g382 = E(g232, 'g', {'clip-path': 'url(#clip_137)'})
    E(g382, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M49.47273 99.6H66.38182V116.399997H49.47273Z', 'fill': P['c33']})
    E(g382, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 99.6H66.38182V116.399997H49.47273Z'})
    g383 = E(g232, 'g', {'clip-path': 'url(#clip_138)'})
    E(g383, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M66.38182 99.6H83.29091V116.399997H66.38182Z', 'fill': P['c14']})
    E(g383, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 99.6H83.29091V116.399997H66.38182Z'})
    g384 = E(g232, 'g', {'clip-path': 'url(#clip_139)'})
    E(g384, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M83.29091 99.6H100.2V116.399997H83.29091Z', 'fill': P['c32']})
    E(g384, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 99.6H100.2V116.399997H83.29091Z'})
    g385 = E(g232, 'g', {'clip-path': 'url(#clip_140)'})
    E(g385, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M100.2 99.6H117.109088V116.399997H100.2Z', 'fill': P['c20']})
    E(g385, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 99.6H117.109088V116.399997H100.2Z'})
    g386 = E(g232, 'g', {'clip-path': 'url(#clip_141)'})
    E(g386, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M117.1091 99.6H134.01819V116.399997H117.1091Z', 'fill': P['c11']})
    E(g386, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 99.6H134.01819V116.399997H117.1091Z'})
    g387 = E(g232, 'g', {'clip-path': 'url(#clip_142)'})
    E(g387, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M134.0182 99.6H150.92729V116.399997H134.0182Z', 'fill': P['c54']})
    E(g387, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 99.6H150.92729V116.399997H134.0182Z'})
    g388 = E(g232, 'g', {'clip-path': 'url(#clip_143)'})
    E(g388, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M150.9273 99.6H167.8364V116.399997H150.9273Z', 'fill': P['c12']})
    E(g388, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 99.6H167.8364V116.399997H150.9273Z'})
    g389 = E(g232, 'g', {'clip-path': 'url(#clip_144)'})
    E(g389, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M167.8364 99.6H184.74549V116.399997H167.8364Z', 'fill': P['c55']})
    E(g389, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M167.8364 99.6H184.74549V116.399997H167.8364Z'})
    g390 = E(g232, 'g', {'clip-path': 'url(#clip_145)'})
    E(g390, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M15.65454 82.8H32.56363V99.600009H15.65454Z', 'fill': P['c25']})
    E(g390, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65454 82.8H32.56363V99.600009H15.65454Z'})
    g391 = E(g232, 'g', {'clip-path': 'url(#clip_146)'})
    E(g391, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M32.56364 82.8H49.472734V99.600009H32.56364Z', 'fill': P['c19']})
    E(g391, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 82.8H49.472734V99.600009H32.56364Z'})
    g392 = E(g232, 'g', {'clip-path': 'url(#clip_147)'})
    E(g392, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M49.47273 82.8H66.38182V99.600009H49.47273Z', 'fill': P['c50']})
    E(g392, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 82.8H66.38182V99.600009H49.47273Z'})
    g393 = E(g232, 'g', {'clip-path': 'url(#clip_148)'})
    E(g393, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M66.38182 82.8H83.29091V99.600009H66.38182Z', 'fill': P['c53']})
    E(g393, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 82.8H83.29091V99.600009H66.38182Z'})
    g394 = E(g232, 'g', {'clip-path': 'url(#clip_149)'})
    E(g394, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M83.29091 82.8H100.2V99.600009H83.29091Z', 'fill': P['c20']})
    E(g394, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 82.8H100.2V99.600009H83.29091Z'})
    g395 = E(g232, 'g', {'clip-path': 'url(#clip_150)'})
    E(g395, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M100.2 82.8H117.109088V99.600009H100.2Z', 'fill': P['c56']})
    E(g395, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 82.8H117.109088V99.600009H100.2Z'})
    g396 = E(g232, 'g', {'clip-path': 'url(#clip_151)'})
    E(g396, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M117.1091 82.8H134.01819V99.600009H117.1091Z', 'fill': P['c49']})
    E(g396, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 82.8H134.01819V99.600009H117.1091Z'})
    g397 = E(g232, 'g', {'clip-path': 'url(#clip_152)'})
    E(g397, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M134.0182 82.8H150.92729V99.600009H134.0182Z', 'fill': P['c52']})
    E(g397, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 82.8H150.92729V99.600009H134.0182Z'})
    g398 = E(g232, 'g', {'clip-path': 'url(#clip_153)'})
    E(g398, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M150.9273 82.8H167.8364V99.600009H150.9273Z', 'fill': P['c57']})
    E(g398, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 82.8H167.8364V99.600009H150.9273Z'})
    g399 = E(g232, 'g', {'clip-path': 'url(#clip_154)'})
    E(g399, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M167.8364 82.8H184.74549V99.600009H167.8364Z', 'fill': P['c58']})
    E(g399, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M167.8364 82.8H184.74549V99.600009H167.8364Z'})
    g400 = E(g232, 'g', {'clip-path': 'url(#clip_155)'})
    E(g400, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M15.65454 66H32.56363V82.8H15.65454Z', 'fill': P['c26']})
    E(g400, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65454 66H32.56363V82.8H15.65454Z'})
    g401 = E(g232, 'g', {'clip-path': 'url(#clip_156)'})
    E(g401, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M32.56364 66H49.472734V82.8H32.56364Z', 'fill': P['c39']})
    E(g401, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 66H49.472734V82.8H32.56364Z'})
    g402 = E(g232, 'g', {'clip-path': 'url(#clip_157)'})
    E(g402, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M49.47273 66H66.38182V82.8H49.47273Z', 'fill': P['c36']})
    E(g402, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 66H66.38182V82.8H49.47273Z'})
    g403 = E(g232, 'g', {'clip-path': 'url(#clip_158)'})
    E(g403, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M66.38182 66H83.29091V82.8H66.38182Z', 'fill': P['c19']})
    E(g403, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 66H83.29091V82.8H66.38182Z'})
    g404 = E(g232, 'g', {'clip-path': 'url(#clip_159)'})
    E(g404, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M83.29091 66H100.2V82.8H83.29091Z', 'fill': P['c11']})
    E(g404, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 66H100.2V82.8H83.29091Z'})
    g405 = E(g232, 'g', {'clip-path': 'url(#clip_160)'})
    E(g405, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M100.2 66H117.109088V82.8H100.2Z', 'fill': P['c49']})
    E(g405, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 66H117.109088V82.8H100.2Z'})
    g406 = E(g232, 'g', {'clip-path': 'url(#clip_161)'})
    E(g406, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M117.1091 66H134.01819V82.8H117.1091Z', 'fill': P['c59']})
    E(g406, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 66H134.01819V82.8H117.1091Z'})
    g407 = E(g232, 'g', {'clip-path': 'url(#clip_162)'})
    E(g407, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M134.0182 66H150.92729V82.8H134.0182Z', 'fill': P['c60']})
    E(g407, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 66H150.92729V82.8H134.0182Z'})
    g408 = E(g232, 'g', {'clip-path': 'url(#clip_163)'})
    E(g408, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M150.9273 66H167.8364V82.8H150.9273Z', 'fill': P['c55']})
    E(g408, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 66H167.8364V82.8H150.9273Z'})
    g409 = E(g232, 'g', {'clip-path': 'url(#clip_164)'})
    E(g409, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M167.8364 66H184.74549V82.8H167.8364Z', 'fill': P['c43']})
    E(g409, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M167.8364 66H184.74549V82.8H167.8364Z'})
    g410 = E(g232, 'g', {'clip-path': 'url(#clip_165)'})
    E(g410, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M15.65454 49.2H32.56363V66H15.65454Z', 'fill': P['c40']})
    E(g410, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65454 49.2H32.56363V66H15.65454Z'})
    g411 = E(g232, 'g', {'clip-path': 'url(#clip_166)'})
    E(g411, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M32.56364 49.2H49.472734V66H32.56364Z', 'fill': P['c46']})
    E(g411, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 49.2H49.472734V66H32.56364Z'})
    g412 = E(g232, 'g', {'clip-path': 'url(#clip_167)'})
    E(g412, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M49.47273 49.2H66.38182V66H49.47273Z', 'fill': P['c51']})
    E(g412, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 49.2H66.38182V66H49.47273Z'})
    g413 = E(g232, 'g', {'clip-path': 'url(#clip_168)'})
    E(g413, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M66.38182 49.2H83.29091V66H66.38182Z', 'fill': P['c51']})
    E(g413, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 49.2H83.29091V66H66.38182Z'})
    g414 = E(g232, 'g', {'clip-path': 'url(#clip_169)'})
    E(g414, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M83.29091 49.2H100.2V66H83.29091Z', 'fill': P['c54']})
    E(g414, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 49.2H100.2V66H83.29091Z'})
    g415 = E(g232, 'g', {'clip-path': 'url(#clip_170)'})
    E(g415, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M100.2 49.2H117.109088V66H100.2Z', 'fill': P['c52']})
    E(g415, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 49.2H117.109088V66H100.2Z'})
    g416 = E(g232, 'g', {'clip-path': 'url(#clip_171)'})
    E(g416, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M117.1091 49.2H134.01819V66H117.1091Z', 'fill': P['c60']})
    E(g416, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 49.2H134.01819V66H117.1091Z'})
    g417 = E(g232, 'g', {'clip-path': 'url(#clip_172)'})
    E(g417, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M134.0182 49.2H150.92729V66H134.0182Z', 'fill': P['c61']})
    E(g417, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 49.2H150.92729V66H134.0182Z'})
    g418 = E(g232, 'g', {'clip-path': 'url(#clip_173)'})
    E(g418, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M150.9273 49.2H167.8364V66H150.9273Z', 'fill': P['c42']})
    E(g418, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 49.2H167.8364V66H150.9273Z'})
    g419 = E(g232, 'g', {'clip-path': 'url(#clip_174)'})
    E(g419, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M167.8364 49.2H184.74549V66H167.8364Z', 'fill': P['c41']})
    E(g419, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M167.8364 49.2H184.74549V66H167.8364Z'})
    g420 = E(g232, 'g', {'clip-path': 'url(#clip_175)'})
    E(g420, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M15.65454 32.4H32.56363V49.2H15.65454Z', 'fill': P['c41']})
    E(g420, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65454 32.4H32.56363V49.2H15.65454Z'})
    g421 = E(g232, 'g', {'clip-path': 'url(#clip_176)'})
    E(g421, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M32.56364 32.4H49.472734V49.2H32.56364Z', 'fill': P['c47']})
    E(g421, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 32.4H49.472734V49.2H32.56364Z'})
    g422 = E(g232, 'g', {'clip-path': 'url(#clip_177)'})
    E(g422, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M49.47273 32.4H66.38182V49.2H49.47273Z', 'fill': P['c47']})
    E(g422, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 32.4H66.38182V49.2H49.47273Z'})
    g423 = E(g232, 'g', {'clip-path': 'url(#clip_178)'})
    E(g423, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M66.38182 32.4H83.29091V49.2H66.38182Z', 'fill': P['c22']})
    E(g423, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 32.4H83.29091V49.2H66.38182Z'})
    g424 = E(g232, 'g', {'clip-path': 'url(#clip_179)'})
    E(g424, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M83.29091 32.4H100.2V49.2H83.29091Z', 'fill': P['c12']})
    E(g424, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 32.4H100.2V49.2H83.29091Z'})
    g425 = E(g232, 'g', {'clip-path': 'url(#clip_180)'})
    E(g425, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M100.2 32.4H117.109088V49.2H100.2Z', 'fill': P['c57']})
    E(g425, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 32.4H117.109088V49.2H100.2Z'})
    g426 = E(g232, 'g', {'clip-path': 'url(#clip_181)'})
    E(g426, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M117.1091 32.4H134.01819V49.2H117.1091Z', 'fill': P['c55']})
    E(g426, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 32.4H134.01819V49.2H117.1091Z'})
    g427 = E(g232, 'g', {'clip-path': 'url(#clip_182)'})
    E(g427, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M134.0182 32.4H150.92729V49.2H134.0182Z', 'fill': P['c42']})
    E(g427, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 32.4H150.92729V49.2H134.0182Z'})
    g428 = E(g232, 'g', {'clip-path': 'url(#clip_183)'})
    E(g428, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M150.9273 32.4H167.8364V49.2H150.9273Z', 'fill': P['c01']})
    E(g428, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 32.4H167.8364V49.2H150.9273Z'})
    g429 = E(g232, 'g', {'clip-path': 'url(#clip_184)'})
    E(g429, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M167.8364 32.4H184.74549V49.2H167.8364Z', 'fill': P['c01']})
    E(g429, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M167.8364 32.4H184.74549V49.2H167.8364Z'})
    g430 = E(g232, 'g', {'clip-path': 'url(#clip_185)'})
    E(g430, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M15.65454 15.6H32.56363V32.4H15.65454Z', 'fill': P['c42']})
    E(g430, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65454 15.6H32.56363V32.4H15.65454Z'})
    g431 = E(g232, 'g', {'clip-path': 'url(#clip_186)'})
    E(g431, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M32.56364 15.6H49.472734V32.4H32.56364Z', 'fill': P['c48']})
    E(g431, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 15.6H49.472734V32.4H32.56364Z'})
    g432 = E(g232, 'g', {'clip-path': 'url(#clip_187)'})
    E(g432, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M49.47273 15.6H66.38182V32.4H49.47273Z', 'fill': P['c48']})
    E(g432, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 15.6H66.38182V32.4H49.47273Z'})
    g433 = E(g232, 'g', {'clip-path': 'url(#clip_188)'})
    E(g433, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M66.38182 15.6H83.29091V32.4H66.38182Z', 'fill': P['c40']})
    E(g433, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 15.6H83.29091V32.4H66.38182Z'})
    g434 = E(g232, 'g', {'clip-path': 'url(#clip_189)'})
    E(g434, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M83.29091 15.6H100.2V32.4H83.29091Z', 'fill': P['c55']})
    E(g434, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 15.6H100.2V32.4H83.29091Z'})
    g435 = E(g232, 'g', {'clip-path': 'url(#clip_190)'})
    E(g435, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M100.2 15.6H117.109088V32.4H100.2Z', 'fill': P['c58']})
    E(g435, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 15.6H117.109088V32.4H100.2Z'})
    g436 = E(g232, 'g', {'clip-path': 'url(#clip_191)'})
    E(g436, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M117.1091 15.6H134.01819V32.4H117.1091Z', 'fill': P['c43']})
    E(g436, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 15.6H134.01819V32.4H117.1091Z'})
    g437 = E(g232, 'g', {'clip-path': 'url(#clip_192)'})
    E(g437, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M134.0182 15.6H150.92729V32.4H134.0182Z', 'fill': P['c41']})
    E(g437, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 15.6H150.92729V32.4H134.0182Z'})
    g438 = E(g232, 'g', {'clip-path': 'url(#clip_193)'})
    E(g438, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M150.9273 15.6H167.8364V32.4H150.9273Z', 'fill': P['c01']})
    E(g438, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 15.6H167.8364V32.4H150.9273Z'})
    g439 = E(g232, 'g', {'clip-path': 'url(#clip_194)'})
    E(g439, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'd': 'M167.8364 15.6H184.74549V32.4H167.8364Z', 'fill': P['c01']})
    E(g439, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M167.8364 15.6H184.74549V32.4H167.8364Z'})
    g440 = E(g232, 'g', {'clip-path': 'url(#clip_195)'})
    E(g440, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65454 150H66.38182'})
    g441 = E(g232, 'g', {'clip-path': 'url(#clip_196)'})
    E(g441, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 133.2H83.29091'})
    g442 = E(g232, 'g', {'clip-path': 'url(#clip_197)'})
    E(g442, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 116.4H100.2'})
    g443 = E(g232, 'g', {'clip-path': 'url(#clip_198)'})
    E(g443, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 99.6H117.1091'})
    g444 = E(g232, 'g', {'clip-path': 'url(#clip_199)'})
    E(g444, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 82.8H134.0182'})
    g445 = E(g232, 'g', {'clip-path': 'url(#clip_200)'})
    E(g445, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 66H150.9273'})
    g446 = E(g232, 'g', {'clip-path': 'url(#clip_201)'})
    E(g446, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 49.2H167.8364'})
    g447 = E(g232, 'g', {'clip-path': 'url(#clip_202)'})
    E(g447, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 32.4H184.7455'})
    g448 = E(g232, 'g', {'clip-path': 'url(#clip_203)'})
    E(g448, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 15.6H184.7455'})
    g449 = E(g232, 'g', {'clip-path': 'url(#clip_204)'})
    E(g449, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M32.56364 166.8V133.2'})
    g450 = E(g232, 'g', {'clip-path': 'url(#clip_205)'})
    E(g450, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M49.47273 150V116.4'})
    g451 = E(g232, 'g', {'clip-path': 'url(#clip_206)'})
    E(g451, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M66.38182 133.2V99.6'})
    g452 = E(g232, 'g', {'clip-path': 'url(#clip_207)'})
    E(g452, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M83.29091 116.4V82.8'})
    g453 = E(g232, 'g', {'clip-path': 'url(#clip_208)'})
    E(g453, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M100.2 99.6V66'})
    g454 = E(g232, 'g', {'clip-path': 'url(#clip_209)'})
    E(g454, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M117.1091 82.8V49.2'})
    g455 = E(g232, 'g', {'clip-path': 'url(#clip_210)'})
    E(g455, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M134.0182 66V32.4'})
    g456 = E(g232, 'g', {'clip-path': 'url(#clip_211)'})
    E(g456, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M150.9273 49.2V15.6'})
    g457 = E(g232, 'g', {'clip-path': 'url(#clip_212)'})
    E(g457, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '.6', 'stroke-linecap': 'square', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M167.8364 32.4V15.6'})
    g458 = E(g232, 'g', {'clip-path': 'url(#clip_213)'})
    E(g458, 'path', {'transform': 'matrix(.3631717,0,0,-.36322276,291.37196,142.35855)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M15.65454 15.6H184.74544V183.6H15.65454Z'})
    g459 = E(g232, 'g', {'clip-path': 'url(#clip_214)'})
    x460 = E(g459, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.7333078 0 -0 .7353834 166.4543 101.28073)', 'font-size': '9.96264', 'font-family': F['f05'], 'font-style': 'italic'})
    S(x460, 't0017', x='0', y='-16.308', n=1)
    x461 = E(g459, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.7333078 0 -0 .7353834 166.4543 101.28073)', 'font-size': '6.97385', 'font-family': F['f05']})
    S(x461, 't0018', x='8.747', y='-14.814', n=1)
    g462 = E(g232, 'g', {'clip-path': 'url(#clip_215)'})
    x463 = E(g462, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.7400964 0 -0 .73449847 186.81336 118.91742)', 'font-size': '9.96264', 'font-family': F['f05'], 'font-style': 'italic'})
    S(x463, 't0019', x='0', y='-16.308', n=1)
    x464 = E(g462, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.7400964 0 -0 .73449847 186.81336 118.91742)', 'font-size': '6.97385', 'font-family': F['f05']})
    S(x464, 't0020', x='8.747', y='-14.814', n=1)
    x465 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 285.75688 227.78827)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x465, 't0021', x='0', y='-2241', n=1)
    x466 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 288.0636 229.91635)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x466, 't0022', x='0', y='-2241', n=1)
    x467 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 289.72984 224.31244)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x467, 't0023', x='0', y='-2241', n=1)
    x468 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 291.68055 224.31244)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x468, 't0024', x='0', y='-2241', n=1)
    x469 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 293.87995 224.31244)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x469, 't0025', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M958.6581 301.3758C960.6967 300.84 962.2682 299.4515 963.3724 297.2103 964.4767 294.9692 965.0288 292.3163 965.0288 289.2518 965.0288 286.1873 964.4767 283.5345 963.3724 281.2933 962.2682 279.0521 960.6967 277.6636 958.6581 277.1278L958.413 277.9315C959.9943 278.5261 961.1917 279.8215 962.0052 281.8177 962.8186 283.8138 963.2254 286.2886 963.2254 289.242 963.2254 292.202 962.8186 294.6817 962.0052 296.6811 961.1917 298.6805 959.9943 299.9775 958.413 300.5721ZM921.4609 301.3758 921.7059 300.5721C920.1247 299.9775 918.9273 298.6805 918.1138 296.6811 917.3003 294.6817 916.8936 292.202 916.8936 289.242 916.8936 286.2886 917.3003 283.8138 918.1138 281.8177 918.9273 279.8215 920.1247 278.5261 921.7059 277.9315L921.4609 277.1278C919.4223 277.6636 917.8508 279.0521 916.7466 281.2933 915.6423 283.5345 915.0902 286.1873 915.0902 289.2518 915.0902 292.3163 915.6423 294.9692 916.7466 297.2103 917.8508 299.4515 919.4223 300.84 921.4609 301.3758Z', 'fill-rule': 'evenodd'})
    x470 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 299.02174 227.78827)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x470, 't0026', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M951.3499 301.7873C952.7394 301.4209 953.8065 300.6297 954.5512 299.4139 955.2959 298.1981 955.6683 296.7313 955.6683 295.0135 955.6683 293.2909 955.2971 291.8241 954.5548 290.6131 953.8125 289.402 952.7442 288.6133 951.3499 288.2469L951.1786 288.7965C952.2778 289.1629 953.0951 289.8862 953.6304 290.9664 954.1658 292.0466 954.4334 293.4194 954.4334 295.0849 954.4334 296.6933 954.167 298.0292 953.634 299.0927 953.1011 300.1563 952.2755 300.8712 951.1572 301.2376ZM943.6641 301.7873 943.8568 301.2376C942.7434 300.8712 941.9189 300.1563 941.3836 299.0927 940.8483 298.0292 940.5806 296.6933 940.5806 295.0849 940.5806 293.4194 940.8483 292.0466 941.3836 290.9664 941.9189 289.8862 942.7362 289.1629 943.8354 288.7965L943.6641 288.2469C942.2699 288.6133 941.2016 289.402 940.4593 290.6131 939.7169 291.8241 939.3458 293.2909 939.3458 295.0135 939.3458 296.7313 939.7181 298.1981 940.4628 299.4139 941.2075 300.6297 942.2746 301.4209 943.6641 301.7873Z', 'fill-rule': 'evenodd'})
    x471 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 306.1126 225.37647)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x471, 't0027', x='0', y='-2241', n=1)
    x472 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 315.2794 227.78827)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x472, 't0028', x='0', y='-2241', n=1)
    x473 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 321.96223 227.78827)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x473, 't0029', x='0', y='-2241', n=1)
    x474 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 326.55455 227.78827)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x474, 't0030', x='0', y='-2241', n=1)
    x475 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 330.93717 229.06511)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x475, 't0031', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M1124.093 301.3758C1126.132 300.84 1127.703 299.4515 1128.807 297.2103 1129.912 294.9692 1130.464 292.3163 1130.464 289.2518 1130.464 286.1873 1129.912 283.5345 1128.807 281.2933 1127.703 279.0521 1126.132 277.6636 1124.093 277.1278L1123.848 277.9315C1125.429 278.5261 1126.627 279.8215 1127.44 281.8177 1128.254 283.8138 1128.66 286.2886 1128.66 289.242 1128.66 292.202 1128.254 294.6817 1127.44 296.6811 1126.627 298.6805 1125.429 299.9775 1123.848 300.5721ZM1036.866 301.3758 1037.111 300.5721C1035.53 299.9775 1034.332 298.6805 1033.519 296.6811 1032.705 294.6817 1032.299 292.202 1032.299 289.242 1032.299 286.2886 1032.705 283.8138 1033.519 281.8177 1034.332 279.8215 1035.53 278.5261 1037.111 277.9315L1036.866 277.1278C1034.827 277.6636 1033.256 279.0521 1032.152 281.2933 1031.047 283.5345 1030.495 286.1873 1030.495 289.2518 1030.495 292.3163 1031.047 294.9692 1032.152 297.2103 1033.256 299.4515 1034.827 300.84 1036.866 301.3758Z', 'fill-rule': 'evenodd'})
    x476 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 336.5422 227.78827)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x476, 't0032', x='0', y='-2241', n=1)
    x477 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 339.51219 229.06511)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x477, 't0033', x='0', y='-2241', n=1)
    x478 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 342.19606 227.78827)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x478, 't0034', x='0', y='-2241', n=1)
    x479 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 346.48603 227.78827)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x479, 't0035', x='0', y='-2241', n=1)
    x480 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 352.80799 227.78827)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x480, 't0036', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M1116.785 301.7873C1118.174 301.4209 1119.242 300.6297 1119.986 299.4139 1120.731 298.1981 1121.103 296.7313 1121.103 295.0135 1121.103 293.2909 1120.732 291.8241 1119.99 290.6131 1119.247 289.402 1118.179 288.6133 1116.785 288.2469L1116.614 288.7965C1117.713 289.1629 1118.53 289.8862 1119.065 290.9664 1119.601 292.0466 1119.868 293.4194 1119.868 295.0849 1119.868 296.6933 1119.602 298.0292 1119.069 299.0927 1118.536 300.1563 1117.71 300.8712 1116.592 301.2376ZM1109.099 301.7873 1109.292 301.2376C1108.178 300.8712 1107.354 300.1563 1106.819 299.0927 1106.283 298.0292 1106.016 296.6933 1106.016 295.0849 1106.016 293.4194 1106.283 292.0466 1106.819 290.9664 1107.354 289.8862 1108.171 289.1629 1109.27 288.7965L1109.099 288.2469C1107.705 288.6133 1106.637 289.402 1105.894 290.6131 1105.152 291.8241 1104.781 293.2909 1104.781 295.0135 1104.781 296.7313 1105.153 298.1981 1105.898 299.4139 1106.643 300.6297 1107.71 301.4209 1109.099 301.7873Z', 'fill-rule': 'evenodd'})
    x481 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 359.89888 225.37647)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x481, 't0037', x='0', y='-2241', n=1)
    x482 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 367.25959 223.31934)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x482, 't0038', x='0', y='-2241', n=1)
    x483 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 370.714 223.31934)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x483, 't0039', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,82.0065,113.026859)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 497378.6 248688.5 0H904009.4L1152698 497378.6 904009.4 994756H248688.5Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M374.8182 108.4546C374.8182 114.9615 380.0931 120.2364 386.6 120.2364 393.1069 120.2364 398.3818 114.9615 398.3818 108.4546 398.3818 101.9476 393.1069 96.67275 386.6 96.67275 380.0931 96.67275 374.8182 101.9476 374.8182 108.4546Z', 'fill': P['c62'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,121.0209,121.89372)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 149629C0 66991.18 66991.18 0 149629 0 232266.8 0 299258 66991.18 299258 149629 299258 232266.8 232266.8 299258 149629 299258 66991.18 299258 0 232266.8 0 149629Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M333.8 108.4546C333.8 114.9615 339.1238 120.2364 345.6909 120.2364 352.2581 120.2364 357.5818 114.9615 357.5818 108.4546 357.5818 101.9476 352.2581 96.67275 345.6909 96.67275 339.1238 96.67275 333.8 101.9476 333.8 108.4546Z', 'fill': P['c62'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,107.68506,121.89372)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 149629C0 66991.18 67611.49 0 151014.5 0 234417.5 0 302029 66991.18 302029 149629 302029 232266.8 234417.5 299258 151014.5 299258 67611.49 299258 0 232266.8 0 149629Z'})
    E(g232, 'path', {'transform': 'matrix(-.0000256,-0,0,.0000256,121.04568,125.72423)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 219870 1'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M415.6182 108.4546C415.6182 114.9615 420.9419 120.2364 427.5091 120.2364 434.0763 120.2364 439.4 114.9615 439.4 108.4546 439.4 101.9476 434.0763 96.67275 427.5091 96.67275 420.9419 96.67275 415.6182 101.9476 415.6182 108.4546Z', 'fill': P['c62'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,134.2858,121.89372)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 149629C0 66991.18 67611.49 0 151014.5 0 234417.5 0 302029 66991.18 302029 149629 302029 232266.8 234417.5 299258 151014.5 299258 67611.49 299258 0 232266.8 0 149629Z'})
    E(g232, 'path', {'transform': 'matrix(-.0000256,-0,0,.0000256,134.31056,125.72423)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 219870 1'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M457.2909 108.4546C457.2909 114.9615 462.5658 120.2364 469.0727 120.2364 475.5797 120.2364 480.8546 114.9615 480.8546 108.4546 480.8546 101.9476 475.5797 96.67275 469.0727 96.67275 462.5658 96.67275 457.2909 101.9476 457.2909 108.4546Z', 'fill': P['c62'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,147.83443,121.89372)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 149629C0 66991.18 66991.18 0 149629 0 232266.8 0 299258 66991.18 299258 149629 299258 232266.8 232266.8 299258 149629 299258 66991.18 299258 0 232266.8 0 149629Z'})
    E(g232, 'path', {'transform': 'matrix(-.0000256,-0,0,.0000256,147.78833,125.72423)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 219871 1'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M314.3818 69.18181C314.3818 75.68872 319.6567 80.96362 326.1636 80.96362 332.6705 80.96362 337.9454 75.68872 337.9454 69.18181 337.9454 62.67489 332.6705 57.4 326.1636 57.4 319.6567 57.4 314.3818 62.67489 314.3818 69.18181Z', 'fill': P['c62'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,101.37182,134.6621)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 149629C0 66991.18 66991.18 0 149629 0 232266.8 0 299258 66991.18 299258 149629 299258 232266.8 232266.8 299258 149629 299258 66991.18 299258 0 232266.8 0 149629Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M262.2364 69.18181C262.2364 75.68872 267.5113 80.96362 274.0182 80.96362 280.5251 80.96362 285.8 75.68872 285.8 69.18181 285.8 62.67489 280.5251 57.4 274.0182 57.4 267.5113 57.4 262.2364 62.67489 262.2364 69.18181Z', 'fill': P['c62'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,84.4183,134.6621)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 149629C0 66991.18 66991.18 0 149629 0 232266.8 0 299258 66991.18 299258 149629 299258 232266.8 232266.8 299258 149629 299258 66991.18 299258 0 232266.8 0 149629Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M243.0364 108.4546C243.0364 114.9615 248.3113 120.2364 254.8182 120.2364 261.3251 120.2364 266.6 114.9615 266.6 108.4546 266.6 101.9476 261.3251 96.67275 254.8182 96.67275 248.3113 96.67275 243.0364 101.9476 243.0364 108.4546Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,78.176,121.89372)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 149629C0 66991.18 66991.18 0 149629 0 232266.8 0 299258 66991.18 299258 149629 299258 232266.8 232266.8 299258 149629 299258 66991.18 299258 0 232266.8 0 149629Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M262.2364 147.5091C262.2364 154.016 267.5113 159.2909 274.0182 159.2909 280.5251 159.2909 285.8 154.016 285.8 147.5091 285.8 141.0022 280.5251 135.7272 274.0182 135.7272 267.5113 135.7272 262.2364 141.0022 262.2364 147.5091Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,84.4183,109.196338)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 149629.5C0 66991.4 66991.18 0 149629 0 232266.8 0 299258 66991.4 299258 149629.5 299258 232267.6 232266.8 299259 149629 299259 66991.18 299259 0 232267.6 0 149629.5Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M314.3818 147.5091C314.3818 154.016 319.6567 159.2909 326.1636 159.2909 332.6705 159.2909 337.9454 154.016 337.9454 147.5091 337.9454 141.0022 332.6705 135.7272 326.1636 135.7272 319.6567 135.7272 314.3818 141.0022 314.3818 147.5091Z', 'fill': P['c62'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,101.37182,109.196338)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 149629.5C0 66991.4 66991.18 0 149629 0 232266.8 0 299258 66991.4 299258 149629.5 299258 232267.6 232266.8 299259 149629 299259 66991.18 299259 0 232267.6 0 149629.5Z'})
    E(g232, 'path', {'transform': 'matrix(-.0000256,-0,0,.0000256,78.4136,125.72423)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 219870 1'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M202.2364 108.4546C202.2364 114.9615 207.5113 120.2364 214.0182 120.2364 220.5251 120.2364 225.8 114.9615 225.8 108.4546 225.8 101.9476 220.5251 96.67275 214.0182 96.67275 207.5113 96.67275 202.2364 101.9476 202.2364 108.4546Z', 'fill': P['c62'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,64.9111,121.89372)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 149629C0 66991.18 66991.18 0 149629 0 232266.8 0 299258 66991.18 299258 149629 299258 232266.8 232266.8 299258 149629 299258 66991.18 299258 0 232266.8 0 149629Z'})
    x484 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 79.0046 264.53276)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x484, 't0040', x='0', y='-2241', n=1)
    x485 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 82.530529 266.66078)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x485, 't0041', x='0', y='-2241', n=1)
    x486 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 83.10924 261.05693)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x486, 't0042', x='0', y='-2241', n=1)
    x487 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 85.05996 261.05693)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x487, 't0043', x='0', y='-2241', n=1)
    x488 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 87.2594 261.05693)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x488, 't0044', x='0', y='-2241', n=1)
    x489 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 72.2568 277.93949)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x489, 't0045', x='0', y='-2241', n=1)
    x490 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 76.36144 280.06758)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x490, 't0046', x='0', y='-2241', n=1)
    x491 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 76.36144 274.46366)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x491, 't0047', x='0', y='-2241', n=1)
    x492 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 78.31216 274.46366)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x492, 't0048', x='0', y='-2241', n=1)
    x493 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 80.5116 274.46366)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x493, 't0049', x='0', y='-2241', n=1)
    x494 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 133.4275 229.4198)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x494, 't0050', x='0', y='-2241', n=1)
    x495 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 137.65407 231.54782)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x495, 't0051', x='0', y='-2241', n=1)
    x496 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 137.65407 225.94397)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x496, 't0052', x='0', y='-2241', n=1)
    x497 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 139.6048 225.94397)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x497, 't0053', x='0', y='-2241', n=1)
    x498 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 141.80422 225.94397)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x498, 't0054', x='0', y='-2241', n=1)
    x499 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 147.06154 229.34885)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x499, 't0055', x='0', y='-2241', n=1)
    x500 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 150.7094 231.40598)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x500, 't0056', x='0', y='-2241', n=1)
    x501 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 151.2881 225.87302)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x501, 't0057', x='0', y='-2241', n=1)
    x502 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 153.23883 225.87302)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x502, 't0058', x='0', y='-2241', n=1)
    x503 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 155.23018 225.87302)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x503, 't0059', x='0', y='-2241', n=1)
    x504 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 178.14127 227.50455)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x504, 't0060', x='0', y='-2241', n=1)
    x505 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 183.09935 227.50455)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x505, 't0061', x='0', y='-2241', n=1)
    x506 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 185.78159 227.50455)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x506, 't0062', x='0', y='-2241', n=1)
    x507 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 190.00815 229.56165)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x507, 't0063', x='0', y='-2241', n=1)
    x508 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 190.00815 224.02872)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x508, 't0064', x='0', y='-2241', n=1)
    x509 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 191.95886 224.02872)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x509, 't0065', x='0', y='-2241', n=1)
    x510 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 194.15831 224.02872)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x510, 't0066', x='0', y='-2241', n=1)
    x511 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 196.37886 227.50455)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x511, 't0067', x='0', y='-2241', n=1)
    x512 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 198.80426 227.50455)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x512, 't0068', x='0', y='-2241', n=1)
    x513 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 202.45212 229.56165)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x513, 't0069', x='0', y='-2241', n=1)
    x514 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 203.03083 224.02872)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x514, 't0070', x='0', y='-2241', n=1)
    x515 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 204.98154 224.02872)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x515, 't0071', x='0', y='-2241', n=1)
    x516 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 207.18099 224.02872)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x516, 't0072', x='0', y='-2241', n=1)
    x517 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 209.40157 227.50455)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x517, 't0073', x='0', y='-2241', n=1)
    x518 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 251.05756 228.92322)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x518, 't0074', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M803.8223 298.2104C805.2118 297.844 806.2789 297.0529 807.0236 295.837 807.7683 294.6212 808.1406 293.1544 808.1406 291.4366 808.1406 289.714 807.7695 288.2472 807.0271 287.0362 806.2848 285.8251 805.2165 285.0364 803.8223 284.67L803.651 285.2196C804.7502 285.586 805.5675 286.3093 806.1028 287.3895 806.6381 288.4697 806.9058 289.8425 806.9058 291.508 806.9058 293.1164 806.6393 294.4523 806.1064 295.5158 805.5734 296.5794 804.7478 297.2943 803.6296 297.6608ZM796.1365 298.2104 796.3292 297.6608C795.2157 297.2943 794.3913 296.5794 793.856 295.5158 793.3206 294.4523 793.053 293.1164 793.053 291.508 793.053 289.8425 793.3206 288.4697 793.856 287.3895 794.3913 286.3093 795.2086 285.586 796.3078 285.2196L796.1365 284.67C794.7422 285.0364 793.6739 285.8251 792.9316 287.0362 792.1893 288.2472 791.8181 289.714 791.8181 291.4366 791.8181 293.1544 792.1905 294.6212 792.9352 295.837 793.6799 297.0529 794.747 297.844 796.1365 298.2104Z', 'fill-rule': 'evenodd'})
    x519 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 258.14845 226.58237)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x519, 't0075', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M295.4428 161.5992C295.7984 161.1078 295.8381 161.6109 296.0978 162.1801 296.6471 163.3839 296.8859 164.8457 297.1744 166.1475 297.0645 165.6162 297.5829 167.5504 297.5506 167.4474 297.8004 168.2372 298.0808 169.0155 298.3748 169.787 299.0568 171.5767 299.8427 173.3093 300.7237 174.9943 302.4885 178.3703 304.5929 181.5405 306.9873 184.4423 311.8686 190.3595 317.9775 195.1196 324.8607 198.2161 337.5597 203.9285 352.3993 203.8373 365.5023 198.3702L363.2251 192.5014 390.4535 194.8662 373.2798 218.4176 370.5567 211.3992C359.1463 216.8244 346.2179 218.0534 334.3562 214.7548 322.415 211.4342 312.0691 203.365 305.2714 192.6675 300.9793 185.9133 298.4289 178.3025 296.6244 170.3763 296.2189 168.5948 295.8948 166.7562 295.6572 164.9347 295.6201 164.6472 295.1261 162.0376 295.4428 161.5992Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(-.000024394176,.000007764289,.000007764289,.000024394176,122.54883,86.48718)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c63'], 'd': 'M1277611 493515.8C1275201 500833 1272783 494897.6 1267447 489008.7 1256162 476556.5 1247642 459786.5 1239137 445143.7 1242513 451150 1228789 429739.4 1229577 430861.7 1223512 422265 1217122 413926.9 1210591 405722.3 1195444 386690.7 1179259 368750.2 1162108 351752.8 1127747 317693.9 1090069 287434.7 1049915 261541.4 968050.4 208734 875787 174659 780560 163698.5 604877.1 143482 425641.7 201745.6 288130.8 318376.7L338294.2 380629.4-327.7271 456889.3 116789.7 105724.7 176777.9 180171C293968.1 70566.25 445690.1 5895.663 601944 125.08 759244.4-5685.224 915528.8 52116.1 1038999 155391.6 1116957 220597.2 1177136 302878.7 1229504 391849.4 1241274 411846.2 1252278 432848.6 1262170 453976.2 1263725 457312.7 1279756 486990.5 1277611 493515.8Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M207.0364 332.3091H345.8V208.6H207.0364Z', 'fill': P['c04']})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,66.47168,52.94465)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H1762298V1571105H0Z'})
    x520 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 68.7786 217.92826)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x520, 't0076', x='0 38.9601 63.758199 100.4553 134.7434 158.5925 195.2896 211.9117 228.5338 265.2309 300.176 325.9961 364.3722 399.3173 437.6934 454.3155 491.01258', y='-2241', n=17)
    x521 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 68.7786 224.17057)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x521, 't0077', x='0 16.6148 55.567598 85.90639 120.844188 137.45899 154.07378 190.76358 249.20737 287.57618 324.26597 362.63478 401.00358 417.61839 455.98719 490.34098', y='-2241', n=16)
    x522 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 68.7786 230.41287)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x522, 't0078', x='0 22.345299 46.953596 85.942897 144.35019 161.00148 199.40679 238.39609 276.8014 313.45469', y='-2241', n=10)
    x523 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 68.7786 236.65518)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x523, 't0079', x='0 34.2589 57.8598 82.4827 108.2736 124.8665 163.28639 201.70629 225.59918 262.2671 290.905 318.95893 339.4938 376.1617 410.42063 435.04353 473.4634 498.3053 534.97317 563.611', y='-2241', n=20)
    x524 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 68.7786 242.89748)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x524, 't0080', x='0', y='-2241', n=1)
    x525 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 70.36356 242.89748)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x525, 't0081', x='0 36.667898 71.07279', y='-2241', n=3)
    x526 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 77.88196 242.89748)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x526, 't0082', x='0 62.451498 100.301998 147.8615 195.421 213.7805 230.388 292.8395 334.70503 373.6505 409.749 428.1085', y='-2241', n=12)
    x527 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 68.7786 249.13977)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x527, 't0083', x='0 38.317705 84.738399 132.3271 179.9158 198.2315 216.54721 234.86292', y='-2241', n=8)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M446.7742 168.1226C446.9038 168.7211 447.1412 168.2706 447.6069 167.8472 448.5915 166.952 449.3945 165.6928 450.1791 164.6019 449.8661 165.0503 451.1143 163.4655 451.0434 163.548 451.5881 162.9161 452.156 162.3073 452.7339 161.7102 454.0743 160.3251 455.4872 159.0346 456.9681 157.8265 459.9351 155.4058 463.1311 153.3123 466.4859 151.5842 473.3255 148.0596 480.8282 146.1009 488.3762 145.9954 502.3013 145.8011 515.8702 151.8469 525.6988 162.1785L521.266 166.7043 547.1745 175.4498 540.8397 146.7184 535.5388 152.1307C527.2452 142.5179 515.8833 136.1852 503.6902 134.4781 491.4154 132.7595 478.706 136.0838 468.1992 143.2699 461.5654 147.807 456.1861 153.838 451.3646 160.4608 450.281 161.9494 449.2491 163.5236 448.3035 165.1167 448.1547 165.3683 446.659 167.589 446.7742 168.1226Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(-.000025467458,.0000026016283,-.0000026016283,-.000025467458,178.25009,115.700649)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c63'], 'd': 'M1277611 498658.6C1275201 506052 1272783 500054.8 1267447 494104.5 1256162 481522.5 1247642 464577.8 1239137 449782.4 1242513 455851.3 1228789 434217.6 1229577 435351.6 1223512 426665.3 1217122 418240.3 1210591 409950.2 1195444 390720.3 1179259 372592.8 1162108 355418.4 1127747 321004.5 1090069 290430 1049915 264266.9 968050.4 210909.2 875787 176479.1 780560 165404.3 604877.1 144977.2 425641.7 203847.9 288130.8 321694.5L338294.2 384595.8-327.7271 461650.5 116789.7 106826.4 176777.9 182048.5C293968.1 71301.6 445690.1 5957.1 601944 126.3834 759244.4-5744.468 915528.8 52659.19 1038999 157010.9 1116957 222896 1177136 306034.9 1229504 395932.8 1241274 416137.9 1252278 437359.2 1262169 458706.9 1263725 462078.3 1279756 492065.3 1277611 498658.6Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M502.4546 138.7818H652.3454V92.74542H502.4546Z', 'fill': P['c05']})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,162.51804,115.86424)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H1903614V584662H0Z'})
    x528 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 164.79912 280.84785)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x528, 't0084', x='0 38.9601 77.9202 116.296298 144.0874 168.7395 194.5596 232.9357 263.86579 288.51789 305.13999 333.80708 372.18318 407.12828 431.63438 460.30146 496.99855', y='-2241', n=17)
    x529 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 164.79912 287.09016)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x529, 't0085', x='0 36.667898 75.01479 113.36169 129.95458 162.09647 197.01236 222.80326 239.39615 274.31208 312.00196', y='-2241', n=11)
    x530 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 189.87075 287.09016)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x530, 't0086', x='0 58.436498 92.71 117.347499 143.15299 159.7605', y='-2241', n=6)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M864.023 64.09061C864.2127 64.6718 864.4029 64.20036 864.8229 63.73261 865.7109 62.74354 866.3814 61.4115 867.0507 60.24844 866.7851 60.72552 867.865 59.02488 867.803 59.11403 868.2803 58.4312 868.7832 57.76891 869.2971 57.11722 870.4891 55.60555 871.7627 54.18055 873.1125 52.83046 875.8165 50.12518 878.7815 47.72171 881.9414 45.66502 888.3837 41.47056 895.6442 38.764 903.1381 37.89341 916.9633 36.28763 931.0681 40.91547 941.8894 50.17942L937.9418 55.12411 964.5894 61.18139 955.3729 33.28859 950.6522 39.20182C941.43 30.49598 929.4904 25.35923 917.1941 24.90088 904.8155 24.43937 892.5168 29.03049 882.8004 37.23361 876.6656 42.41284 871.9298 48.94841 867.8088 56.01531 866.8826 57.60364 866.0166 59.27185 865.2382 60.95 865.1158 61.21502 863.8543 63.57231 864.023 64.09061Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(-.0000256,-0,0,-.0000256,312.7589,152.89244)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c63'], 'd': 'M1276865 497835.7C1274457 505216.9 1272040 499229.6 1266707 493289.2 1255429 480727.9 1246914 463811.1 1238414 449040.2 1241788 455099.1 1228072 433501 1228860 434633.2 1222798 425961.2 1216411 417550.1 1209885 409273.8 1194747 390075.6 1178571 371978 1161430 354831.8 1127088 320474.8 1089433 289950.7 1049302 263830.8 967485.4 210561.1 875275.8 176187.8 780104.4 165131.4 604524.1 144737.9 425393.2 203511.5 287962.6 321163.6L338096.7 383961.2-327.5358 460888.7 116721.6 106650.2 176674.7 181748.1C293796.5 71183.94 445430 5947.269 601592.7 126.1749 758801.3-5734.989 914994.4 52572.29 1038393 156751.8 1116305 222528.1 1176449 305529.9 1228786 395279.4 1240549 415451.2 1251547 436637.5 1261433 457950 1262988 461315.8 1279009 491253.3 1276865 497835.7Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M709.9454 52.3818H893.8727V6.345421H709.9454Z', 'fill': P['c06']})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,229.97745,143.95462)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H2335877V584662H0Z'})
    x531 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 232.3044 309.00917)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x531, 't0087', x='0 48.6983 86.7386 110.4709 145.44519 162.02349 200.42877 217.08008 255.48537 294.47468', y='-2241', n=10)
    x532 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 255.9114 309.00917)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x532, 't0088', x='0', y='-2241', n=1)
    x533 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 257.49638 309.00917)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x533, 't0089', x='0 16.6148 55.567598 85.90639 120.844188 137.45899 154.07379 178.7186 211.9774 228.5922 250.97399 275.54579 314.4986 372.94239 389.5572', y='-2241', n=15)
    x534 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 232.3044 315.25148)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x534, 't0090', x='0 16.6148 53.304597 88.24239 114.05519 152.42398 187.36179 225.73058 242.34537', y='-2241', n=9)
    x535 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 253.27465 315.25148)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x535, 't0091', x='0 58.436498 92.71 117.347499 143.15299 159.7605', y='-2241', n=6)
    x536 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 268.01887 315.25148)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x536, 't0092', x='0 22.345299 60.7506 99.1559 130.1152 154.7235 171.3018 210.2911', y='-2241', n=8)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M1010.093 337.688 1011.546 337.6383 1013.032 337.4877 1014.51 337.2412 1015.975 336.9024 1017.426 336.4749 1018.873 335.9572 1021.662 334.6967 1024.364 333.1298 1026.945 331.2894 1029.383 329.2005 1031.658 326.8878 1033.749 324.3754 1035.636 321.6872 1037.295 318.8467 1038.705 315.8772 1039.851 312.7801 1040.69 309.012 1038.494 308.5231 1037.672 312.2166 1037.715 312.0706 1036.612 315.0493 1036.651 314.9572 1035.283 317.8381 1035.328 317.7532 1033.716 320.5119 1033.767 320.4332 1031.934 323.0451 1031.99 322.9715 1029.959 325.4123 1030.021 325.3431 1027.812 327.5883 1027.882 327.523 1025.519 329.5482 1025.597 329.4866 1023.101 331.2673 1023.19 331.21 1020.583 332.7217 1020.684 332.6698 1017.988 333.8882 1018.072 333.854 1016.698 334.3456 1016.759 334.3257 1015.371 334.7347 1015.436 334.7178 1014.037 335.0412 1014.105 335.0276 1012.698 335.2624 1012.77 335.2528 1011.357 335.396 1011.432 335.3909 1010.016 335.4393ZM1042.809 310.2873 1040.263 303.1828 1036.107 309.4818Z', 'fill': P['c65']})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M1010.206 337.6785 1010.701 337.6113 1011.294 337.3737 1011.819 337.027 1012.288 336.5977 1012.717 336.0968 1013.128 335.5138 1013.865 334.1952 1014.562 332.5961 1015.215 330.7495 1015.828 328.6721 1016.396 326.3835 1016.918 323.9052 1017.386 321.2596 1017.798 318.4698 1018.147 315.5592 1018.429 312.545 1018.635 308.8681 1016.389 308.7421 1016.183 312.3981 1016.187 312.3564 1015.908 315.3351 1015.911 315.3058 1015.566 318.1867 1015.57 318.1565 1015.163 320.9151 1015.168 320.883 1014.705 323.495 1014.712 323.4598 1014.199 325.9006 1014.208 325.8608 1013.65 328.106 1013.663 328.0592 1013.066 330.0844 1013.084 330.027 1012.454 331.8077 1012.483 331.734 1011.825 333.2457 1011.874 333.1462 1011.193 334.3646 1011.256 334.2645 1010.909 334.756 1010.974 334.6728 1010.623 335.0818 1010.718 334.984 1010.365 335.3075 1010.504 335.1986 1010.149 335.4335 1010.35 335.328 1009.993 335.4711 1010.261 335.4004 1009.904 335.4488ZM1020.851 310.0328 1017.684 303.1828 1014.104 309.8264Z', 'fill': P['c65']})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,295.20246,46.80876)', 'stroke-width': '22225', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H1263535V368531H0Z'})
    x537 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 297.7157 212.53719)', 'font-size': '82.99999', 'font-family': F['f09']})
    S(x537, 't0093', x='0 22.916302 73.8866 124.275897 156.6542 208.7865 259.1758 311.3081 334.2244', y='-2241', n=9)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M329.5454 332.2C329.5454 340.0324 335.8949 346.3818 343.7273 346.3818 351.5597 346.3818 357.9091 340.0324 357.9091 332.2 357.9091 324.3676 351.5597 318.0182 343.7273 318.0182 335.8949 318.0182 329.5454 324.3676 329.5454 332.2Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,106.30181,48.36933)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 180109C0 80637.54 80637.54 0 180109 0 279580.4 0 360218 80637.54 360218 180109 360218 279580.4 279580.4 360218 180109 360218 80637.54 360218 0 279580.4 0 180109Z'})
    x538 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 108.9672 214.59432)', 'font-size': '110', 'font-family': F['f10']})
    S(x538, 't0094', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M574.3454 449.5818C574.3454 457.4142 580.6948 463.7636 588.5272 463.7636 596.3596 463.7636 602.709 457.4142 602.709 449.5818 602.709 441.7494 596.3596 435.4 588.5272 435.4 580.6948 435.4 574.3454 441.7494 574.3454 449.5818Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,185.89118,10.2061619)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 180109C0 80637.54 80637.54 0 180109 0 279580.4 0 360218 80637.54 360218 180109 360218 279580.4 279580.4 360218 180109 360218 80637.54 360218 0 279580.4 0 180109Z'})
    x539 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 188.54776 176.43114)', 'font-size': '110', 'font-family': F['f10']})
    S(x539, 't0095', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M756.0909 449.3636C756.0909 457.196 762.4403 463.5454 770.2727 463.5454 778.1051 463.5454 784.4546 457.196 784.4546 449.3636 784.4546 441.5312 778.1051 435.1818 770.2727 435.1818 762.4403 435.1818 756.0909 441.5312 756.0909 449.3636Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,244.98027,10.2771)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 180109C0 80637.54 80637.54 0 180109 0 279580.4 0 360218 80637.54 360218 180109 360218 279580.4 279580.4 360218 180109 360218 80637.54 360218 0 279580.4 0 180109Z'})
    x540 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 247.63506 176.43114)', 'font-size': '110', 'font-family': F['f10']})
    S(x540, 't0096', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M975.5818 447.8364C975.5818 455.6688 981.9312 462.0182 989.7636 462.0182 997.596 462.0182 1003.945 455.6688 1003.945 447.8364 1003.945 440.004 997.596 433.6546 989.7636 433.6546 981.9312 433.6546 975.5818 440.004 975.5818 447.8364Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,316.34117,10.773636)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 180109C0 80637.54 80637.54 0 180109 0 279580.4 0 360218 80637.54 360218 180109 360218 279580.4 279580.4 360218 180109 360218 80637.54 360218 0 279580.4 0 180109Z'})
    x541 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 318.9961 176.99861)', 'font-size': '110', 'font-family': F['f10']})
    S(x541, 't0097', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M397.1818 449.1454C397.1818 456.9778 403.5312 463.3272 411.3636 463.3272 419.196 463.3272 425.5454 456.9778 425.5454 449.1454 425.5454 441.313 419.196 434.9636 411.3636 434.9636 403.5312 434.9636 397.1818 441.313 397.1818 449.1454Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,128.29175,10.348038)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 180109C0 80637.54 80637.54 0 180109 0 279580.4 0 360218 80637.54 360218 180109 360218 279580.4 279580.4 360218 180109 360218 80637.54 360218 0 279580.4 0 180109Z'})
    x542 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 130.9282 176.573)', 'font-size': '110', 'font-family': F['f10']})
    S(x542, 't0098', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M636.7454 138.6727C636.7454 146.5051 643.0948 152.8546 650.9272 152.8546 658.7596 152.8546 665.109 146.5051 665.109 138.6727 665.109 130.8403 658.7596 124.4909 650.9272 124.4909 643.0948 124.4909 636.7454 130.8403 636.7454 138.6727Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,206.17868,111.288898)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 180109C0 80637.54 80637.54 0 180109 0 279580.4 0 360218 80637.54 360218 180109 360218 279580.4 279580.4 360218 180109 360218 80637.54 360218 0 279580.4 0 180109Z'})
    x543 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 208.8273 277.51393)', 'font-size': '110', 'font-family': F['f10']})
    S(x543, 't0099', x='0', y='-2241', n=1)
    g544 = E(g232, 'g', {'clip-path': 'url(#clip_216)'})
    E(g544, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M879.5857 50.60318C879.5857 58.31037 885.9822 64.55827 893.8727 64.55827 901.7632 64.55827 908.1597 58.31037 908.1597 50.60318 908.1597 42.896 901.7632 36.6481 893.8727 36.6481 885.9822 36.6481 879.5857 42.896 879.5857 50.60318Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g544, 'path', {'transform': 'matrix(.000025666476,0,0,.000025517868,285.13093,139.9958)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 177800C0 79603.77 81025.27 0 180975 0 280924.7 0 361950 79603.77 361950 177800 361950 275996.2 280924.7 355600 180975 355600 81025.27 355600 0 275996.2 0 177800Z'})
    x545 = E(g544, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1629821 0 -0 .16203848 287.71543 163.41036)', 'font-size': '48', 'font-family': F['f11']})
    S(x545, 't0100', x='0', y='-102', n=1)
    x546 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 195.51355 185.36898)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x546, 't0101', x='0', y='-2241', n=1)
    x547 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 200.10591 183.24092)', 'font-size': '61', 'font-family': F['f04']})
    S(x547, 't0102', x='0', y='-2241', n=1)
    x548 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 201.89403 183.24092)', 'font-size': '61', 'font-family': F['f04']})
    S(x548, 't0103', x='0', y='-2241', n=1)
    x549 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 203.87728 183.24092)', 'font-size': '61', 'font-family': F['f04']})
    S(x549, 't0104', x='0', y='-2241', n=1)
    x550 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 254.2091 184.73056)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x550, 't0105', x='0', y='-2241', n=1)
    x551 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 256.27687 186.64582)', 'font-size': '61', 'font-family': F['f04']})
    S(x551, 't0106', x='0', y='-2241', n=1)
    x552 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 257.77568 181.6094)', 'font-size': '61', 'font-family': F['f04']})
    S(x552, 't0107', x='0', y='-2241', n=1)
    x553 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 259.5638 181.6094)', 'font-size': '61', 'font-family': F['f04']})
    S(x553, 't0108', x='0', y='-2241', n=1)
    x554 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 261.54707 181.6094)', 'font-size': '61', 'font-family': F['f04']})
    S(x554, 't0109', x='0', y='-2241', n=1)
    x555 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 263.57743 184.73056)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x555, 't0110', x='0', y='-2241', n=1)
    x556 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 266.01585 184.73056)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x556, 't0111', x='0', y='-2241', n=1)
    x557 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 270.60816 182.60251)', 'font-size': '61', 'font-family': F['f04']})
    S(x557, 't0112', x='0', y='-2241', n=1)
    x558 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 272.39634 182.60251)', 'font-size': '61', 'font-family': F['f04']})
    S(x558, 't0113', x='0', y='-2241', n=1)
    x559 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 274.37956 182.60251)', 'font-size': '61', 'font-family': F['f04']})
    S(x559, 't0114', x='0', y='-2241', n=1)
    x560 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 276.4099 184.73056)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x560, 't0115', x='0', y='-2241', n=1)
    x561 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 73.025028 312.76875)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x561, 't0116', x='0', y='-2241', n=1)
    x562 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 76.55095 314.8968)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x562, 't0117', x='0', y='-2241', n=1)
    x563 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 77.12966 309.2929)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x563, 't0118', x='0', y='-2241', n=1)
    x564 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 79.08038 309.2929)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x564, 't0119', x='0', y='-2241', n=1)
    x565 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 81.27982 309.2929)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x565, 't0120', x='0', y='-2241', n=1)
    x566 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 85.306438 312.76875)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x566, 't0121', x='0', y='-2241', n=1)
    x567 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 91.98927 312.76875)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x567, 't0122', x='0', y='-2241', n=1)
    x568 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 94.67152 312.76875)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x568, 't0123', x='0', y='-2241', n=1)
    x569 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 98.062519 314.11653)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x569, 't0124', x='0', y='-2241', n=1)
    x570 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 100.16117 312.76875)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x570, 't0125', x='0', y='-2241', n=1)
    x571 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 102.58656 312.76875)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x571, 't0126', x='0', y='-2241', n=1)
    x572 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 106.6912 314.82588)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x572, 't0127', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M344.032 43.02551C345.4215 42.65911 346.4886 41.868 347.2333 40.6522 347.978 39.4364 348.3504 37.96958 348.3504 36.25176 348.3504 34.52917 347.9792 33.06236 347.2369 31.85131 346.4946 30.64027 345.4263 29.85154 344.032 29.48514L343.8607 30.03474C344.9599 30.40115 345.7772 31.12445 346.3125 32.20463 346.8479 33.28482 347.1155 34.65765 347.1155 36.32313 347.1155 37.93151 346.8491 39.26747 346.3161 40.331 345.7832 41.39453 344.9576 42.1095 343.8393 42.4759ZM336.3462 43.02551 336.539 42.4759C335.4255 42.1095 334.601 41.39453 334.0657 40.331 333.5304 39.26747 333.2627 37.93151 333.2627 36.32313 333.2627 34.65765 333.5304 33.28482 334.0657 32.20463 334.601 31.12445 335.4183 30.40115 336.5175 30.03474L336.3462 29.48514C334.952 29.85154 333.8837 30.64027 333.1414 31.85131 332.399 33.06236 332.0279 34.52917 332.0279 36.25176 332.0279 37.96958 332.4002 39.4364 333.1449 40.6522 333.8896 41.868 334.9567 42.65911 336.3462 43.02551Z', 'fill-rule': 'evenodd'})
    x573 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 108.66143 309.50575)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x573, 't0128', x='0', y='-2241', n=1)
    x574 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 113.100948 312.76875)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x574, 't0129', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M986.131 210.6067C985.9664 209.7221 986.6067 210.1226 987.5826 210.307 989.6461 210.6969 991.6512 211.706 993.5255 212.5099 992.7698 212.172 995.6596 213.254 995.5001 213.2023 996.7248 213.5965 997.9714 213.9421 999.2261 214.2646 1002.137 215.0127 1005.101 215.5797 1008.12 215.9851 1014.17 216.798 1020.373 217.0019 1026.599 216.6026 1039.292 215.7904 1052.054 212.4071 1063.757 206.5667 1085.347 195.7913 1102.588 177.1452 1111.451 155.862L1101.86 153.4597 1136.483 121.5127 1144.214 164.0691 1132.744 161.1962C1125.81 180.3247 1112.147 197.5977 1094.385 209.4854 1076.505 221.4529 1054.882 227.1759 1034.304 226.1086 1021.312 225.4349 1009.344 221.8158 997.8756 216.9815 995.298 215.8949 992.7482 214.6553 990.3198 213.3229 989.9371 213.112 986.2783 211.3952 986.131 210.6067Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(-.000021704435,-.000013574881,-.000013574881,.000021704435,377.65367,107.06113)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c63'], 'd': 'M2218337 717137.6C2214153 727770.3 2209955 719145.5 2200689 710588.2 2181096 692493.6 2166302 668124.8 2151534 646847.1 2157396 655575 2133567 624462.8 2134936 626093.7 2124404 613601.6 2113308 601485.4 2101970 589563.1 2075670 561907.9 2047567 535838.2 2017787 511139 1958125 461647.3 1892705 417677 1822985 380051 1680842 303315.5 1520643 253800.5 1355299 237873.5 1050258 208496.5 739048.7 293160.5 500286.3 462639.6L587385.8 553100.1-569.038 663914.9 202784 153630.7 306942.4 261810C510421.7 102541.2 773859.1 8567.104 1045165 181.7562 1318289-8261.312 1589648 75730.94 1804031 225802.6 1939390 320554.1 2043881 440119 2134808 569404.2 2155244 598461.8 2174351 628980.9 2191526 659681.8 2194227 664530.2 2222061 707655.6 2218337 717137.6Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M1117.073 262.9273H1197.364V178.0546H1117.073Z', 'fill': P['c07']})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,362.34278,75.50206)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H1019694V1077883H0Z'})
    x575 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 364.63816 240.55661)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x575, 't0130', x='0 46.9828 85.3516 123.7204 158.0012 181.843 218.53279', y='-2241', n=7)
    x576 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 364.63816 246.79892)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x576, 't0131', x='0 38.3834 67.0578 83.687198 122.070598 156.439', y='-2241', n=6)
    x577 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 364.63816 253.04122)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x577, 't0132', x='0 38.3834 77.3508', y='-2241', n=3)
    x578 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 372.8474 253.04122)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x578, 't0133', x='0', y='-2241', n=1)
    x579 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 374.43238 253.04122)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x579, 't0134', x='0 16.6148 55.567598 85.90639 120.844188 137.45899', y='-2241', n=6)
    x580 = E(g232, 'text', {'fill': P['c64'], 'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 364.63816 259.2835)', 'font-size': '72.99999', 'font-family': F['f08']})
    S(x580, 't0135', x='0 20.512999 57.158998 91.395999 116.07 154.468 179.288 215.93399', y='-2241', n=8)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M1183.073 260.8546C1183.073 268.687 1189.422 275.0364 1197.255 275.0364 1205.087 275.0364 1211.436 268.687 1211.436 260.8546 1211.436 253.0222 1205.087 246.6727 1197.255 246.6727 1189.422 246.6727 1183.073 253.0222 1183.073 260.8546Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,383.8007,71.56515)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 180109C0 80637.54 80637.54 0 180109 0 279580.4 0 360218 80637.54 360218 180109 360218 279580.4 279580.4 360218 180109 360218 80637.54 360218 0 279580.4 0 180109Z'})
    x581 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 386.43418 237.79013)', 'font-size': '110', 'font-family': F['f10']})
    S(x581, 't0136', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,377.52299,130.33502)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M249287.9 0H540327V994757H249287.9L0 497378.5Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M1171.182 16.05453C1171.182 22.6217 1176.457 27.94544 1182.964 27.94544 1189.471 27.94544 1194.745 22.6217 1194.745 16.05453 1194.745 9.487365 1189.471 4.163625 1182.964 4.163625 1176.457 4.163625 1171.182 9.487365 1171.182 16.05453Z', 'fill': P['c62'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,379.9347,151.89937)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 151014.5C0 67611.49 66991.18 0 149629 0 232266.8 0 299258 67611.49 299258 151014.5 299258 234417.5 232266.8 302029 149629 302029 66991.18 302029 0 234417.5 0 151014.5Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M1151.982 55.2182C1151.982 61.72511 1157.257 67.00001 1163.764 67.00001 1170.271 67.00001 1175.545 61.72511 1175.545 55.2182 1175.545 48.71128 1170.271 43.43639 1163.764 43.43639 1157.257 43.43639 1151.982 48.71128 1151.982 55.2182Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,373.6924,139.20194)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 149629C0 66991.18 66991.18 0 149629 0 232266.8 0 299258 66991.18 299258 149629 299258 232266.8 232266.8 299258 149629 299258 66991.18 299258 0 232266.8 0 149629Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M1171.182 94.27274C1171.182 100.7797 1176.457 106.0546 1182.964 106.0546 1189.471 106.0546 1194.745 100.7797 1194.745 94.27274 1194.745 87.76583 1189.471 82.49093 1182.964 82.49093 1176.457 82.49093 1171.182 87.76583 1171.182 94.27274Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,379.9347,126.50452)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 149629C0 66991.18 66991.18 0 149629 0 232266.8 0 299258 66991.18 299258 149629 299258 232266.8 232266.8 299258 149629 299258 66991.18 299258 0 232266.8 0 149629Z'})
    E(g232, 'path', {'transform': 'matrix(-.0000256,-0,0,.0000256,373.85887,143.03244)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 219870 1'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M1111.182 55.2182C1111.182 61.72511 1116.457 67.00001 1122.964 67.00001 1129.471 67.00001 1134.745 61.72511 1134.745 55.2182 1134.745 48.71128 1129.471 43.43639 1122.964 43.43639 1116.457 43.43639 1111.182 48.71128 1111.182 55.2182Z', 'fill': P['c62'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,360.4275,139.20194)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 149629C0 66991.18 66991.18 0 149629 0 232266.8 0 299258 66991.18 299258 149629 299258 232266.8 232266.8 299258 149629 299258 66991.18 299258 0 232266.8 0 149629Z'})
    x582 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 374.54975 281.84095)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x582, 't0137', x='0', y='-2241', n=1)
    x583 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 378.07566 283.969)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x583, 't0138', x='0', y='-2241', n=1)
    x584 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 378.6544 278.3651)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x584, 't0139', x='0', y='-2241', n=1)
    x585 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 380.6051 278.3651)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x585, 't0140', x='0', y='-2241', n=1)
    x586 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 382.80455 278.3651)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x586, 't0141', x='0', y='-2241', n=1)
    x587 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 386.25895 278.3651)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x587, 't0142', x='0', y='-2241', n=1)
    x588 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 389.02247 278.3651)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x588, 't0143', x='0', y='-2241', n=1)
    x589 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 362.21177 295.2477)', 'font-size': '91.99999', 'font-family': F['f06']})
    S(x589, 't0144', x='0', y='-2241', n=1)
    x590 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 366.3164 297.3758)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x590, 't0145', x='0', y='-2241', n=1)
    x591 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 366.3164 291.77189)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x591, 't0146', x='0', y='-2241', n=1)
    x592 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 368.26713 291.77189)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x592, 't0147', x='0', y='-2241', n=1)
    x593 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 370.46659 291.77189)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x593, 't0148', x='0', y='-2241', n=1)
    x594 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 373.92097 291.77189)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x594, 't0149', x='0', y='-2241', n=1)
    x595 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 376.68449 291.77189)', 'font-size': '66.99999', 'font-family': F['f07']})
    S(x595, 't0150', x='0', y='-2241', n=1)
    g596 = E(g232, 'g', {'mask': 'url(#mask_217)'})
    g597 = E(g596, 'g', {'transform': 'matrix(.070935267,0,0,.070935297,384.33848,123.65529)'})
    E(g597, 'image', {'id': 'image_219', 'width': '123', 'height': '519', 'xlink:href': IMG('img_be22b8ca71.png')})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M41.65457 445.8591 119.2432 445.859V444.359L41.65457 444.3591ZM118.2432 448.109 124.2432 445.109 118.2432 442.109Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M46.78182 379.2907C46.78182 383.2873 50.02171 386.5272 54.01832 386.5272H148.1999C152.1965 386.5272 155.4364 383.2873 155.4364 379.2907V350.3456C155.4364 346.349 152.1965 343.1091 148.1999 343.1091H54.01832C50.02171 343.1091 46.78182 346.349 46.78182 350.3456Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,14.369709,35.31726)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 91903.85C0 41146.75 41146.67 0 91903.66 0H1288009C1338766 0 1379913 41146.75 1379913 91903.85V459507.2C1379913 510264.3 1338766 551411 1288009 551411H91903.66C41146.67 551411 0 510264.3 0 459507.2Z'})
    x598 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 19.27887 203.31562)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x598, 't0151', x='0 70.466999 108.314998 161.601 180.525 215.46799 253.482 289.67 330.92103', y='-2241', n=9)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M140.5864 426.3454 140.5865 391.3117 139.0865 391.3116 139.0864 426.3454ZM142.8364 392.3117 139.8365 386.3117 136.8364 392.3116Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M24.41819 402.2228H62.99205V391.3745H61.49205V401.4728L62.24205 400.7228H24.41819ZM65.24205 392.3745 62.24205 386.3745 59.24205 392.3745Z'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,7.0988457,21.378464)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 5060 3719584'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M46.78182 305.7635C46.78182 309.7601 50.02171 313 54.01832 313H148.1999C152.1965 313 155.4364 309.7601 155.4364 305.7635V276.8183C155.4364 272.8217 152.1965 269.5818 148.1999 269.5818H54.01832C50.02171 269.5818 46.78182 272.8217 46.78182 276.8183Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,14.369709,59.222429)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 91903.85C0 41146.75 41146.67 0 91903.66 0H1288009C1338766 0 1379913 41146.75 1379913 91903.85V459507.2C1379913 510264.3 1338766 551411 1288009 551411H91903.66C41146.67 551411 0 510264.3 0 459507.2Z'})
    x599 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 19.27887 227.22077)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x599, 't0152', x='0 70.466999 108.314998 161.601 180.525 215.46799 253.482 289.67 330.92103', y='-2241', n=9)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M140.5864 342.3454V317.8771H139.0864V342.3454ZM142.8364 318.8771 139.8365 312.8771 136.8364 318.8771Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M24.41819 328.6954H62.99205V317.8472H61.49205V327.9454L62.24205 327.1954H24.41819ZM65.24205 318.8472 62.24205 312.8472 59.24205 318.8472Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M46.78182 186.8908C46.78182 190.8673 50.00543 194.0909 53.98196 194.0909H148.2362C152.2128 194.0909 155.4364 190.8673 155.4364 186.8908V158.0911C155.4364 154.1146 152.2128 150.8909 148.2362 150.8909H53.98196C50.00543 150.8909 46.78182 154.1146 46.78182 158.0911Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,14.369709,97.88216)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 91442.01C0 40939.98 40939.92 0 91441.88 0H1288471C1338973 0 1379913 40939.98 1379913 91442.01V457198C1379913 507700 1338973 548640 1288471 548640H91441.88C40939.92 548640 0 507700 0 457198Z'})
    x600 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 19.27887 265.8096)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x600, 't0153', x='0 70.466999 108.314998 161.601 180.525 215.46799 253.482 289.67 330.92103', y='-2241', n=9)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M140.5864 269.4727 140.5865 199.1805H139.0865L139.0864 269.4727ZM142.8365 200.1805 139.8365 194.1805 136.8365 200.1805Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M24.41819 210.0046H62.99205V199.1563H61.49205V209.2546L62.24205 208.5046H24.41819ZM65.24205 200.1563 62.24205 194.1563 59.24205 200.1563Z'})
    g601 = E(g232, 'g', {'mask': 'url(#mask_220)'})
    g602 = E(g601, 'g', {'transform': 'matrix(.07093525,0,0,.070935267,10.084035,76.34146)'})
    E(g602, 'image', {'id': 'image_222', 'width': '542', 'height': '200', 'xlink:href': IMG('img_528330c7df.png')})
    g603 = E(g232, 'g', {'clip-path': 'url(#clip_223)'})
    x604 = E(g603, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45108647 0 -0 .5853542 29.266116 95.27657)', 'font-size': '9.96264', 'font-family': F['f05'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x604, 't0154', x='0 5.0849316 10.179826', y='-16.308', n=3)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M46.78182 113.3271C46.78182 117.3237 50.02171 120.5636 54.01832 120.5636H148.1999C152.1965 120.5636 155.4364 117.3237 155.4364 113.3271V84.38195C155.4364 80.38533 152.1965 77.14543 148.1999 77.14543H54.01832C50.02171 77.14543 46.78182 80.38533 46.78182 84.38195Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,14.369709,121.78735)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 91903.85C0 41146.75 41146.67 0 91903.66 0H1288009C1338766 0 1379913 41146.75 1379913 91903.85V459507.2C1379913 510264.3 1338766 551411 1288009 551411H91903.66C41146.67 551411 0 510264.3 0 459507.2Z'})
    x605 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 22.023688 289.71476)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x605, 't0155', x='0 43.243 84.493999 124.002 167.577 211.152 254.72699', y='-2241', n=7)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M140.5864 149.909V125.4407H139.0864V149.909ZM142.8364 126.4407 139.8365 120.4407 136.8364 126.4407Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M52.23638 457.6544C52.23638 460.426 54.48316 462.6728 57.2547 462.6728H106.3453C109.1168 462.6728 111.3636 460.426 111.3636 457.6544V437.5819C111.3636 434.8104 109.1168 432.5636 106.3453 432.5636H57.2547C54.48316 432.5636 52.23638 434.8104 52.23638 437.5819Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,16.143097,10.560806)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 63732.64C0 28534.08 28534.06 0 63732.6 0H687183.4C722381.9 0 750916 28534.08 750916 63732.64V318653.4C750916 353851.9 722381.9 382386 687183.4 382386H63732.6C28534.06 382386 0 353851.9 0 318653.4Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M31.31894 453.0275H31.54884C32.93414 453.0039 33.97016 452.687 34.65692 452.0769 35.34367 451.4668 35.68705 450.5487 35.68705 449.3225 35.68705 448.8332 35.61779 448.2762 35.47926 447.6513 35.34073 447.0265 35.27146 446.6079 35.27146 446.3957 35.27146 445.989 35.41146 445.6574 35.69147 445.401 35.97148 445.1445 36.39444 445.0075 36.96034 444.9898V444.2647C36.39444 444.247 35.97148 444.11 35.69147 443.8535 35.41146 443.5971 35.27146 443.2655 35.27146 442.8588 35.27146 442.6466 35.34073 442.228 35.47926 441.6032 35.61779 440.9783 35.68705 440.4212 35.68705 439.932 35.68705 438.6646 35.34367 437.7258 34.65692 437.1157 33.97016 436.5056 32.93414 436.1887 31.54884 436.1651H31.31894V436.8372H31.45158C32.30633 436.8372 32.9754 437.0597 33.45878 437.5048 33.94216 437.9498 34.18386 438.7058 34.18386 439.7728 34.18386 440.1854 34.12491 440.6954 34.00701 441.3025 33.88911 441.9097 33.83016 442.343 33.83016 442.6024 33.83016 443.1034 33.97753 443.5146 34.27228 443.8359 34.56702 444.1571 34.91777 444.3944 35.32452 444.5477V444.7068C34.91777 444.8601 34.56702 445.0974 34.27228 445.4186 33.97753 445.7399 33.83016 446.1511 33.83016 446.6521 33.83016 446.9115 33.88911 447.3448 34.00701 447.952 34.12491 448.5591 34.18386 449.069 34.18386 449.4817 34.18386 450.5074 33.94216 451.2428 33.45878 451.6878 32.9754 452.1329 32.30633 452.3554 31.45158 452.3554H31.31894ZM13.87493 453.0275H14.10483V452.3554H13.97219C13.11744 452.3554 12.44837 452.1329 11.96499 451.6878 11.4816 451.2428 11.23991 450.5103 11.23991 449.4905 11.23991 449.0779 11.29886 448.568 11.41676 447.9608 11.53466 447.3536 11.59361 446.9204 11.59361 446.661 11.59361 446.1599 11.44624 445.7487 11.15149 445.4275 10.85675 445.1062 10.506 444.8689 10.09925 444.7157V444.5565C10.506 444.4032 10.85675 444.166 11.15149 443.8447 11.44624 443.5234 11.59361 443.1123 11.59361 442.6112 11.59361 442.3518 11.53466 441.9185 11.41676 441.3114 11.29886 440.7042 11.23991 440.1943 11.23991 439.7817 11.23991 438.7088 11.4816 437.9498 11.96499 437.5048 12.44837 437.0597 13.11744 436.8372 13.97219 436.8372H14.10483V436.1651H13.87493C12.48963 436.1887 11.4536 436.5056 10.76685 437.1157 10.0801 437.7258 9.736719 438.6675 9.736719 439.9408 9.736719 440.4301 9.805983 440.9872 9.944514 441.612 10.08304 442.2369 10.15231 442.6554 10.15231 442.8676 10.15231 443.2744 10.0123 443.606 9.732297 443.8624 9.45229 444.1188 9.029332 444.2559 8.463423 444.2736V444.9986C9.029332 445.0163 9.45229 445.1534 9.732297 445.4098 10.0123 445.6662 10.15231 445.9978 10.15231 446.4046 10.15231 446.6168 10.08304 447.0353 9.944514 447.6602 9.805983 448.285 9.736719 448.8421 9.736719 449.3314 9.736719 450.5516 10.0801 451.4668 10.76685 452.0769 11.4536 452.687 12.48963 453.0039 13.87493 453.0275Z', 'fill-rule': 'evenodd'})
    x606 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 3.9046097 177.06955)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x606, 't0156', x='0', y='-2241', n=1)
    x607 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 7.27773 178.27545)', 'font-size': '61', 'font-family': F['f04']})
    S(x607, 't0157', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M101.9682 77.03637 101.9683 52.56803 100.4683 52.56802 100.4682 77.03637ZM104.2183 53.56803 101.2183 47.56803 98.21826 53.56802Z'})
    x608 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 22.953467 310.85346)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x608, 't0158', x='0 32.6522 78.501399 117.46159 167.8758 208.579', y='-2241', n=6)
    x609 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 17.618237 176.07646)', 'font-size': '79.99999', 'font-family': F['f12']})
    S(x609, 't0159', x='0 40.104 104.287998 146.712 186.81601', y='-2241', n=5)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M154.8956 456.109H155.1255C156.5108 456.0796 157.5469 455.6728 158.2336 454.8888 158.9204 454.1048 159.2637 452.861 159.2637 451.1573 159.2637 450.5266 159.1945 449.8104 159.0559 449.0087 158.9174 448.207 158.8482 447.6705 158.8482 447.3994 158.8482 446.8747 158.9882 446.4488 159.2682 446.1216 159.5482 445.7945 159.9711 445.6191 160.537 445.5955V444.8704C159.9711 444.8469 159.5482 444.673 159.2682 444.3488 158.9882 444.0245 158.8482 443.603 158.8482 443.0843 158.8482 442.8131 158.9174 442.2811 159.0559 441.4883 159.1945 440.6954 159.2637 439.9865 159.2637 439.3617 159.2637 437.5932 158.9204 436.3214 158.2336 435.5462 157.5469 434.771 156.5108 434.3687 155.1255 434.3392H154.8956V435.0113H155.0283C155.883 435.0113 156.5521 435.2972 157.0355 435.869 157.5189 436.4408 157.7605 437.493 157.7605 439.0257 157.7605 439.5503 157.7016 440.2032 157.5837 440.9842 157.4658 441.7653 157.4069 442.3239 157.4069 442.6599 157.4069 443.3024 157.5542 443.83 157.849 444.2426 158.1437 444.6553 158.4945 444.9589 158.9012 445.1534V445.3126C158.4945 445.513 158.1437 445.821 157.849 446.2366 157.5542 446.6522 157.4069 447.1842 157.4069 447.8326 157.4069 448.1745 157.4658 448.739 157.5837 449.5259 157.7016 450.3129 157.7605 450.9746 157.7605 451.511 157.7605 452.973 157.5189 453.9928 157.0355 454.5705 156.5521 455.1482 155.883 455.437 155.0283 455.437H154.8956ZM133.9016 456.109H134.1315V455.437H133.9989C133.1441 455.437 132.4751 455.1482 131.9917 454.5705 131.5083 453.9928 131.2666 452.973 131.2666 451.511 131.2666 450.9746 131.3256 450.3129 131.4435 449.5259 131.5614 448.739 131.6203 448.1745 131.6203 447.8326 131.6203 447.1842 131.4729 446.6522 131.1782 446.2366 130.8834 445.821 130.5327 445.513 130.1259 445.3126V445.1534C130.5327 444.9589 130.8834 444.6553 131.1782 444.2426 131.4729 443.83 131.6203 443.3024 131.6203 442.6599 131.6203 442.3239 131.5614 441.7653 131.4435 440.9842 131.3256 440.2032 131.2666 439.5503 131.2666 439.0257 131.2666 437.493 131.5083 436.4408 131.9917 435.869 132.4751 435.2972 133.1441 435.0113 133.9989 435.0113H134.1315V434.3392H133.9016C132.5163 434.3687 131.4803 434.771 130.7935 435.5462 130.1068 436.3214 129.7634 437.5932 129.7634 439.3617 129.7634 439.9865 129.8327 440.6954 129.9712 441.4883 130.1097 442.2811 130.179 442.8131 130.179 443.0843 130.179 443.603 130.039 444.0245 129.759 444.3488 129.479 444.673 129.056 444.8469 128.4901 444.8704V445.5955C129.056 445.6191 129.479 445.7945 129.759 446.1216 130.039 446.4488 130.179 446.8747 130.179 447.3994 130.179 447.6705 130.1097 448.207 129.9712 449.0087 129.8327 449.8104 129.7634 450.5266 129.7634 451.1573 129.7634 452.861 130.1068 454.1048 130.7935 454.8888 131.4803 455.6728 132.5163 456.0796 133.9016 456.109Z', 'fill-rule': 'evenodd'})
    x610 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 42.927694 176.85674)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x610, 't0160', x='0', y='-2241', n=1)
    x611 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 46.62593 178.34639)', 'font-size': '61', 'font-family': F['f04']})
    S(x611, 't0161', x='0', y='-2241', n=1)
    x612 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 46.62593 174.51589)', 'font-size': '61', 'font-family': F['f04']})
    S(x612, 't0162', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,56.68261,42.304346)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 1 3381532'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M176.9259 99.60422 159.4299 99.08106 159.4748 97.58173 176.9708 98.10489ZM160.3622 101.3599 154.4546 98.18195 160.5416 95.36262Z'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,-.0000256,49.730924,66.29967)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 272509 6291'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,-.0000256,49.730924,42.465417)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 272509 6291'})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,-.0000256,49.730924,104.9594)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 272509 6291'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M24.85457 137.35H63.42843V126.5017H61.92843V136.6L62.67843 135.85H24.85457ZM65.67843 127.5017 62.67843 121.5017 59.67843 127.5017Z'})
    g613 = E(g232, 'g', {'clip-path': 'url(#clip_224)'})
    g614 = E(g613, 'g', {'clip-path': 'url(#clip_225)'})
    g615 = E(g614, 'g', {'mask': 'url(#mask_226)'})
    g616 = E(g615, 'g', {'transform': 'matrix(.07093527,0,0,.07093527,301.2024,79.74637)'})
    E(g616, 'image', {'id': 'image_228', 'width': '143', 'height': '142', 'xlink:href': IMG('img_f74cefe21a.jpg')})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M934.891 243.9454H954.3091V224.7454H934.891Z', 'fill': P['c07']})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,303.11177,81.673458)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c66'], 'd': 'M0 0H246610V243840H0Z'})
    g617 = E(g232, 'g', {'clip-path': 'url(#clip_229)'})
    g618 = E(g617, 'g', {'clip-path': 'url(#clip_230)'})
    g619 = E(g618, 'g', {'mask': 'url(#mask_231)'})
    g620 = E(g619, 'g', {'transform': 'matrix(.07093527,0,0,.07093527,307.4447,85.91773)'})
    E(g620, 'use', {'xlink:href': '#image_228', 'x': '0', 'y': '0', 'width': '143', 'height': '142'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M954.091 224.9636H973.5091V205.7636H954.091Z', 'fill': P['c67']})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,309.35408,87.84482)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c66'], 'd': 'M0 0H246610V243840H0Z'})
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M934.891 243.9454H954.091V224.7454H934.891Z', 'fill': P['c07']})
    E(g232, 'path', {'transform': 'matrix(.0000256,0,0,.0000256,303.11177,81.673458)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c66'], 'd': 'M0 0H243840V243840H0Z'})
    x621 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 80.91871 286.66456)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x621, 't0163', x='0', y='-2241', n=1)
    x622 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 87.43782 273.3287)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x622, 't0164', x='0', y='-2241', n=1)
    x623 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 376.4234 303.97279)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x623, 't0165', x='0', y='-2241', n=1)
    x624 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 382.94239 290.63694)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x624, 't0166', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M452.6222 434.5876C454.1785 434.511 455.3678 433.948 456.1901 432.8987 457.0125 431.8494 457.4236 430.2254 457.4236 428.0266 457.4236 427.2367 457.3337 426.2552 457.1539 425.0821 456.9741 423.909 456.8842 423.1456 456.8842 422.7919 456.8842 421.9666 457.0552 421.3212 457.3971 420.8555 457.739 420.3898 458.2371 420.151 458.8915 420.1392V419.3788C458.2312 419.3611 457.7316 419.1179 457.3927 418.6493 457.0537 418.1807 456.8842 417.5425 456.8842 416.7349 456.8842 416.4107 456.9741 415.6061 457.1539 414.321 457.3337 413.0359 457.4236 412.0544 457.4236 411.3765 457.4236 409.3192 457.0346 407.7393 456.2564 406.637 455.4783 405.5347 454.2669 404.9599 452.6222 404.9127V405.6201C453.141 405.6555 453.5978 405.7808 453.9928 405.9959 454.3878 406.2111 454.7297 406.5368 455.0185 406.973 455.3074 407.3974 455.5196 407.9457 455.6552 408.6177 455.7907 409.2897 455.8585 410.0973 455.8585 411.0405 455.8585 411.459 455.779 412.3447 455.6198 413.6976 455.4606 415.0505 455.3811 415.8743 455.3811 416.169 455.3811 417.1829 455.5962 417.9847 456.0265 418.5741 456.4569 419.1636 456.8518 419.5291 457.2114 419.6706V419.8474C456.8518 419.9771 456.4569 420.3441 456.0265 420.9483 455.5962 421.5525 455.3811 422.3587 455.3811 423.3667 455.3811 423.8147 455.4606 424.6238 455.6198 425.7939 455.779 426.964 455.8585 427.8763 455.8585 428.5306 455.8585 429.4679 455.7834 430.2681 455.6331 430.9313 455.4827 431.5945 455.2661 432.1383 454.9831 432.5627 454.7002 432.9871 454.3598 433.304 453.9619 433.5133 453.564 433.7225 453.1174 433.8448 452.6222 433.8802ZM422.1009 434.5876V433.8802C421.6058 433.8448 421.1578 433.7225 420.7569 433.5133 420.3561 433.304 420.0156 432.9871 419.7356 432.5627 419.4556 432.1383 419.2404 431.5945 419.0901 430.9313 418.9398 430.2681 418.8646 429.4679 418.8646 428.5306 418.8646 427.8763 418.9442 426.964 419.1034 425.7939 419.2626 424.6238 419.3421 423.8147 419.3421 423.3667 419.3421 422.3587 419.1255 421.5525 418.6922 420.9483 418.2589 420.3441 417.8655 419.9771 417.5118 419.8474V419.6706C417.8655 419.5291 418.2589 419.1636 418.6922 418.5741 419.1255 417.9847 419.3421 417.1829 419.3421 416.169 419.3421 415.8743 419.2626 415.0505 419.1034 413.6976 418.9442 412.3447 418.8646 411.459 418.8646 411.0405 418.8646 410.0973 418.9324 409.2897 419.068 408.6177 419.2036 407.9457 419.4129 407.3974 419.6958 406.973 419.9906 406.5368 420.3354 406.2111 420.7304 405.9959 421.1253 405.7808 421.5822 405.6555 422.1009 405.6201V404.9127C420.4504 404.9599 419.2375 405.5347 418.4623 406.637 417.6871 407.7393 417.2996 409.3192 417.2996 411.3765 417.2996 412.0544 417.3895 413.0359 417.5692 414.321 417.749 415.6061 417.8389 416.4107 417.8389 416.7349 417.8389 417.5425 417.6695 418.1807 417.3305 418.6493 416.9915 419.1179 416.492 419.3611 415.8317 419.3788V420.1392C416.4861 420.151 416.9842 420.3898 417.3261 420.8555 417.668 421.3212 417.8389 421.9666 417.8389 422.7919 417.8389 423.1456 417.749 423.909 417.5692 425.0821 417.3895 426.2552 417.2996 427.2367 417.2996 428.0266 417.2996 430.2254 417.7093 431.8494 418.5286 432.8987 419.348 433.948 420.5388 434.511 422.1009 434.5876Z', 'fill-rule': 'evenodd'})
    x625 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 136.55702 185.15618)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x625, 't0167', x='0', y='-2241', n=1)
    x626 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 140.33654 187.07143)', 'font-size': '61', 'font-family': F['f04']})
    S(x626, 't0168', x='0', y='-2241', n=1)
    x627 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 140.33654 182.03502)', 'font-size': '61', 'font-family': F['f04']})
    S(x627, 't0169', x='0', y='-2241', n=1)
    x628 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 142.1247 182.03502)', 'font-size': '61', 'font-family': F['f04']})
    S(x628, 't0170', x='0', y='-2241', n=1)
    x629 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 144.10793 182.03502)', 'font-size': '61', 'font-family': F['f04']})
    S(x629, 't0171', x='0', y='-2241', n=1)
    E(g232, 'path', {'transform': 'matrix(.32512,0,0,-.32512,-.83999636,160.98499)', 'd': 'M1099.993 436.965C1101.549 436.8884 1102.739 436.3254 1103.561 435.2761 1104.383 434.2268 1104.795 432.6028 1104.795 430.404 1104.795 429.6141 1104.705 428.6326 1104.525 427.4595 1104.345 426.2864 1104.255 425.523 1104.255 425.1693 1104.255 424.344 1104.426 423.6986 1104.768 423.2329 1105.11 422.7672 1105.608 422.5284 1106.262 422.5166V421.7562C1105.602 421.7385 1105.103 421.4953 1104.764 421.0267 1104.425 420.5581 1104.255 419.9199 1104.255 419.1123 1104.255 418.7881 1104.345 417.9835 1104.525 416.6984 1104.705 415.4133 1104.795 414.4318 1104.795 413.7539 1104.795 411.6966 1104.406 410.1167 1103.627 409.0144 1102.849 407.9121 1101.638 407.3373 1099.993 407.2901V407.9975C1100.512 408.0329 1100.969 408.1582 1101.364 408.3733 1101.759 408.5885 1102.101 408.9142 1102.389 409.3504 1102.678 409.7748 1102.891 410.3231 1103.026 410.9951 1103.162 411.6671 1103.23 412.4747 1103.23 413.4179 1103.23 413.8364 1103.15 414.7221 1102.991 416.075 1102.832 417.4279 1102.752 418.2517 1102.752 418.5464 1102.752 419.5603 1102.967 420.3621 1103.398 420.9515 1103.828 421.541 1104.223 421.9065 1104.582 422.048V422.2248C1104.223 422.3545 1103.828 422.7215 1103.398 423.3257 1102.967 423.9299 1102.752 424.7361 1102.752 425.7441 1102.752 426.1921 1102.832 427.0012 1102.991 428.1713 1103.15 429.3414 1103.23 430.2537 1103.23 430.908 1103.23 431.8453 1103.154 432.6455 1103.004 433.3087 1102.854 433.9719 1102.637 434.5157 1102.354 434.9401 1102.071 435.3645 1101.731 435.6814 1101.333 435.8907 1100.935 436.0999 1100.488 436.2222 1099.993 436.2576ZM1052.597 436.965V436.2576C1052.102 436.2222 1051.654 436.0999 1051.253 435.8907 1050.852 435.6814 1050.512 435.3645 1050.232 434.9401 1049.952 434.5157 1049.736 433.9719 1049.586 433.3087 1049.436 432.6455 1049.361 431.8453 1049.361 430.908 1049.361 430.2537 1049.44 429.3414 1049.599 428.1713 1049.759 427.0012 1049.838 426.1921 1049.838 425.7441 1049.838 424.7361 1049.621 423.9299 1049.188 423.3257 1048.755 422.7215 1048.361 422.3545 1048.008 422.2248V422.048C1048.361 421.9065 1048.755 421.541 1049.188 420.9515 1049.621 420.3621 1049.838 419.5603 1049.838 418.5464 1049.838 418.2517 1049.759 417.4279 1049.599 416.075 1049.44 414.7221 1049.361 413.8364 1049.361 413.4179 1049.361 412.4747 1049.428 411.6671 1049.564 410.9951 1049.7 410.3231 1049.909 409.7748 1050.192 409.3504 1050.487 408.9142 1050.831 408.5885 1051.226 408.3733 1051.621 408.1582 1052.078 408.0329 1052.597 407.9975V407.2901C1050.946 407.3373 1049.733 407.9121 1048.958 409.0144 1048.183 410.1167 1047.796 411.6966 1047.796 413.7539 1047.796 414.4318 1047.885 415.4133 1048.065 416.6984 1048.245 417.9835 1048.335 418.7881 1048.335 419.1123 1048.335 419.9199 1048.165 420.5581 1047.826 421.0267 1047.488 421.4953 1046.988 421.7385 1046.328 421.7562V422.5166C1046.982 422.5284 1047.48 422.7672 1047.822 423.2329 1048.164 423.6986 1048.335 424.344 1048.335 425.1693 1048.335 425.523 1048.245 426.2864 1048.065 427.4595 1047.885 428.6326 1047.796 429.6141 1047.796 430.404 1047.796 432.6028 1048.205 434.2268 1049.025 435.2761 1049.844 436.3254 1051.035 436.8884 1052.597 436.965Z', 'fill-rule': 'evenodd'})
    x630 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 341.54389 184.37589)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x630, 't0172', x='0', y='-2241', n=1)
    x631 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 345.2421 186.29114)', 'font-size': '61', 'font-family': F['f04']})
    S(x631, 't0173', x='0', y='-2241', n=1)
    x632 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 345.2421 181.25473)', 'font-size': '61', 'font-family': F['f04']})
    S(x632, 't0174', x='0', y='-2241', n=1)
    x633 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 347.03028 181.25473)', 'font-size': '61', 'font-family': F['f04']})
    S(x633, 't0175', x='0', y='-2241', n=1)
    x634 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 349.0135 181.25473)', 'font-size': '61', 'font-family': F['f04']})
    S(x634, 't0176', x='0', y='-2241', n=1)
    x635 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 352.10215 181.25473)', 'font-size': '61', 'font-family': F['f04']})
    S(x635, 't0177', x='0', y='-2241', n=1)
    x636 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07093527 0 -0 .07093527 354.58119 181.25473)', 'font-size': '61', 'font-family': F['f04']})
    S(x636, 't0178', x='0', y='-2241', n=1)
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
