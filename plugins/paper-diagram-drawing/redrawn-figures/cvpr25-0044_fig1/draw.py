"""Dựng lại hình cvpr25-0044_fig1 dưới dạng SVG có thể chỉnh sửa.

Enhancing Online Continual Learning with Plug-and-Play State Space Model and Class-Conditional Mixture of Discretization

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
    'width': '420.96',
    'height': '310.08003',
    'viewBox': '0 0 420.96 310.08003',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#fff3fb',
    'c03': '#fed8f3',
    'c04': '#000000',
    'c05': '#e1efd8',
    'c06': '#538134',
    'c07': '#c45910',
    'c08': '#8a8a8a',
    'c09': '#b8cce4',
    'c10': '#0070c0',
    'c11': '#b388d4',
    'c12': '#7030a0',
    'c13': '#e5b8b7',
    'c14': '#c00000',
    'c15': '#d9d9d9',
    'c16': '#f2f2f2',
    'c17': '#1c334e',
    'c18': '#dbeef4',
    'c19': '#eef7ee',
    'c20': '#f3f3f1',
    'c21': '#fae4d5',
    'c22': '#ec7d30',
    'c23': '#ffeaf6',
    'c24': '#f5ebc6',
    'c25': '#7f7f7f',
    'c26': '#8064a2',
    'c27': '#ff0000',
    'c28': '#71a1dc',
    'c29': '#77933c',
    'c30': '#95b3d7',
    'c31': '#f4ecc8',
    'c32': '#4e95d9',
    'c33': '#13501b',
}
P = PALETTE

FONTS = {
    'f01': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: PBGAKO+CambriaMath, sans-serif
    'f02': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f03': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: XAIJUC+TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f04': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: TimesNewRomanPSMT, 'Times New Roman', Times, serif
}
F = FONTS

LABELS = {
    't0001': 'ℎ',
    't0002': '𝑡−1',
    't0003': 'ℎ',
    't0004': '𝑡',
    't0005': '𝐴',
    't0006': 'project',
    't0007': '𝐵',
    't0008': '𝑡',
    't0009': '𝐶',
    't0010': '𝑡',
    't0011': 'Discretize',
    't0012': 'Output',
    't0013': '(b) Class-Conditional Routing',
    't0014': 'pattern distributions',
    't0015': '𝑁',
    't0016': '𝑘',
    't0017': '𝑁',
    't0018': '𝑘',
    't0019': '𝑁',
    't0020': '𝑤',
    't0021': '𝑁',
    't0022': '𝑘',
    't0023': '𝑡',
    't0024': '∙𝚫 ',
    't0025': '𝑁',
    't0026': '𝑘',
    't0027': '𝑡',
    't0028': '𝚫',
    't0029': '𝑡',
    't0030': '𝑤',
    't0031': '2𝑡',
    't0032': '∙𝚫',
    't0033': '2𝑡',
    't0034': '𝑤',
    't0035': '1𝑡',
    't0036': '∙𝚫',
    't0037': '1𝑡',
    't0038': 'Backbone',
    't0039': 'Base Method',
    't0040': 'Learnable ',
    't0041': 'Classifier',
    't0042': '(a) Framework',
    't0043': 'class-conditional',
    't0044': ' routing',
    't0045': 'MLP',
    't0046': 'X',
    't0047': 'Z',
    't0048': 'SiLU',
    't0049': 'Conv',
    't0050': 'SiLU',
    't0051': 'S6MOD',
    't0052': 'ETF Classifier',
    't0053': '𝑁',
    't0054': '𝑘',
    't0055': 'F',
    't0056': '𝓛',
    't0057': '𝐃𝐑',
    't0058': '𝓛',
    't0059': '𝐃𝐢𝐟𝐟',
    't0060': 'Plug-and-Play Branch',
    't0061': '𝐗',
    't0062': '𝑡−1',
    't0063': '(c) S6 with Mixture of Discretization (S6MOD)',
    't0064': 'class-conditional ',
    't0065': 'router',
    't0066': '…',
    't0067': 'pattern',
    't0068': ' ',
    't0069': '1',
    't0070': 'pattern',
    't0071': ' ',
    't0072': '2',
    't0073': 'pattern',
    't0074': 'pattern',
    't0075': '…',
    't0076': 'Σ',
    't0077': 'Pull',
    't0078': 'Push',
    't0079': 'Push',
    't0080': '𝒎𝒊𝒏 𝜽',
    't0081': '𝟏',
    't0082': '𝒎𝒂𝒙 𝜽',
    't0083': '𝟑',
    't0084': '𝒎𝒂𝒙 𝜽',
    't0085': '𝟐',
    't0086': '𝒎𝒂𝒙 𝜽',
    't0087': '𝟒',
    't0088': 'Push',
    't0089': 'class-conditional ',
    't0090': 'router',
    't0091': 'A',
    't0092': 'B',
    't0093': 'C',
    't0094': 'Mean feature map',
    't0095': '(d) Contrastive ',
    't0096': 'Discretization ',
    't0097': 'Loss',
    't0098': '𝓛',
    't0099': '𝐂𝐨𝐧𝐭',
    't0100': '𝑵',
    't0101': '𝒌',
    't0102': '𝑵',
    't0103': 'w',
    't0104': '𝑁',
    't0105': '𝑘',
    't0106': '𝑡',
    't0107': '∙𝚫 ',
    't0108': '𝑁',
    't0109': '𝑘',
    't0110': '𝑡',
    't0111': 'w',
    't0112': '2𝑡',
    't0113': '∙𝚫',
    't0114': '2𝑡',
    't0115': 'w',
    't0116': '1𝑡',
    't0117': '∙𝚫',
    't0118': '1𝑡',
    't0119': '𝚫',
    't0120': '𝑡',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-95.34,719.64)', 'd': 'M95.34 409.56H516.3V719.64H95.34Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.78 4094.37H5151.27V7200.02H943.78Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1903.83 4424.61H2260.15V4768.005H1903.83Z', 'clip-rule': 'evenodd'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1903.83 4424.61H2260.15V4768.005H1903.83Z', 'clip-rule': 'evenodd'})
    g8 = E(g1, 'mask', {'id': 'mask_7'})
    g9 = E(g8, 'g', {'transform': 'matrix(.32392908,0,0,.32092709,95.043,242.83982)'})
    E(g9, 'image', {'id': 'image_8', 'width': '110', 'height': '107', 'xlink:href': IMG('img_056c35a96f.png')})
    g10 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g10, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z'})
    g11 = E(g1, 'clipPath', {'id': 'clip_11'})
    E(g11, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1129.18 5430.95H2297.86V5527.591H1129.18Z', 'clip-rule': 'evenodd'})
    g12 = E(g1, 'clipPath', {'id': 'clip_12'})
    E(g12, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1129.18 5430.95H2297.86V5527.591H1129.18Z', 'clip-rule': 'evenodd'})
    g13 = E(g1, 'mask', {'id': 'mask_13'})
    g14 = E(g13, 'g', {'transform': 'matrix(.229151,0,0,.24160175,17.57801,166.88092)'})
    E(g14, 'image', {'id': 'image_14', 'width': '510', 'height': '40', 'xlink:href': IMG('img_69d3400740.png')})
    g15 = E(g1, 'clipPath', {'id': 'clip_16'})
    E(g15, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1361.68 5318.09H1998.9421V5397.6369H1361.68Z', 'clip-rule': 'evenodd'})
    g16 = E(g1, 'clipPath', {'id': 'clip_17'})
    E(g16, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1361.68 5318.09H1998.9421V5397.6369H1361.68Z', 'clip-rule': 'evenodd'})
    g17 = E(g1, 'mask', {'id': 'mask_18'})
    g18 = E(g17, 'g', {'transform': 'matrix(.24047509,0,0,.24105396,40.82802,179.87622)'})
    E(g18, 'image', {'id': 'image_19', 'width': '265', 'height': '33', 'xlink:href': IMG('img_ecc408861b.png')})
    g19 = E(g1, 'clipPath', {'id': 'clip_21'})
    E(g19, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g20 = E(g1, 'clipPath', {'id': 'clip_22'})
    E(g20, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g21 = E(g1, 'clipPath', {'id': 'clip_23'})
    E(g21, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g22 = E(g1, 'clipPath', {'id': 'clip_24'})
    E(g22, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g23 = E(g1, 'clipPath', {'id': 'clip_25'})
    E(g23, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g24 = E(g1, 'clipPath', {'id': 'clip_26'})
    E(g24, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3069.44 6703.89H3155.3306V6784.9606H3069.44Z', 'clip-rule': 'evenodd'})
    g25 = E(g1, 'clipPath', {'id': 'clip_27'})
    E(g25, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3069.44 6703.89H3155.3306V6784.9606H3069.44Z', 'clip-rule': 'evenodd'})
    g26 = E(g1, 'mask', {'id': 'mask_28'})
    g27 = E(g26, 'g', {'transform': 'matrix(.2385825,0,0,.24567576,211.604,41.143678)'})
    E(g27, 'image', {'id': 'image_29', 'width': '36', 'height': '33', 'xlink:href': IMG('img_72c9a66450.png')})
    g28 = E(g1, 'clipPath', {'id': 'clip_31'})
    E(g28, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z'})
    g29 = E(g1, 'clipPath', {'id': 'clip_32'})
    E(g29, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g30 = E(g1, 'clipPath', {'id': 'clip_33'})
    E(g30, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z'})
    g31 = E(g1, 'clipPath', {'id': 'clip_34'})
    E(g31, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g32 = E(g1, 'clipPath', {'id': 'clip_35'})
    E(g32, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z'})
    g33 = E(g1, 'clipPath', {'id': 'clip_36'})
    E(g33, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g34 = E(g1, 'clipPath', {'id': 'clip_37'})
    E(g34, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z'})
    g35 = E(g1, 'clipPath', {'id': 'clip_38'})
    E(g35, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g36 = E(g1, 'clipPath', {'id': 'clip_39'})
    E(g36, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.777 4094.37H5151.267V7200.02H943.777Z', 'clip-rule': 'evenodd'})
    g37 = E(g1, 'clipPath', {'id': 'clip_40'})
    E(g37, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z'})
    g38 = E(g1, 'clipPath', {'id': 'clip_41'})
    E(g38, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.777 7200.02H5151.27V4094.37H943.781', 'clip-rule': 'evenodd'})
    g39 = E(g1, 'clipPath', {'id': 'clip_42'})
    E(g39, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.777 4094.37H5151.267V7200.02H943.777Z', 'clip-rule': 'evenodd'})
    g40 = E(g1, 'clipPath', {'id': 'clip_43'})
    E(g40, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.777 7200.02H5151.27V4094.37H943.781', 'clip-rule': 'evenodd'})
    g41 = E(g1, 'clipPath', {'id': 'clip_44'})
    E(g41, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z'})
    g42 = E(g1, 'clipPath', {'id': 'clip_45'})
    E(g42, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.777 7200.02H5151.27V4094.37H943.781', 'clip-rule': 'evenodd'})
    g43 = E(g1, 'clipPath', {'id': 'clip_46'})
    E(g43, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z'})
    g44 = E(g1, 'clipPath', {'id': 'clip_47'})
    E(g44, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.777 7200.02H5151.27V4094.37H943.781', 'clip-rule': 'evenodd'})
    g45 = E(g1, 'clipPath', {'id': 'clip_48'})
    E(g45, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z'})
    g46 = E(g1, 'clipPath', {'id': 'clip_49'})
    E(g46, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g47 = E(g1, 'clipPath', {'id': 'clip_50'})
    E(g47, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z'})
    g48 = E(g1, 'clipPath', {'id': 'clip_51'})
    E(g48, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g49 = E(g1, 'clipPath', {'id': 'clip_52'})
    E(g49, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z'})
    g50 = E(g1, 'clipPath', {'id': 'clip_53'})
    E(g50, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 7200.02H5151.27V4094.37H943.777', 'clip-rule': 'evenodd'})
    g51 = E(g1, 'clipPath', {'id': 'clip_54'})
    E(g51, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g52 = E(g1, 'clipPath', {'id': 'clip_55'})
    E(g52, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g53 = E(g1, 'clipPath', {'id': 'clip_56'})
    E(g53, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g54 = E(g1, 'clipPath', {'id': 'clip_57'})
    E(g54, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g55 = E(g1, 'clipPath', {'id': 'clip_58'})
    E(g55, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.37H5151.2717V7200.02H943.781Z', 'clip-rule': 'evenodd'})
    g56 = E(g1, 'clipPath', {'id': 'clip_59'})
    E(g56, 'path', {'transform': 'matrix(1,0,0,-1,-95.34,719.64)', 'd': 'M0 0H612V792H0Z', 'clip-rule': 'evenodd'})
    g57 = E(root, 'g', {})
    g58 = E(g57, 'g', {'clip-path': 'url(#clip_1)'})
    g59 = E(g58, 'g', {'clip-path': 'url(#clip_2)'})
    g60 = E(g59, 'g', {})
    g61 = E(g60, 'g', {'clip-path': 'url(#clip_3)'})
    g62 = E(g61, 'g', {'clip-path': 'url(#clip_4)'})
    E(g62, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M943.781 4094.26H5151.2717V7200.04H943.781Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g61, 'g', {'clip-path': 'url(#clip_5)'})
    g63 = E(g61, 'g', {'clip-path': 'url(#clip_6)'})
    g64 = E(g63, 'g', {'mask': 'url(#mask_7)'})
    g65 = E(g64, 'g', {'transform': 'matrix(.32392908,0,0,.32092709,95.043,242.83982)'})
    E(g65, 'image', {'id': 'image_9', 'width': '110', 'height': '107', 'xlink:href': IMG('img_544f8f2409.png')})
    g66 = E(g61, 'g', {'clip-path': 'url(#clip_10)'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M975.504 5933.09C975.504 6044.76 1066.06 6135.31 1177.77 6135.31H4934.1C5045.82 6135.31 5136.37 6044.76 5136.37 5933.09V4324.64C5136.37 4212.94 5045.82 4122.38 4934.1 4122.38H1177.77C1066.06 4122.38 975.504 4212.94 975.504 4324.64', 'fill': P['c02'], 'fill-opacity': '.55294', 'fill-rule': 'evenodd'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M975.504 5933.09C975.504 6044.76 1066.06 6135.31 1177.77 6135.31H4934.1C5045.82 6135.31 5136.37 6044.76 5136.37 5933.09V4324.64C5136.37 4212.94 5045.82 4122.38 4934.1 4122.38H1177.77C1066.06 4122.38 975.504 4212.94 975.504 4324.64Z'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M3119.58 5694.27H3335.2132V5811.551H3119.58Z'})
    x67 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f01']})
    S(x67, 't0001', x='316.091', y='-572.731', n=1)
    x68 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x68, 't0002', x='319.9832 322.4023 326.13633', y='-571.3111', n=3)
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M4625.86 5694.27H4774.173V5811.551H4625.86Z'})
    x69 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f01']})
    S(x69, 't0003', x='466.771', y='-572.731', n=1)
    x70 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x70, 't0004', x='470.66279', y='-571.3111', n=1)
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3836.43 5760.75H3899.5394V6010.789H3836.43Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M3836.43 5760.75H3899.5394V6010.789H3836.43Z'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3899.54 5795.82H4528.474V5791.437H3899.54ZM4524.09 5806.77 4550.39 5793.63 4524.09 5780.48', 'fill': P['c07']})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3901.51 5856.96H4528.471V5861.343H3901.51ZM4524.09 5846 4550.39 5859.15 4524.09 5872.3', 'fill': P['c07']})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3899.54 5928.18 4528.47 5926.69V5922.3L3899.54 5923.8ZM4524.13 5937.69 4550.39 5924.45 4524.05 5911.39', 'fill': P['c07']})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3899.54 5982.74 4523.65 5984.23V5988.62L3899.54 5987.13ZM4519.31 5973.28 4545.57 5986.47 4519.22 5999.57', 'fill': P['c07']})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4624.02 5989.32H4659.0827V5984.937H4624.02ZM4672.23 5989.32H4707.2927V5984.937H4672.23ZM4720.44 5989.32H4755.5026V5984.937H4720.44ZM4768.65 5989.32H4802.8376V5984.937H4768.65ZM4798.45 6000.27 4824.75 5987.13 4798.45 5973.98', 'fill': P['c07']})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4626.21 5925.77H4661.2727V5921.387H4626.21ZM4674.42 5925.77H4709.4826V5921.387H4674.42ZM4722.63 5925.77H4757.6926V5921.387H4722.63ZM4770.84 5925.77H4805.0275V5921.387H4770.84ZM4800.64 5936.72 4826.94 5923.57 4800.64 5910.43', 'fill': P['c07']})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4624.02 5860.02H4659.0827V5855.637H4624.02ZM4672.23 5860.02H4707.2927V5855.637H4672.23ZM4720.44 5860.02H4755.5026V5855.637H4720.44ZM4768.65 5860.02H4802.8376V5855.637H4768.65ZM4798.45 5870.98 4824.75 5857.83 4798.45 5844.68', 'fill': P['c07']})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4626.21 5796.47H4661.2727V5792.0915H4626.21ZM4674.42 5796.47H4709.4826V5792.0915H4674.42ZM4722.63 5796.47H4757.6926V5792.0915H4722.63ZM4770.84 5796.47H4805.0275V5792.0915H4770.84ZM4800.64 5807.43 4826.94 5794.29 4800.64 5781.14', 'fill': P['c07']})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M3807.5 6005.1H3934.777V6122.381H3807.5Z'})
    x71 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f01']})
    S(x71, 't0005', x='384.914', y='-603.832', n=1)
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3262.94 5189.68H3362.4322V5289.1687H3262.94Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M3262.94 5189.68H3362.4322V5289.1687H3262.94Z'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3365.06 5250.82H3507.06V5340.45H3502.68V5253.01L3504.87 5255.2H3365.06ZM3518.02 5336.06 3504.87 5362.36 3491.72 5336.06', 'fill': P['c08']})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3362.43 5217.51H4327.74V5347.02H4323.36V5219.7L4325.55 5221.89H3362.43ZM4338.7 5342.64 4325.55 5368.93 4312.4 5342.64', 'fill': P['c08']})
    x72 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.25936', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x72, 't0006', x='323.664 326.60386 328.81285 331.4425 333.19389 335.4921 337.80616', y='-534.355', n=7)
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-dasharray': '17.5312,13.1484', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M2846.13 5641.98 3275.65 5287.41'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-dasharray': '17.5312,13.1484', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M2851.39 5356.66 3267.1 5189.89'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M3268.42 5424.99H3420.416V5542.2756H3268.42Z'})
    x73 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f01']})
    S(x73, 't0007', x='330.975', y='-545.812', n=1)
    x74 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x74, 't0008', x='335.23518', y='-544.3921', n=1)
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M4413.38 5424.99H4569.06V5542.2756H4413.38Z'})
    x75 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f01']})
    S(x75, 't0009', x='445.957', y='-545.812', n=1)
    x76 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x76, 't0010', x='449.69139', y='-544.3921', n=1)
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3473.75 5362.58H3535.7696V5673.1H3473.75Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'stroke-opacity': '.94118', 'd': 'M3473.75 5362.58H3535.7696V5673.1H3473.75Z'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4294.65 5368.93H4356.6696V5679.45H4294.65Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'stroke-opacity': '.94118', 'd': 'M4294.65 5368.93H4356.6696V5679.45H4294.65Z'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4356.23 5411.88H4418.2497V5722.403H4356.23Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'stroke-opacity': '.94118', 'd': 'M4356.23 5411.88H4418.2497V5722.403H4356.23Z'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3536.86 5406.41H3598.8758V5716.93H3536.86Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'stroke-opacity': '.94118', 'd': 'M3536.86 5406.41H3598.8758V5716.93H3536.86Z'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4232.37 5335.63H4294.3859V5646.15H4232.37Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.94118', 'd': 'M4232.37 5335.63H4294.3859V5646.15H4232.37Z'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3871.71 5739.72H3867.3272V5288.5095H3871.71ZM3882.67 5735.34 3869.52 5761.63 3856.37 5735.34'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3570.17 5384.27H3565.787V5286.094H3570.17ZM3581.13 5379.89 3567.98 5406.19 3554.83 5379.89'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M3950.38 5290.04H3567.54'})
    x77 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.25936', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x77, 't0011', x='392.72 396.51728 397.97938 400.02528 402.3446 404.5536 406.86766 408.61903 410.08113 412.3899', y='-532.695', n=10)
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-dasharray': '17.5312,13.1484', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M2302.45 6038.63 2308.59 4184.71'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4460.76 5573.39H4543.5959V5569.0075H4460.76ZM4539.21 5584.35 4565.51 5571.2 4539.21 5558.05'})
    x78 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.25936', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x78, 't0012', x='459.684 463.7758 466.7262 468.47758 471.40177 474.3469', y='-556.204', n=6)
    x79 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '8.78313', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x79, 't0013', x='114.763 117.68778 122.58878 125.513568 127.639179 133.98059 136.4223 140.81388 144.24817 147.68567 150.631 156.97241 161.36399 166.2474 171.13083 173.57254 176.45328 178.89499 183.23375 188.11717 192.50875 194.90642 196.96149 203.3029 207.73845 212.62187 215.56424 218.00595 222.88938', y='-419.94499', n=29)
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1677.02 5103.55H1672.6372V5286.093H1677.02ZM1687.98 5107.94 1674.83 5081.64 1661.68 5107.94'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1625.09 5034.09H1250.14V4880.69H1254.52V5031.89L1252.33 5029.7H1625.09ZM1239.18 4885.07 1252.33 4858.77 1265.48 4885.07'})
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1724.36 5034.09H2199.89V4874.77H2195.51V5031.89L2197.7 5029.7H1724.36ZM2210.85 4879.16 2197.7 4852.86 2184.55 4879.16'})
    x80 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x80, 't0014', x='133.592 137.48119 140.99982 143.32913 145.63028 148.73604 151.8418 155.73099 157.56348 161.45267 163.39727 166.1183 168.44762 171.55338 173.49797 177.38716 181.27635 183.60567 185.55027 189.04775 192.95098', y='-437.564', n=21)
    E(g66, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1677.02 4880.91H1672.6372V4982.375H1677.02ZM1687.98 4885.29 1674.83 4858.99 1661.68 4885.29'})
    E(g61, 'g', {'clip-path': 'url(#clip_11)'})
    g81 = E(g61, 'g', {'clip-path': 'url(#clip_12)'})
    g82 = E(g81, 'g', {'mask': 'url(#mask_13)'})
    g83 = E(g82, 'g', {'transform': 'matrix(.229151,0,0,.24160175,17.57801,166.88092)'})
    E(g83, 'image', {'id': 'image_15', 'width': '510', 'height': '40', 'xlink:href': IMG('img_ab4f8a0745.png')})
    E(g61, 'g', {'clip-path': 'url(#clip_16)'})
    g84 = E(g61, 'g', {'clip-path': 'url(#clip_17)'})
    g85 = E(g84, 'g', {'mask': 'url(#mask_18)'})
    g86 = E(g85, 'g', {'transform': 'matrix(.24047509,0,0,.24105396,40.82802,179.87622)'})
    E(g86, 'image', {'id': 'image_20', 'width': '265', 'height': '33', 'xlink:href': IMG('img_85e81b3af2.png')})
    g87 = E(g61, 'g', {'clip-path': 'url(#clip_21)'})
    E(g87, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M2645.18 4409.41H2796.1209V4509.8635H2645.18Z'})
    x88 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f01']})
    S(x88, 't0015', x='267.998', y='-444.138', n=1)
    x89 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x89, 't0016', x='272.52104', y='-442.71809', n=1)
    E(g87, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M3182.16 4674.48H3318.9019V4774.933H3182.16Z'})
    x90 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f01']})
    S(x90, 't0017', x='320.995', y='-470.634', n=1)
    x91 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x91, 't0018', x='325.51805', y='-469.21409', n=1)
    E(g87, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M3194.79 4460.95H3293.1417V4552.462H3194.79Z'})
    x92 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.00547', 'font-family': F['f01']})
    S(x92, 't0019', x='321.845', y='-448.398', n=1)
    E(g87, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M3491.41 4554.04H3859.0389V4661.329H3491.41Z'})
    x93 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f01']})
    S(x93, 't0020', x='350.855', y='-459.392', n=1)
    x94 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x94, 't0021', x='355.81205', y='-457.97209', n=1)
    x95 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '4.20749', 'font-family': F['f01']})
    S(x95, 't0022', x='359.6515', y='-456.92015', n=1)
    x96 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x96, 't0023', x='362.64915', y='-457.97209', n=1)
    x97 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f01']})
    S(x97, 't0024', x='366.85658 370.38038 373.6413', y='-459.392', n=3)
    x98 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x98, 't0025', x='375.16636', y='-457.97209', n=1)
    x99 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '4.20749', 'font-family': F['f01']})
    S(x99, 't0026', x='379.0058', y='-456.92015', n=1)
    x100 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x100, 't0027', x='381.9511', y='-457.97209', n=1)
    E(g87, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M4126.22 4691.83H4235.615V4790.709H4126.22Z'})
    x101 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.00547', 'font-family': F['f01']})
    S(x101, 't0028', x='415.041', y='-472.243', n=1)
    x102 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.1121', 'font-family': F['f01']})
    S(x102, 't0029', x='419.73045', y='-470.8231', n=1)
    E(g87, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M3491.41 4756.52H3774.3629V4855.9226H3491.41Z'})
    x103 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f01']})
    S(x103, 't0030', x='350.855', y='-478.746', n=1)
    x104 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x104, 't0031', x='355.81205 358.75727', y='-477.32609', n=2)
    x105 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f01']})
    S(x105, 't0032', x='363.01713 366.54093', y='-478.746', n=2)
    x106 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x106, 't0033', x='370.59095 373.53617', y='-477.32609', n=2)
    E(g87, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M3490.89 4987.41H3771.2139V5086.8127H3490.89Z'})
    x107 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f01']})
    S(x107, 't0034', x='350.802', y='-501.822', n=1)
    x108 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x108, 't0035', x='355.60124 358.54646', y='-500.40168', n=2)
    x109 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f01']})
    S(x109, 't0036', x='362.85945 366.38288', y='-501.822', n=2)
    x110 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x110, 't0037', x='370.27507 373.22029', y='-500.40168', n=2)
    E(g87, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M975.504 7005.86C975.504 7099.74 1051.62 7175.88 1145.51 7175.88H4966.36C5060.24 7175.88 5136.37 7099.74 5136.37 7005.86V6325.88C5136.37 6231.99 5060.24 6155.86 4966.36 6155.86H1145.51C1051.62 6155.86 975.504 6231.99 975.504 6325.88', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g87, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M975.504 7005.86C975.504 7099.74 1051.62 7175.88 1145.51 7175.88H4966.36C5060.24 7175.88 5136.37 7099.74 5136.37 7005.86V6325.88C5136.37 6231.99 5060.24 6155.86 4966.36 6155.86H1145.51C1051.62 6155.86 975.504 6231.99 975.504 6325.88Z'})
    E(g87, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1027.6 6997.1C1027.6 7072.05 1088.33 7132.75 1163.25 7132.75H2421.79C2496.7 7132.75 2557.44 7072.05 2557.44 6997.1V6454.51C2557.44 6379.61 2496.7 6318.86 2421.79 6318.86H1163.25C1088.33 6318.86 1027.6 6379.61 1027.6 6454.51', 'fill': P['c15'], 'fill-opacity': '.50196', 'fill-rule': 'evenodd'})
    g111 = E(g61, 'g', {'clip-path': 'url(#clip_22)'})
    E(g111, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1102.16 7103.21 1463.98 7012.75V6496.8L1102.16 6406.34Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g111, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M1102.16 7103.21 1463.98 7012.75V6496.8L1102.16 6406.34Z'})
    g112 = E(g61, 'g', {'clip-path': 'url(#clip_23)'})
    x113 = E(g112, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x113, 't0038', x='112.67 117.33563 120.86804 123.9738 127.807109 131.6963 135.21494 139.10413', y='-674.833', n=8)
    E(g112, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1463.98 6905.67H1754.207V6901.287H1463.98ZM1749.82 6916.63 1776.12 6903.48 1749.82 6890.34'})
    x114 = E(g112, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.00547', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x114, 't0039', x='154.904 159.57666 163.1005 165.82563 168.93605 170.68743 177.30059 180.41101 182.71573 186.61077 190.1135', y='-704.36', n=11)
    E(g112, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1776.12 6955.59C1776.12 6970.01 1787.78 6981.67 1802.15 6981.67H2177.01C2191.39 6981.67 2203.09 6970.01 2203.09 6955.59V6851.37C2203.09 6837 2191.39 6825.34 2177.01 6825.34H1802.15C1787.78 6825.34 1776.12 6837 1776.12 6851.37', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g112, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M1776.12 6955.59C1776.12 6970.01 1787.78 6981.67 1802.15 6981.67H2177.01C2191.39 6981.67 2203.09 6970.01 2203.09 6955.59V6851.37C2203.09 6837 2191.39 6825.34 2177.01 6825.34H1802.15C1787.78 6825.34 1776.12 6837 1776.12 6851.37Z'})
    x115 = E(g112, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.00547', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x115, 't0040', x='183.599 188.27165 191.38208 194.899 198.00943 201.90447 205.4072 209.30223 211.24976 214.36019', y='-691.979', n=10)
    x116 = E(g112, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x116, 't0041', x='184.75603 189.80638 191.75098 195.26932 197.99036 200.73223 202.67682 205.00614 206.95073 210.05649', y='-683.55557', n=10)
    E(g112, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1659.14 6697.36C1659.14 6752.06 1703.5 6796.41 1758.15 6796.41H4828.56C4883.26 6796.41 4927.57 6752.06 4927.57 6697.36V6301.29C4927.57 6246.59 4883.26 6202.23 4828.56 6202.23H1758.15C1703.5 6202.23 1659.14 6246.59 1659.14 6301.29', 'fill': P['c18'], 'fill-rule': 'evenodd'})
    x117 = E(g112, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '8.78313', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x117, 't0042', x='271.544 274.46879 278.89558 281.82035 283.89323 289.2597 293.15943 297.551 304.86735 308.76707 315.0823 319.47389 323.3736', y='-707.704', n=13)
    g118 = E(g61, 'g', {'clip-path': 'url(#clip_24)'})
    E(g118, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4274.62 6669.75H4270.2375V6652.2189H4274.62ZM4274.62 6700.43H4270.2375V6682.899H4274.62ZM4274.62 6731.11H4270.2375V6713.5788H4274.62ZM4274.62 6761.79H4270.2375V6744.259H4274.62ZM4274.62 6792.46H4270.2375V6774.9289H4274.62ZM4274.62 6823.14H4270.2375V6805.609H4274.62ZM4274.62 6853.82H4270.2375V6836.2888H4274.62ZM4274.62 6884.5H4270.2375V6866.9689H4274.62ZM4274.62 6897.65V6905.67H4260.73V6901.29H4272.43L4270.24 6903.48V6897.65ZM4247.58 6905.67H4230.049V6901.287H4247.58ZM4216.9 6905.67H4199.3688V6901.287H4216.9ZM4186.22 6905.67H4168.689V6901.287H4186.22ZM4155.54 6905.67H4138.009V6901.287H4155.54ZM4124.86 6905.67H4107.3288V6901.287H4124.86ZM4094.18 6905.67H4076.6488V6901.287H4094.18ZM4063.5 6905.67H4045.9688V6901.287H4063.5ZM4032.82 6905.67H4015.2889V6901.287H4032.82ZM4002.14 6905.67H3984.6087V6901.287H4002.14ZM3971.46 6905.67H3953.9288V6901.287H3971.46ZM3940.78 6905.67H3923.2489V6901.287H3940.78ZM3910.1 6905.67H3892.5689V6901.287H3910.1ZM3879.42 6905.67H3861.8887V6901.287H3879.42ZM3848.74 6905.67H3831.2088V6901.287H3848.74ZM3818.06 6905.67H3800.5289V6901.287H3818.06ZM3787.38 6905.67H3769.8487V6901.287H3787.38ZM3756.7 6905.67H3739.1727V6901.287H3756.7ZM3726.03 6905.67H3708.4989V6901.287H3726.03ZM3695.35 6905.67H3677.8189V6901.287H3695.35ZM3664.67 6905.67H3647.1387V6901.287H3664.67ZM3633.99 6905.67H3616.4588V6901.287H3633.99ZM3603.31 6905.67H3585.7789V6901.287H3603.31ZM3572.63 6905.67H3555.0987V6901.287H3572.63ZM3541.95 6905.67H3524.4188V6901.287H3541.95ZM3511.27 6905.67H3493.7388V6901.287H3511.27ZM3480.59 6905.67H3463.0589V6901.287H3480.59ZM3449.91 6905.67H3432.3787V6901.287H3449.91ZM3419.23 6905.67H3401.6988V6901.287H3419.23ZM3388.55 6905.67H3371.0189V6901.287H3388.55ZM3357.87 6905.67H3340.3389V6901.287H3357.87ZM3327.19 6905.67H3309.6588V6901.287H3327.19ZM3296.51 6905.67H3278.9788V6901.287H3296.51ZM3265.83 6905.67H3248.2989V6901.287H3265.83ZM3235.15 6905.67H3217.6187V6901.287H3235.15ZM3204.47 6905.67H3186.9388V6901.287H3204.47ZM3173.79 6905.67H3156.2589V6901.287H3173.79ZM3143.11 6905.67H3125.5789V6901.287H3143.11ZM3112.43 6905.67H3094.8988V6901.287H3112.43ZM3081.75 6905.67H3064.2188V6901.287H3081.75ZM3051.07 6905.67H3033.5389V6901.287H3051.07ZM3020.39 6905.67H3002.8587V6901.287H3020.39ZM2989.71 6905.67H2972.1788V6901.287H2989.71ZM2959.04 6905.67H2941.5089V6901.287H2959.04ZM2928.36 6905.67H2910.8289V6901.287H2928.36ZM2897.68 6905.67H2880.1488V6901.287H2897.68ZM2867 6905.67H2849.4688V6901.287H2867ZM2836.32 6905.67H2818.7889V6901.287H2836.32ZM2805.64 6905.67H2788.1087V6901.287H2805.64ZM2774.96 6905.67H2757.4288V6901.287H2774.96ZM2744.28 6905.67H2726.7489V6901.287H2744.28ZM2713.6 6905.67H2696.0689V6901.287H2713.6ZM2682.92 6905.67H2665.3887V6901.287H2682.92ZM2652.24 6905.67H2634.7088V6901.287H2652.24ZM2621.56 6905.67H2604.0289V6901.287H2621.56ZM2590.88 6905.67H2573.3487V6901.287H2590.88ZM2560.2 6905.67H2542.6688V6901.287H2560.2ZM2529.52 6905.67H2511.9888V6901.287H2529.52ZM2498.84 6905.67H2481.3089V6901.287H2498.84ZM2468.16 6905.67H2450.6287V6901.287H2468.16ZM2437.48 6905.67H2419.9488V6901.287H2437.48ZM2406.8 6905.67H2389.2689V6901.287H2406.8ZM2376.12 6905.67H2358.5889V6901.287H2376.12ZM2345.45 6905.67H2327.9188V6901.287H2345.45ZM2314.77 6905.67H2297.2388V6901.287H2314.77ZM2284.09 6905.67H2266.5589V6901.287H2284.09ZM2253.41 6905.67H2235.8787V6901.287H2253.41ZM2229.39 6916.63 2203.09 6903.48 2229.39 6890.34', 'fill': P['c14']})
    g119 = E(g61, 'g', {'clip-path': 'url(#clip_25)'})
    x120 = E(g119, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.15345', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x120, 't0043', x='290.636 293.3681 295.0973 298.1926 300.6047 303.04808 305.09925 307.83137 310.9328 314.35414 317.71995 319.44923 321.44923 323.1785 326.23045 329.65177 332.69764', y='-654.795', n=17)
    x121 = E(g119, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x121, 't0044', x='334.40669 335.98484 338.9856 342.50395 346.39314 348.72245 350.66706 354.55625', y='-654.795', n=8)
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1959.54 6589.41C1959.54 6597.43 1966.02 6603.92 1974.05 6603.92H2231.27C2239.29 6603.92 2245.78 6597.43 2245.78 6589.41V6531.34C2245.78 6523.32 2239.29 6516.83 2231.27 6516.83H1974.05C1966.02 6516.83 1959.54 6523.32 1959.54 6531.34', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M1959.54 6589.41C1959.54 6597.43 1966.02 6603.92 1974.05 6603.92H2231.27C2239.29 6603.92 2245.78 6597.43 2245.78 6589.41V6531.34C2245.78 6523.32 2239.29 6516.83 2231.27 6516.83H1974.05C1966.02 6516.83 1959.54 6523.32 1959.54 6531.34Z'})
    x122 = E(g119, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x122, 't0045', x='202.458 209.08925 213.77597', y='-653.45', n=3)
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1884.33 6562.59H1937.6268V6558.207H1884.33ZM1933.24 6573.55 1959.54 6560.4 1933.24 6547.25'})
    x123 = E(g119, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x123, 't0046', x='237.139', y='-669.114', n=1)
    S(x123, 't0047', x='237.71753', y='-644.4167', n=1)
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2912.23 6455.95C2912.23 6465.11 2919.63 6472.52 2928.79 6472.52H3144.16C3153.28 6472.52 3160.73 6465.11 3160.73 6455.95V6389.69C3160.73 6380.53 3153.28 6373.12 3144.16 6373.12H2928.79C2919.63 6373.12 2912.23 6380.53 2912.23 6389.69', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M2912.23 6455.95C2912.23 6465.11 2919.63 6472.52 2928.79 6472.52H3144.16C3153.28 6472.52 3160.73 6465.11 3160.73 6455.95V6389.69C3160.73 6380.53 3153.28 6373.12 3144.16 6373.12H2928.79C2919.63 6373.12 2912.23 6380.53 2912.23 6389.69Z'})
    x124 = E(g119, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x124, 't0048', x='295.855 299.7442 301.6888 306.35444', y='-639.692', n=4)
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2499.98 6724.58C2499.98 6733.69 2507.39 6741.14 2516.55 6741.14H2731.88C2741.04 6741.14 2748.44 6733.69 2748.44 6724.58V6658.31C2748.44 6649.15 2741.04 6641.74 2731.88 6641.74H2516.55C2507.39 6641.74 2499.98 6649.15 2499.98 6658.31', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M2499.98 6724.58C2499.98 6733.69 2507.39 6741.14 2516.55 6741.14H2731.88C2741.04 6741.14 2748.44 6733.69 2748.44 6724.58V6658.31C2748.44 6649.15 2741.04 6641.74 2731.88 6641.74H2516.55C2507.39 6641.74 2499.98 6649.15 2499.98 6658.31Z'})
    x125 = E(g119, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x125, 't0049', x='254.412 259.46235 262.98075 266.86994', y='-666.558', n=4)
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2829.39 6724.58C2829.39 6733.69 2836.8 6741.14 2845.96 6741.14H3061.29C3070.45 6741.14 3077.85 6733.69 3077.85 6724.58V6658.31C3077.85 6649.15 3070.45 6641.74 3061.29 6641.74H2845.96C2836.8 6641.74 2829.39 6649.15 2829.39 6658.31', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M2829.39 6724.58C2829.39 6733.69 2836.8 6741.14 2845.96 6741.14H3061.29C3070.45 6741.14 3077.85 6733.69 3077.85 6724.58V6658.31C3077.85 6649.15 3070.45 6641.74 3061.29 6641.74H2845.96C2836.8 6641.74 2829.39 6649.15 2829.39 6658.31Z'})
    x126 = E(g119, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x126, 't0050', x='287.563 291.45219 293.3968 298.0624', y='-666.558', n=4)
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3373.12 6736.37C3373.12 6748.95 3383.34 6759.16 3395.96 6759.16H3698.2C3710.82 6759.16 3721.03 6748.95 3721.03 6736.37V6645.12C3721.03 6632.54 3710.82 6622.32 3698.2 6622.32H3395.96C3383.34 6622.32 3373.12 6632.54 3373.12 6645.12', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M3373.12 6736.37C3373.12 6748.95 3383.34 6759.16 3395.96 6759.16H3698.2C3710.82 6759.16 3721.03 6748.95 3721.03 6736.37V6645.12C3721.03 6632.54 3710.82 6622.32 3698.2 6622.32H3395.96C3383.34 6622.32 3373.12 6632.54 3373.12 6645.12Z'})
    x127 = E(g119, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x127, 't0051', x='342.493 346.3822 349.90083 356.51805 361.9321', y='-666.484', n=5)
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M2245.78 6560.4H2309.15'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M2314.32 6552.16V6674.13'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M2314.32 6574.6V6418.83'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2311.65 6675.05 2464.44 6675.01V6670.63L2311.65 6670.67ZM2460.05 6685.96 2486.35 6672.82 2460.05 6659.67'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2311.65 6421.2 2890.31 6421.02V6416.64L2311.65 6416.82ZM2885.93 6431.98 2912.23 6418.83 2885.93 6405.68'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2748.44 6693.63H2807.475V6689.247H2748.44ZM2803.09 6704.59 2829.39 6691.44 2803.09 6678.29'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3077.85 6693.63 3351.25 6692.98 3351.21 6688.59 3077.85 6689.25ZM3346.87 6703.93 3373.12 6690.74 3346.82 6677.64'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3777.83 6562.11C3777.83 6582.66 3794.48 6599.36 3815.09 6599.36 3835.68 6599.36 3852.34 6582.66 3852.34 6562.11 3852.34 6541.51 3835.68 6524.81 3815.09 6524.81 3794.48 6524.81 3777.83 6541.51 3777.83 6562.11', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M3788.74 6588.45 3841.43 6535.72M3841.43 6588.45 3788.74 6535.72'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M3777.83 6562.11C3777.83 6582.66 3794.48 6599.36 3815.09 6599.36 3835.68 6599.36 3852.34 6582.66 3852.34 6562.11 3852.34 6541.51 3835.68 6524.81 3815.09 6524.81 3794.48 6524.81 3777.83 6541.51 3777.83 6562.11Z'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3721.03 6692.93H3817.28V6621.27H3812.89V6690.74L3815.09 6688.55H3721.03ZM3828.23 6625.66 3815.09 6599.36 3801.94 6625.66'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3160.73 6420.63H3817.28V6502.89H3812.89V6422.82L3815.09 6425.01H3160.73ZM3828.23 6498.51 3815.09 6524.81 3801.94 6498.51'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3852.38 6564.3 4157.38 6561.45 4157.34 6557.07 3852.34 6559.91ZM4153.09 6572.45 4179.25 6559.04 4152.82 6546.15'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4179.25 6559.04C4179.25 6610.54 4220.98 6652.21 4272.43 6652.21 4323.88 6652.21 4365.61 6610.54 4365.61 6559.04 4365.61 6507.58 4323.88 6465.86 4272.43 6465.86 4220.98 6465.86 4179.25 6507.58 4179.25 6559.04', 'fill': P['c20'], 'fill-rule': 'evenodd'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M4179.25 6559.04C4179.25 6610.54 4220.98 6652.21 4272.43 6652.21 4323.88 6652.21 4365.61 6610.54 4365.61 6559.04 4365.61 6507.58 4323.88 6465.86 4272.43 6465.86 4220.98 6465.86 4179.25 6507.58 4179.25 6559.04Z'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4272.43 6652.21V6553.78'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4273.66 6561.19 4206.55 6493.16'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M4273.66 6556.23 4338.3 6493.16'})
    x128 = E(g119, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x128, 't0052', x='405.513 410.17863 414.86534 418.85948 420.60823 425.65858 427.60319 431.10066 433.84269 436.56373 438.50834 440.83766 442.78227 445.888', y='-638.189', n=14)
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1463.98 6562.59H1754.207V6558.207H1463.98ZM1749.82 6573.55 1776.12 6560.4 1749.82 6547.25'})
    E(g119, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M3195.31 6677.24H3345.2012V6794.5256H3195.31Z'})
    x129 = E(g119, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f01']})
    S(x129, 't0053', x='322.98', y='-671.046', n=1)
    x130 = E(g119, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x130, 't0054', x='327.50306', y='-669.62576', n=1)
    x131 = E(g119, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x131, 't0055', x='180.91605', y='-653.5015', n=1)
    E(g61, 'g', {'clip-path': 'url(#clip_26)'})
    g132 = E(g61, 'g', {'clip-path': 'url(#clip_27)'})
    g133 = E(g132, 'g', {'mask': 'url(#mask_28)'})
    g134 = E(g133, 'g', {'transform': 'matrix(.2385825,0,0,.24567576,211.604,41.143678)'})
    E(g134, 'image', {'id': 'image_30', 'width': '36', 'height': '33', 'xlink:href': IMG('img_d380da9a26.png')})
    g135 = E(g61, 'g', {'clip-path': 'url(#clip_31)'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4365.61 6556.85H4383.137V6561.233H4365.61ZM4396.29 6556.85H4413.8215V6561.233H4396.29ZM4426.96 6556.85H4444.491V6561.233H4426.96ZM4457.64 6556.85H4475.1716V6561.233H4457.64ZM4488.32 6556.85H4505.99V6559.08L4503.8 6556.89H4505.81V6561.27H4501.61V6559.04L4503.8 6561.23H4488.32ZM4518.96 6556.89H4536.491V6561.273H4518.96ZM4549.64 6556.89H4567.1716V6561.273H4549.64ZM4580.32 6556.89H4597.851V6561.273H4580.32ZM4611 6556.89H4620.0275V6561.273H4611ZM4615.64 6545.93 4641.94 6559.08 4615.64 6572.23', 'fill': P['c14']})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M4651.1 6488.43H4887.248V6637.27H4651.1Z'})
    x136 = E(g135, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '10.5187', 'font-family': F['f01']})
    S(x136, 't0056', x='468.77', y='-653.568', n=1)
    x137 = E(g135, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.67867', 'font-family': F['f01']})
    S(x137, 't0057', x='475.44929 480.97163', y='-651.4114', n=2)
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M3798.04 6897.08H4072.579V7047.498H3798.04Z'})
    x138 = E(g135, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '10.5292', 'font-family': F['f01']})
    S(x138, 't0058', x='383.441', y='-694.569', n=1)
    x139 = E(g135, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.67867', 'font-family': F['f01']})
    S(x139, 't0059', x='390.1207 395.64167 398.16795 401.36994', y='-692.4127', n=4)
    x140 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.88904', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x140, 't0060', x='273.661 278.4812 280.6981 285.0844 289.0184 291.6477 295.59223 299.97853 304.32307 306.95274 311.77293 313.9898 317.93434 321.92616 323.8195 329.08149 332.58424 336.52876 340.91505 344.4178', y='-623.291', n=20)
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2962.94 5749.14H3026.0572V5999.249H2962.94Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c22'], 'd': 'M2962.94 5749.14H3026.0572V5999.249H2962.94Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2977.97 5761.94H3041.0872V6012.049H2977.97Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c22'], 'd': 'M2977.97 5761.94H3041.0872V6012.049H2977.97Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2991.29 5773.2H3054.4073V6023.305H2991.29Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c22'], 'd': 'M2991.29 5773.2H3054.4073V6023.305H2991.29Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4531.85 5751.38H4594.9675V6001.489H4531.85Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c22'], 'd': 'M4531.85 5751.38H4594.9675V6001.489H4531.85Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4546.88 5764.13H4609.997V6014.239H4546.88Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c22'], 'd': 'M4546.88 5764.13H4609.997V6014.239H4546.88Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4560.2 5775.44H4623.3176V6025.549H4560.2Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c22'], 'd': 'M4560.2 5775.44H4623.3176V6025.549H4560.2Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3049.85 5987.26H3813.729V5982.877H3049.85ZM3809.34 5998.21 3835.64 5985.07 3809.34 5971.92', 'fill': P['c07']})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3051.64 5928.27H3815.519V5923.887H3051.64ZM3811.14 5939.22 3837.44 5926.07 3811.14 5912.93', 'fill': P['c07']})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3055.28 5861.34H3819.1593V5856.957H3055.28ZM3814.78 5872.3 3841.07 5859.15 3814.78 5846', 'fill': P['c07']})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3049.85 5795.99H3813.729V5791.6076H3049.85ZM3809.34 5806.95 3835.64 5793.8 3809.34 5780.65', 'fill': P['c07']})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2439.5 5987.26H2474.5626V5982.877H2439.5ZM2487.71 5987.26H2522.7686V5982.877H2487.71ZM2535.92 5987.26H2570.9825V5982.877H2535.92ZM2584.13 5987.26H2619.1925V5982.877H2584.13ZM2632.34 5987.26H2667.4027V5982.877H2632.34ZM2680.55 5987.26H2715.6126V5982.877H2680.55ZM2728.76 5987.26H2763.8226V5982.877H2728.76ZM2776.97 5987.26H2812.0325V5982.877H2776.97ZM2825.18 5987.26H2860.2425V5982.877H2825.18ZM2873.39 5987.26H2908.4525V5982.877H2873.39ZM2921.61 5987.26H2956.6727V5982.877H2921.61ZM2960.75 5998.21 2987.04 5985.07 2960.75 5971.92', 'fill': P['c07']})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2439.5 5928.09H2474.5626V5923.707H2439.5ZM2487.71 5928.09H2522.7686V5923.707H2487.71ZM2535.92 5928.09H2570.9825V5923.707H2535.92ZM2584.13 5928.09H2619.1925V5923.707H2584.13ZM2632.34 5928.09H2667.4027V5923.707H2632.34ZM2680.55 5928.09H2715.6126V5923.707H2680.55ZM2728.76 5928.09H2763.8226V5923.707H2728.76ZM2776.97 5928.09H2812.0325V5923.707H2776.97ZM2825.18 5928.09H2860.2425V5923.707H2825.18ZM2873.39 5928.09H2908.4525V5923.707H2873.39ZM2921.61 5928.09H2956.6727V5923.707H2921.61ZM2960.75 5939.05 2987.04 5925.9 2960.75 5912.75', 'fill': P['c07']})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2439.5 5860.16H2474.5626V5855.7775H2439.5ZM2487.71 5860.16H2522.7686V5855.7775H2487.71ZM2535.92 5860.16H2570.9825V5855.7775H2535.92ZM2584.13 5860.16H2619.1925V5855.7775H2584.13ZM2632.34 5860.16H2667.4027V5855.7775H2632.34ZM2680.55 5860.16H2715.6126V5855.7775H2680.55ZM2728.76 5860.16H2763.8226V5855.7775H2728.76ZM2776.97 5860.16H2812.0325V5855.7775H2776.97ZM2825.18 5860.16H2860.2425V5855.7775H2825.18ZM2873.39 5860.16H2908.4525V5855.7775H2873.39ZM2921.61 5860.16H2956.6727V5855.7775H2921.61ZM2962.94 5871.11 2989.23 5857.96 2962.94 5844.82', 'fill': P['c07']})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2440.59 5796.61H2475.6527V5792.227H2440.59ZM2488.8 5796.61H2523.8626V5792.227H2488.8ZM2537.02 5796.61H2572.0826V5792.227H2537.02ZM2585.23 5796.61H2620.2926V5792.227H2585.23ZM2633.44 5796.61H2668.5025V5792.227H2633.44ZM2681.65 5796.61H2716.7125V5792.227H2681.65ZM2729.86 5796.61H2764.9227V5792.227H2729.86ZM2778.07 5796.61H2813.1326V5792.227H2778.07ZM2826.28 5796.61H2861.3426V5792.227H2826.28ZM2874.49 5796.61H2909.5526V5792.227H2874.49ZM2922.7 5796.61H2957.7625V5792.227H2922.7ZM2965.13 5807.56 2991.43 5794.41 2965.13 5781.27', 'fill': P['c07']})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.94118', 'd': 'M2659.82 5533.42H2721.9373V5595.537H2659.82Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.94118', 'd': 'M2659.82 5471.4H2721.9373V5533.517H2659.82Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.94118', 'd': 'M2659.82 5409.34H2721.9373V5471.457H2659.82Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.94118', 'd': 'M2659.82 5347.59H2721.9373V5409.707H2659.82Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.94118', 'd': 'M2659.82 5286.05H2721.9373V5348.167H2659.82Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'stroke-opacity': '.94118', 'd': 'M2722.63 5565.55H2784.747V5627.667H2722.63Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'stroke-opacity': '.94118', 'd': 'M2722.63 5503.53H2784.747V5565.647H2722.63Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'stroke-opacity': '.94118', 'd': 'M2722.63 5441.51H2784.747V5503.627H2722.63Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'stroke-opacity': '.94118', 'd': 'M2722.63 5379.76H2784.747V5441.877H2722.63Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'stroke-opacity': '.94118', 'd': 'M2722.41 5320.33H2784.527V5382.4475H2722.41Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'stroke-opacity': '.94118', 'd': 'M2785.04 5611H2846.1456V5673.117H2785.04Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'stroke-opacity': '.94118', 'd': 'M2785.04 5548.98H2846.1456V5611.097H2785.04Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'stroke-opacity': '.94118', 'd': 'M2785.04 5486.96H2846.1456V5549.077H2785.04Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'stroke-opacity': '.94118', 'd': 'M2785.04 5425.21H2846.1456V5487.327H2785.04Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'stroke-opacity': '.94118', 'd': 'M2785.13 5364.11H2847.247V5426.227H2785.13Z'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M2455.85 5424.99H2678.8463V5542.2756H2455.85Z'})
    x141 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f01']})
    S(x141, 't0061', x='249.731', y='-545.812', n=1)
    x142 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.10158', 'font-family': F['f01']})
    S(x142, 't0062', x='254.3064 256.72593 260.45994', y='-544.3921', n=3)
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3408.14 5336.54H3470.257V5647.138H3408.14Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g135, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.94118', 'd': 'M3408.14 5336.54H3470.257V5647.138H3408.14Z'})
    g143 = E(g61, 'g', {'clip-path': 'url(#clip_32)'})
    E(g143, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M3437.9 5760.8C3437.9 5778.72 3451.62 5793.32 3468.58 5793.32'})
    g144 = E(g61, 'g', {'clip-path': 'url(#clip_33)'})
    E(g144, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M3439.21 5647.15 3436.76 5951.8'})
    g145 = E(g61, 'g', {'clip-path': 'url(#clip_34)'})
    E(g145, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M3436.76 5951.8C3436.76 5969.77 3450.48 5984.32 3467.44 5984.32'})
    E(g145, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M3437.86 5893.73C3437.86 5911.7 3451.57 5926.25 3468.54 5926.25'})
    E(g145, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M3438.38 5825.58C3438.38 5843.55 3452.14 5858.1 3469.06 5858.1'})
    E(g145, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M3506.14 5760.58C3506.14 5778.55 3519.9 5793.1 3536.82 5793.1'})
    g146 = E(g61, 'g', {'clip-path': 'url(#clip_35)'})
    E(g146, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M3504.78 5673.1 3505.79 5953.99'})
    g147 = E(g61, 'g', {'clip-path': 'url(#clip_36)'})
    E(g147, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M3505.79 5953.99C3505.79 5971.96 3519.51 5986.51 3536.47 5986.51'})
    E(g147, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M3505.31 5893.6C3505.31 5911.52 3519.03 5926.12 3535.99 5926.12'})
    E(g147, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M3504.61 5826.67C3504.61 5844.64 3518.32 5859.19 3535.29 5859.19'})
    E(g147, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M3568.29 5761.46C3568.29 5779.43 3582.01 5793.98 3598.97 5793.98'})
    g148 = E(g61, 'g', {'clip-path': 'url(#clip_37)'})
    E(g148, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M3567.89 5718.02 3568.29 5952.55'})
    g149 = E(g61, 'g', {'clip-path': 'url(#clip_38)'})
    E(g149, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M3568.29 5952.55C3568.29 5970.52 3582.01 5985.07 3598.97 5985.07'})
    E(g149, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M3568.29 5891.71C3568.29 5909.64 3582.01 5924.23 3598.97 5924.23'})
    E(g149, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M3568.25 5826.8C3568.25 5844.77 3581.96 5859.32 3598.93 5859.32'})
    g150 = E(g61, 'g', {'clip-path': 'url(#clip_39)'})
    E(g150, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M4389.45 5760.58C4389.45 5778.55 4375.73 5793.1 4358.77 5793.1'})
    g151 = E(g61, 'g', {'clip-path': 'url(#clip_40)'})
    E(g151, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4391.16 5952.72 4391.64 5739.94H4387.26L4386.78 5952.72ZM4402.6 5744.36 4389.49 5718.02 4376.3 5744.32', 'fill': P['c07']})
    g152 = E(g61, 'g', {'clip-path': 'url(#clip_41)'})
    E(g152, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M4388.97 5952.72C4388.97 5970.69 4375.21 5985.24 4358.29 5985.24'})
    g153 = E(g61, 'g', {'clip-path': 'url(#clip_42)'})
    E(g153, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M4388.66 5890.79C4388.66 5908.76 4374.94 5923.31 4357.98 5923.31'})
    E(g153, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M4389.49 5825.93C4389.49 5843.9 4375.78 5858.45 4358.81 5858.45'})
    g154 = E(g61, 'g', {'clip-path': 'url(#clip_43)'})
    E(g154, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M4324.54 5760.58C4324.54 5778.55 4310.78 5793.1 4293.86 5793.1'})
    g155 = E(g61, 'g', {'clip-path': 'url(#clip_44)'})
    E(g155, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4325.42 5952.46 4327.57 5701.59 4323.18 5701.54 4321.04 5952.41ZM4338.48 5706.06 4325.59 5679.67 4312.18 5705.84', 'fill': P['c07']})
    g156 = E(g61, 'g', {'clip-path': 'url(#clip_45)'})
    E(g156, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M4323.23 5952.46C4323.23 5970.38 4309.46 5984.93 4292.55 5984.93'})
    E(g156, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M4324.59 5891.1C4324.59 5909.02 4310.87 5923.57 4293.91 5923.57'})
    E(g156, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M4324.85 5825.93C4324.85 5843.9 4311.13 5858.45 4294.17 5858.45'})
    E(g156, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M4262.09 5760.4C4262.09 5778.38 4248.32 5792.93 4231.41 5792.93'})
    g157 = E(g61, 'g', {'clip-path': 'url(#clip_46)'})
    E(g157, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4263.75 5953.38 4265.42 5668.1 4261.04 5668.06 4259.37 5953.38ZM4276.38 5672.53 4263.36 5646.14 4250.08 5672.4', 'fill': P['c07']})
    g158 = E(g61, 'g', {'clip-path': 'url(#clip_47)'})
    E(g158, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M4261.56 5953.38C4261.56 5971.35 4247.84 5985.9 4230.88 5985.9'})
    E(g158, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M4260.77 5890.93C4260.77 5908.89 4247.01 5923.45 4230.09 5923.45'})
    E(g158, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M4260.77 5825.49C4260.77 5843.46 4247.01 5858.01 4230.09 5858.01'})
    g159 = E(g61, 'g', {'clip-path': 'url(#clip_48)'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2359.82 5016.73C2359.82 5092.6 2421.35 5154.09 2497.22 5154.09H4203.36C4279.22 5154.09 4340.76 5092.6 4340.76 5016.73V4467.3C4340.76 4391.43 4279.22 4329.93 4203.36 4329.93H2497.22C2421.35 4329.93 2359.82 4391.43 2359.82 4467.3', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M2359.82 5016.73C2359.82 5092.6 2421.35 5154.09 2497.22 5154.09H4203.36C4279.22 5154.09 4340.76 5092.6 4340.76 5016.73V4467.3C4340.76 4391.43 4279.22 4329.93 4203.36 4329.93H2497.22C2421.35 4329.93 2359.82 4391.43 2359.82 4467.3Z'})
    x160 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '8.78313', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x160, 't0063', x='252.518 255.4428 259.3425 262.2938 264.4016 269.28504 273.7028 275.86335 282.1786 284.6203 287.54508 292.4285 294.5891 302.89808 305.33979 309.73136 312.65614 317.56605 321.29887 325.19859 327.24497 331.63655 334.59654 336.70436 343.04579 345.4875 348.9041 352.80384 356.5278 360.42753 363.3523 365.794 369.6235 374.01509 376.97508 379.41679 383.80836 388.69178 390.7032 393.62797 398.52897 402.92054 411.2559 418.08918 424.4306', y='-419.956', n=45)
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3290.73 4965.8H3352.8472V5027.917H3290.73Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.94118', 'd': 'M3290.73 4965.8H3352.8472V5027.917H3290.73Z'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3353.49 4997.97H3415.6072V5060.0876H3353.49Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'stroke-opacity': '.94118', 'd': 'M3353.49 4997.97H3415.6072V5060.0876H3353.49Z'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3415.94 5043.42H3477.0455V5105.537H3415.94Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'stroke-opacity': '.94118', 'd': 'M3415.94 5043.42H3477.0455V5105.537H3415.94Z'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2595.57 4775.85H2694.9569V4875.2448H2595.57Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '6.5742', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M2595.57 4775.85H2694.9569V4875.2448H2595.57Z'})
    x161 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x161, 't0064', x='238.432 241.53777 243.48236 247.00077 249.7218 252.47422 254.78867 257.8944 261.40583 265.295 269.1842 271.1288 273.45814 275.40275 278.9002 282.8035 286.32185 288.26646', y='-467.123', n=18)
    x162 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x162, 't0065', x='253.8945 256.89527 260.4136 264.3028 266.6321 269.73786', y='-458.70817', n=6)
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3094.82 4974.7H3194.2069V5074.0949H3094.82Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '6.5742', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M3094.82 4974.7H3194.2069V5074.0949H3094.82Z'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3094.82 4791.32H3194.2069V4890.7106H3094.82Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M3094.82 4791.32H3194.2069V4890.7106H3094.82Z'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3094.82 4588H3194.2069V4687.3947H3094.82Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M3094.82 4588H3194.2069V4687.3947H3094.82Z'})
    x163 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f03'], 'font-weight': 'bold'})
    S(x163, 't0066', x='311.011', y='-475.105', n=1)
    x164 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.25936', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x164, 't0067', x='300.0102 302.95005 305.5797 307.3311 309.0508 311.36488 313.67893', y='-508.75624', n=7)
    x165 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x165, 't0068', x='316.6297', y='-508.75624', n=1)
    x166 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.25936', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x166, 't0069', x='318.41798', y='-508.75624', n=1)
    x167 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.26988', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x167, 't0070', x='300.33439 303.26445 305.89939 307.65428 309.38285 311.6965 314.01017', y='-490.10743', n=7)
    x168 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.00547', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x168, 't0071', x='316.95429', y='-490.10743', n=1)
    x169 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.26988', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x169, 't0072', x='318.7422', y='-490.10743', n=1)
    x170 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.25936', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x170, 't0073', x='299.50199 302.44184 305.0715 306.82289 308.5426 310.85667 313.17073', y='-471.2347', n=7)
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2695.94 4823.58 3076.19 5012.66 3074.21 5016.6 2694.01 4827.48ZM3077.11 5000.91 3094.82 5024.4 3065.41 5024.45'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2695.06 4823.36 3072.99 4838 3072.81 4842.38 2694.88 4827.7ZM3069.04 4826.87 3094.82 4841.02 3068.04 4853.16'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2695.89 4827.52 3075.93 4649.02 3074.04 4645.07 2694.05 4823.54ZM3076.63 4660.8 3094.82 4637.71 3065.41 4637'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3200.7 5030.05H3264.075V5025.667H3200.7ZM3259.7 5041.01 3285.99 5027.86 3259.7 5014.71'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3200.7 4843.61H3264.075V4839.227H3200.7ZM3259.7 4854.57 3285.99 4841.42 3259.7 4828.27'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3200.7 4639.63H3264.075V4635.247H3200.7ZM3259.7 4650.59 3285.99 4637.44 3259.7 4624.29'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3298.84 4739.08H3360.9573V4801.1975H3298.84Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.94118', 'd': 'M3298.84 4739.08H3360.9573V4801.1975H3298.84Z'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3361.64 4771.25H3423.757V4833.367H3361.64Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'stroke-opacity': '.94118', 'd': 'M3361.64 4771.25H3423.757V4833.367H3361.64Z'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3424.05 4816.7H3485.1556V4878.8176H3424.05Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'stroke-opacity': '.94118', 'd': 'M3424.05 4816.7H3485.1556V4878.8176H3424.05Z'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3292.7 4551.23H3354.8172V4613.347H3292.7Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.94118', 'd': 'M3292.7 4551.23H3354.8172V4613.347H3292.7Z'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3355.5 4583.36H3417.6173V4645.477H3355.5Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'stroke-opacity': '.94118', 'd': 'M3355.5 4583.36H3417.6173V4645.477H3355.5Z'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3417.91 4628.81H3479.0155V4690.9274H3417.91Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'stroke-opacity': '.94118', 'd': 'M3417.91 4628.81H3479.0155V4690.9274H3417.91Z'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4089.4 4804.16H4151.517V4866.2775H4089.4Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.94118', 'd': 'M4089.4 4804.16H4151.517V4866.2775H4089.4Z'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4152.16 4836.29H4214.2775V4898.407H4152.16Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'stroke-opacity': '.94118', 'd': 'M4152.16 4836.29H4214.2775V4898.407H4152.16Z'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4214.58 4881.74H4275.6818V4943.8576H4214.58Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'stroke-opacity': '.94118', 'd': 'M4214.58 4881.74H4275.6818V4943.8576H4214.58Z'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3485.15 4849.96 3842.21 4849.75V4845.36L3485.15 4845.58ZM3837.83 4860.7 3864.13 4847.55 3837.83 4834.41'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4241.44 4828.14H4258.971V4823.7575H4241.44ZM4272.12 4828.14H4289.6516V4823.7575H4272.12ZM4302.8 4828.14H4320.331V4823.7575H4302.8ZM4333.48 4828.14H4351.011V4823.7575H4333.48ZM4364.16 4828.14H4381.6916V4823.7575H4364.16ZM4394.84 4828.14H4412.371V4823.7575H4394.84ZM4425.52 4828.14H4443.0515V4823.7575H4425.52ZM4456.2 4828.14H4473.7316V4823.7575H4456.2ZM4486.88 4828.14H4504.411V4823.7575H4486.88ZM4504.85 4839.1 4531.14 4825.95 4504.85 4812.8', 'fill': P['c14']})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3098.1 4370.57H3197.4908V4469.9606H3098.1Z', 'fill': P['c25'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c25'], 'd': 'M3098.1 4370.57H3197.4908V4469.9606H3098.1Z'})
    x171 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.25936', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x171, 't0074', x='299.379 302.32939 304.95906 306.71043 308.43016 310.7442 313.05827', y='-449.629', n=7)
    x172 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f03'], 'font-weight': 'bold'})
    S(x172, 't0075', x='311.5372', y='-454.68955', n=1)
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M3864.13 4847.55C3864.13 4881.87 3891.96 4909.66 3926.28 4909.66 3960.55 4909.66 3988.38 4881.87 3988.38 4847.55 3988.38 4813.24 3960.55 4785.45 3926.28 4785.45 3891.96 4785.45 3864.13 4813.24 3864.13 4847.55Z'})
    x173 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f03'], 'font-weight': 'bold'})
    S(x173, 't0076', x='390.366', y='-482.143', n=1)
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3477.04 5076.69H3928.47V4931.57H3924.09V5074.5L3926.28 5072.3H3477.04ZM3939.43 4935.96 3926.28 4909.66 3913.13 4935.96'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3479.01 4657.69H3928.47V4763.54H3924.09V4659.88L3926.23 4662.07H3479.01ZM3939.38 4759.15 3926.23 4785.45 3913.08 4759.15'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M3988.38 4849.96H4051.755V4845.577H3988.38ZM4047.37 4860.92 4073.67 4847.77 4047.37 4834.63'})
    x174 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x174, 't0077', x='473.188 477.4619 481.3511 483.29573', y='-505.955', n=4)
    S(x174, 't0078', x='442.06568 446.3396 450.2288 452.94984', y='-489.68589', n=4)
    S(x174, 't0079', x='472.60939 476.8833 480.7725 483.49354', y='-450.80699', n=4)
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4556.65 4811.57C4556.65 4931.22 4653.78 5028.26 4773.6 5028.26 4893.43 5028.26 4990.55 4931.22 4990.55 4811.57 4990.55 4691.92 4893.43 4594.89 4773.6 4594.89 4653.78 4594.89 4556.65 4691.92 4556.65 4811.57', 'fill': P['c20'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M4556.65 4811.57C4556.65 4931.22 4653.78 5028.26 4773.6 5028.26 4893.43 5028.26 4990.55 4931.22 4990.55 4811.57 4990.55 4691.92 4893.43 4594.89 4773.6 4594.89 4653.78 4594.89 4556.65 4691.92 4556.65 4811.57Z'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-dasharray': '4.3828,4.3828', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c26'], 'd': 'M4696.51 4979.91 4773.47 4810.04'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '3.2871', 'stroke-linecap': 'butt', 'stroke-dasharray': '3.2871,3.2871', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c27'], 'd': 'M4774.26 4809.21 4940.41 4715.68'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4645.63 5001C4645.63 5017.48 4658.95 5030.8 4675.43 5030.8 4691.91 5030.8 4705.23 5017.48 4705.23 5001 4705.23 4984.52 4691.91 4971.2 4675.43 4971.2 4658.95 4971.2 4645.63 4984.52 4645.63 5001', 'fill': P['c28'], 'fill-rule': 'evenodd'})
    E(g159, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c28'], 'd': 'M4645.63 5001C4645.63 5017.48 4658.95 5030.8 4675.43 5030.8 4691.91 5030.8 4705.23 5017.48 4705.23 5001 4705.23 4984.52 4691.91 4971.2 4675.43 4971.2 4658.95 4971.2 4645.63 4984.52 4645.63 5001Z'})
    g175 = E(g61, 'g', {'clip-path': 'url(#clip_49)'})
    E(g175, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4706.15 5021.68 4707.77 5022.21 4718.86 5025.36 4730.13 5027.91 4741.39 5029.88 4752.74 5031.24 4764.14 5032.03 4775.53 5032.2 4786.93 5031.81 4798.23 5030.84 4809.54 5029.31 4820.76 5027.12 4831.89 5024.4 4842.85 5021.11 4853.68 5017.26 4864.37 5012.83 4865.9 5012.09 4861.61 5003.19 4860.21 5003.89 4860.43 5003.76 4850 5008.1 4850.26 5008.01 4839.65 5011.78 4839.91 5011.69 4829.18 5014.93 4829.39 5014.89 4818.57 5017.52 4818.79 5017.48 4807.83 5019.58 4808.09 5019.54 4797.05 5021.07 4797.27 5021.03 4786.23 5021.99 4786.45 5021.95 4775.31 5022.34H4775.57L4764.44 5022.16H4764.66L4753.53 5021.42H4753.79L4742.7 5020.11H4742.96L4731.92 5018.22 4732.18 5018.27 4721.18 5015.77 4721.45 5015.81 4710.58 5012.79 4710.84 5012.83 4709.35 5012.35ZM4740.34 5005.34 4698.48 5013.88 4726.49 5046.09C4728.29 5048.16 4731.39 5048.38 4733.46 5046.58 4735.52 5044.78 4735.73 5041.67 4733.94 5039.61L4711.45 5013.79 4708.74 5021.86 4742.31 5015.02C4744.94 5014.45 4746.69 5011.87 4746.12 5009.19 4745.6 5006.52 4743.01 5004.81 4740.34 5005.34ZM4848.68 5038.78 4872.57 5003.36 4830.01 5000.03C4827.29 4999.81 4824.93 5001.83 4824.71 5004.55 4824.49 5007.27 4826.5 5009.63 4829.22 5009.85L4863.36 5012.52 4859.68 5004.85 4840.53 5033.25C4838.99 5035.53 4839.61 5038.6 4841.84 5040.09 4844.12 5041.63 4847.19 5041.05 4848.68 5038.78', 'fill': P['c28']})
    g176 = E(g61, 'g', {'clip-path': 'url(#clip_50)'})
    E(g176, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4862 4985C4862 5001.43 4875.33 5014.8 4891.8 5014.8 4908.29 5014.8 4921.61 5001.43 4921.61 4985 4921.61 4968.52 4908.29 4955.15 4891.8 4955.15 4875.33 4955.15 4862 4968.52 4862 4985', 'fill': P['c28'], 'fill-rule': 'evenodd'})
    E(g176, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c28'], 'd': 'M4862 4985C4862 5001.43 4875.33 5014.8 4891.8 5014.8 4908.29 5014.8 4921.61 5001.43 4921.61 4985 4921.61 4968.52 4908.29 4955.15 4891.8 4955.15 4875.33 4955.15 4862 4968.52 4862 4985Z'})
    E(g176, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-dasharray': '4.3828,4.3828', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c26'], 'd': 'M4870.73 4963.92 4773.6 4811.84'})
    g177 = E(g61, 'g', {'clip-path': 'url(#clip_51)'})
    E(g177, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4929.15 4969.75 4934.67 4964.09 4940.63 4957.52 4946.33 4950.73 4951.72 4943.71 4956.76 4936.57 4961.54 4929.25 4965.96 4921.75 4970.08 4914.13 4973.94 4906.33 4977.45 4898.44 4980.64 4890.42 4983.54 4882.31 4986.08 4874.07 4988.36 4865.74 4990.25 4857.37 4991.87 4848.91 4993.09 4840.37 4994.01 4831.86 4994.63 4823.23 4994.89 4814.6 4994.8 4805.92 4994.41 4797.29 4993.62 4788.61 4992.57 4779.97 4991.12 4771.34 4989.28 4762.75 4987.18 4754.16 4984.63 4745.7 4981.83 4737.29 4978.98 4729.88 4969.78 4733.38 4972.58 4740.7 4972.49 4740.48 4975.25 4748.77 4975.21 4748.59 4977.66 4756.88 4977.62 4756.66 4979.68 4765.03 4979.64 4764.89 4981.43 4773.27 4981.39 4773.05 4982.79 4781.5V4781.29L4983.84 4789.75 4983.8 4789.57 4984.55 4798.03V4797.86L4984.94 4806.27V4806.09L4985.03 4814.6V4814.42L4984.77 4822.84 4984.81 4822.66 4984.2 4831.07V4830.86L4983.28 4839.23 4983.32 4839.05 4982.09 4847.38 4982.14 4847.2 4980.6 4855.45 4980.64 4855.27 4978.76 4863.46 4978.8 4863.29 4976.61 4871.4 4976.66 4871.22 4974.16 4879.29 4974.2 4879.11 4971.4 4887.04 4971.44 4886.87 4968.33 4894.71 4968.42 4894.5 4964.96 4902.25 4965.04 4902.08 4961.27 4909.7 4961.36 4909.53 4957.33 4916.98 4957.42 4916.8 4953.08 4924.12 4953.21 4923.95 4948.52 4931.09 4948.65 4930.96 4943.7 4937.97 4943.83 4937.8 4938.57 4944.63 4938.7 4944.46 4933.14 4951.12 4933.27 4950.99 4927.44 4957.43 4927.57 4957.26 4922.09 4962.82ZM4930.42 4932.01 4918.54 4973.04 4960.09 4963.21C4962.72 4962.6 4964.39 4959.93 4963.77 4957.3 4963.11 4954.63 4960.48 4953 4957.81 4953.62L4924.5 4961.51 4930.38 4967.64 4939.93 4934.77C4940.68 4932.14 4939.18 4929.43 4936.55 4928.68 4933.93 4927.89 4931.21 4929.43 4930.42 4932.01ZM5004.8 4748.15 4970.57 4722.6 4965.18 4764.98C4964.82 4767.66 4966.75 4770.16 4969.43 4770.5 4972.14 4770.81 4974.6 4768.93 4974.95 4766.21L4979.29 4732.24 4971.44 4735.57 4998.88 4756.04C5001.07 4757.71 5004.18 4757.23 5005.8 4755.08 5007.43 4752.89 5006.99 4749.77 5004.8 4748.15', 'fill': P['c27']})
    g178 = E(g61, 'g', {'clip-path': 'url(#clip_52)'})
    E(g178, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4931.69 4694.59C4931.69 4711.07 4945.06 4724.4 4961.49 4724.4 4977.97 4724.4 4991.34 4711.07 4991.34 4694.59 4991.34 4678.12 4977.97 4664.79 4961.49 4664.79 4945.06 4664.79 4931.69 4678.12 4931.69 4694.59', 'fill': P['c27'], 'fill-rule': 'evenodd'})
    E(g178, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c27'], 'd': 'M4931.69 4694.59C4931.69 4711.07 4945.06 4724.4 4961.49 4724.4 4977.97 4724.4 4991.34 4711.07 4991.34 4694.59 4991.34 4678.12 4977.97 4664.79 4961.49 4664.79 4945.06 4664.79 4931.69 4678.12 4931.69 4694.59Z'})
    g179 = E(g61, 'g', {'clip-path': 'url(#clip_53)'})
    E(g179, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4556.52 4765.9 4555.07 4773.27 4553.72 4781.86 4552.75 4790.45 4552.05 4799.04 4551.75 4807.63V4816.13L4552.09 4824.68 4552.8 4833.18 4553.76 4841.55 4555.07 4849.96 4556.7 4858.25 4558.63 4866.45 4560.86 4874.6 4563.45 4882.62 4566.3 4890.51 4569.45 4898.35 4572.87 4906.07 4576.59 4913.6 4580.63 4921.01 4584.96 4928.29 4589.57 4935.39 4594.43 4942.31 4599.56 4949.11 4605.04 4955.68 4610.7 4962.08 4616.66 4968.26 4622.88 4974.22 4629.32 4979.96 4636.07 4985.48 4642.03 4990.04 4647.99 4982.15 4642.07 4977.68 4642.25 4977.81 4635.68 4972.38 4635.81 4972.51 4629.5 4966.9 4629.63 4967.03 4623.54 4961.2 4623.71 4961.33 4617.88 4955.29 4618.01 4955.41 4612.45 4949.19 4612.58 4949.32 4607.23 4942.88 4607.36 4943.05 4602.32 4936.44 4602.45 4936.57 4597.68 4929.82 4597.77 4929.95 4593.29 4922.98 4593.38 4923.16 4589.18 4916.06 4589.26 4916.23 4585.32 4908.96 4585.41 4909.13 4581.77 4901.77 4581.86 4901.95 4578.48 4894.41 4578.57 4894.58 4575.46 4886.91 4575.54 4887.09 4572.74 4879.38 4572.78 4879.55 4570.29 4871.7 4570.37 4871.88 4568.14 4863.9 4568.22 4864.12 4566.34 4856.1 4566.38 4856.23 4564.76 4848.13 4564.8 4848.34 4563.49 4840.15 4563.54 4840.32 4562.57 4832.13 4562.61 4832.3 4561.96 4824.02V4824.2L4561.61 4815.87V4816.04 4807.71 4807.89L4561.91 4799.48V4799.7L4562.57 4791.28V4791.45L4563.49 4783.08V4783.3L4564.8 4774.89 4564.76 4775.06 4566.16 4767.79ZM4576.11 4798.16 4563.58 4757.31 4534.21 4788.34C4532.33 4790.32 4532.42 4793.43 4534.39 4795.31 4536.36 4797.15 4539.52 4797.11 4541.36 4795.09L4564.94 4770.24 4556.61 4768.31 4566.69 4801.05C4567.48 4803.64 4570.24 4805.09 4572.83 4804.3 4575.46 4803.51 4576.9 4800.75 4576.11 4798.16ZM4610.47 4988.16 4653.03 4991.7 4635.15 4952.92C4634.01 4950.46 4631.07 4949.37 4628.62 4950.51 4626.12 4951.64 4625.07 4954.58 4626.21 4957.04L4640.54 4988.16 4645.41 4981.19 4611.31 4978.34C4608.59 4978.12 4606.18 4980.13 4605.96 4982.85 4605.74 4985.57 4607.76 4987.94 4610.47 4988.16', 'fill': P['c29']})
    g180 = E(g61, 'g', {'clip-path': 'url(#clip_54)'})
    E(g180, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c30'], 'd': 'M4745.2 4865.52C4766.5 4877.45 4792.84 4875.39 4811.95 4860.27'})
    E(g180, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c27'], 'd': 'M4814.32 4857.55C4836.1 4837.87 4840.57 4805.39 4824.88 4780.67'})
    E(g180, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c29'], 'd': 'M4823.52 4778.92C4804.63 4751.57 4767.12 4744.73 4739.72 4763.58 4712.33 4782.47 4705.45 4819.99 4724.38 4847.34 4729.38 4854.61 4736 4860.7 4743.63 4865.17'})
    g181 = E(g61, 'g', {'clip-path': 'url(#clip_55)'})
    E(g181, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M4701.59 4911.15H4869.363V4973.736H4701.59Z'})
    x182 = E(g181, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '4.36527', 'font-family': F['f01']})
    S(x182, 't0080', x='471.706 475.7526 477.38099 480.22633 481.22557', y='-493.083', n=5)
    x183 = E(g181, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '3.20821', 'font-family': F['f01']})
    S(x183, 't0081', x='483.9607', y='-492.18888', n=1)
    E(g181, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M4827.29 4803.33H4999.27V4865.916H4827.29Z'})
    x184 = E(g181, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '4.37579', 'font-family': F['f01']})
    S(x184, 't0082', x='483.93 487.98637 490.70375 493.23899 494.2382', y='-482.323', n=5)
    x185 = E(g181, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '3.21873', 'font-family': F['f01']})
    S(x185, 't0083', x='496.9734', y='-481.42887', n=1)
    E(g181, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M4560.64 4821.21H4732.62V4883.2687H4560.64Z'})
    x186 = E(g181, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '4.36527', 'font-family': F['f01']})
    S(x186, 't0084', x='457.243 461.2896 464.02235 466.55204 467.55128', y='-484.076', n=5)
    x187 = E(g181, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '3.20821', 'font-family': F['f01']})
    S(x187, 't0085', x='470.286', y='-483.18186', n=1)
    E(g181, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4539.73 4725.58C4539.73 4742.06 4553.06 4755.43 4569.54 4755.43 4586.02 4755.43 4599.34 4742.06 4599.34 4725.58 4599.34 4709.14 4586.02 4695.78 4569.54 4695.78 4553.06 4695.78 4539.73 4709.14 4539.73 4725.58', 'fill': P['c29'], 'fill-rule': 'evenodd'})
    E(g181, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c29'], 'd': 'M4539.73 4725.58C4539.73 4742.06 4553.06 4755.43 4569.54 4755.43 4586.02 4755.43 4599.34 4742.06 4599.34 4725.58 4599.34 4709.14 4586.02 4695.78 4569.54 4695.78 4553.06 4695.78 4539.73 4709.14 4539.73 4725.58Z'})
    E(g181, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-dasharray': '4.3828,4.3828', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c29'], 'd': 'M4774.26 4810.87 4599.34 4725.58'})
    E(g181, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M4668.98 4646.6H4840.96V4708.6628H4668.98Z'})
    x188 = E(g181, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '4.36527', 'font-family': F['f01']})
    S(x188, 't0086', x='468.077 472.1236 474.85633 477.39503 478.39427', y='-466.598', n=5)
    x189 = E(g181, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '3.20821', 'font-family': F['f01']})
    S(x189, 't0087', x='481.129', y='-465.70387', n=1)
    g190 = E(g61, 'g', {'clip-path': 'url(#clip_56)'})
    E(g190, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M4938.48 4661.99 4937.48 4660.85 4929.68 4652.74 4921.48 4645.11 4913.02 4637.97 4904.3 4631.26 4895.27 4625.08 4885.98 4619.34 4876.51 4614.17 4866.82 4609.39 4856.96 4605.23 4846.93 4601.46 4836.71 4598.22 4826.41 4595.46 4816.03 4593.22 4805.51 4591.47 4794.95 4590.2 4784.3 4589.5 4773.64 4589.28 4763.04 4589.54 4752.39 4590.33 4741.79 4591.64 4731.22 4593.44 4720.7 4595.76 4710.32 4598.61 4700.02 4601.98 4689.85 4605.89 4679.86 4610.27 4669.99 4615.22 4660.35 4620.7 4650.84 4626.71 4641.64 4633.23 4632.7 4640.25 4625.64 4646.34 4618.85 4652.7 4612.36 4659.36 4606.14 4666.24 4600.22 4673.43 4594.61 4680.83 4589.74 4687.8 4597.85 4693.46 4602.67 4686.53 4602.54 4686.71 4608.02 4679.47 4607.89 4679.61 4613.68 4672.64 4613.54 4672.77 4619.63 4666.06 4619.5 4666.2 4625.86 4659.66 4625.68 4659.84 4632.3 4653.62 4632.17 4653.75 4639.05 4647.79 4638.88 4647.96 4647.64 4641.04 4647.46 4641.21 4656.45 4634.81 4656.23 4634.95 4665.52 4629.12 4665.3 4629.25 4674.73 4623.86 4674.51 4623.99 4684.15 4619.17 4683.93 4619.25 4693.7 4614.96 4693.48 4615.05 4703.43 4611.23 4703.17 4611.32 4713.25 4608.04 4713.03 4608.08 4723.2 4605.32 4722.98 4605.36 4733.24 4603.08 4733.02 4603.13 4743.32 4601.37 4743.1 4601.42 4753.48 4600.1 4753.22 4600.14 4763.61 4599.4H4763.39L4773.82 4599.14H4773.6L4783.99 4599.31H4783.77L4794.16 4600.06 4793.89 4600.02 4804.24 4601.24 4804.02 4601.2 4814.27 4602.91 4814.05 4602.86 4824.22 4605.05 4823.96 4605.01 4834.09 4607.73 4833.87 4607.64 4843.82 4610.8 4843.59 4610.71 4853.41 4614.39 4853.2 4614.3 4862.84 4618.42 4862.62 4618.34 4872.08 4622.98 4871.86 4622.85 4881.11 4627.93 4880.94 4627.84 4890.01 4633.41 4889.79 4633.28 4898.6 4639.33 4898.38 4639.2 4906.93 4645.73 4906.75 4645.55 4915.04 4652.56 4914.86 4652.39 4922.84 4659.88 4922.66 4659.71 4930.33 4667.6 4930.16 4667.42 4931.08 4668.47ZM4900.75 4658.96 4941.2 4672.64 4933.18 4630.7C4932.7 4628.02 4930.11 4626.27 4927.44 4626.75 4924.77 4627.27 4923.01 4629.86 4923.5 4632.54L4929.94 4666.15 4936.34 4660.59 4903.9 4649.58C4901.32 4648.71 4898.55 4650.11 4897.68 4652.7 4896.8 4655.28 4898.16 4658.09 4900.75 4658.96ZM4590.18 4656.2 4588.52 4698.89 4626.52 4679.34C4628.93 4678.07 4629.89 4675.09 4628.62 4672.68 4627.39 4670.27 4624.41 4669.3 4622 4670.58L4591.54 4686.27 4598.73 4690.82 4600.04 4656.6C4600.18 4653.88 4598.03 4651.6 4595.31 4651.47 4592.59 4651.38 4590.31 4653.48 4590.18 4656.2', 'fill': P['c29']})
    g191 = E(g61, 'g', {'clip-path': 'url(#clip_57)'})
    x192 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x192, 't0088', x='497.867 502.14094 506.03013 508.75117', y='-490.44', n=4)
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1625.04 4982.37H1724.4268V5081.7609H1625.04Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '6.5742', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M1625.04 4982.37H1724.4268V5081.7609H1625.04Z'})
    x193 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x193, 't0089', x='170.63 173.73577 175.68036 179.19876 181.9198 184.67221 186.98667 190.09243 193.60385 197.49304 201.38224 203.32683 205.65615 207.60074 211.09822 215.0015 218.51985 220.46445', y='-515.203', n=18)
    x194 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x194, 't0090', x='186.0925 189.09328 192.61165 196.50084 198.83016 201.93592', y='-506.78819', n=6)
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1115.4 5991.2C1115.4 6039.68 1154.69 6078.95 1203.16 6078.95H2163.29C2211.77 6078.95 2251.08 6039.68 2251.08 5991.2V5640.18C2251.08 5591.71 2211.77 5552.4 2163.29 5552.4H1203.16C1154.69 5552.4 1115.4 5591.71 1115.4 5640.18', 'fill': P['c31'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M1115.4 5991.2C1115.4 6039.68 1154.69 6078.95 1203.16 6078.95H2163.29C2211.77 6078.95 2251.08 6039.68 2251.08 5991.2V5640.18C2251.08 5591.71 2211.77 5552.4 2163.29 5552.4H1203.16C1154.69 5552.4 1115.4 5591.71 1115.4 5640.18Z'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1354.57 5995.54C1354.57 6022.98 1376.82 6045.24 1404.28 6045.24 1431.72 6045.24 1453.94 6022.98 1453.94 5995.54 1453.94 5968.06 1431.72 5945.84 1404.28 5945.84 1376.82 5945.84 1354.57 5968.06 1354.57 5995.54', 'fill': P['c28'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c28'], 'd': 'M1354.57 5995.54C1354.57 6022.98 1376.82 6045.24 1404.28 6045.24 1431.72 6045.24 1453.94 6022.98 1453.94 5995.54 1453.94 5968.06 1431.72 5945.84 1404.28 5945.84 1376.82 5945.84 1354.57 5968.06 1354.57 5995.54Z'})
    x195 = E(g191, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f04']})
    S(x195, 't0091', x='137.915', y='-596.955', n=1)
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1292.55 5744.23C1292.55 5771.67 1314.8 5793.89 1342.24 5793.89 1369.69 5793.89 1391.92 5771.67 1391.92 5744.23 1391.92 5716.75 1369.69 5694.53 1342.24 5694.53 1314.8 5694.53 1292.55 5716.75 1292.55 5744.23', 'fill': P['c29'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c29'], 'd': 'M1292.55 5744.23C1292.55 5771.67 1314.8 5793.89 1342.24 5793.89 1369.69 5793.89 1391.92 5771.67 1391.92 5744.23 1391.92 5716.75 1369.69 5694.53 1342.24 5694.53 1314.8 5694.53 1292.55 5716.75 1292.55 5744.23Z'})
    x196 = E(g191, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.00547', 'font-family': F['f04']})
    S(x196, 't0092', x='131.898', y='-571.824', n=1)
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2023.92 5833.73C2023.92 5861.16 2046.19 5883.43 2073.62 5883.43 2101.06 5883.43 2123.32 5861.16 2123.32 5833.73 2123.32 5806.29 2101.06 5784.03 2073.62 5784.03 2046.19 5784.03 2023.92 5806.29 2023.92 5833.73', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M2023.92 5833.73C2023.92 5861.16 2046.19 5883.43 2073.62 5883.43 2101.06 5883.43 2123.32 5861.16 2123.32 5833.73 2123.32 5806.29 2101.06 5784.03 2073.62 5784.03 2046.19 5784.03 2023.92 5806.29 2023.92 5833.73Z'})
    x197 = E(g191, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f04']})
    S(x197, 't0093', x='205.044', y='-580.778', n=1)
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-dasharray': '4.3828,4.3828', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M1342.24 5793.89 1404.28 5945.84'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-dasharray': '4.3828,4.3828', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M1391.92 5744.23 2038.47 5798.58'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-dasharray': '4.3828,4.3828', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M1453.94 5995.54 2038.47 5868.88'})
    x198 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '6.99495', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x198, 't0094', x='136.232 142.84917 145.95493 149.46636 153.35555 155.10428 157.40579 160.51155 164.02298 166.3523 170.24149 173.22844 176.3342 178.21593 183.95188 187.47025', y='-560.929', n=16)
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1093.89 4496.31H1156.0072V4732.533H1093.89Z', 'fill': P['c32'], 'fill-opacity': '.25098', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '.94118', 'd': 'M1093.89 4496.31H1156.0072V4732.533H1093.89Z'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1156.01 4495.85H1218.1272V4771.709H1156.01Z', 'fill': P['c28'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '.94118', 'd': 'M1156.01 4495.85H1218.1272V4771.709H1156.01Z'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1221.2 4496.31H1283.3171V4858.943H1221.2Z', 'fill': P['c28'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '.94118', 'd': 'M1221.2 4496.31H1283.3171V4858.943H1221.2Z'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1283.31 4496.31H1345.4273V4806.478H1283.31Z', 'fill': P['c28'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '.94118', 'd': 'M1283.31 4496.31H1345.4273V4806.478H1283.31Z'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1345.43 4496.31H1407.5473V4751.744H1345.43Z', 'fill': P['c28'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '.94118', 'd': 'M1345.43 4496.31H1407.5473V4751.744H1345.43Z'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1511.48 4494.25H1573.5972V4670.824H1511.48Z', 'fill': P['c33'], 'fill-opacity': '.25098', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '.94118', 'd': 'M1511.48 4494.25H1573.5972V4670.824H1511.48Z'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1573.63 4494.07H1635.7472V4769.925H1573.63Z', 'fill': P['c29'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '.94118', 'd': 'M1573.63 4494.07H1635.7472V4769.925H1573.63Z'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1638.8 4494.26H1700.9172V4856.8928H1638.8Z', 'fill': P['c29'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '.94118', 'd': 'M1638.8 4494.26H1700.9172V4856.8928H1638.8Z'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1700.91 4494.25H1763.0272V4804.414H1700.91Z', 'fill': P['c29'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '.94118', 'd': 'M1700.91 4494.25H1763.0272V4804.414H1700.91Z'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1763.01 4494.26H1825.1272V4749.694H1763.01Z', 'fill': P['c33'], 'fill-opacity': '.25098', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '.94118', 'd': 'M1763.01 4494.26H1825.1272V4749.694H1763.01Z'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1915.27 4490.4H1977.3872V4746.4509H1915.27Z', 'fill': P['c14'], 'fill-opacity': '.24706', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '.94118', 'd': 'M1915.27 4490.4H1977.3872V4746.4509H1915.27Z'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M1977.38 4490.24H2039.4972V4787.748H1977.38Z', 'fill': P['c14'], 'fill-opacity': '.25098', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '.94118', 'd': 'M1977.38 4490.24H2039.4972V4787.748H1977.38Z'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2042.55 4490.4H2104.6673V4732.205H2042.55Z', 'fill': P['c14'], 'fill-opacity': '.25098', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '.94118', 'd': 'M2042.55 4490.4H2104.6673V4732.205H2042.55Z'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2104.65 4490.4H2166.767V4822.802H2104.65Z', 'fill': P['c14'], 'fill-opacity': '.25098', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '.94118', 'd': 'M2104.65 4490.4H2166.767V4822.802H2104.65Z'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'd': 'M2166.8 4490.4H2228.9173V4853.0559H2166.8Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '.94118', 'd': 'M2166.8 4490.4H2228.9173V4853.0559H2166.8Z'})
    x199 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '8.78313', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x199, 't0095', x='449.302 452.22679 457.12779 460.05256 462.17817 468.5196 472.9551 477.83854 480.78089 484.6806 489.07218 492.4888 495.41358 497.8203 502.21189 506.0766', y='-436.638', n=16)
    x200 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '8.78313', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x200, 't0096', x='451.72114 458.06257 460.50428 463.9209 467.82063 471.54463 475.44435 478.3691 480.81083 484.64033 489.0319 491.99189 494.4336 498.82518 503.7086', y='-426.1192', n=15)
    x201 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '8.78313', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x201, 't0097', x='469.18244 475.04078 479.43235 482.84898', y='-415.6008', n=4)
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M4603.77 5119.42H4899.344V5269.315H4603.77Z'})
    x202 = E(g191, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '10.5292', 'font-family': F['f01']})
    S(x202, 't0098', x='464.067', y='-516.728', n=1)
    x203 = E(g191, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.67867', 'font-family': F['f01']})
    S(x203, 't0099', x='470.74629 475.26133 479.74568 484.4911', y='-514.5714', n=4)
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M3140.61 4690.26H3289.977V4785.9787H3140.61Z'})
    x204 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.25936', 'font-family': F['f01']})
    S(x204, 't0100', x='318.247', y='-471.874', n=1)
    x205 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '3.83933', 'font-family': F['f01']})
    S(x205, 't0101', x='322.2443', y='-470.82243', n=1)
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M3140.61 4467.79H3289.977V4564.036H3140.61Z'})
    x206 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.25936', 'font-family': F['f01']})
    S(x206, 't0102', x='319.509', y='-449.639', n=1)
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M3510.35 4518.27H3929.522V4639.762H3510.35Z'})
    x207 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.88904', 'font-family': F['f01']})
    S(x207, 't0103', x='352.928', y='-456.372', n=1)
    x208 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.7853', 'font-family': F['f01']})
    S(x208, 't0104', x='359.08155', y='-454.74195', n=1)
    x209 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '4.73342', 'font-family': F['f01']})
    S(x209, 't0105', x='363.44679', y='-453.53218', n=1)
    x210 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.7853', 'font-family': F['f01']})
    S(x210, 't0106', x='366.76008', y='-454.74195', n=1)
    x211 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.88904', 'font-family': F['f01']})
    S(x211, 't0107', x='371.44093 375.43818 379.2249', y='-456.372', n=3)
    x212 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.7853', 'font-family': F['f01']})
    S(x212, 't0108', x='380.96046', y='-454.74195', n=1)
    x213 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '4.73342', 'font-family': F['f01']})
    S(x213, 't0109', x='385.32569', y='-453.53218', n=1)
    x214 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.7853', 'font-family': F['f01']})
    S(x214, 't0110', x='388.63899', y='-454.74195', n=1)
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M3509.82 4723.91H3833.797V4833.832H3509.82Z'})
    x215 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.89956', 'font-family': F['f01']})
    S(x215, 't0111', x='352.875', y='-475.924', n=1)
    x216 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.7853', 'font-family': F['f01']})
    S(x216, 't0112', x='358.97618 362.34217', y='-474.28459', n=2)
    x217 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.89956', 'font-family': F['f01']})
    S(x217, 't0113', x='367.07539 371.07264', y='-475.924', n=2)
    x218 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.7853', 'font-family': F['f01']})
    S(x218, 't0114', x='375.64805 379.01405', y='-474.28459', n=2)
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M3511.93 4954.8H3833.801V5064.7219H3511.93Z'})
    x219 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.88904', 'font-family': F['f01']})
    S(x219, 't0115', x='353.086', y='-499.013', n=1)
    x220 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.7853', 'font-family': F['f01']})
    S(x220, 't0116', x='359.02897 362.39497', y='-497.38255', n=2)
    x221 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.88904', 'font-family': F['f01']})
    S(x221, 't0117', x='367.12858 371.12544', y='-499.013', n=2)
    x222 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.7853', 'font-family': F['f01']})
    S(x222, 't0118', x='375.5434 378.9094', y='-497.38255', n=2)
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '.613592', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'stroke-opacity': '0', 'd': 'M4117.8 4673.43H4240.8659V4783.352H4117.8Z'})
    x223 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '7.89956', 'font-family': F['f01']})
    S(x223, 't0119', x='414.524', y='-470.857', n=1)
    x224 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -95.34 719.64)', 'font-size': '5.7853', 'font-family': F['f01']})
    S(x224, 't0120', x='419.78337', y='-469.21363', n=1)
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-dasharray': '17.5312,13.1484', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M2844.25 5358.5 2695.37 4883.19'})
    E(g191, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-dasharray': '17.5312,13.1484', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M2662.93 5283.64 2597.54 4883.19'})
    g225 = E(g61, 'g', {'clip-path': 'url(#clip_58)'})
    E(g225, 'path', {'transform': 'matrix(.1,0,0,-.1,-95.34,719.64)', 'stroke-width': '4.3828', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M3948.19 5288.6V5290.74H4183.24V4898.44'})
    E(g58, 'g', {'clip-path': 'url(#clip_59)'})
    # Vùng ảnh raster có trong bản in nhưng bị mất khi trích SVG: cắt từ ảnh bản in, đặt đúng vị trí.
    crops = E(root, 'g', {'id': 'print-crops', 'data-source': 'print-crop'})
    E(crops, 'image', {'x': '17.280', 'y': '167.040', 'width': '117.600', 'height': '10.080', 'preserveAspectRatio': 'none', 'data-source': 'print-crop', 'xlink:href': IMG('print_crop_1.png')})  # Công thức σ_k trong SVG tham chiếu là ảnh mờ độ phân giải thấp; lấy dòng này từ bản in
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
