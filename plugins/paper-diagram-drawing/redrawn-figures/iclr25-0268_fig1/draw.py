"""Dựng lại hình iclr25-0268_fig1 dưới dạng SVG có thể chỉnh sửa.

Student-Informed Teacher Training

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
    'width': '361.44',
    'height': '122.880008',
    'viewBox': '0 0 361.44 122.880008',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#d9d9d9',
    'c03': '#000000',
    'c04': '#ff0000',
    'c05': '#0070c0',
    'c06': '#ffc000',
    'c07': '#7f7f7f',
}
P = PALETTE

FONTS = {
    'f01': "'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: Cambria Math, sans-serif
    'f02': "'Nimbus Roman', 'Times New Roman', Times, 'Liberation Serif', 'TeX Gyre Termes', serif",  # PDF gốc: Nimbus Roman, sans-serif
}
F = FONTS

LABELS = {
    't0001': '𝐴',
    't0002': '𝐴',
    't0003': '𝐴',
    't0004': '𝐴',
    't0005': '𝐴',
    't0006': '𝐴',
    't0007': '𝐴',
    't0008': 'Teacher ',
    't0009': 'Obs',
    't0010': 'Teacher ',
    't0011': 'Obs',
    't0012': '𝑎',
    't0013': '𝑇',
    't0014': '𝑎',
    't0015': '𝑆',
    't0016': 'Student ',
    't0017': 'Obs',
    't0018': '',
    't0019': '𝐹̂',
    't0020': '𝑆',
    't0021': '',
    't0022': '𝑎̂',
    't0023': '𝑆',
    't0024': 'Teacher ',
    't0025': 'Obs',
    't0026': '',
    't0027': '𝐹̂',
    't0028': '𝑆',
    't0029': 'ℎ',
    't0030': '𝑇',
    't0031': '',
    't0032': 'ℎ̂',
    't0033': '𝑆',
    't0034': '𝑎',
    't0035': '𝑇',
    't0036': 'KL',
    't0037': '-',
    't0038': 'Div Penalty',
    't0039': 'R',
    't0040': 'oll',
    't0041': '-',
    't0042': 'Out Phase',
    't0043': 'Overview',
    't0044': 'Teacher ',
    't0045': 'Obs',
    't0046': '',
    't0047': '𝐹̂',
    't0048': '𝑆',
    't0049': 'ℎ',
    't0050': '𝑇',
    't0051': '',
    't0052': 'ℎ̂',
    't0053': '𝑆',
    't0054': 'KL',
    't0055': '-',
    't0056': 'Div Loss',
    't0057': 'Policy Update Phase',
    't0058': 'Teacher ',
    't0059': 'Obs',
    't0060': '',
    't0061': '𝐹̂',
    't0062': '𝑆',
    't0063': 'ℎ',
    't0064': '𝑇',
    't0065': '',
    't0066': 'ℎ̂',
    't0067': '𝑆',
    't0068': '𝐴',
    't0069': '𝑎',
    't0070': '𝑇',
    't0071': '',
    't0072': '𝑎̂',
    't0073': '𝑆',
    't0074': 'ℎ',
    't0075': '𝑆',
    't0076': 'Student ',
    't0077': 'Obs',
    't0078': '𝑎',
    't0079': '𝑆',
    't0080': 'Alignment ',
    't0081': 'Phase',
    't0082': 'Paired L1',
    't0083': '-',
    't0084': 'Loss',
    't0085': 'Teacher ',
    't0086': 'Obs',
    't0087': '(a)',
    't0088': '(b)',
    't0089': '(c)',
    't0090': '(d)',
    't0091': 'L1 Loss',
    't0092': '',
    't0093': '𝑎̂',
    't0094': '𝑆',
    't0095': '𝑎',
    't0096': '𝑇',
    't0097': '',
    't0098': '𝑎̂',
    't0099': '𝑆',
    't0100': 'Grad',
    't0101': 'ient',
    't0102': 'Gradient',
    't0103': 'Gradient',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-123.24,618.18)', 'd': 'M123.24 495.3H484.68V618.18H123.24Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 0H1133.88V396.84H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 .000091553H1133.88V396.8401H0Z', 'clip-rule': 'evenodd'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g8 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g8, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g9 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g9, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g10 = E(g1, 'clipPath', {'id': 'clip_9'})
    E(g10, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g11 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g11, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g12 = E(g1, 'clipPath', {'id': 'clip_11'})
    E(g12, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g13 = E(g1, 'clipPath', {'id': 'clip_12'})
    E(g13, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g14 = E(g1, 'clipPath', {'id': 'clip_13'})
    E(g14, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g15 = E(g1, 'clipPath', {'id': 'clip_14'})
    E(g15, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g16 = E(g1, 'clipPath', {'id': 'clip_15'})
    E(g16, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g17 = E(g1, 'clipPath', {'id': 'clip_16'})
    E(g17, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g18 = E(g1, 'clipPath', {'id': 'clip_17'})
    E(g18, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g19 = E(g1, 'clipPath', {'id': 'clip_18'})
    E(g19, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g20 = E(g1, 'clipPath', {'id': 'clip_19'})
    E(g20, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g21 = E(g1, 'clipPath', {'id': 'clip_20'})
    E(g21, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g22 = E(g1, 'clipPath', {'id': 'clip_21'})
    E(g22, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 .000091553H1133.88V396.8401H0Z', 'clip-rule': 'evenodd'})
    g23 = E(g1, 'clipPath', {'id': 'clip_22'})
    E(g23, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000030518 396.84H1133.88V.000091553L-.000061035 .000061035', 'clip-rule': 'evenodd'})
    g24 = E(g1, 'clipPath', {'id': 'clip_23'})
    E(g24, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000030518 396.84H1133.88V.000091553L-.000061035 .000061035', 'clip-rule': 'evenodd'})
    g25 = E(g1, 'clipPath', {'id': 'clip_24'})
    E(g25, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 .000091553H1133.88V396.8401H0Z', 'clip-rule': 'evenodd'})
    g26 = E(g1, 'clipPath', {'id': 'clip_25'})
    E(g26, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g27 = E(g1, 'clipPath', {'id': 'clip_26'})
    E(g27, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g28 = E(g1, 'clipPath', {'id': 'clip_27'})
    E(g28, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g29 = E(g1, 'clipPath', {'id': 'clip_28'})
    E(g29, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 .000091553H1133.88V396.8401H0Z', 'clip-rule': 'evenodd'})
    g30 = E(g1, 'clipPath', {'id': 'clip_29'})
    E(g30, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000007629 396.84H1133.88V.000091553H-.000007629', 'clip-rule': 'evenodd'})
    g31 = E(g1, 'clipPath', {'id': 'clip_30'})
    E(g31, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000007629 396.84H1133.88V.000091553H-.000007629', 'clip-rule': 'evenodd'})
    g32 = E(g1, 'clipPath', {'id': 'clip_31'})
    E(g32, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g33 = E(g1, 'clipPath', {'id': 'clip_32'})
    E(g33, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g34 = E(g1, 'clipPath', {'id': 'clip_33'})
    E(g34, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g35 = E(g1, 'clipPath', {'id': 'clip_34'})
    E(g35, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g36 = E(g1, 'clipPath', {'id': 'clip_35'})
    E(g36, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g37 = E(g1, 'clipPath', {'id': 'clip_36'})
    E(g37, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 .000091553H1133.88V396.8401H0Z', 'clip-rule': 'evenodd'})
    g38 = E(g1, 'clipPath', {'id': 'clip_37'})
    E(g38, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g39 = E(g1, 'clipPath', {'id': 'clip_38'})
    E(g39, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g40 = E(g1, 'clipPath', {'id': 'clip_39'})
    E(g40, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g41 = E(g1, 'clipPath', {'id': 'clip_40'})
    E(g41, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 .000091553H1133.88V396.8401H0Z', 'clip-rule': 'evenodd'})
    g42 = E(g1, 'clipPath', {'id': 'clip_41'})
    E(g42, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 396.84H1133.88V.000061035H-.000030518', 'clip-rule': 'evenodd'})
    g43 = E(g1, 'clipPath', {'id': 'clip_42'})
    E(g43, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000030518 396.84H1133.88V.000091553L-.000030518 .000061035', 'clip-rule': 'evenodd'})
    g44 = E(g1, 'clipPath', {'id': 'clip_43'})
    E(g44, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g45 = E(g1, 'clipPath', {'id': 'clip_44'})
    E(g45, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g46 = E(g1, 'clipPath', {'id': 'clip_45'})
    E(g46, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g47 = E(g1, 'clipPath', {'id': 'clip_46'})
    E(g47, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g48 = E(g1, 'clipPath', {'id': 'clip_47'})
    E(g48, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g49 = E(g1, 'clipPath', {'id': 'clip_48'})
    E(g49, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g50 = E(g1, 'clipPath', {'id': 'clip_49'})
    E(g50, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g51 = E(g1, 'clipPath', {'id': 'clip_50'})
    E(g51, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g52 = E(g1, 'clipPath', {'id': 'clip_51'})
    E(g52, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g53 = E(g1, 'clipPath', {'id': 'clip_52'})
    E(g53, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g54 = E(g1, 'clipPath', {'id': 'clip_53'})
    E(g54, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g55 = E(g1, 'clipPath', {'id': 'clip_54'})
    E(g55, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g56 = E(g1, 'clipPath', {'id': 'clip_55'})
    E(g56, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g57 = E(g1, 'clipPath', {'id': 'clip_56'})
    E(g57, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g58 = E(g1, 'clipPath', {'id': 'clip_57'})
    E(g58, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g59 = E(g1, 'clipPath', {'id': 'clip_58'})
    E(g59, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g60 = E(g1, 'clipPath', {'id': 'clip_59'})
    E(g60, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g61 = E(g1, 'clipPath', {'id': 'clip_60'})
    E(g61, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 .000091553H1133.88V396.8401H0Z', 'clip-rule': 'evenodd'})
    g62 = E(g1, 'clipPath', {'id': 'clip_61'})
    E(g62, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g63 = E(g1, 'clipPath', {'id': 'clip_62'})
    E(g63, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g64 = E(g1, 'clipPath', {'id': 'clip_63'})
    E(g64, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g65 = E(g1, 'clipPath', {'id': 'clip_64'})
    E(g65, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 .000091553H1133.88V396.8401H0Z', 'clip-rule': 'evenodd'})
    g66 = E(g1, 'clipPath', {'id': 'clip_65'})
    E(g66, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 396.84H1133.88V.000061035H0', 'clip-rule': 'evenodd'})
    g67 = E(g1, 'clipPath', {'id': 'clip_66'})
    E(g67, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000061035 396.84H1133.88V.000091553H-.000061035', 'clip-rule': 'evenodd'})
    g68 = E(g1, 'clipPath', {'id': 'clip_67'})
    E(g68, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g69 = E(g1, 'clipPath', {'id': 'clip_68'})
    E(g69, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g70 = E(g1, 'clipPath', {'id': 'clip_69'})
    E(g70, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g71 = E(g1, 'clipPath', {'id': 'clip_70'})
    E(g71, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g72 = E(g1, 'clipPath', {'id': 'clip_71'})
    E(g72, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g73 = E(g1, 'clipPath', {'id': 'clip_72'})
    E(g73, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g74 = E(g1, 'clipPath', {'id': 'clip_73'})
    E(g74, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g75 = E(g1, 'clipPath', {'id': 'clip_74'})
    E(g75, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g76 = E(g1, 'clipPath', {'id': 'clip_75'})
    E(g76, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g77 = E(g1, 'clipPath', {'id': 'clip_76'})
    E(g77, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g78 = E(g1, 'clipPath', {'id': 'clip_77'})
    E(g78, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g79 = E(g1, 'clipPath', {'id': 'clip_78'})
    E(g79, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 .000091553H1133.88V396.8401H0Z', 'clip-rule': 'evenodd'})
    g80 = E(g1, 'clipPath', {'id': 'clip_79'})
    E(g80, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g81 = E(g1, 'clipPath', {'id': 'clip_80'})
    E(g81, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g82 = E(g1, 'clipPath', {'id': 'clip_81'})
    E(g82, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g83 = E(g1, 'clipPath', {'id': 'clip_82'})
    E(g83, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 .000091553H1133.88V396.8401H0Z', 'clip-rule': 'evenodd'})
    g84 = E(g1, 'clipPath', {'id': 'clip_83'})
    E(g84, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000061035 396.84H1133.88V.000091553H-.000061035', 'clip-rule': 'evenodd'})
    g85 = E(g1, 'clipPath', {'id': 'clip_84'})
    E(g85, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000061035 396.84H1133.88V.000091553H0', 'clip-rule': 'evenodd'})
    g86 = E(g1, 'clipPath', {'id': 'clip_85'})
    E(g86, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g87 = E(g1, 'clipPath', {'id': 'clip_86'})
    E(g87, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g88 = E(g1, 'clipPath', {'id': 'clip_87'})
    E(g88, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g89 = E(g1, 'clipPath', {'id': 'clip_88'})
    E(g89, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g90 = E(g1, 'clipPath', {'id': 'clip_89'})
    E(g90, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g91 = E(g1, 'clipPath', {'id': 'clip_90'})
    E(g91, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g92 = E(g1, 'clipPath', {'id': 'clip_91'})
    E(g92, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g93 = E(g1, 'clipPath', {'id': 'clip_92'})
    E(g93, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g94 = E(g1, 'clipPath', {'id': 'clip_93'})
    E(g94, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g95 = E(g1, 'clipPath', {'id': 'clip_94'})
    E(g95, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g96 = E(g1, 'clipPath', {'id': 'clip_95'})
    E(g96, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g97 = E(g1, 'clipPath', {'id': 'clip_96'})
    E(g97, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g98 = E(g1, 'clipPath', {'id': 'clip_97'})
    E(g98, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g99 = E(g1, 'clipPath', {'id': 'clip_98'})
    E(g99, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g100 = E(g1, 'clipPath', {'id': 'clip_99'})
    E(g100, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g101 = E(g1, 'clipPath', {'id': 'clip_100'})
    E(g101, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 .000091553H1133.88V396.8401H0Z', 'clip-rule': 'evenodd'})
    g102 = E(g1, 'clipPath', {'id': 'clip_101'})
    E(g102, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000061035 396.84H1133.88V.000091553L-.00012207 .000061035', 'clip-rule': 'evenodd'})
    g103 = E(g1, 'clipPath', {'id': 'clip_102'})
    E(g103, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.00012207 396.84H1133.88V.00015259L-.00012207 .000091553', 'clip-rule': 'evenodd'})
    g104 = E(g1, 'clipPath', {'id': 'clip_103'})
    E(g104, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g105 = E(g1, 'clipPath', {'id': 'clip_104'})
    E(g105, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g106 = E(g1, 'clipPath', {'id': 'clip_105'})
    E(g106, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g107 = E(g1, 'clipPath', {'id': 'clip_106'})
    E(g107, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g108 = E(g1, 'clipPath', {'id': 'clip_107'})
    E(g108, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g109 = E(g1, 'clipPath', {'id': 'clip_108'})
    E(g109, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g110 = E(g1, 'clipPath', {'id': 'clip_109'})
    E(g110, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g111 = E(g1, 'clipPath', {'id': 'clip_110'})
    E(g111, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g112 = E(g1, 'clipPath', {'id': 'clip_111'})
    E(g112, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g113 = E(g1, 'clipPath', {'id': 'clip_112'})
    E(g113, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g114 = E(g1, 'clipPath', {'id': 'clip_113'})
    E(g114, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g115 = E(g1, 'clipPath', {'id': 'clip_114'})
    E(g115, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g116 = E(g1, 'clipPath', {'id': 'clip_115'})
    E(g116, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g117 = E(g1, 'clipPath', {'id': 'clip_116'})
    E(g117, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000022888 396.84H1133.88V.000091553L-.000030518 .000030518', 'clip-rule': 'evenodd'})
    g118 = E(g1, 'clipPath', {'id': 'clip_117'})
    E(g118, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000007629 396.84H1133.88V.00015259L-.000022888 .000061035', 'clip-rule': 'evenodd'})
    g119 = E(g1, 'clipPath', {'id': 'clip_118'})
    E(g119, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000030518 396.84H1133.88V.000091553L-.000030518 .000030518', 'clip-rule': 'evenodd'})
    g120 = E(g1, 'clipPath', {'id': 'clip_119'})
    E(g120, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000030518 396.84H1133.88V.00012207L-.000061035 .000030518', 'clip-rule': 'evenodd'})
    g121 = E(g1, 'clipPath', {'id': 'clip_120'})
    E(g121, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g122 = E(g1, 'clipPath', {'id': 'clip_121'})
    E(g122, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000030518 396.84H1133.88V.00018311L-.000045776 .000091553', 'clip-rule': 'evenodd'})
    g123 = E(g1, 'clipPath', {'id': 'clip_122'})
    E(g123, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g124 = E(g1, 'clipPath', {'id': 'clip_123'})
    E(g124, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g125 = E(g1, 'clipPath', {'id': 'clip_124'})
    E(g125, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g126 = E(g1, 'clipPath', {'id': 'clip_125'})
    E(g126, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 .000091553H1133.88V396.8401H0Z', 'clip-rule': 'evenodd'})
    g127 = E(g1, 'clipPath', {'id': 'clip_126'})
    E(g127, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000061035 396.84H1133.88V.000091553H-.000061035', 'clip-rule': 'evenodd'})
    g128 = E(g1, 'clipPath', {'id': 'clip_127'})
    E(g128, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g129 = E(g1, 'clipPath', {'id': 'clip_128'})
    E(g129, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g130 = E(g1, 'clipPath', {'id': 'clip_129'})
    E(g130, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g131 = E(g1, 'clipPath', {'id': 'clip_130'})
    E(g131, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g132 = E(g1, 'clipPath', {'id': 'clip_131'})
    E(g132, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g133 = E(g1, 'clipPath', {'id': 'clip_132'})
    E(g133, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0 .000091553H1133.88V396.8401H0Z', 'clip-rule': 'evenodd'})
    g134 = E(g1, 'clipPath', {'id': 'clip_133'})
    E(g134, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M-.000007629 396.84H1133.88V.000061035H-.000007629', 'clip-rule': 'evenodd'})
    g135 = E(g1, 'clipPath', {'id': 'clip_134'})
    E(g135, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g136 = E(g1, 'clipPath', {'id': 'clip_135'})
    E(g136, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g137 = E(g1, 'clipPath', {'id': 'clip_136'})
    E(g137, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M.000016896 0H1133.88V396.84H.000016896Z', 'clip-rule': 'evenodd'})
    g138 = E(root, 'g', {})
    g139 = E(g138, 'g', {'clip-path': 'url(#clip_1)'})
    g140 = E(g139, 'g', {})
    g141 = E(g140, 'g', {'clip-path': 'url(#clip_2)'})
    g142 = E(g141, 'g', {'clip-path': 'url(#clip_3)'})
    E(g142, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M0-.035004H1133.88V396.845H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M169.5 213.71H201.988V243.845H169.5Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g143 = E(g141, 'g', {'clip-path': 'url(#clip_4)'})
    x144 = E(g143, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18.024', 'font-family': F['f01']})
    S(x144, 't0001', x='179.95', y='-223.51', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M278.77 113.65H311.163V142.731H278.77Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g145 = E(g141, 'g', {'clip-path': 'url(#clip_5)'})
    x146 = E(g145, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x146, 't0002', x='289.13', y='-122.35', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M1044.63 113.91H1077.023V142.991H1044.63Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g147 = E(g141, 'g', {'clip-path': 'url(#clip_6)'})
    x148 = E(g147, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x148, 't0003', x='1055.06', y='-122.62', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M944.29 145.85H976.683V174.931H944.29Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g149 = E(g141, 'g', {'clip-path': 'url(#clip_7)'})
    x150 = E(g149, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x150, 't0004', x='954.72', y='-154.56', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M704.55 123.75H736.943V152.831H704.55Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g151 = E(g141, 'g', {'clip-path': 'url(#clip_8)'})
    x152 = E(g151, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x152, 't0005', x='714.94', y='-132.46', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M412.31 124.19H444.703V153.271H412.31Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g153 = E(g141, 'g', {'clip-path': 'url(#clip_9)'})
    x154 = E(g153, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18.024', 'font-family': F['f01']})
    S(x154, 't0006', x='422.66', y='-132.91', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M499.11 123.88H532.018V153.423H499.11Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g155 = E(g141, 'g', {'clip-path': 'url(#clip_10)'})
    x156 = E(g155, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x156, 't0007', x='509.86', y='-133.06', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M17.071 219.64H136.131V248.721H17.071Z'})
    g157 = E(g141, 'g', {'clip-path': 'url(#clip_11)'})
    x158 = E(g157, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x158, 't0008', x='31.488 41.334 49.326 57.39 65.382 74.382 82.44601 88.44001', y='-227.66', n=8)
    g159 = E(g141, 'g', {'clip-path': 'url(#clip_12)'})
    x160 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x160, 't0009', x='92.688 105.684009 114.684009', y='-227.66', n=3)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M124.41 319.26H243.47V348.341H124.41Z'})
    g161 = E(g141, 'g', {'clip-path': 'url(#clip_13)'})
    x162 = E(g161, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x162, 't0010', x='138.84 148.686 156.67801 164.74202 172.73403 181.73403 189.79804 195.79204', y='-327.31', n=8)
    g163 = E(g141, 'g', {'clip-path': 'url(#clip_14)'})
    x164 = E(g163, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x164, 't0011', x='200.04 213.036 222.036', y='-327.31', n=3)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M58.033 88.731C58.033 98.124 65.648 105.74 75.041 105.74 84.434 105.74 92.049 98.124 92.049 88.731 92.049 79.337 84.434 71.723 75.041 71.723 65.648 71.723 58.033 79.337 58.033 88.731Z'})
    g165 = E(g141, 'g', {'clip-path': 'url(#clip_15)'})
    x166 = E(g165, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x166, 't0012', x='63.288', y='-82.752', n=1)
    g167 = E(g141, 'g', {'clip-path': 'url(#clip_16)'})
    x168 = E(g167, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x168, 't0013', x='73.968', y='-79.032', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M278.14 87.41C278.14 96.803 285.75 104.42 295.15 104.42 304.54 104.42 312.15 96.803 312.15 87.41 312.15 78.017 304.54 70.402 295.15 70.402 285.75 70.402 278.14 78.017 278.14 87.41Z'})
    g169 = E(g141, 'g', {'clip-path': 'url(#clip_17)'})
    x170 = E(g169, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18.024', 'font-family': F['f01']})
    S(x170, 't0014', x='284.5', y='-81.432', n=1)
    g171 = E(g141, 'g', {'clip-path': 'url(#clip_18)'})
    x172 = E(g171, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x172, 't0015', x='294.1', y='-77.712', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M242.66 219.04H346.89V248.12099H242.66Z'})
    g173 = E(g141, 'g', {'clip-path': 'url(#clip_19)'})
    x174 = E(g173, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x174, 't0016', x='250.51 260.518 265.522 274.522 283.522 291.514 300.514 305.572', y='-227.06', n=8)
    g175 = E(g141, 'g', {'clip-path': 'url(#clip_20)'})
    x176 = E(g175, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x176, 't0017', x='310.06 323.056 332.056', y='-227.06', n=3)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M106.38 212.88 95.997 149.89H55.926L45.546 212.88Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M215.99 311.71 205.61 248.72H165.53L155.16 311.71Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M325.09 211.69 314.71 148.7H274.63L264.26 211.69Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M176.89 174.26 97.096 101.32 99.12 99.106 178.92 172.05ZM96.179 104.55 92.572 95.153 102.25 97.903Z', 'fill': P['c04']})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M203.56 172.5 284.12 100.56 282.12 98.318 201.57 170.26ZM200.69 167.02 196.97 176.37 206.68 173.73Z', 'fill': P['c05']})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M270.63 85.964 92.038 87.231 92.059 90.231 270.65 88.963ZM269.17 91.974 278.14 87.41 269.11 82.974Z', 'fill': P['c05']})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M168.41 181.19 90.897 109.41 92.936 107.21 170.45 178.99ZM89.96 112.63 86.413 103.22 96.075 106.03Z', 'fill': P['c06']})
    g177 = E(g141, 'g', {'clip-path': 'url(#clip_21)'})
    E(g177, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M269.28 165.6H320.4V194.76001H269.28Z'})
    g178 = E(g141, 'g', {'clip-path': 'url(#clip_22)'})
    E(g178, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M289.84 177.02C289.72 176.47 289.65 176.01 289.65 175.65 289.65 175.46 289.68 175.32 289.74 175.22 289.8 175.12 289.89 175.04 290.01 174.99 290.12 174.95 290.32 174.91 290.61 174.89L290.51 174.46H286.9L287 174.89C287.22 174.93 287.39 174.98 287.5 175.06 287.61 175.14 287.71 175.25 287.78 175.39 287.86 175.53 287.93 175.7 287.99 175.91 288.06 176.11 288.16 176.5 288.28 177.08L289.79 183.85C289.91 184.43 289.98 184.89 289.98 185.23 289.98 185.52 289.91 185.72 289.78 185.83 289.64 185.94 289.42 186.01 289.12 186.03L289.22 186.46 297.14 186.45 296.54 183.75H295.69C295.67 184.2 295.63 184.56 295.58 184.82 295.53 185.08 295.46 185.27 295.37 185.38 295.28 185.5 295.17 185.57 295.04 185.62 294.91 185.66 294.72 185.68 294.46 185.68H291.76L290.71 180.9H292.35C292.61 180.9 292.82 180.93 292.99 181 293.16 181.07 293.32 181.2 293.47 181.39 293.61 181.57 293.79 181.88 294.01 182.33H294.81L293.96 178.62H293.18C293.18 179.21 293.16 179.58 293.13 179.73 293.09 179.88 293.01 179.99 292.91 180.04 292.8 180.1 292.58 180.12 292.26 180.13H290.54Z'})
    g179 = E(g141, 'g', {'clip-path': 'url(#clip_23)'})
    E(g179, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M296.37 172.72C296.38 172.21 296.52 171.83 296.78 171.6 297.04 171.37 297.44 171.25 297.99 171.25 298.27 171.25 298.52 171.29 298.74 171.36 298.97 171.43 299.16 171.54 299.31 171.68 299.47 171.81 299.58 171.98 299.67 172.18 299.75 172.38 299.79 172.6 299.79 172.84 299.79 173.01 299.77 173.17 299.73 173.31 299.68 173.45 299.61 173.59 299.5 173.73 299.39 173.86 299.25 174 299.07 174.15 298.88 174.29 298.66 174.44 298.39 174.61 298.12 174.78 297.88 174.94 297.68 175.11 297.48 175.28 297.32 175.45 297.18 175.63 297.05 175.8 296.95 175.99 296.88 176.18 296.82 176.38 296.78 176.58 296.78 176.8 296.78 177.16 296.86 177.49 297 177.79 297.14 178.08 297.34 178.33 297.61 178.55 297.87 178.76 298.19 178.92 298.57 179.04 298.94 179.15 299.36 179.21 299.82 179.21 300.23 179.21 300.62 179.18 301 179.12 301.37 179.05 301.77 178.95 302.18 178.82L301.81 177.18H301.11C301.1 177.42 301.06 177.63 301 177.8 300.93 177.98 300.85 178.12 300.74 178.23 300.62 178.34 300.48 178.42 300.31 178.47 300.14 178.53 299.94 178.55 299.7 178.55 299.45 178.55 299.22 178.52 299.01 178.45 298.8 178.38 298.63 178.28 298.48 178.16 298.33 178.03 298.22 177.88 298.14 177.7 298.06 177.52 298.02 177.33 298.02 177.12 298.02 176.96 298.04 176.81 298.08 176.68 298.12 176.55 298.18 176.42 298.28 176.29 298.37 176.17 298.5 176.04 298.67 175.91 298.83 175.78 299.04 175.64 299.3 175.49 299.61 175.29 299.87 175.11 300.09 174.94 300.31 174.77 300.49 174.59 300.63 174.4 300.77 174.22 300.87 174.02 300.94 173.81 301 173.6 301.03 173.37 301.03 173.11 301.03 172.74 300.96 172.4 300.81 172.09 300.66 171.78 300.45 171.51 300.18 171.29 299.91 171.07 299.58 170.89 299.2 170.77 298.82 170.65 298.39 170.59 297.92 170.59 297.53 170.59 297.1 170.62 296.65 170.69 296.19 170.76 295.74 170.86 295.3 170.98L295.68 172.72Z'})
    g180 = E(g141, 'g', {'clip-path': 'url(#clip_24)'})
    E(g180, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M159.96 267.6H215.04001V298.44H159.96Z'})
    g181 = E(g141, 'g', {'clip-path': 'url(#clip_25)'})
    x182 = E(g181, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x182, 't0018', x='180.48', y='-279.77', n=1)
    g183 = E(g141, 'g', {'clip-path': 'url(#clip_26)'})
    x184 = E(g183, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x184, 't0019', x='177.12', y='-276.29', n=1)
    g185 = E(g141, 'g', {'clip-path': 'url(#clip_27)'})
    x186 = E(g185, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x186, 't0020', x='185.76', y='-272.57', n=1)
    g187 = E(g141, 'g', {'clip-path': 'url(#clip_28)'})
    E(g187, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M50.16 166.32H101.759998V196.44H50.16Z'})
    g188 = E(g141, 'g', {'clip-path': 'url(#clip_29)'})
    E(g188, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M69.803 178.31C69.67 177.76 69.601 177.3 69.595 176.94 69.592 176.76 69.618 176.62 69.675 176.51 69.732 176.41 69.818 176.33 69.935 176.28 70.051 176.24 70.253 176.2 70.539 176.17L70.435 175.74 66.823 175.8 66.928 176.23C67.151 176.26 67.319 176.32 67.431 176.39 67.544 176.47 67.64 176.58 67.718 176.72 67.797 176.86 67.87 177.03 67.938 177.23 68.006 177.43 68.11 177.82 68.249 178.4L69.861 185.14C70 185.72 70.072 186.18 70.078 186.52 70.083 186.81 70.019 187.01 69.886 187.12 69.754 187.24 69.535 187.31 69.231 187.33L69.335 187.76 77.261 187.62 76.608 184.93 75.764 184.95C75.749 185.4 75.718 185.76 75.673 186.02 75.628 186.28 75.561 186.47 75.472 186.58 75.383 186.7 75.275 186.78 75.147 186.82 75.018 186.86 74.825 186.89 74.568 186.89L71.861 186.94 70.732 182.18 72.375 182.15C72.633 182.14 72.848 182.18 73.019 182.24 73.19 182.31 73.35 182.44 73.5 182.62 73.65 182.8 73.837 183.11 74.061 183.55L74.861 183.54 73.944 179.85 73.17 179.86C73.181 180.45 73.168 180.82 73.133 180.97 73.097 181.12 73.026 181.23 72.918 181.28 72.811 181.34 72.596 181.37 72.274 181.38L70.552 181.41Z'})
    g189 = E(g141, 'g', {'clip-path': 'url(#clip_30)'})
    E(g189, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M77.233 171.9 77.324 172.29C77.431 172.32 77.524 172.34 77.602 172.36 77.679 172.37 77.747 172.4 77.803 172.43 77.859 172.46 77.908 172.5 77.95 172.56 77.992 172.61 78.033 172.69 78.073 172.79 78.114 172.88 78.155 173.01 78.196 173.16 78.237 173.31 78.286 173.5 78.341 173.73L79.745 179.53 78.855 179.55C78.714 179.55 78.593 179.55 78.494 179.54 78.395 179.54 78.305 179.52 78.222 179.48 78.14 179.45 78.063 179.4 77.991 179.33 77.919 179.27 77.844 179.18 77.767 179.07 77.69 178.96 77.606 178.83 77.515 178.66 77.424 178.5 77.319 178.31 77.199 178.08L76.509 178.1 77.031 180.27 84.061 180.14 83.5 177.88 82.823 177.89 82.829 178.26C82.831 178.32 82.829 178.4 82.824 178.49 82.819 178.58 82.811 178.67 82.799 178.76 82.788 178.84 82.775 178.93 82.759 179 82.743 179.08 82.724 179.14 82.704 179.19 82.675 179.25 82.645 179.3 82.613 179.34 82.581 179.38 82.541 179.41 82.492 179.43 82.443 179.45 82.384 179.47 82.316 179.48 82.247 179.49 82.159 179.49 82.052 179.49L81.014 179.51 79.584 173.66C79.533 173.46 79.497 173.29 79.475 173.15 79.454 173.01 79.442 172.89 79.44 172.78 79.443 172.69 79.454 172.62 79.475 172.55 79.495 172.49 79.533 172.44 79.588 172.39 79.643 172.35 79.718 172.32 79.812 172.29 79.906 172.27 80.028 172.25 80.178 172.24L80.081 171.85Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M167.94 188.4C167.94 197.79 175.55 205.41 184.94 205.41 194.34 205.41 201.95 197.79 201.95 188.4 201.95 179.01 194.34 171.39 184.94 171.39 175.55 171.39 167.94 179.01 167.94 188.4Z'})
    g190 = E(g141, 'g', {'clip-path': 'url(#clip_31)'})
    x191 = E(g190, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x191, 't0021', x='176.57', y='-182.45', n=1)
    g192 = E(g141, 'g', {'clip-path': 'url(#clip_32)'})
    x193 = E(g192, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x193, 't0022', x='174.29', y='-182.45', n=1)
    g194 = E(g141, 'g', {'clip-path': 'url(#clip_33)'})
    x195 = E(g194, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x195, 't0023', x='183.89', y='-178.73', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M366.44 376.73V62.29'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M408.58 293.57H527.64V322.651H408.58Z'})
    g196 = E(g141, 'g', {'clip-path': 'url(#clip_34)'})
    x197 = E(g196, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18.024', 'font-family': F['f02']})
    S(x197, 't0024', x='423.05 432.89109 440.89375 448.95048 456.95314 465.96513 474.0038 480.0058', y='-301.63', n=8)
    g198 = E(g141, 'g', {'clip-path': 'url(#clip_35)'})
    x199 = E(g198, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18.024', 'font-family': F['f02']})
    S(x199, 't0025', x='484.25 497.26335 506.20326', y='-301.63', n=3)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M455.58 277.06 445.2 214.08H405.13L394.75 277.06Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M455.58 277.06 445.2 214.08H405.13L394.75 277.06Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M543.05 277.06 532.67 214.08H492.6L482.22 277.06Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M543.05 277.06 532.67 214.08H492.6L482.22 277.06Z'})
    g200 = E(g141, 'g', {'clip-path': 'url(#clip_36)'})
    E(g200, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M487.08 232.92H542.16V263.88H487.08Z'})
    g201 = E(g141, 'g', {'clip-path': 'url(#clip_37)'})
    x202 = E(g201, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x202, 't0026', x='507.58', y='-245.11', n=1)
    g203 = E(g141, 'g', {'clip-path': 'url(#clip_38)'})
    x204 = E(g203, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x204, 't0027', x='504.22', y='-241.63', n=1)
    g205 = E(g141, 'g', {'clip-path': 'url(#clip_39)'})
    x206 = E(g205, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x206, 't0028', x='512.86', y='-237.91', n=1)
    g207 = E(g141, 'g', {'clip-path': 'url(#clip_40)'})
    E(g207, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M399.36 230.52H450.96V260.64H399.36Z'})
    g208 = E(g141, 'g', {'clip-path': 'url(#clip_41)'})
    E(g208, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M419.01 242.49C418.88 241.95 418.81 241.49 418.8 241.13 418.8 240.94 418.83 240.8 418.88 240.7 418.94 240.59 419.03 240.52 419.14 240.47 419.26 240.42 419.46 240.38 419.75 240.35L419.64 239.92 416.03 239.99 416.14 240.42C416.36 240.45 416.53 240.5 416.64 240.58 416.75 240.66 416.85 240.76 416.93 240.9 417 241.04 417.08 241.21 417.15 241.41 417.21 241.62 417.32 242 417.46 242.58L419.07 249.32C419.21 249.91 419.28 250.37 419.29 250.71 419.29 251 419.23 251.2 419.09 251.31 418.96 251.42 418.74 251.49 418.44 251.51L418.54 251.94 426.47 251.8 425.82 249.12 424.97 249.13C424.96 249.58 424.93 249.94 424.88 250.2 424.84 250.46 424.77 250.65 424.68 250.77 424.59 250.88 424.48 250.96 424.35 251.01 424.23 251.05 424.03 251.07 423.78 251.08L421.07 251.13 419.94 246.36 421.58 246.33C421.84 246.33 422.06 246.36 422.23 246.43 422.4 246.5 422.56 246.62 422.71 246.8 422.86 246.98 423.04 247.3 423.27 247.74L424.07 247.72 423.15 244.03 422.38 244.04C422.39 244.64 422.38 245.01 422.34 245.16 422.3 245.31 422.23 245.41 422.13 245.47 422.02 245.53 421.8 245.56 421.48 245.56L419.76 245.59Z'})
    g209 = E(g141, 'g', {'clip-path': 'url(#clip_42)'})
    E(g209, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M426.44 236.09 426.53 236.48C426.64 236.5 426.73 236.52 426.81 236.54 426.89 236.56 426.95 236.58 427.01 236.61 427.07 236.65 427.12 236.69 427.16 236.74 427.2 236.8 427.24 236.87 427.28 236.97 427.32 237.07 427.36 237.19 427.4 237.35 427.45 237.5 427.49 237.69 427.55 237.92L428.95 243.72 428.06 243.73C427.92 243.74 427.8 243.74 427.7 243.73 427.6 243.72 427.51 243.7 427.43 243.67 427.35 243.63 427.27 243.58 427.2 243.52 427.13 243.45 427.05 243.37 426.97 243.26 426.9 243.15 426.81 243.01 426.72 242.85 426.63 242.69 426.53 242.49 426.41 242.27L425.72 242.28 426.24 244.45 433.27 244.33 432.71 242.06 432.03 242.07 432.04 242.44C432.04 242.51 432.04 242.59 432.03 242.68 432.03 242.76 432.02 242.85 432.01 242.94 432 243.03 431.98 243.11 431.97 243.19 431.95 243.26 431.93 243.32 431.91 243.37 431.88 243.43 431.85 243.48 431.82 243.52 431.79 243.56 431.75 243.59 431.7 243.61 431.65 243.64 431.59 243.65 431.52 243.66 431.45 243.67 431.37 243.68 431.26 243.68L430.22 243.7 428.79 237.84C428.74 237.65 428.7 237.48 428.68 237.34 428.66 237.2 428.65 237.07 428.65 236.96 428.65 236.88 428.66 236.8 428.68 236.74 428.7 236.68 428.74 236.62 428.8 236.58 428.85 236.54 428.93 236.5 429.02 236.48 429.11 236.46 429.24 236.44 429.39 236.43L429.29 236.04Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M404.45 183.86C404.45 196.39 414.61 206.54 427.13 206.54 439.65 206.54 449.81 196.39 449.81 183.86 449.81 171.34 439.65 161.19 427.13 161.19 414.61 161.19 404.45 171.34 404.45 183.86Z'})
    g210 = E(g141, 'g', {'clip-path': 'url(#clip_43)'})
    x211 = E(g210, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x211, 't0029', x='415.42', y='-177.91', n=1)
    g212 = E(g141, 'g', {'clip-path': 'url(#clip_44)'})
    x213 = E(g212, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x213, 't0030', x='425.98', y='-174.19', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M489.95 183.86C489.95 196.39 500.11 206.54 512.63 206.54 525.16 206.54 535.31 196.39 535.31 183.86 535.31 171.34 525.16 161.19 512.63 161.19 500.11 161.19 489.95 171.34 489.95 183.86Z'})
    g214 = E(g141, 'g', {'clip-path': 'url(#clip_45)'})
    x215 = E(g214, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x215, 't0031', x='503.81', y='-181.25', n=1)
    g216 = E(g141, 'g', {'clip-path': 'url(#clip_46)'})
    x217 = E(g216, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x217, 't0032', x='502.01', y='-177.17', n=1)
    g218 = E(g141, 'g', {'clip-path': 'url(#clip_47)'})
    x219 = E(g218, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x219, 't0033', x='511.49', y='-173.45', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M412.05 123.77H444.664V154.08899H412.05Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M499.37 123.45H531.984V153.769H499.37Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M410.65 95.411C410.65 104.8 418.27 112.42 427.66 112.42 437.05 112.42 444.67 104.8 444.67 95.411 444.67 86.018 437.05 78.403 427.66 78.403 418.27 78.403 410.65 86.018 410.65 95.411Z'})
    g220 = E(g141, 'g', {'clip-path': 'url(#clip_48)'})
    x221 = E(g220, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x221, 't0034', x='415.94', y='-89.424', n=1)
    g222 = E(g141, 'g', {'clip-path': 'url(#clip_49)'})
    x223 = E(g222, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x223, 't0035', x='426.62', y='-85.704', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M499.36 93.58 452.16 93.866 452.18 96.866 499.38 96.58ZM453.64 90.857 444.67 95.411 453.69 99.857Z', 'fill': P['c06']})
    g224 = E(g141, 'g', {'clip-path': 'url(#clip_50)'})
    x225 = E(g224, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x225, 't0036', x='412.32 425.28', y='-56.112', n=2)
    g226 = E(g141, 'g', {'clip-path': 'url(#clip_51)'})
    x227 = E(g226, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x227, 't0037', x='436.34', y='-56.112', n=1)
    g228 = E(g141, 'g', {'clip-path': 'url(#clip_52)'})
    x229 = E(g228, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x229, 't0038', x='442.34 455.336 460.34 469.34 473.786 483.794 491.786 500.786 508.778 513.85409 518.8581', y='-56.112', n=11)
    g230 = E(g141, 'g', {'clip-path': 'url(#clip_53)'})
    x231 = E(g230, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x231, 't0039', x='415.03', y='-365.62', n=1)
    g232 = E(g141, 'g', {'clip-path': 'url(#clip_54)'})
    x233 = E(g232, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x233, 't0040', x='427.03 436.03 441.034', y='-365.62', n=3)
    g234 = E(g141, 'g', {'clip-path': 'url(#clip_55)'})
    x235 = E(g234, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x235, 't0041', x='446.11', y='-365.62', n=1)
    g236 = E(g141, 'g', {'clip-path': 'url(#clip_56)'})
    x237 = E(g236, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x237, 't0042', x='452.11 465.106 474.106 479.11 483.556 493.564 502.564 510.556 517.558', y='-365.62', n=9)
    g238 = E(g141, 'g', {'clip-path': 'url(#clip_57)'})
    x239 = E(g238, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x239, 't0043', x='152.18 165.176 174.176 182.24 188.23401 197.23401 202.292 210.33802', y='-365.62', n=8)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M574.08 376.73V62.29'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M615.5 293.17H734.56V322.251H615.5Z'})
    g240 = E(g141, 'g', {'clip-path': 'url(#clip_58)'})
    x241 = E(g240, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x241, 't0044', x='629.98 639.826 647.818 655.882 663.874 672.874 680.93807 686.93209', y='-301.22', n=8)
    g242 = E(g141, 'g', {'clip-path': 'url(#clip_59)'})
    x243 = E(g242, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x243, 't0045', x='691.2 704.196 713.196', y='-301.22', n=3)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M662.51 276.66 652.13 213.67H612.06L601.68 276.66Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M749.97 276.66 739.59 213.67H699.52L689.14 276.66Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M749.97 276.66 739.59 213.67H699.52L689.14 276.66Z'})
    g244 = E(g141, 'g', {'clip-path': 'url(#clip_60)'})
    E(g244, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M693.96 232.56H749.04006V263.4H693.96Z'})
    g245 = E(g141, 'g', {'clip-path': 'url(#clip_61)'})
    x246 = E(g245, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x246, 't0046', x='714.53', y='-244.7', n=1)
    g247 = E(g141, 'g', {'clip-path': 'url(#clip_62)'})
    x248 = E(g247, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x248, 't0047', x='711.17', y='-241.22', n=1)
    g249 = E(g141, 'g', {'clip-path': 'url(#clip_63)'})
    x250 = E(g249, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x250, 't0048', x='719.81', y='-237.5', n=1)
    g251 = E(g141, 'g', {'clip-path': 'url(#clip_64)'})
    E(g251, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M606.24 230.16H657.95999V260.16H606.24Z'})
    g252 = E(g141, 'g', {'clip-path': 'url(#clip_65)'})
    E(g252, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M625.93 242.09C625.8 241.54 625.73 241.09 625.73 240.72 625.72 240.54 625.75 240.4 625.81 240.3 625.86 240.19 625.95 240.12 626.07 240.07 626.18 240.02 626.38 239.98 626.67 239.95L626.57 239.52 622.95 239.58 623.06 240.01C623.28 240.04 623.45 240.1 623.56 240.18 623.68 240.25 623.77 240.36 623.85 240.5 623.93 240.64 624 240.81 624.07 241.01 624.14 241.21 624.24 241.6 624.38 242.18L625.99 248.92C626.13 249.5 626.2 249.97 626.21 250.3 626.21 250.59 626.15 250.79 626.02 250.91 625.89 251.02 625.67 251.09 625.36 251.11L625.47 251.54 633.39 251.4 632.74 248.71 631.9 248.73C631.88 249.18 631.85 249.54 631.8 249.8 631.76 250.06 631.69 250.25 631.6 250.36 631.51 250.48 631.41 250.56 631.28 250.6 631.15 250.65 630.96 250.67 630.7 250.67L627.99 250.72 626.86 245.96 628.51 245.93C628.76 245.93 628.98 245.96 629.15 246.03 629.32 246.09 629.48 246.22 629.63 246.4 629.78 246.58 629.97 246.89 630.19 247.33L630.99 247.32 630.08 243.63 629.3 243.64C629.31 244.23 629.3 244.6 629.26 244.75 629.23 244.9 629.16 245.01 629.05 245.06 628.94 245.12 628.73 245.15 628.41 245.16L626.68 245.19Z'})
    g253 = E(g141, 'g', {'clip-path': 'url(#clip_66)'})
    E(g253, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M633.36 235.68 633.45 236.07C633.56 236.1 633.66 236.12 633.73 236.14 633.81 236.16 633.88 236.18 633.93 236.21 633.99 236.24 634.04 236.29 634.08 236.34 634.12 236.4 634.16 236.47 634.2 236.57 634.25 236.66 634.29 236.79 634.33 236.94 634.37 237.1 634.42 237.29 634.47 237.51L635.88 243.32 634.99 243.33C634.84 243.33 634.72 243.33 634.63 243.33 634.53 243.32 634.44 243.3 634.35 243.26 634.27 243.23 634.19 243.18 634.12 243.11 634.05 243.05 633.98 242.96 633.9 242.85 633.82 242.74 633.74 242.61 633.65 242.45 633.56 242.28 633.45 242.09 633.33 241.87L632.64 241.88 633.16 244.05 640.19 243.92 639.63 241.66 638.95 241.67 638.96 242.04C638.96 242.11 638.96 242.18 638.96 242.27 638.95 242.36 638.94 242.45 638.93 242.54 638.92 242.63 638.91 242.71 638.89 242.78 638.87 242.86 638.86 242.92 638.84 242.97 638.81 243.03 638.78 243.08 638.74 243.12 638.71 243.16 638.67 243.19 638.62 243.21 638.57 243.23 638.52 243.25 638.45 243.26 638.38 243.27 638.29 243.27 638.18 243.28L637.15 243.29 635.72 237.44C635.66 237.24 635.63 237.08 635.61 236.94 635.59 236.8 635.57 236.67 635.57 236.56 635.57 236.47 635.59 236.4 635.61 236.34 635.63 236.27 635.66 236.22 635.72 236.18 635.77 236.13 635.85 236.1 635.94 236.08 636.04 236.05 636.16 236.04 636.31 236.02L636.21 235.63Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M611.38 183.46C611.38 195.99 621.53 206.14 634.05 206.14 646.58 206.14 656.73 195.99 656.73 183.46 656.73 170.94 646.58 160.78 634.05 160.78 621.53 160.78 611.38 170.94 611.38 183.46Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M611.38 183.46C611.38 195.99 621.53 206.14 634.05 206.14 646.58 206.14 656.73 195.99 656.73 183.46 656.73 170.94 646.58 160.78 634.05 160.78 621.53 160.78 611.38 170.94 611.38 183.46Z'})
    g254 = E(g141, 'g', {'clip-path': 'url(#clip_67)'})
    x255 = E(g254, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x255, 't0049', x='622.37', y='-177.5', n=1)
    g256 = E(g141, 'g', {'clip-path': 'url(#clip_68)'})
    x257 = E(g256, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x257, 't0050', x='632.93', y='-173.78', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M696.88 183.46C696.88 195.99 707.03 206.14 719.55 206.14 732.08 206.14 742.23 195.99 742.23 183.46 742.23 170.94 732.08 160.78 719.55 160.78 707.03 160.78 696.88 170.94 696.88 183.46Z'})
    g258 = E(g141, 'g', {'clip-path': 'url(#clip_69)'})
    x259 = E(g258, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x259, 't0051', x='710.76', y='-180.84', n=1)
    g260 = E(g141, 'g', {'clip-path': 'url(#clip_70)'})
    x261 = E(g260, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x261, 't0052', x='708.96', y='-176.76', n=1)
    g262 = E(g141, 'g', {'clip-path': 'url(#clip_71)'})
    x263 = E(g262, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x263, 't0053', x='718.44', y='-173.04', n=1)
    g264 = E(g141, 'g', {'clip-path': 'url(#clip_72)'})
    x265 = E(g264, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x265, 't0054', x='633.38 646.34', y='-56.256', n=2)
    g266 = E(g141, 'g', {'clip-path': 'url(#clip_73)'})
    x267 = E(g266, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x267, 't0055', x='657.41', y='-56.256', n=1)
    g268 = E(g141, 'g', {'clip-path': 'url(#clip_74)'})
    x269 = E(g268, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x269, 't0056', x='663.41 676.40597 681.41 690.41 694.85598 705.85397 714.85397 721.85598', y='-56.256', n=8)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M704.29 93.457 657.09 93.742 657.1 96.742 704.3 96.457ZM658.57 90.733 649.6 95.287 658.62 99.733Z', 'fill': P['c04']})
    g270 = E(g141, 'g', {'clip-path': 'url(#clip_75)'})
    x271 = E(g270, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x271, 't0057', x='599.9 609.908 618.908 623.91207 628.9701 637.0161 646.2681 650.4621 663.45809 672.45809 681.45809 689.5401 694.5441 702.62619 707.07217 717.08016 726.08016 734.12619 741.1282', y='-365.62', n=19)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M774.36 376.63V62.182'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M793.87 274.22H912.93V303.301H793.87Z'})
    g272 = E(g141, 'g', {'clip-path': 'url(#clip_76)'})
    x273 = E(g272, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x273, 't0058', x='808.37 818.216 826.208 834.27206 842.26406 851.26406 859.32809 865.3221', y='-282.26', n=8)
    g274 = E(g141, 'g', {'clip-path': 'url(#clip_77)'})
    x275 = E(g274, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x275, 't0059', x='869.59 882.586 891.586', y='-282.26', n=3)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M883.6 267.1 873.22 204.11H833.15L822.77 267.1Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M883.6 267.1 873.22 204.11H833.15L822.77 267.1Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M1088.06 267.1 1077.68 204.11H1037.61L1027.23 267.1Z'})
    g276 = E(g141, 'g', {'clip-path': 'url(#clip_78)'})
    E(g276, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M1032.12 222.96H1087.2V253.8H1032.12Z'})
    g277 = E(g141, 'g', {'clip-path': 'url(#clip_79)'})
    x278 = E(g277, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18.024', 'font-family': F['f01']})
    S(x278, 't0060', x='1052.66', y='-235.15', n=1)
    g279 = E(g141, 'g', {'clip-path': 'url(#clip_80)'})
    x280 = E(g279, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18.024', 'font-family': F['f01']})
    S(x280, 't0061', x='1049.3', y='-231.67', n=1)
    g281 = E(g141, 'g', {'clip-path': 'url(#clip_81)'})
    x282 = E(g281, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x282, 't0062', x='1057.94', y='-227.93', n=1)
    g283 = E(g141, 'g', {'clip-path': 'url(#clip_82)'})
    E(g283, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M827.4 220.56H879V250.68H827.4Z'})
    g284 = E(g141, 'g', {'clip-path': 'url(#clip_83)'})
    E(g284, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M847.02 232.53C846.89 231.98 846.82 231.52 846.82 231.16 846.81 230.98 846.84 230.84 846.9 230.73 846.95 230.63 847.04 230.55 847.16 230.5 847.27 230.46 847.47 230.42 847.76 230.39L847.66 229.96 844.04 230.02 844.15 230.45C844.37 230.48 844.54 230.54 844.65 230.61 844.76 230.69 844.86 230.8 844.94 230.94 845.02 231.08 845.09 231.25 845.16 231.45 845.23 231.65 845.33 232.04 845.47 232.62L847.08 239.36C847.22 239.94 847.29 240.4 847.3 240.74 847.3 241.03 847.24 241.23 847.11 241.34 846.97 241.46 846.76 241.53 846.45 241.55L846.56 241.98 854.48 241.84 853.83 239.15 852.98 239.17C852.97 239.62 852.94 239.98 852.89 240.24 852.85 240.5 852.78 240.69 852.69 240.8 852.6 240.92 852.5 241 852.37 241.04 852.24 241.08 852.05 241.11 851.79 241.11L849.08 241.16 847.95 236.4 849.6 236.37C849.85 236.36 850.07 236.4 850.24 236.46 850.41 236.53 850.57 236.66 850.72 236.84 850.87 237.02 851.06 237.33 851.28 237.77L852.08 237.76 851.16 234.07 850.39 234.08C850.4 234.67 850.39 235.04 850.35 235.19 850.32 235.34 850.25 235.45 850.14 235.5 850.03 235.56 849.82 235.59 849.49 235.6L847.77 235.63Z'})
    g285 = E(g141, 'g', {'clip-path': 'url(#clip_84)'})
    E(g285, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M854.45 226.12 854.54 226.51C854.65 226.54 854.74 226.56 854.82 226.58 854.9 226.59 854.97 226.62 855.02 226.65 855.08 226.68 855.13 226.72 855.17 226.78 855.21 226.83 855.25 226.91 855.29 227.01 855.33 227.1 855.38 227.23 855.42 227.38 855.46 227.53 855.51 227.72 855.56 227.95L856.97 233.75 856.08 233.77C855.93 233.77 855.81 233.77 855.71 233.76 855.62 233.76 855.53 233.74 855.44 233.7 855.36 233.67 855.28 233.62 855.21 233.55 855.14 233.49 855.06 233.4 854.99 233.29 854.91 233.18 854.83 233.05 854.74 232.88 854.64 232.72 854.54 232.53 854.42 232.3L853.73 232.32 854.25 234.49 861.28 234.36 860.72 232.1 860.04 232.11 860.05 232.48C860.05 232.54 860.05 232.62 860.04 232.71 860.04 232.8 860.03 232.89 860.02 232.98 860.01 233.06 860 233.15 859.98 233.22 859.96 233.3 859.95 233.36 859.92 233.41 859.9 233.47 859.86 233.52 859.83 233.56 859.8 233.6 859.76 233.63 859.71 233.65 859.66 233.67 859.6 233.69 859.54 233.7 859.47 233.71 859.38 233.71 859.27 233.71L858.23 233.73 856.8 227.88C856.75 227.68 856.72 227.51 856.7 227.37 856.67 227.23 856.66 227.11 856.66 227 856.66 226.91 856.67 226.84 856.7 226.77 856.72 226.71 856.75 226.66 856.81 226.61 856.86 226.57 856.94 226.54 857.03 226.51 857.13 226.49 857.25 226.47 857.4 226.46L857.3 226.07Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M832.47 173.9C832.47 186.42 842.62 196.58 855.14 196.58 867.67 196.58 877.82 186.42 877.82 173.9 877.82 161.38 867.67 151.22 855.14 151.22 842.62 151.22 832.47 161.38 832.47 173.9Z'})
    g286 = E(g141, 'g', {'clip-path': 'url(#clip_85)'})
    x287 = E(g286, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18.024', 'font-family': F['f01']})
    S(x287, 't0063', x='843.48', y='-167.95', n=1)
    g288 = E(g141, 'g', {'clip-path': 'url(#clip_86)'})
    x289 = E(g288, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.224', 'font-family': F['f01']})
    S(x289, 't0064', x='854.04', y='-164.23', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M1034.97 173.9C1034.97 186.42 1045.12 196.58 1057.64 196.58 1070.17 196.58 1080.32 186.42 1080.32 173.9 1080.32 161.38 1070.17 151.22 1057.64 151.22 1045.12 151.22 1034.97 161.38 1034.97 173.9Z'})
    g290 = E(g141, 'g', {'clip-path': 'url(#clip_87)'})
    x291 = E(g290, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x291, 't0065', x='1048.87', y='-171.29', n=1)
    g292 = E(g141, 'g', {'clip-path': 'url(#clip_88)'})
    x293 = E(g292, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18.024', 'font-family': F['f01']})
    S(x293, 't0066', x='1047.07', y='-167.21', n=1)
    g294 = E(g141, 'g', {'clip-path': 'url(#clip_89)'})
    x295 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.224', 'font-family': F['f01']})
    S(x295, 't0067', x='1056.55', y='-163.49', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M840.32 114.23H872.713V143.311H840.32Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g296 = E(g141, 'g', {'clip-path': 'url(#clip_90)'})
    x297 = E(g296, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x297, 't0068', x='850.73', y='-122.93', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M840.07 113.8H872.684V144.119H840.07Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M1044.38 113.49H1076.994V143.80899H1044.38Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M838.66 85.446C838.66 94.839 846.28 102.45 855.67 102.45 865.07 102.45 872.68 94.839 872.68 85.446 872.68 76.053 865.07 68.438 855.67 68.438 846.28 68.438 838.66 76.053 838.66 85.446Z'})
    g298 = E(g141, 'g', {'clip-path': 'url(#clip_91)'})
    x299 = E(g298, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x299, 't0069', x='844.01', y='-79.464', n=1)
    g300 = E(g141, 'g', {'clip-path': 'url(#clip_92)'})
    x301 = E(g300, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x301, 't0070', x='854.69', y='-75.744', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M1044.38 85.115C1044.38 94.326 1051.99 101.79 1061.39 101.79 1070.78 101.79 1078.4 94.326 1078.4 85.115 1078.4 75.905 1070.78 68.438 1061.39 68.438 1051.99 68.438 1044.38 75.905 1044.38 85.115Z'})
    g302 = E(g141, 'g', {'clip-path': 'url(#clip_93)'})
    x303 = E(g302, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x303, 't0071', x='1053.1', y='-79.128', n=1)
    g304 = E(g141, 'g', {'clip-path': 'url(#clip_94)'})
    x305 = E(g304, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x305, 't0072', x='1050.82', y='-79.128', n=1)
    g306 = E(g141, 'g', {'clip-path': 'url(#clip_95)'})
    x307 = E(g306, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x307, 't0073', x='1060.42', y='-75.408', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M1034.69 89.782 977.44 115.69 978.67 118.42 1035.93 92.515ZM1035.8 95.867 1042.14 88.057 1032.09 87.667Z', 'fill': P['c05']})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M937.4 205.77C937.4 218.3 947.55 228.45 960.08 228.45 972.6 228.45 982.75 218.3 982.75 205.77 982.75 193.25 972.6 183.09 960.08 183.09 947.55 183.09 937.4 193.25 937.4 205.77Z'})
    g308 = E(g141, 'g', {'clip-path': 'url(#clip_96)'})
    x309 = E(g308, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x309, 't0074', x='949.49', y='-199.82', n=1)
    g310 = E(g141, 'g', {'clip-path': 'url(#clip_97)'})
    x311 = E(g310, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x311, 't0075', x='958.97', y='-196.1', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M896.97 312.16H1016.02999V341.241H896.97Z'})
    g312 = E(g141, 'g', {'clip-path': 'url(#clip_98)'})
    x313 = E(g312, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x313, 't0076', x='912.31 922.318 927.322 936.322 945.35806 953.40408 962.40408 967.4441', y='-320.21', n=8)
    g314 = E(g141, 'g', {'clip-path': 'url(#clip_99)'})
    x315 = E(g314, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x315, 't0077', x='971.86 984.85598 993.85598', y='-320.21', n=3)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M987.32 303.68 976.94 240.69H936.87L926.49 303.68Z'})
    g316 = E(g141, 'g', {'clip-path': 'url(#clip_100)'})
    E(g316, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M931.56 257.52H982.68V286.8H931.56Z'})
    g317 = E(g141, 'g', {'clip-path': 'url(#clip_101)'})
    E(g317, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M952.07 269.01C951.95 268.46 951.89 268 951.88 267.64 951.88 267.46 951.91 267.32 951.97 267.21 952.03 267.11 952.12 267.04 952.24 266.99 952.35 266.94 952.56 266.91 952.84 266.88L952.75 266.45 949.13 266.46 949.23 266.89C949.45 266.92 949.62 266.98 949.73 267.06 949.84 267.14 949.94 267.25 950.01 267.39 950.09 267.53 950.16 267.7 950.22 267.9 950.29 268.1 950.39 268.49 950.52 269.07L952.02 275.84C952.15 276.43 952.21 276.89 952.21 277.23 952.21 277.52 952.14 277.72 952.01 277.83 951.87 277.94 951.65 278 951.35 278.02L951.45 278.45 959.37 278.44 958.77 275.75H957.92C957.9 276.2 957.86 276.55 957.81 276.81 957.76 277.08 957.69 277.26 957.6 277.38 957.51 277.49 957.4 277.57 957.27 277.61 957.14 277.65 956.95 277.67 956.69 277.67L953.99 277.68 952.94 272.9 954.58 272.89C954.84 272.89 955.05 272.93 955.22 273 955.39 273.07 955.55 273.2 955.7 273.38 955.84 273.56 956.02 273.88 956.24 274.32H957.04L956.19 270.62H955.41C955.41 271.21 955.39 271.58 955.36 271.73 955.32 271.88 955.25 271.98 955.14 272.04 955.03 272.09 954.81 272.12 954.49 272.12H952.77Z'})
    g318 = E(g141, 'g', {'clip-path': 'url(#clip_102)'})
    E(g318, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M958.6 264.72C958.61 264.2 958.75 263.83 959.01 263.6 959.27 263.36 959.67 263.25 960.22 263.25 960.5 263.25 960.75 263.28 960.97 263.36 961.2 263.43 961.39 263.53 961.54 263.67 961.7 263.81 961.82 263.98 961.9 264.17 961.98 264.37 962.02 264.59 962.02 264.84 962.02 265.01 962 265.17 961.96 265.31 961.91 265.44 961.84 265.58 961.73 265.72 961.62 265.86 961.48 266 961.3 266.14 961.11 266.28 960.89 266.44 960.62 266.61 960.35 266.77 960.11 266.94 959.91 267.11 959.71 267.27 959.55 267.44 959.41 267.62 959.28 267.8 959.18 267.99 959.11 268.18 959.05 268.37 959.01 268.58 959.01 268.8 959.01 269.16 959.09 269.49 959.23 269.78 959.37 270.08 959.57 270.33 959.84 270.54 960.1 270.75 960.42 270.92 960.8 271.03 961.17 271.15 961.59 271.21 962.05 271.21 962.46 271.21 962.85 271.17 963.23 271.11 963.6 271.05 964 270.95 964.41 270.81L964.04 269.17H963.34C963.33 269.41 963.29 269.62 963.23 269.8 963.17 269.97 963.08 270.11 962.97 270.22 962.85 270.33 962.71 270.41 962.54 270.47 962.37 270.52 962.17 270.55 961.93 270.55 961.68 270.55 961.45 270.51 961.24 270.45 961.03 270.38 960.86 270.28 960.71 270.15 960.56 270.03 960.45 269.87 960.37 269.7 960.29 269.52 960.25 269.32 960.25 269.11 960.25 268.95 960.27 268.81 960.31 268.67 960.35 268.54 960.41 268.41 960.51 268.29 960.6 268.16 960.73 268.04 960.9 267.91 961.06 267.78 961.27 267.64 961.53 267.48 961.84 267.29 962.1 267.1 962.32 266.93 962.54 266.76 962.72 266.58 962.86 266.4 963 266.21 963.1 266.02 963.17 265.81 963.23 265.6 963.26 265.37 963.26 265.11 963.26 264.73 963.19 264.39 963.04 264.08 962.89 263.77 962.68 263.51 962.41 263.28 962.14 263.06 961.81 262.89 961.43 262.77 961.05 262.64 960.62 262.58 960.16 262.58 959.76 262.58 959.33 262.62 958.88 262.69 958.42 262.75 957.98 262.85 957.53 262.98L957.91 264.72Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M944.04 145.42H976.654V175.738H944.04Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M944.04 117.05C944.04 126.26 951.65 133.73 961.05 133.73 970.44 133.73 978.06 126.26 978.06 117.05 978.06 107.84 970.44 100.38 961.05 100.38 951.65 100.38 944.04 107.84 944.04 117.05Z'})
    g319 = E(g141, 'g', {'clip-path': 'url(#clip_103)'})
    x320 = E(g319, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x320, 't0078', x='950.47', y='-111.07', n=1)
    g321 = E(g141, 'g', {'clip-path': 'url(#clip_104)'})
    x322 = E(g321, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x322, 't0079', x='960.07', y='-107.35', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M936.59 115.32 874.02 86.874 875.26 84.143 937.83 112.58ZM937.71 109.23 944.04 117.05 933.98 117.43Z', 'fill': P['c05']})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M1036.68 130.36 976.04 159.03 977.33 161.75 1037.96 133.08ZM1037.88 136.43 1044.1 128.51 1034.04 128.29Z', 'fill': P['c05']})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M936.59 158.84 873.74 130.27 874.98 127.54 937.83 156.11ZM937.71 152.76 944.04 160.58 933.98 160.95Z', 'fill': P['c05']})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M1027.29 183.39 982.12 204.41 983.39 207.13 1028.55 186.11ZM1028.46 189.46 1034.72 181.58 1024.66 181.3Z', 'fill': P['c05']})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M929.97 203.98 876.57 179.2 877.83 176.48 931.23 201.25ZM931.13 197.9 937.4 205.77 927.34 206.07Z', 'fill': P['c05']})
    g323 = E(g141, 'g', {'clip-path': 'url(#clip_105)'})
    x324 = E(g323, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x324, 't0080', x='894.36 907.35598 912.36 917.364 926.364 935.364 949.36807 957.36007 966.36007 971.3641', y='-365.86', n=10)
    g325 = E(g141, 'g', {'clip-path': 'url(#clip_106)'})
    x326 = E(g325, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x326, 't0081', x='975.84 985.848 994.848 1002.84 1009.84207', y='-365.86', n=5)
    g327 = E(g141, 'g', {'clip-path': 'url(#clip_107)'})
    x328 = E(g327, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18.024', 'font-family': F['f02']})
    S(x328, 't0082', x='906.98 916.94729 924.94998 930.0147 936.0167 944.0194 953.03146 957.5374 968.55007', y='-56.52', n=9)
    g329 = E(g141, 'g', {'clip-path': 'url(#clip_108)'})
    x330 = E(g329, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18.024', 'font-family': F['f02']})
    S(x330, 't0083', x='977.57', y='-56.52', n=1)
    g331 = E(g141, 'g', {'clip-path': 'url(#clip_109)'})
    x332 = E(g331, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18.024', 'font-family': F['f02']})
    S(x332, 't0084', x='983.57 994.58267 1003.59469 1010.606', y='-56.52', n=4)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M999.22 274.22H1118.28V303.301H999.22Z'})
    g333 = E(g141, 'g', {'clip-path': 'url(#clip_110)'})
    x334 = E(g333, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x334, 't0085', x='1013.74 1023.58609 1031.578 1039.642 1047.6339 1056.6339 1064.6979 1070.6919', y='-282.26', n=8)
    g335 = E(g141, 'g', {'clip-path': 'url(#clip_111)'})
    x336 = E(g335, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f02']})
    S(x336, 't0086', x='1074.96 1087.9559 1096.9559', y='-282.26', n=3)
    g337 = E(g141, 'g', {'clip-path': 'url(#clip_112)'})
    x338 = E(g337, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '24', 'font-family': F['f02']})
    S(x338, 't0087', x='174.67 182.662 193.31801', y='-13.776', n=3)
    g339 = E(g141, 'g', {'clip-path': 'url(#clip_113)'})
    x340 = E(g339, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '24', 'font-family': F['f02']})
    S(x340, 't0088', x='455.93 463.922 475.922', y='-14.232', n=3)
    g341 = E(g141, 'g', {'clip-path': 'url(#clip_114)'})
    x342 = E(g341, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '24', 'font-family': F['f02']})
    S(x342, 't0089', x='669.38 677.372 688.028', y='-14.688', n=3)
    g343 = E(g141, 'g', {'clip-path': 'url(#clip_115)'})
    x344 = E(g343, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '24', 'font-family': F['f02']})
    S(x344, 't0090', x='936.29 944.282 956.282', y='-13.824', n=3)
    g345 = E(g141, 'g', {'clip-path': 'url(#clip_116)'})
    E(g345, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M116.67 147.35 118.52 145.37C118.92 144.95 119.22 144.72 119.41 144.71 119.67 144.68 119.93 144.79 120.19 145.03L120.45 145.27 120.62 145.09 117.72 142.36 117.54 142.55 117.8 142.79C118.09 143.06 118.2 143.34 118.15 143.64 118.12 143.81 117.93 144.09 117.56 144.47L113.46 148.86C113.06 149.29 112.77 149.51 112.58 149.53 112.31 149.55 112.05 149.45 111.79 149.21L111.54 148.97 111.36 149.15 113.85 151.48C114.46 152.05 115 152.43 115.46 152.64 115.93 152.84 116.43 152.9 116.94 152.83 117.46 152.76 117.91 152.52 118.29 152.11 118.81 151.56 119.05 150.94 119.01 150.25 118.97 149.56 118.61 148.9 117.95 148.28 117.78 148.13 117.6 147.97 117.38 147.82 117.17 147.66 116.93 147.51 116.67 147.35ZM116.41 147.64C116.62 147.77 116.8 147.89 116.95 148 117.1 148.11 117.23 148.21 117.32 148.3 117.67 148.63 117.84 149.04 117.84 149.55 117.84 150.05 117.64 150.52 117.24 150.95 116.97 151.24 116.65 151.46 116.3 151.59 115.94 151.73 115.6 151.76 115.26 151.68 114.92 151.6 114.61 151.43 114.33 151.17 114.16 151.01 113.97 150.77 113.77 150.46ZM121.66 151.41C122.29 150.73 122.96 150.35 123.65 150.28 124.35 150.2 124.92 150.37 125.37 150.8 125.67 151.08 125.86 151.4 125.92 151.78 125.99 152.15 125.91 152.61 125.69 153.15L125.94 153.19C126.29 152.67 126.48 152.06 126.49 151.37 126.51 150.68 126.26 150.1 125.76 149.62 125.2 149.11 124.53 148.88 123.74 148.94 122.95 149.01 122.21 149.4 121.53 150.12 120.8 150.91 120.43 151.71 120.42 152.52 120.41 153.34 120.71 154.03 121.32 154.6 121.83 155.08 122.41 155.3 123.06 155.27 123.71 155.24 124.3 154.95 124.83 154.38ZM121.39 151.7 123.51 153.69C123.22 153.97 122.99 154.14 122.82 154.21 122.56 154.32 122.3 154.35 122.04 154.3 121.77 154.26 121.55 154.15 121.37 153.98 121.09 153.72 120.95 153.38 120.93 152.96 120.91 152.54 121.06 152.12 121.39 151.7ZM125.95 157.1C125.88 158.25 126.09 159.05 126.57 159.51 126.82 159.74 127.1 159.88 127.4 159.92 127.69 159.97 128.03 159.89 128.4 159.71 128.67 159.58 128.99 159.3 129.38 158.89L131.21 156.93C131.48 156.64 131.69 156.47 131.83 156.41 131.95 156.36 132.07 156.35 132.19 156.38 132.32 156.41 132.49 156.53 132.71 156.73L132.88 156.55 130.61 154.43 130.44 154.61 130.54 154.7C130.75 154.9 130.87 155.07 130.89 155.22 130.92 155.36 130.89 155.51 130.8 155.67 130.77 155.73 130.63 155.9 130.38 156.16L128.63 158.04C128.24 158.45 127.9 158.71 127.61 158.79 127.33 158.88 127.06 158.8 126.8 158.56 126.4 158.19 126.21 157.6 126.22 156.8L128.49 154.38C128.78 154.07 128.97 153.9 129.08 153.86 129.22 153.81 129.35 153.8 129.47 153.83 129.59 153.86 129.78 153.99 130.03 154.23L130.2 154.05 127.93 151.92 127.76 152.1 127.86 152.2C128.1 152.42 128.2 152.62 128.17 152.82 128.14 153.01 127.97 153.28 127.66 153.61L126.07 155.31C125.55 155.86 125.22 156.19 125.09 156.28 124.95 156.38 124.84 156.43 124.74 156.42 124.65 156.42 124.56 156.37 124.47 156.29 124.38 156.21 124.29 156.08 124.21 155.9L123.97 156.01 124.82 157.87 125.04 158.07ZM135.27 160.03C135.14 159.22 135.04 158.74 134.97 158.57 134.87 158.32 134.72 158.09 134.51 157.9 134.2 157.61 133.83 157.47 133.43 157.5 133.02 157.52 132.65 157.71 132.32 158.06 132.11 158.29 131.98 158.53 131.92 158.78 131.85 159.14 131.89 159.58 132.04 160.09 132.19 160.61 132.52 161.38 133.04 162.4L132.87 162.58C132.45 163.04 132.08 163.29 131.78 163.32 131.47 163.36 131.18 163.24 130.9 162.98 130.69 162.79 130.58 162.58 130.56 162.35 130.54 162.11 130.6 161.92 130.74 161.78L131.02 161.5C131.16 161.34 131.23 161.19 131.23 161.03 131.23 160.87 131.17 160.74 131.04 160.62 130.92 160.5 130.78 160.45 130.62 160.46 130.46 160.48 130.31 160.56 130.17 160.71 129.9 161 129.8 161.4 129.87 161.91 129.94 162.43 130.24 162.93 130.77 163.43 131.17 163.81 131.57 164.06 131.96 164.16 132.25 164.24 132.55 164.22 132.85 164.08 133.05 164 133.35 163.73 133.77 163.29L135.22 161.73C135.63 161.29 135.89 161.03 136 160.95 136.11 160.87 136.2 160.83 136.27 160.83 136.34 160.83 136.4 160.86 136.45 160.9 136.5 160.95 136.54 161.01 136.55 161.07 136.58 161.18 136.6 161.43 136.62 161.82L136.88 161.54C136.97 160.68 136.85 160.1 136.51 159.78 136.35 159.63 136.16 159.56 135.96 159.59 135.76 159.61 135.53 159.76 135.27 160.03ZM134.96 160.35 133.33 162.1C133.01 161.43 132.82 160.98 132.75 160.76 132.62 160.37 132.58 160.04 132.62 159.77 132.65 159.5 132.76 159.28 132.94 159.09 133.16 158.85 133.42 158.71 133.71 158.69 134 158.66 134.24 158.74 134.43 158.91 134.68 159.15 134.86 159.63 134.96 160.35ZM132.76 169.79 138.45 163.71C138.72 163.42 138.92 163.25 139.05 163.2 139.18 163.14 139.31 163.13 139.44 163.17 139.57 163.2 139.76 163.33 139.99 163.55L140.16 163.37 137.91 161.26 137.75 161.44C137.96 161.64 138.08 161.8 138.12 161.91 138.15 162.03 138.14 162.16 138.09 162.3 138.04 162.44 137.89 162.65 137.62 162.93L133.72 167.1C133.24 167.61 132.93 167.92 132.8 168.02 132.66 168.11 132.55 168.16 132.46 168.16 132.36 168.15 132.28 168.11 132.2 168.04 132.11 167.95 132.03 167.82 131.94 167.65L131.69 167.74 132.53 169.58ZM136.37 171.24 137.78 169.74 138.85 170.74 139.18 170.39 138.1 169.39 140.89 166.41C141.16 166.11 141.39 165.95 141.58 165.93 141.76 165.91 141.92 165.96 142.05 166.08 142.16 166.19 142.23 166.32 142.27 166.48 142.31 166.65 142.3 166.83 142.23 167.01L142.43 167.19C142.62 166.76 142.68 166.36 142.62 165.99 142.56 165.63 142.42 165.34 142.19 165.13 142.04 164.98 141.85 164.89 141.62 164.83 141.4 164.78 141.17 164.8 140.96 164.89 140.74 164.99 140.47 165.2 140.16 165.53L137.28 168.61 136.55 167.93 136.4 168.1C136.51 168.34 136.58 168.64 136.61 169 136.64 169.35 136.62 169.72 136.54 170.1 136.5 170.3 136.39 170.63 136.21 171.1ZM139.08 170.95 141.21 172.95 141.39 172.77 141.28 172.67C141.13 172.53 141.05 172.39 141.04 172.25 141.02 172.12 141.06 172 141.15 171.91 141.27 171.78 141.5 171.65 141.82 171.52L145.1 170.25 143.76 173.75C143.69 173.94 143.59 174.1 143.46 174.23 143.41 174.29 143.35 174.32 143.3 174.33 143.24 174.34 143.17 174.33 143.09 174.3 143.02 174.27 142.91 174.19 142.76 174.05L142.59 174.24 144.08 175.64 144.25 175.45C144.14 175.32 144.07 175.21 144.04 175.1 144.02 175 144.01 174.86 144.04 174.67 144.05 174.6 144.11 174.42 144.23 174.13L146.64 167.81C146.87 167.19 146.95 166.64 146.87 166.14 146.79 165.64 146.62 165.26 146.35 165.01 146.15 164.82 145.94 164.73 145.7 164.72 145.47 164.72 145.29 164.79 145.15 164.93 145.02 165.08 144.96 165.23 144.97 165.4 144.98 165.57 145.07 165.73 145.23 165.88 145.34 165.99 145.52 166.09 145.78 166.19 145.96 166.27 146.07 166.32 146.1 166.35 146.2 166.45 146.26 166.6 146.28 166.82 146.31 167.03 146.24 167.34 146.08 167.75L145.66 168.85 140.78 170.77C140.63 170.83 140.43 170.88 140.18 170.93 139.98 170.97 139.84 170.98 139.75 170.97 139.62 170.95 139.46 170.89 139.25 170.77Z'})
    g346 = E(g141, 'g', {'clip-path': 'url(#clip_117)'})
    E(g346, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M125.55 108.95 130.38 108.8C131.18 108.77 131.79 108.82 132.22 108.95 132.65 109.07 133.02 109.26 133.33 109.51L133.5 109.32 130.27 106.3 130.1 106.49C130.29 106.67 130.4 106.83 130.43 106.98 130.45 107.12 130.42 107.23 130.35 107.31 130.27 107.39 130.19 107.45 130.1 107.48 130.01 107.52 129.79 107.54 129.46 107.55L124.94 107.67 126.99 105.48C127.31 105.14 127.55 104.93 127.69 104.86 127.8 104.81 127.94 104.81 128.1 104.85 128.32 104.9 128.51 105 128.67 105.15L128.9 105.37 129.08 105.18 126.18 102.47 126.01 102.66 126.25 102.88C126.53 103.15 126.66 103.42 126.63 103.7 126.61 103.88 126.41 104.18 126.03 104.58L121.93 108.97C121.6 109.31 121.37 109.52 121.22 109.59 121.11 109.64 120.98 109.65 120.82 109.61 120.6 109.56 120.4 109.45 120.24 109.3L120 109.08 119.83 109.26 122.72 111.97 122.9 111.78 122.67 111.57C122.51 111.42 122.39 111.24 122.32 111.03 122.27 110.88 122.27 110.73 122.33 110.59 122.39 110.44 122.58 110.2 122.89 109.87L124.83 107.79C124.84 107.92 124.87 108.34 124.92 109.07 125.06 110.9 125.1 112.07 125.02 112.57 124.98 112.79 124.92 112.94 124.83 113.04 124.75 113.12 124.66 113.16 124.53 113.15 124.41 113.14 124.26 113.06 124.09 112.9L123.94 112.76 123.77 112.94 126.26 115.28 126.43 115.09C126.29 114.95 126.17 114.81 126.09 114.66 126 114.51 125.92 114.3 125.85 114.03 125.77 113.76 125.72 113.4 125.68 112.92 125.67 112.79 125.65 112.13 125.62 110.95ZM137.49 116.58 137.69 116.7 138.83 114.31 133.58 109.39 133.4 109.58 133.66 109.82C133.95 110.09 134.06 110.37 134.01 110.68 133.98 110.85 133.79 111.13 133.43 111.51L129.33 115.89C128.93 116.32 128.64 116.54 128.44 116.56 128.17 116.58 127.91 116.48 127.65 116.24L127.4 116 127.23 116.18 130.3 119.06 130.47 118.87C130.11 118.54 129.89 118.27 129.81 118.06 129.73 117.86 129.71 117.68 129.76 117.52 129.81 117.36 130.02 117.08 130.4 116.68L134.39 112.41C134.65 112.14 134.85 111.97 135 111.92 135.11 111.89 135.22 111.89 135.33 111.94 135.45 111.98 135.72 112.21 136.16 112.62L136.65 113.08C137.17 113.57 137.5 113.95 137.64 114.22 137.78 114.5 137.85 114.81 137.84 115.17 137.83 115.53 137.71 116 137.49 116.58Z'})
    g347 = E(g141, 'g', {'clip-path': 'url(#clip_118)'})
    E(g347, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M137.5 118.09 140.09 120.51 140.8 119.76 138.21 117.34Z'})
    g348 = E(g141, 'g', {'clip-path': 'url(#clip_119)'})
    E(g348, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M143.19 118.39 143.01 118.57 143.27 118.81C143.56 119.08 143.67 119.36 143.62 119.66 143.59 119.84 143.4 120.12 143.04 120.5L138.93 124.89C138.54 125.31 138.24 125.53 138.05 125.55 137.78 125.58 137.52 125.47 137.26 125.23L137.01 124.99 136.83 125.17 139.6 127.76C140.61 128.71 141.49 129.32 142.24 129.58 142.98 129.84 143.76 129.86 144.59 129.62 145.41 129.39 146.16 128.92 146.82 128.21 147.7 127.27 148.15 126.21 148.17 125.04 148.19 123.73 147.54 122.46 146.22 121.22ZM144.66 120.69C145.18 120.99 145.57 121.28 145.86 121.55 146.64 122.27 147.02 123.14 147.03 124.17 147.03 125.19 146.59 126.16 145.72 127.1 144.84 128.03 143.9 128.53 142.88 128.6 141.86 128.66 140.95 128.32 140.15 127.57 139.85 127.28 139.56 126.92 139.26 126.46ZM145.2 133.62C145.34 133.75 145.5 133.81 145.69 133.81 145.88 133.8 146.04 133.73 146.18 133.59 146.31 133.45 146.37 133.28 146.37 133.09 146.36 132.9 146.29 132.73 146.15 132.6 146.01 132.47 145.84 132.41 145.65 132.42 145.45 132.42 145.29 132.49 145.16 132.64 145.03 132.78 144.97 132.94 144.97 133.13 144.98 133.32 145.05 133.48 145.2 133.62ZM147.86 131.61 151.3 127.93C151.57 127.64 151.77 127.47 151.9 127.41 152.03 127.35 152.16 127.34 152.29 127.37 152.41 127.4 152.58 127.52 152.8 127.72L152.97 127.54 150.74 125.46 150.57 125.64C150.8 125.85 150.93 126.01 150.96 126.12 151 126.24 150.99 126.37 150.94 126.51 150.9 126.65 150.74 126.86 150.47 127.15L148.82 128.91C148.35 129.41 148.04 129.72 147.87 129.84 147.75 129.92 147.64 129.96 147.55 129.96 147.46 129.95 147.37 129.91 147.29 129.83 147.19 129.74 147.1 129.61 147.02 129.44L146.78 129.55 147.64 131.4ZM149.06 132.48 151.21 134.5 151.39 134.31 151.25 134.18C151.12 134.06 151.05 133.94 151.04 133.81 151.03 133.68 151.08 133.56 151.18 133.46 151.28 133.34 151.45 133.23 151.67 133.14L155.11 131.6 153.72 135.24C153.62 135.49 153.52 135.67 153.43 135.77 153.39 135.82 153.34 135.84 153.29 135.85 153.2 135.86 153.12 135.85 153.05 135.82 152.98 135.78 152.85 135.68 152.68 135.52L152.51 135.71 154 137.11 154.18 136.92C154.01 136.75 153.93 136.6 153.91 136.48 153.89 136.27 153.94 136.01 154.07 135.68L156.12 130.23 155.92 130.04 150.66 132.37C150.42 132.48 150.23 132.55 150.09 132.56 149.95 132.58 149.8 132.57 149.65 132.52 149.56 132.5 149.42 132.42 149.23 132.29ZM165.01 142.32 165.2 142.44 166.35 140.06 161.09 135.14 160.92 135.33 161.17 135.56C161.46 135.83 161.58 136.12 161.53 136.42 161.5 136.59 161.3 136.87 160.94 137.26L156.84 141.64C156.44 142.06 156.15 142.29 155.95 142.3 155.69 142.33 155.42 142.22 155.17 141.98L154.91 141.74 154.74 141.93 157.81 144.8 157.99 144.62C157.62 144.28 157.4 144.01 157.32 143.81 157.24 143.6 157.23 143.42 157.27 143.27 157.32 143.11 157.53 142.83 157.91 142.42L161.9 138.16C162.16 137.88 162.36 137.72 162.51 137.66 162.62 137.63 162.73 137.64 162.84 137.68 162.96 137.73 163.23 137.95 163.67 138.36L164.17 138.83C164.69 139.31 165.02 139.69 165.16 139.97 165.29 140.24 165.36 140.56 165.35 140.91 165.34 141.27 165.23 141.74 165.01 142.32ZM165.25 147.89C165.95 148.54 166.75 148.8 167.66 148.66 168.44 148.55 169.11 148.2 169.65 147.61 170.04 147.2 170.33 146.69 170.52 146.09 170.72 145.48 170.75 144.91 170.6 144.38 170.45 143.84 170.17 143.37 169.75 142.98 169.05 142.33 168.25 142.09 167.33 142.26 166.55 142.4 165.89 142.76 165.35 143.34 164.96 143.76 164.67 144.28 164.49 144.89 164.31 145.5 164.3 146.06 164.45 146.58 164.6 147.1 164.87 147.53 165.25 147.89ZM165.4 147.42C165.22 147.25 165.1 147.03 165.02 146.76 164.94 146.49 164.96 146.17 165.1 145.8 165.24 145.44 165.5 145.05 165.89 144.63 166.51 143.96 167.18 143.51 167.9 143.28 168.62 143.04 169.19 143.13 169.63 143.53 169.95 143.84 170.09 144.22 170.05 144.68 170.01 145.15 169.69 145.7 169.08 146.35 168.32 147.17 167.54 147.65 166.76 147.79 166.22 147.88 165.77 147.76 165.4 147.42ZM171.14 153.4 172.6 151.84 172.44 151.68C171.85 152.06 171.38 152.24 171.01 152.23 170.65 152.22 170.31 152.07 170.01 151.78 169.77 151.57 169.64 151.33 169.62 151.07 169.59 150.81 169.64 150.61 169.78 150.46 169.96 150.27 170.16 150.16 170.39 150.13 170.63 150.09 170.97 150.14 171.43 150.28L172.5 150.61C173.48 150.91 174.23 150.8 174.73 150.25 175.12 149.84 175.28 149.35 175.2 148.8 175.13 148.25 174.9 147.8 174.5 147.43 174.22 147.17 173.86 146.92 173.4 146.68 173.26 146.61 173.16 146.54 173.09 146.48 173.01 146.41 172.99 146.31 173.03 146.18L172.86 146.02 171.33 147.66 171.5 147.82C172.03 147.44 172.53 147.25 173.02 147.26 173.51 147.27 173.91 147.43 174.24 147.73 174.47 147.95 174.59 148.19 174.61 148.46 174.63 148.74 174.55 148.97 174.37 149.16 174.16 149.39 173.9 149.5 173.59 149.51 173.28 149.51 172.77 149.41 172.06 149.2 171.35 148.99 170.83 148.91 170.5 148.96 170.17 149.01 169.87 149.18 169.6 149.47 169.25 149.85 169.08 150.28 169.1 150.78 169.12 151.27 169.34 151.71 169.75 152.1 169.93 152.27 170.19 152.43 170.51 152.6 170.73 152.71 170.87 152.79 170.93 152.84 170.98 152.89 171.01 152.94 171.02 152.99 171.03 153.04 171.01 153.13 170.98 153.25ZM175.17 157.17 176.63 155.61 176.47 155.46C175.88 155.83 175.41 156.01 175.04 156 174.68 155.99 174.34 155.84 174.04 155.56 173.8 155.34 173.67 155.1 173.65 154.84 173.62 154.58 173.67 154.38 173.81 154.23 173.99 154.04 174.19 153.93 174.42 153.9 174.66 153.86 175 153.91 175.46 154.05L176.53 154.38C177.51 154.69 178.26 154.57 178.76 154.03 179.16 153.61 179.31 153.13 179.24 152.58 179.16 152.02 178.93 151.57 178.54 151.2 178.25 150.94 177.89 150.69 177.43 150.45 177.29 150.38 177.19 150.31 177.12 150.25 177.04 150.18 177.02 150.08 177.06 149.95L176.89 149.8 175.36 151.43 175.53 151.59C176.06 151.21 176.56 151.02 177.05 151.03 177.54 151.04 177.94 151.2 178.27 151.51 178.5 151.72 178.62 151.96 178.64 152.24 178.66 152.51 178.58 152.74 178.4 152.93 178.19 153.16 177.93 153.28 177.62 153.28 177.31 153.29 176.8 153.18 176.09 152.97 175.38 152.76 174.86 152.68 174.53 152.73 174.2 152.78 173.9 152.95 173.63 153.24 173.28 153.62 173.11 154.05 173.13 154.55 173.16 155.05 173.37 155.49 173.78 155.87 173.96 156.04 174.22 156.2 174.55 156.37 174.76 156.48 174.9 156.56 174.96 156.61 175.01 156.66 175.04 156.71 175.05 156.76 175.06 156.82 175.04 156.9 175.01 157.02Z'})
    g349 = E(g141, 'g', {'clip-path': 'url(#clip_120)'})
    x350 = E(g349, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '14.04', 'font-family': F['f02']})
    S(x350, 't0091', x='162.82 171.34229 178.4044 181.75997 190.28224 197.34436 202.84804', y='-67.584', n=7)
    g351 = E(g141, 'g', {'clip-path': 'url(#clip_121)'})
    E(g351, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M218.2 138.57 218.33 138.39 216.05 137.05 210.71 141.87 210.88 142.06 211.14 141.83C211.43 141.56 211.73 141.47 212.02 141.54 212.19 141.59 212.46 141.81 212.81 142.2L216.83 146.65C217.22 147.08 217.42 147.4 217.42 147.59 217.42 147.86 217.29 148.11 217.03 148.35L216.77 148.58 216.94 148.77 220.07 145.95 219.9 145.76C219.53 146.09 219.25 146.29 219.03 146.35 218.82 146.42 218.64 146.42 218.49 146.36 218.34 146.3 218.07 146.06 217.7 145.65L213.79 141.32C213.53 141.04 213.39 140.82 213.35 140.67 213.32 140.56 213.34 140.45 213.39 140.34 213.45 140.23 213.69 139.97 214.14 139.57L214.64 139.12C215.17 138.64 215.58 138.34 215.86 138.23 216.15 138.11 216.47 138.07 216.82 138.11 217.18 138.15 217.64 138.3 218.2 138.57ZM223.67 141.47 226.09 140.77 226.25 140.62 220.99 134.79C220.64 134.41 220.44 134.15 220.39 134.03 220.33 133.9 220.34 133.77 220.39 133.63 220.45 133.48 220.63 133.27 220.93 132.98L220.76 132.79 218.17 135.14 218.34 135.32C218.67 135.04 218.91 134.87 219.05 134.84 219.19 134.8 219.31 134.81 219.42 134.86 219.54 134.91 219.78 135.14 220.15 135.55L223.52 139.28C223.97 139.78 224.24 140.12 224.34 140.29 224.41 140.42 224.44 140.54 224.42 140.64 224.41 140.75 224.36 140.85 224.27 140.93 224.14 141.04 223.92 141.14 223.6 141.24ZM232.27 125.86 232.4 125.68 230.12 124.34 224.78 129.16 224.95 129.35 225.21 129.12C225.5 128.85 225.8 128.76 226.09 128.84 226.26 128.88 226.53 129.1 226.88 129.49L230.9 133.94C231.29 134.37 231.49 134.69 231.49 134.88 231.49 135.15 231.36 135.4 231.1 135.64L230.84 135.87 231.01 136.06 234.14 133.24 233.97 133.05C233.6 133.39 233.32 133.58 233.1 133.65 232.89 133.71 232.71 133.71 232.56 133.65 232.41 133.59 232.14 133.35 231.77 132.94L227.86 128.61C227.6 128.33 227.46 128.11 227.42 127.96 227.39 127.85 227.41 127.74 227.46 127.63 227.52 127.52 227.76 127.26 228.21 126.86L228.71 126.41C229.24 125.93 229.65 125.63 229.93 125.52 230.22 125.4 230.54 125.36 230.89 125.4 231.25 125.44 231.71 125.6 232.27 125.86ZM237.83 126.08C238.54 125.45 238.86 124.67 238.81 123.75 238.76 122.96 238.46 122.27 237.93 121.68 237.55 121.26 237.07 120.93 236.48 120.68 235.9 120.43 235.33 120.36 234.78 120.46 234.24 120.56 233.75 120.81 233.32 121.2 232.61 121.83 232.31 122.61 232.4 123.55 232.48 124.33 232.78 125.02 233.31 125.61 233.7 126.03 234.19 126.36 234.78 126.59 235.37 126.82 235.93 126.88 236.46 126.77 236.99 126.66 237.45 126.43 237.83 126.08ZM237.38 125.9C237.2 126.06 236.97 126.17 236.69 126.23 236.41 126.28 236.1 126.23 235.74 126.06 235.39 125.89 235.02 125.6 234.64 125.18 234.03 124.5 233.64 123.79 233.46 123.06 233.29 122.32 233.42 121.76 233.86 121.36 234.19 121.06 234.58 120.95 235.04 121.03 235.5 121.11 236.03 121.48 236.63 122.14 237.37 122.97 237.78 123.78 237.86 124.58 237.91 125.12 237.75 125.56 237.38 125.9ZM243.82 120.68 242.39 119.09 242.22 119.24C242.54 119.86 242.68 120.34 242.64 120.71 242.6 121.07 242.43 121.39 242.11 121.67 241.88 121.89 241.63 122 241.37 122 241.11 122.01 240.91 121.94 240.77 121.78 240.6 121.59 240.51 121.38 240.5 121.15 240.48 120.91 240.56 120.57 240.74 120.13L241.15 119.09C241.54 118.14 241.48 117.38 240.99 116.83 240.6 116.41 240.14 116.21 239.58 116.24 239.03 116.27 238.55 116.47 238.15 116.83 237.87 117.08 237.59 117.43 237.31 117.86 237.23 118 237.16 118.1 237.09 118.16 237.01 118.23 236.91 118.24 236.78 118.19L236.61 118.34 238.12 120.01 238.29 119.86C237.95 119.3 237.81 118.77 237.86 118.29 237.91 117.81 238.1 117.42 238.43 117.12 238.67 116.91 238.92 116.8 239.19 116.81 239.46 116.81 239.69 116.91 239.86 117.1 240.07 117.34 240.17 117.61 240.15 117.92 240.13 118.22 239.98 118.72 239.71 119.41 239.44 120.1 239.32 120.61 239.34 120.94 239.36 121.28 239.51 121.59 239.77 121.88 240.12 122.27 240.54 122.47 241.04 122.49 241.53 122.51 241.99 122.33 242.41 121.95 242.59 121.79 242.78 121.55 242.97 121.24 243.09 121.03 243.19 120.9 243.24 120.85 243.3 120.8 243.35 120.77 243.4 120.77 243.46 120.76 243.54 120.78 243.65 120.83ZM247.92 116.98 246.48 115.39 246.32 115.54C246.64 116.16 246.78 116.64 246.74 117.01 246.7 117.37 246.52 117.69 246.21 117.97 245.97 118.19 245.73 118.3 245.47 118.3 245.21 118.31 245.01 118.24 244.87 118.08 244.7 117.89 244.61 117.68 244.59 117.45 244.57 117.21 244.65 116.87 244.83 116.43L245.25 115.39C245.64 114.44 245.58 113.68 245.08 113.13 244.7 112.71 244.23 112.51 243.68 112.54 243.12 112.57 242.65 112.77 242.25 113.13 241.96 113.38 241.68 113.73 241.41 114.16 241.33 114.3 241.25 114.4 241.18 114.46 241.1 114.53 241 114.54 240.88 114.49L240.71 114.64 242.21 116.31 242.38 116.16C242.05 115.6 241.91 115.07 241.96 114.59 242.01 114.11 242.2 113.72 242.53 113.42 242.76 113.21 243.02 113.1 243.29 113.11 243.56 113.11 243.78 113.21 243.96 113.4 244.17 113.64 244.26 113.91 244.24 114.22 244.22 114.52 244.08 115.02 243.81 115.71 243.54 116.4 243.41 116.91 243.44 117.24 243.46 117.58 243.6 117.89 243.87 118.18 244.22 118.57 244.64 118.77 245.13 118.79 245.63 118.81 246.09 118.63 246.5 118.25 246.69 118.09 246.87 117.85 247.06 117.54 247.19 117.33 247.28 117.2 247.34 117.15 247.39 117.1 247.45 117.07 247.5 117.07 247.55 117.06 247.63 117.08 247.75 117.13Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M499.37 95.08C499.37 104.29 506.98 111.76 516.37 111.76 525.77 111.76 533.38 104.29 533.38 95.08 533.38 85.87 525.77 78.403 516.37 78.403 506.98 78.403 499.37 85.87 499.37 95.08Z'})
    g352 = E(g141, 'g', {'clip-path': 'url(#clip_122)'})
    x353 = E(g352, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x353, 't0092', x='508.03', y='-89.088', n=1)
    g354 = E(g141, 'g', {'clip-path': 'url(#clip_123)'})
    x355 = E(g354, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x355, 't0093', x='505.75', y='-89.088', n=1)
    g356 = E(g141, 'g', {'clip-path': 'url(#clip_124)'})
    x357 = E(g356, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x357, 't0094', x='515.35', y='-85.368', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M616.98 123.64H649.594V153.95801H616.98Z'})
    g358 = E(g141, 'g', {'clip-path': 'url(#clip_125)'})
    E(g358, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M616.92 123.72H649.92V153.48H616.92Z'})
    g359 = E(g141, 'g', {'clip-path': 'url(#clip_126)'})
    E(g359, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M634.12 132.86 634.22 133.28C634.57 133.31 634.83 133.44 635 133.68 635.18 133.91 635.27 134.33 635.28 134.94 635.28 135.16 635.28 135.41 635.26 135.68L635.22 136.82 631.36 136.89 630.86 136.03C630.62 135.63 630.45 135.29 630.34 135 630.23 134.71 630.17 134.46 630.17 134.23 630.16 133.74 630.45 133.44 631.04 133.34L630.94 132.91 627.34 132.97 627.45 133.4C627.63 133.42 627.8 133.49 627.96 133.61 628.13 133.73 628.3 133.9 628.49 134.14 628.67 134.38 628.93 134.78 629.27 135.34L635.07 144.98 636.4 144.96 636.86 135.15C636.89 134.68 636.93 134.32 637 134.06 637.07 133.8 637.18 133.6 637.3 133.47 637.43 133.34 637.63 133.26 637.88 133.22L637.77 132.79ZM631.76 137.64 635.2 137.58 635.1 140.42C635.09 140.8 635.08 141.29 635.08 141.87 635.08 142.45 635.08 142.87 635.09 143.12L634.99 143.13Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M704.3 123.33H736.914V153.649H704.3Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M615.58 95.287C615.58 104.68 623.19 112.3 632.59 112.3 641.98 112.3 649.6 104.68 649.6 95.287 649.6 85.894 641.98 78.279 632.59 78.279 623.19 78.279 615.58 85.894 615.58 95.287Z'})
    g360 = E(g141, 'g', {'clip-path': 'url(#clip_127)'})
    x361 = E(g360, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x361, 't0095', x='620.88', y='-89.304', n=1)
    g362 = E(g141, 'g', {'clip-path': 'url(#clip_128)'})
    x363 = E(g362, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x363, 't0096', x='631.56', y='-85.584', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M704.29 94.957C704.29 104.17 711.91 111.63 721.3 111.63 730.7 111.63 738.31 104.17 738.31 94.957 738.31 85.746 730.7 78.279 721.3 78.279 711.91 78.279 704.29 85.746 704.29 94.957Z'})
    g364 = E(g141, 'g', {'clip-path': 'url(#clip_129)'})
    x365 = E(g364, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x365, 't0097', x='712.97', y='-88.968', n=1)
    g366 = E(g141, 'g', {'clip-path': 'url(#clip_130)'})
    x367 = E(g366, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '18', 'font-family': F['f01']})
    S(x367, 't0098', x='710.69', y='-88.968', n=1)
    g368 = E(g141, 'g', {'clip-path': 'url(#clip_131)'})
    x369 = E(g368, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3213 0 -0 .3213 -.64499667 123.763)', 'font-size': '13.2', 'font-family': F['f01']})
    S(x369, 't0099', x='720.29', y='-85.248', n=1)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M58.767 113.24H91.381V143.55899H58.767Z'})
    g370 = E(g141, 'g', {'clip-path': 'url(#clip_132)'})
    E(g370, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M58.68 113.28H91.68V143.04H58.68Z'})
    g371 = E(g141, 'g', {'clip-path': 'url(#clip_133)'})
    E(g371, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M75.902 122.45 76.006 122.88C76.353 122.91 76.613 123.04 76.787 123.27 76.961 123.51 77.053 123.93 77.064 124.53 77.068 124.76 77.063 125.01 77.05 125.28L77.009 126.42 73.142 126.48 72.644 125.63C72.408 125.23 72.235 124.89 72.125 124.6 72.014 124.31 71.957 124.05 71.953 123.83 71.944 123.34 72.235 123.04 72.825 122.94L72.721 122.51 69.127 122.57 69.231 123C69.413 123.02 69.586 123.09 69.749 123.21 69.912 123.32 70.087 123.5 70.272 123.74 70.458 123.98 70.72 124.38 71.058 124.94L76.861 134.58 78.188 134.55 78.65 124.74C78.671 124.28 78.717 123.92 78.789 123.66 78.86 123.39 78.961 123.2 79.091 123.07 79.22 122.94 79.411 122.86 79.662 122.82L79.558 122.39ZM73.551 127.24 76.987 127.18 76.887 130.01C76.876 130.4 76.87 130.88 76.868 131.46 76.866 132.04 76.868 132.46 76.872 132.72H76.776Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M169.34 213.28H201.954V243.59799H169.34Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M278.52 113.23H311.13398V143.548H278.52Z'})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M26.644 204.36V192.36H23.644V204.36ZM26.644 183.36V171.36H23.644V183.36ZM26.644 162.36V150.36H23.644V162.36ZM26.644 141.36V129.36H23.644V141.36ZM26.644 120.36V108.36H23.644V120.36ZM20.644 202.86 25.144 211.86 29.644 202.86Z', 'fill': P['c04']})
    g372 = E(g141, 'g', {'clip-path': 'url(#clip_134)'})
    x373 = E(g372, 'text', {'xml:space': 'preserve', 'transform': 'matrix(-.0000000141372 -.3213 .3213 -.0000000141372 -.64499667 123.763)', 'font-size': '14.04', 'font-family': F['f02']})
    S(x373, 't0100', x='128.81 138.89072 143.56604 149.7998', y='17.256007', n=4)
    S(x373, 't0101', x='156.87598 160.82122 167.05498 174.13115', y='17.256009', n=4)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M40.396 204.84V192.84H37.396V204.84ZM40.396 183.84V171.84H37.396V183.84ZM40.396 162.84V150.84H37.396V162.84ZM40.396 141.84V129.84H37.396V141.84ZM40.396 120.84V108.84H37.396V120.84ZM34.396 203.34 38.896 212.34 43.396 203.34Z', 'fill': P['c06']})
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M223.11 304.66V292.66H220.11V304.66ZM223.11 283.66V271.66H220.11V283.66ZM223.11 262.66V250.66H220.11V262.66ZM223.11 241.66V229.66H220.11V241.66ZM223.11 220.66V215.07H220.11V220.66ZM217.11 303.16 221.61 312.16 226.11 303.16Z', 'fill': P['c05']})
    g374 = E(g141, 'g', {'clip-path': 'url(#clip_135)'})
    x375 = E(g374, 'text', {'xml:space': 'preserve', 'transform': 'matrix(-.0000000141372 -.3213 .3213 -.0000000141372 -.64499667 123.763)', 'font-size': '14.04', 'font-family': F['f02']})
    S(x375, 't0102', x='240.54999 250.6307 255.30603 261.5398 268.61595 272.56117 278.79493 285.87107', y='236.98001', n=8)
    E(g141, 'path', {'transform': 'matrix(.3213,0,0,-.3213,-.64499667,123.763)', 'd': 'M332.24 204.19V192.19H329.24V204.19ZM332.24 183.19V171.19H329.24V183.19ZM332.24 162.19V150.19H329.24V162.19ZM332.24 141.19V129.19H329.24V141.19ZM332.24 120.19V114.59H329.24V120.19ZM326.24 202.69 330.74 211.69 335.24 202.69Z', 'fill': P['c05']})
    g376 = E(g141, 'g', {'clip-path': 'url(#clip_136)'})
    x377 = E(g376, 'text', {'xml:space': 'preserve', 'transform': 'matrix(-.0000000141372 -.3213 .3213 -.0000000141372 -.64499667 123.763)', 'font-size': '14.04', 'font-family': F['f02']})
    S(x377, 't0103', x='137.56999 147.65071 152.32604 158.5598 165.63597 169.5812 175.81497 182.89115', y='345.77', n=8)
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
