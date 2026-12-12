"""Dựng lại hình icml26-0011_fig1 dưới dạng SVG có thể chỉnh sửa.

CAT-Q: Cost-efficient and Accurate Ternary Quantization for LLMs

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
    'width': '438.72',
    'height': '134.40003',
    'viewBox': '0 0 438.72 134.40003',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#000000',
    'c03': '#ff0000',
    'c04': '#0996ff',
}
P = PALETTE

FONTS = {
    'f01': "'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: Cambria Math, sans-serif
    'f02': "'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: Times New Roman, 'Times New Roman', Times, serif
    'f03': "SimSun, 'Sim Sun', 'Songti SC', 'Noto Serif CJK SC', serif",  # PDF gốc: SimSun, sans-serif
}
F = FONTS

LABELS = {
    't0001': '𝐓',
    't0002': 'Ternary ',
    't0003': 'weights',
    't0004': 'Learnable',
    't0005': 'factors',
    't0006': '𝛿',
    't0007': '𝜇',
    't0008': '𝛿',
    't0009': '𝛼',
    't0010': '𝛿',
    't0011': 'Δ',
    't0012': 'Statistics',
    't0013': '-',
    't0014': 'based',
    't0015': 'priors',
    't0016': '𝜇',
    't0017': '0',
    't0018': '𝛼',
    't0019': '0',
    't0020': 'Δ',
    't0021': '0',
    't0022': 'Learnable ',
    't0023': 'modulation',
    't0024': '𝜇',
    't0025': '=',
    't0026': '𝜇',
    't0027': '0',
    't0028': '+',
    't0029': '𝛿',
    't0030': '𝜇',
    't0031': '𝛼',
    't0032': '0',
    't0033': '𝛼',
    't0034': '=',
    't0035': '𝛿',
    't0036': '𝛼',
    't0037': '𝛼',
    't0038': '0',
    't0039': 'Δ',
    't0040': '=',
    't0041': '𝛿',
    't0042': 'Δ',
    't0043': 'Δ',
    't0044': '0',
    't0045': '',
    't0046': 'Ŵ',
    't0047': '=',
    't0048': '𝐖',
    't0049': '−',
    't0050': '𝜇',
    't0051': '𝛼',
    't0052': '𝐖',
    't0053': 'Original ',
    't0054': 'weights',
    't0055': '',
    't0056': 'Ŵ',
    't0057': 'Redistribution ',
    't0058': 'proxy',
    't0059': 'Differentiable ',
    't0060': 'ternarization',
    't0061': 'Redistribute',
    't0062': 'Hard ',
    't0063': 'ternarization',
    't0064': 'Softened ',
    't0065': 'ternarization',
    't0066': '𝐖',
    't0067': '≈',
    't0068': 'α',
    't0069': '𝐓',
    't0070': 'Weight ',
    't0071': 'reconstruction',
    't0072': '(inference)',
    't0073': '𝑖',
    't0074': '𝑓',
    't0075': ' ',
    't0076': '',
    't0077': 'Ŵ',
    't0078': '𝑖',
    't0079': '>',
    't0080': 'Δ',
    't0081': ' ',
    't0082': '𝑖',
    't0083': '𝑓',
    't0084': '',
    't0085': 'Ŵ',
    't0086': '𝑖',
    't0087': '≤',
    't0088': 'Δ',
    't0089': ' ',
    't0090': '𝑖',
    't0091': '𝑓',
    't0092': ' ',
    't0093': '',
    't0094': 'Ŵ',
    't0095': '𝑖',
    't0096': '＜',
    't0097': '−',
    't0098': 'Δ',
    't0099': '=',
    't0100': '1',
    't0101': ',',
    't0102': '0',
    't0103': ',',
    't0104': '−',
    't0105': '1',
    't0106': ',',
    't0107': '𝑇',
    't0108': '𝑖',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-80.22,725.02)', 'd': 'M80.22 590.62H518.94V725.02H80.22Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 0H892.8V273.6H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g8 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g8, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g9 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g9, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g10 = E(g1, 'clipPath', {'id': 'clip_9'})
    E(g10, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g11 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g11, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g12 = E(g1, 'clipPath', {'id': 'clip_11'})
    E(g12, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g13 = E(g1, 'clipPath', {'id': 'clip_12'})
    E(g13, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g14 = E(g1, 'clipPath', {'id': 'clip_13'})
    E(g14, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g15 = E(g1, 'clipPath', {'id': 'clip_14'})
    E(g15, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g16 = E(g1, 'clipPath', {'id': 'clip_15'})
    E(g16, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g17 = E(g1, 'clipPath', {'id': 'clip_16'})
    E(g17, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g18 = E(g1, 'clipPath', {'id': 'clip_17'})
    E(g18, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g19 = E(g1, 'clipPath', {'id': 'clip_18'})
    E(g19, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g20 = E(g1, 'clipPath', {'id': 'clip_19'})
    E(g20, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g21 = E(g1, 'clipPath', {'id': 'clip_20'})
    E(g21, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g22 = E(g1, 'clipPath', {'id': 'clip_21'})
    E(g22, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g23 = E(g1, 'clipPath', {'id': 'clip_22'})
    E(g23, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g24 = E(g1, 'clipPath', {'id': 'clip_23'})
    E(g24, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g25 = E(g1, 'clipPath', {'id': 'clip_24'})
    E(g25, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g26 = E(g1, 'clipPath', {'id': 'clip_25'})
    E(g26, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g27 = E(g1, 'clipPath', {'id': 'clip_26'})
    E(g27, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g28 = E(g1, 'clipPath', {'id': 'clip_27'})
    E(g28, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g29 = E(g1, 'clipPath', {'id': 'clip_28'})
    E(g29, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g30 = E(g1, 'clipPath', {'id': 'clip_29'})
    E(g30, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g31 = E(g1, 'clipPath', {'id': 'clip_30'})
    E(g31, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g32 = E(g1, 'clipPath', {'id': 'clip_31'})
    E(g32, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g33 = E(g1, 'clipPath', {'id': 'clip_32'})
    E(g33, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g34 = E(g1, 'clipPath', {'id': 'clip_33'})
    E(g34, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g35 = E(g1, 'clipPath', {'id': 'clip_34'})
    E(g35, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g36 = E(g1, 'clipPath', {'id': 'clip_35'})
    E(g36, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g37 = E(g1, 'clipPath', {'id': 'clip_36'})
    E(g37, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g38 = E(g1, 'clipPath', {'id': 'clip_37'})
    E(g38, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g39 = E(g1, 'clipPath', {'id': 'clip_38'})
    E(g39, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g40 = E(g1, 'clipPath', {'id': 'clip_39'})
    E(g40, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g41 = E(g1, 'clipPath', {'id': 'clip_40'})
    E(g41, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g42 = E(g1, 'clipPath', {'id': 'clip_41'})
    E(g42, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g43 = E(g1, 'clipPath', {'id': 'clip_42'})
    E(g43, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g44 = E(g1, 'clipPath', {'id': 'clip_43'})
    E(g44, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g45 = E(g1, 'clipPath', {'id': 'clip_44'})
    E(g45, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g46 = E(g1, 'clipPath', {'id': 'clip_45'})
    E(g46, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g47 = E(g1, 'clipPath', {'id': 'clip_46'})
    E(g47, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g48 = E(g1, 'clipPath', {'id': 'clip_47'})
    E(g48, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g49 = E(g1, 'clipPath', {'id': 'clip_48'})
    E(g49, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g50 = E(g1, 'clipPath', {'id': 'clip_49'})
    E(g50, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g51 = E(g1, 'clipPath', {'id': 'clip_50'})
    E(g51, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g52 = E(g1, 'clipPath', {'id': 'clip_51'})
    E(g52, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g53 = E(g1, 'clipPath', {'id': 'clip_52'})
    E(g53, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g54 = E(g1, 'clipPath', {'id': 'clip_53'})
    E(g54, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g55 = E(g1, 'clipPath', {'id': 'clip_54'})
    E(g55, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g56 = E(g1, 'clipPath', {'id': 'clip_55'})
    E(g56, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g57 = E(g1, 'clipPath', {'id': 'clip_56'})
    E(g57, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g58 = E(g1, 'clipPath', {'id': 'clip_57'})
    E(g58, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g59 = E(g1, 'clipPath', {'id': 'clip_58'})
    E(g59, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000061035H892.8V273.60008H0Z', 'clip-rule': 'evenodd'})
    g60 = E(g1, 'clipPath', {'id': 'clip_59'})
    E(g60, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000030518H892.8V273.60005H0Z', 'clip-rule': 'evenodd'})
    g61 = E(g1, 'clipPath', {'id': 'clip_60'})
    E(g61, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M-.000030518 .000030518H892.7999V273.60005H-.000030518Z', 'clip-rule': 'evenodd'})
    g62 = E(g1, 'clipPath', {'id': 'clip_61'})
    E(g62, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g63 = E(g1, 'clipPath', {'id': 'clip_62'})
    E(g63, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g64 = E(g1, 'clipPath', {'id': 'clip_63'})
    E(g64, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g65 = E(g1, 'clipPath', {'id': 'clip_64'})
    E(g65, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g66 = E(g1, 'clipPath', {'id': 'clip_65'})
    E(g66, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M-.000015259 .000091553H892.8V273.6001H-.000015259Z', 'clip-rule': 'evenodd'})
    g67 = E(g1, 'clipPath', {'id': 'clip_66'})
    E(g67, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g68 = E(g1, 'clipPath', {'id': 'clip_67'})
    E(g68, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g69 = E(g1, 'clipPath', {'id': 'clip_68'})
    E(g69, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g70 = E(g1, 'clipPath', {'id': 'clip_69'})
    E(g70, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g71 = E(g1, 'clipPath', {'id': 'clip_70'})
    E(g71, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g72 = E(g1, 'clipPath', {'id': 'clip_71'})
    E(g72, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g73 = E(g1, 'clipPath', {'id': 'clip_72'})
    E(g73, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g74 = E(g1, 'clipPath', {'id': 'clip_73'})
    E(g74, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g75 = E(g1, 'clipPath', {'id': 'clip_74'})
    E(g75, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g76 = E(g1, 'clipPath', {'id': 'clip_75'})
    E(g76, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g77 = E(g1, 'clipPath', {'id': 'clip_76'})
    E(g77, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g78 = E(g1, 'clipPath', {'id': 'clip_77'})
    E(g78, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g79 = E(g1, 'clipPath', {'id': 'clip_78'})
    E(g79, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g80 = E(g1, 'clipPath', {'id': 'clip_79'})
    E(g80, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M-.000007629 .00012207H892.8V273.60014H-.000007629Z', 'clip-rule': 'evenodd'})
    g81 = E(g1, 'clipPath', {'id': 'clip_80'})
    E(g81, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g82 = E(g1, 'clipPath', {'id': 'clip_81'})
    E(g82, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g83 = E(g1, 'clipPath', {'id': 'clip_82'})
    E(g83, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .00012207H892.8V273.60014H0Z', 'clip-rule': 'evenodd'})
    g84 = E(g1, 'clipPath', {'id': 'clip_83'})
    E(g84, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g85 = E(g1, 'clipPath', {'id': 'clip_84'})
    E(g85, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M-.000030518 .00012207H892.7999V273.60014H-.000030518Z', 'clip-rule': 'evenodd'})
    g86 = E(g1, 'clipPath', {'id': 'clip_85'})
    E(g86, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .00012207H892.8V273.60014H0Z', 'clip-rule': 'evenodd'})
    g87 = E(g1, 'clipPath', {'id': 'clip_86'})
    E(g87, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .00012207H892.8V273.60014H0Z', 'clip-rule': 'evenodd'})
    g88 = E(g1, 'clipPath', {'id': 'clip_87'})
    E(g88, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M-.000061035 .00012207H892.7999V273.60014H-.000061035Z', 'clip-rule': 'evenodd'})
    g89 = E(g1, 'clipPath', {'id': 'clip_88'})
    E(g89, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g90 = E(g1, 'clipPath', {'id': 'clip_89'})
    E(g90, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g91 = E(g1, 'clipPath', {'id': 'clip_90'})
    E(g91, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g92 = E(g1, 'clipPath', {'id': 'clip_91'})
    E(g92, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.00012207 273.6H892.8V.00015259L.00018311 .00012207', 'clip-rule': 'evenodd'})
    g93 = E(g1, 'clipPath', {'id': 'clip_92'})
    E(g93, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g94 = E(g1, 'clipPath', {'id': 'clip_93'})
    E(g94, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g95 = E(g1, 'clipPath', {'id': 'clip_94'})
    E(g95, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .00012207H892.8V273.60014H0Z', 'clip-rule': 'evenodd'})
    g96 = E(g1, 'clipPath', {'id': 'clip_95'})
    E(g96, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .00012207H892.8V273.60014H0Z', 'clip-rule': 'evenodd'})
    g97 = E(g1, 'clipPath', {'id': 'clip_96'})
    E(g97, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g98 = E(g1, 'clipPath', {'id': 'clip_97'})
    E(g98, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g99 = E(g1, 'clipPath', {'id': 'clip_98'})
    E(g99, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g100 = E(g1, 'clipPath', {'id': 'clip_99'})
    E(g100, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g101 = E(g1, 'clipPath', {'id': 'clip_100'})
    E(g101, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g102 = E(g1, 'clipPath', {'id': 'clip_101'})
    E(g102, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g103 = E(g1, 'clipPath', {'id': 'clip_102'})
    E(g103, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g104 = E(g1, 'clipPath', {'id': 'clip_103'})
    E(g104, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000061035H892.8V273.60008H0Z', 'clip-rule': 'evenodd'})
    g105 = E(g1, 'clipPath', {'id': 'clip_104'})
    E(g105, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .00012207H892.8V273.60014H0Z', 'clip-rule': 'evenodd'})
    g106 = E(g1, 'clipPath', {'id': 'clip_105'})
    E(g106, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g107 = E(g1, 'clipPath', {'id': 'clip_106'})
    E(g107, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g108 = E(g1, 'clipPath', {'id': 'clip_107'})
    E(g108, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g109 = E(g1, 'clipPath', {'id': 'clip_108'})
    E(g109, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g110 = E(g1, 'clipPath', {'id': 'clip_109'})
    E(g110, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g111 = E(g1, 'clipPath', {'id': 'clip_110'})
    E(g111, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g112 = E(g1, 'clipPath', {'id': 'clip_111'})
    E(g112, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g113 = E(g1, 'clipPath', {'id': 'clip_112'})
    E(g113, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g114 = E(g1, 'clipPath', {'id': 'clip_113'})
    E(g114, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g115 = E(g1, 'clipPath', {'id': 'clip_114'})
    E(g115, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g116 = E(g1, 'clipPath', {'id': 'clip_115'})
    E(g116, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g117 = E(g1, 'clipPath', {'id': 'clip_116'})
    E(g117, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g118 = E(g1, 'clipPath', {'id': 'clip_117'})
    E(g118, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g119 = E(g1, 'clipPath', {'id': 'clip_118'})
    E(g119, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g120 = E(g1, 'clipPath', {'id': 'clip_119'})
    E(g120, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M-.000061035 .000061035H892.7999V273.60008H-.000061035Z', 'clip-rule': 'evenodd'})
    g121 = E(g1, 'clipPath', {'id': 'clip_120'})
    E(g121, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g122 = E(g1, 'clipPath', {'id': 'clip_121'})
    E(g122, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g123 = E(g1, 'clipPath', {'id': 'clip_122'})
    E(g123, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g124 = E(g1, 'clipPath', {'id': 'clip_123'})
    E(g124, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g125 = E(g1, 'clipPath', {'id': 'clip_124'})
    E(g125, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g126 = E(g1, 'clipPath', {'id': 'clip_125'})
    E(g126, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g127 = E(g1, 'clipPath', {'id': 'clip_126'})
    E(g127, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g128 = E(g1, 'clipPath', {'id': 'clip_127'})
    E(g128, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g129 = E(g1, 'clipPath', {'id': 'clip_128'})
    E(g129, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g130 = E(g1, 'clipPath', {'id': 'clip_129'})
    E(g130, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g131 = E(g1, 'clipPath', {'id': 'clip_130'})
    E(g131, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g132 = E(g1, 'clipPath', {'id': 'clip_131'})
    E(g132, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g133 = E(g1, 'clipPath', {'id': 'clip_132'})
    E(g133, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g134 = E(g1, 'clipPath', {'id': 'clip_133'})
    E(g134, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g135 = E(g1, 'clipPath', {'id': 'clip_134'})
    E(g135, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g136 = E(g1, 'clipPath', {'id': 'clip_135'})
    E(g136, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g137 = E(g1, 'clipPath', {'id': 'clip_136'})
    E(g137, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g138 = E(g1, 'clipPath', {'id': 'clip_137'})
    E(g138, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g139 = E(g1, 'clipPath', {'id': 'clip_138'})
    E(g139, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .00012207H892.8V273.60014H0Z', 'clip-rule': 'evenodd'})
    g140 = E(g1, 'clipPath', {'id': 'clip_139'})
    E(g140, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g141 = E(g1, 'clipPath', {'id': 'clip_140'})
    E(g141, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g142 = E(g1, 'clipPath', {'id': 'clip_141'})
    E(g142, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g143 = E(g1, 'clipPath', {'id': 'clip_142'})
    E(g143, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g144 = E(g1, 'clipPath', {'id': 'clip_143'})
    E(g144, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g145 = E(g1, 'clipPath', {'id': 'clip_144'})
    E(g145, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g146 = E(g1, 'clipPath', {'id': 'clip_145'})
    E(g146, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g147 = E(g1, 'clipPath', {'id': 'clip_146'})
    E(g147, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g148 = E(g1, 'clipPath', {'id': 'clip_147'})
    E(g148, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g149 = E(g1, 'clipPath', {'id': 'clip_148'})
    E(g149, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g150 = E(g1, 'clipPath', {'id': 'clip_149'})
    E(g150, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0 .000091553H892.8V273.6001H0Z', 'clip-rule': 'evenodd'})
    g151 = E(g1, 'clipPath', {'id': 'clip_150'})
    E(g151, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g152 = E(g1, 'clipPath', {'id': 'clip_151'})
    E(g152, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M.000013304 0H892.8V273.6H.000013304Z', 'clip-rule': 'evenodd'})
    g153 = E(root, 'g', {})
    g154 = E(g153, 'g', {'clip-path': 'url(#clip_1)'})
    g155 = E(g154, 'g', {})
    g156 = E(g155, 'g', {'clip-path': 'url(#clip_2)'})
    g157 = E(g156, 'g', {'clip-path': 'url(#clip_3)'})
    E(g157, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M0-.025024H892.75V273.60499H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    g158 = E(g156, 'g', {'clip-path': 'url(#clip_4)'})
    E(g158, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M808.8 165.24H860.16V201.72H808.8Z'})
    g159 = E(g156, 'g', {'clip-path': 'url(#clip_5)'})
    x160 = E(g159, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24', 'font-family': F['f01']})
    S(x160, 't0001', x='826.78', y='-175.66', n=1)
    g161 = E(g156, 'g', {'clip-path': 'url(#clip_6)'})
    x162 = E(g161, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x162, 't0002', x='803.52 814.3216 823.21939 829.8927 839.97286 848.8706 855.54397 865.56399', y='-233.98', n=8)
    g163 = E(g156, 'g', {'clip-path': 'url(#clip_7)'})
    x164 = E(g163, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x164, 't0003', x='803.4 817.8862 826.7947 832.3725 842.4045 852.43649 858.0143', y='-209.98', n=7)
    g165 = E(g156, 'g', {'clip-path': 'url(#clip_8)'})
    x166 = E(g165, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x166, 't0004', x='308.95 321.2091 330.11753 338.94569 345.62699 355.71919 364.6276 374.6596 380.2374', y='-78.6', n=9)
    g167 = E(g156, 'g', {'clip-path': 'url(#clip_9)'})
    x168 = E(g167, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x168, 't0005', x='321.67 328.34333 337.2411 346.13887 351.70997 361.72996 368.44334', y='-54.576', n=7)
    g169 = E(g156, 'g', {'clip-path': 'url(#clip_10)'})
    E(g169, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M294.72 8.16H333.24V48.96H294.72Z'})
    g170 = E(g156, 'g', {'clip-path': 'url(#clip_11)'})
    x171 = E(g170, 'text', {'fill': P['c03'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24', 'font-family': F['f01']})
    S(x171, 't0006', x='303.31', y='-22.368', n=1)
    g172 = E(g156, 'g', {'clip-path': 'url(#clip_12)'})
    x173 = E(g172, 'text', {'fill': P['c03'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '17.52', 'font-family': F['f01']})
    S(x173, 't0007', x='314.59', y='-17.448', n=1)
    g174 = E(g156, 'g', {'clip-path': 'url(#clip_13)'})
    E(g174, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M329.04 12.48H367.56V48.96H329.04Z'})
    g175 = E(g156, 'g', {'clip-path': 'url(#clip_14)'})
    x176 = E(g175, 'text', {'fill': P['c03'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24', 'font-family': F['f01']})
    S(x176, 't0008', x='337.66', y='-22.848', n=1)
    g177 = E(g156, 'g', {'clip-path': 'url(#clip_15)'})
    x178 = E(g177, 'text', {'fill': P['c03'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '17.52', 'font-family': F['f01']})
    S(x178, 't0009', x='349.9', y='-17.928', n=1)
    g179 = E(g156, 'g', {'clip-path': 'url(#clip_16)'})
    E(g179, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M363.36 12.12H401.87998V48.96H363.36Z'})
    g180 = E(g156, 'g', {'clip-path': 'url(#clip_17)'})
    x181 = E(g180, 'text', {'fill': P['c03'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24', 'font-family': F['f01']})
    S(x181, 't0010', x='371.98', y='-22.848', n=1)
    g182 = E(g156, 'g', {'clip-path': 'url(#clip_18)'})
    x183 = E(g182, 'text', {'fill': P['c03'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '17.52', 'font-family': F['f01']})
    S(x183, 't0011', x='384.22', y='-17.928', n=1)
    g184 = E(g156, 'g', {'clip-path': 'url(#clip_19)'})
    x185 = E(g184, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x185, 't0012', x='423.79 434.9456 440.52339 449.35154 454.92933 460.38673 468.19163 473.70924 479.28703 488.11518', y='-78.6', n=10)
    g186 = E(g156, 'g', {'clip-path': 'url(#clip_20)'})
    x187 = E(g186, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x187, 't0013', x='495.94', y='-78.6', n=1)
    g188 = E(g156, 'g', {'clip-path': 'url(#clip_21)'})
    x189 = E(g188, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x189, 't0014', x='502.66 512.61178 521.52017 529.325 538.1732', y='-78.6', n=5)
    g190 = E(g156, 'g', {'clip-path': 'url(#clip_22)'})
    x191 = E(g190, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x191, 't0015', x='462.55 472.56999 479.32347 484.89457 494.91456 501.58787', y='-54.576', n=6)
    g192 = E(g156, 'g', {'clip-path': 'url(#clip_23)'})
    E(g192, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M432.36 9.12H470.27998V47.76H432.36Z'})
    g193 = E(g156, 'g', {'clip-path': 'url(#clip_24)'})
    x194 = E(g193, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24', 'font-family': F['f01']})
    S(x194, 't0016', x='440.35', y='-21.672', n=1)
    g195 = E(g156, 'g', {'clip-path': 'url(#clip_25)'})
    x196 = E(g195, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '17.52', 'font-family': F['f01']})
    S(x196, 't0017', x='453.55', y='-16.752', n=1)
    g197 = E(g156, 'g', {'clip-path': 'url(#clip_26)'})
    E(g197, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M467.4 10.92H504.84V47.760004H467.4Z'})
    g198 = E(g156, 'g', {'clip-path': 'url(#clip_27)'})
    x199 = E(g198, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24', 'font-family': F['f01']})
    S(x199, 't0018', x='474.67', y='-21.672', n=1)
    g200 = E(g156, 'g', {'clip-path': 'url(#clip_28)'})
    x201 = E(g200, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '17.52', 'font-family': F['f01']})
    S(x201, 't0019', x='489.07', y='-16.752', n=1)
    g202 = E(g156, 'g', {'clip-path': 'url(#clip_29)'})
    E(g202, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M500.76 10.92H538.92V47.760004H500.76Z'})
    g203 = E(g156, 'g', {'clip-path': 'url(#clip_30)'})
    x204 = E(g203, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24', 'font-family': F['f01']})
    S(x204, 't0020', x='508.99', y='-21.672', n=1)
    g205 = E(g156, 'g', {'clip-path': 'url(#clip_31)'})
    x206 = E(g205, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '17.52', 'font-family': F['f01']})
    S(x206, 't0021', x='523.27', y='-16.752', n=1)
    g207 = E(g156, 'g', {'clip-path': 'url(#clip_32)'})
    x208 = E(g207, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x208, 't0022', x='29.304 41.548444 50.446207 59.343969 66.01729 76.07737 84.97513 94.99513 100.56625 109.46401', y='-62.256', n=10)
    g209 = E(g156, 'g', {'clip-path': 'url(#clip_33)'})
    x210 = E(g209, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x210, 't0023', x='23.784 39.153024 49.18502 59.297277 69.32928 74.90707 83.81548 89.29295 94.87074 104.90274', y='-38.256', n=10)
    g211 = E(g156, 'g', {'clip-path': 'url(#clip_34)'})
    E(g211, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M125.88 64.56H285.96V101.64H125.88Z'})
    g212 = E(g156, 'g', {'clip-path': 'url(#clip_35)'})
    x213 = E(g212, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24.024', 'font-family': F['f01']})
    S(x213, 't0024', x='133.82', y='-78.72', n=1)
    g214 = E(g156, 'g', {'clip-path': 'url(#clip_36)'})
    x215 = E(g214, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24.024', 'font-family': F['f01']})
    S(x215, 't0025', x='154.34', y='-78.72', n=1)
    g216 = E(g156, 'g', {'clip-path': 'url(#clip_37)'})
    x217 = E(g216, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24.024', 'font-family': F['f01']})
    S(x217, 't0026', x='178.82', y='-78.72', n=1)
    g218 = E(g156, 'g', {'clip-path': 'url(#clip_38)'})
    x219 = E(g218, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '17.544', 'font-family': F['f01']})
    S(x219, 't0027', x='192.02', y='-73.8', n=1)
    g220 = E(g156, 'g', {'clip-path': 'url(#clip_39)'})
    x221 = E(g220, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24.024', 'font-family': F['f01']})
    S(x221, 't0028', x='208.46', y='-78.72', n=1)
    g222 = E(g156, 'g', {'clip-path': 'url(#clip_40)'})
    x223 = E(g222, 'text', {'fill': P['c03'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24.024', 'font-family': F['f01']})
    S(x223, 't0029', x='231.62', y='-78.72', n=1)
    g224 = E(g156, 'g', {'clip-path': 'url(#clip_41)'})
    x225 = E(g224, 'text', {'fill': P['c03'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '17.544', 'font-family': F['f01']})
    S(x225, 't0030', x='242.93', y='-73.8', n=1)
    g226 = E(g156, 'g', {'clip-path': 'url(#clip_42)'})
    x227 = E(g226, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24.024', 'font-family': F['f01']})
    S(x227, 't0031', x='255.77', y='-78.72', n=1)
    g228 = E(g156, 'g', {'clip-path': 'url(#clip_43)'})
    x229 = E(g228, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '17.544', 'font-family': F['f01']})
    S(x229, 't0032', x='270.17', y='-73.8', n=1)
    g230 = E(g156, 'g', {'clip-path': 'url(#clip_44)'})
    E(g230, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M127.68 36.6H235.44V69.84H127.68Z'})
    g231 = E(g156, 'g', {'clip-path': 'url(#clip_45)'})
    x232 = E(g231, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24', 'font-family': F['f01']})
    S(x232, 't0033', x='133.58', y='-47.304', n=1)
    g233 = E(g156, 'g', {'clip-path': 'url(#clip_46)'})
    x234 = E(g233, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24', 'font-family': F['f01']})
    S(x234, 't0034', x='155.3', y='-47.304', n=1)
    g235 = E(g156, 'g', {'clip-path': 'url(#clip_47)'})
    x236 = E(g235, 'text', {'fill': P['c03'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24', 'font-family': F['f01']})
    S(x236, 't0035', x='179.9', y='-47.304', n=1)
    g237 = E(g156, 'g', {'clip-path': 'url(#clip_48)'})
    x238 = E(g237, 'text', {'fill': P['c03'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '17.52', 'font-family': F['f01']})
    S(x238, 't0036', x='192.14', y='-42.384', n=1)
    g239 = E(g156, 'g', {'clip-path': 'url(#clip_49)'})
    x240 = E(g239, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24', 'font-family': F['f01']})
    S(x240, 't0037', x='205.22', y='-47.304', n=1)
    g241 = E(g156, 'g', {'clip-path': 'url(#clip_50)'})
    x242 = E(g241, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '17.52', 'font-family': F['f01']})
    S(x242, 't0038', x='219.62', y='-42.384', n=1)
    g243 = E(g156, 'g', {'clip-path': 'url(#clip_51)'})
    E(g243, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M125.76 7.08H234.36V40.32H125.76Z'})
    g244 = E(g156, 'g', {'clip-path': 'url(#clip_52)'})
    x245 = E(g244, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24.024', 'font-family': F['f01']})
    S(x245, 't0039', x='133.94', y='-17.784', n=1)
    g246 = E(g156, 'g', {'clip-path': 'url(#clip_53)'})
    x247 = E(g246, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24.024', 'font-family': F['f01']})
    S(x247, 't0040', x='154.82', y='-17.784', n=1)
    g248 = E(g156, 'g', {'clip-path': 'url(#clip_54)'})
    x249 = E(g248, 'text', {'fill': P['c03'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24.024', 'font-family': F['f01']})
    S(x249, 't0041', x='179.3', y='-17.784', n=1)
    g250 = E(g156, 'g', {'clip-path': 'url(#clip_55)'})
    x251 = E(g250, 'text', {'fill': P['c03'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '17.544', 'font-family': F['f01']})
    S(x251, 't0042', x='191.54', y='-12.864', n=1)
    g252 = E(g156, 'g', {'clip-path': 'url(#clip_56)'})
    x253 = E(g252, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24.024', 'font-family': F['f01']})
    S(x253, 't0043', x='204.26', y='-17.784', n=1)
    g254 = E(g156, 'g', {'clip-path': 'url(#clip_57)'})
    x255 = E(g254, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '17.544', 'font-family': F['f01']})
    S(x255, 't0044', x='218.54', y='-12.864', n=1)
    g256 = E(g156, 'g', {'clip-path': 'url(#clip_58)'})
    E(g256, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M123.72 5.1718H558.3V104.9718H123.72Z'})
    g257 = E(g156, 'g', {'clip-path': 'url(#clip_59)'})
    E(g257, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M288.96 15.871V93.725'})
    g258 = E(g156, 'g', {'clip-path': 'url(#clip_60)'})
    E(g258, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M410.49 15.871V93.725'})
    g259 = E(g156, 'g', {'clip-path': 'url(#clip_61)'})
    E(g259, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M137.88 144.12H239.76001V189.36H137.88Z'})
    g260 = E(g156, 'g', {'clip-path': 'url(#clip_62)'})
    x261 = E(g260, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '18', 'font-family': F['f01']})
    S(x261, 't0045', x='148.42', y='-164.09', n=-1)
    g262 = E(g156, 'g', {'clip-path': 'url(#clip_63)'})
    x263 = E(g262, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '18', 'font-family': F['f01']})
    S(x263, 't0046', x='143.98', y='-160.61', n=1, attrs={'y': '-160.61', 'x': '143.98', 'font-weight': 'bold'})
    g264 = E(g156, 'g', {'clip-path': 'url(#clip_64)'})
    x265 = E(g264, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '18', 'font-family': F['f01']})
    S(x265, 't0047', x='166.42', y='-160.61', n=1)
    g266 = E(g156, 'g', {'clip-path': 'url(#clip_65)'})
    E(g266, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M184.87 166.41H201.31 217.75 234.19V165.21H217.75 201.31 184.87Z', 'fill-rule': 'evenodd'})
    g267 = E(g156, 'g', {'clip-path': 'url(#clip_66)'})
    x268 = E(g267, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '18', 'font-family': F['f01']})
    S(x268, 't0048', x='184.9', y='-174.29', n=1)
    g269 = E(g156, 'g', {'clip-path': 'url(#clip_67)'})
    x270 = E(g269, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '18', 'font-family': F['f01']})
    S(x270, 't0049', x='206.5', y='-174.29', n=1)
    g271 = E(g156, 'g', {'clip-path': 'url(#clip_68)'})
    x272 = E(g271, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '18', 'font-family': F['f01']})
    S(x272, 't0050', x='223.9', y='-174.29', n=1)
    g273 = E(g156, 'g', {'clip-path': 'url(#clip_69)'})
    x274 = E(g273, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '18.024', 'font-family': F['f01']})
    S(x274, 't0051', x='203.86', y='-148.61', n=1)
    g275 = E(g156, 'g', {'clip-path': 'url(#clip_70)'})
    E(g275, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M12.6 165.96H63.840005V202.44H12.6Z'})
    g276 = E(g156, 'g', {'clip-path': 'url(#clip_71)'})
    x277 = E(g276, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24.024', 'font-family': F['f01']})
    S(x277, 't0052', x='26.544', y='-176.45', n=1)
    g278 = E(g156, 'g', {'clip-path': 'url(#clip_72)'})
    x279 = E(g278, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x279, 't0053', x='4.68 19.148882 25.902363 31.473484 41.493486 47.064607 57.084608 65.98237 71.55349', y='-233.98', n=9)
    g280 = E(g156, 'g', {'clip-path': 'url(#clip_73)'})
    x281 = E(g280, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x281, 't0054', x='6.96 21.446209 30.354626 35.93242 45.964418 55.996416 61.574209', y='-209.98', n=7)
    g282 = E(g156, 'g', {'clip-path': 'url(#clip_74)'})
    E(g282, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M316.44 165.24H380.52003V205.8H316.44Z'})
    g283 = E(g156, 'g', {'clip-path': 'url(#clip_75)'})
    x284 = E(g283, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24.024', 'font-family': F['f01']})
    S(x284, 't0055', x='336.36', y='-180.17', n=-1)
    g285 = E(g156, 'g', {'clip-path': 'url(#clip_76)'})
    x286 = E(g285, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24.024', 'font-family': F['f01']})
    S(x286, 't0056', x='330.48', y='-175.61', n=1, attrs={'y': '-175.61', 'x': '330.48', 'font-weight': 'bold'})
    g287 = E(g156, 'g', {'clip-path': 'url(#clip_77)'})
    x288 = E(g287, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x288, 't0057', x='284.88 298.24668 307.08433 317.1043 322.6754 330.47099 336.04209 342.7154 348.2865 358.3065 368.3866 373.9577 379.30839 389.32838 399.34837', y='-233.98', n=15)
    g289 = E(g156, 'g', {'clip-path': 'url(#clip_78)'})
    x290 = E(g289, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x290, 't0058', x='318.6 328.68 335.4093 345.4893 355.56929', y='-209.98', n=5)
    g291 = E(g156, 'g', {'clip-path': 'url(#clip_79)'})
    E(g291, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M82.097 184.39H109.1V182.89H82.097ZM108.1 188.64 118.1 183.64 108.1 178.64Z'})
    g292 = E(g156, 'g', {'clip-path': 'url(#clip_80)'})
    x293 = E(g292, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x293, 't0059', x='435.41 449.87889 455.44999 461.80265 468.47596 477.37373 484.10716 493.0049 503.0249 508.47578 514.0469 522.8845 532.90457 538.3554 547.2532', y='-187.73', n=15)
    g294 = E(g156, 'g', {'clip-path': 'url(#clip_81)'})
    x295 = E(g294, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x295, 't0060', x='440.69 446.2678 455.1762 461.8575 471.9698 480.8782 487.5595 493.1373 502.04573 510.95414 516.5319 522.10977 532.0414', y='-163.73', n=13)
    g296 = E(g156, 'g', {'clip-path': 'url(#clip_82)'})
    E(g296, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M123.69 139.45H254.54001V227.433H123.69Z'})
    g297 = E(g156, 'g', {'clip-path': 'url(#clip_83)'})
    x298 = E(g297, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x298, 't0061', x='140.16 153.4825 162.39092 172.42292 178.0007 185.8056 191.28307 197.96437 203.54216 213.57416 223.66635 229.24414', y='-198.7', n=12)
    g299 = E(g156, 'g', {'clip-path': 'url(#clip_84)'})
    E(g299, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M262.32 184.39H289.32V182.89H262.32ZM288.32 188.64 298.32 183.64 288.32 178.64Z'})
    g300 = E(g156, 'g', {'clip-path': 'url(#clip_85)'})
    E(g300, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M381.41 184.39H408.41V182.89H381.41ZM407.41 188.64 417.41 183.64 407.41 178.64Z'})
    g301 = E(g156, 'g', {'clip-path': 'url(#clip_86)'})
    E(g301, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M423.9 139.45H558.3V227.433H423.9Z'})
    g302 = E(g156, 'g', {'clip-path': 'url(#clip_87)'})
    E(g302, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M568.17 184.39H595.17V182.89H568.17ZM594.17 188.64 604.17 183.64 594.17 178.64Z'})
    g303 = E(g156, 'g', {'clip-path': 'url(#clip_88)'})
    x304 = E(g303, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x304, 't0062', x='656.47 670.93887 679.8366 686.57009 696.5901', y='-187.1', n=5)
    g305 = E(g156, 'g', {'clip-path': 'url(#clip_89)'})
    x306 = E(g305, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x306, 't0063', x='625.99 631.5611 640.39877 647.0721 657.17227 666.07 672.74337 678.31448 687.2122 696.11 701.5809 707.152 717.05178', y='-163.1', n=13)
    g307 = E(g156, 'g', {'clip-path': 'url(#clip_90)'})
    E(g307, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M609.17 138.83H743.56997V226.813H609.17Z'})
    g308 = E(g156, 'g', {'clip-path': 'url(#clip_91)'})
    E(g308, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M423.9 233.64C423.9 237.85 428.33 241.27 433.8 241.27H573.83C579.3 241.27 583.73 244.68 583.73 248.89 583.73 244.68 588.17 241.27 593.64 241.27H733.67C739.13 241.27 743.57 237.85 743.57 233.64'})
    g309 = E(g156, 'g', {'clip-path': 'url(#clip_92)'})
    x310 = E(g309, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x310, 't0064', x='497.66 508.80226 518.8824 525.5557 531.12686 540.0246 550.0446 558.9424 569.0225', y='-255.26', n=9)
    g311 = E(g156, 'g', {'clip-path': 'url(#clip_93)'})
    x312 = E(g311, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x312, 't0065', x='573.62 579.1911 588.08889 594.7622 604.90249 613.80026 620.5337 626.1048 635.00259 643.9003 649.47146 654.9824 665.06259', y='-255.26', n=13)
    g313 = E(g156, 'g', {'clip-path': 'url(#clip_94)'})
    E(g313, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M751.43 184.39H791.39V182.89H751.43ZM790.39 188.64 800.39 183.64 790.39 178.64Z'})
    g314 = E(g156, 'g', {'clip-path': 'url(#clip_95)'})
    E(g314, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M835.22 157.76V113.97H833.72V157.76ZM839.47 114.97 834.47 104.97 829.47 114.97Z'})
    g315 = E(g156, 'g', {'clip-path': 'url(#clip_96)'})
    E(g315, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M767.16 .000030518H901.68V36.48003H767.16Z'})
    g316 = E(g156, 'g', {'clip-path': 'url(#clip_97)'})
    x317 = E(g316, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24', 'font-family': F['f01']})
    S(x317, 't0066', x='792.7', y='-10.344', n=1)
    g318 = E(g156, 'g', {'clip-path': 'url(#clip_98)'})
    x319 = E(g318, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24', 'font-family': F['f01']})
    S(x319, 't0067', x='822.7', y='-10.344', n=1)
    g320 = E(g156, 'g', {'clip-path': 'url(#clip_99)'})
    x321 = E(g320, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24', 'font-family': F['f01']})
    S(x321, 't0068', x='846.96', y='-10.344', n=1)
    g322 = E(g156, 'g', {'clip-path': 'url(#clip_100)'})
    x323 = E(g322, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '24', 'font-family': F['f01']})
    S(x323, 't0069', x='860.76', y='-10.344', n=1)
    g324 = E(g156, 'g', {'clip-path': 'url(#clip_101)'})
    x325 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x325, 't0070', x='805.8 823.315 832.21279 837.72378 847.7438 857.7638 863.3349', y='-81.12', n=7)
    g326 = E(g156, 'g', {'clip-path': 'url(#clip_102)'})
    x327 = E(g326, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x327, 't0071', x='777.36 784.0413 792.9497 801.85818 811.89016 821.9823 829.7872 835.3048 841.9059 851.93789 860.8463 866.42416 871.78128 881.81326', y='-57.12', n=14)
    g328 = E(g156, 'g', {'clip-path': 'url(#clip_103)'})
    E(g328, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M565.06 5.1718H762.66006V104.9718H565.06Z'})
    g329 = E(g156, 'g', {'clip-path': 'url(#clip_104)'})
    E(g329, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M810.13 158.78 805.85 154.58 806.9 153.51 811.18 157.71ZM802.64 151.42 798.37 147.21 799.42 146.14 803.7 150.35ZM795.16 144.06 790.88 139.85 791.93 138.78 796.21 142.99ZM787.67 136.69 783.4 132.48 784.45 131.41 788.73 135.62ZM780.19 129.33 775.91 125.12 776.96 124.05 781.24 128.26ZM813.45 153.98 817.07 164.56 806.44 161.11ZM773.05 128.27 769.43 117.69 780.06 121.14Z'})
    g330 = E(g156, 'g', {'clip-path': 'url(#clip_105)'})
    x331 = E(g330, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '15.984', 'font-family': F['f02']})
    S(x331, 't0072', x='799.46 804.7827 809.22628 817.21829 822.6049 829.70187 834.9606 842.0575 850.0495 857.1464 864.24337', y='-38.496', n=11)
    g332 = E(g156, 'g', {'clip-path': 'url(#clip_106)'})
    E(g332, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M638.28 65.52H756.36007V104.28H638.28Z'})
    g333 = E(g156, 'g', {'clip-path': 'url(#clip_107)'})
    x334 = E(g333, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x334, 't0073', x='653.69', y='-79.008', n=1)
    g335 = E(g156, 'g', {'clip-path': 'url(#clip_108)'})
    x336 = E(g335, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x336, 't0074', x='660.05', y='-79.008', n=1)
    g337 = E(g156, 'g', {'clip-path': 'url(#clip_109)'})
    x338 = E(g337, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x338, 't0075', x='671.57', y='-79.008', n=1)
    g339 = E(g156, 'g', {'clip-path': 'url(#clip_110)'})
    x340 = E(g339, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x340, 't0076', x='680.93', y='-82.728', n=-1)
    g341 = E(g156, 'g', {'clip-path': 'url(#clip_111)'})
    x342 = E(g341, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x342, 't0077', x='676.01', y='-79.008', n=1, attrs={'y': '-79.008', 'x': '676.01', 'font-style': 'italic'})
    g343 = E(g156, 'g', {'clip-path': 'url(#clip_112)'})
    x344 = E(g343, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '14.64', 'font-family': F['f01']})
    S(x344, 't0078', x='692.45', y='-74.928', n=1)
    g345 = E(g156, 'g', {'clip-path': 'url(#clip_113)'})
    x346 = E(g345, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x346, 't0079', x='704.33', y='-79.008', n=1)
    g347 = E(g156, 'g', {'clip-path': 'url(#clip_114)'})
    x348 = E(g347, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x348, 't0080', x='724.87', y='-79.008', n=1)
    g349 = E(g156, 'g', {'clip-path': 'url(#clip_115)'})
    x350 = E(g349, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x350, 't0081', x='736.75', y='-79.008', n=1)
    g351 = E(g156, 'g', {'clip-path': 'url(#clip_116)'})
    E(g351, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M633.12 33.24H774V71.880008H633.12Z'})
    g352 = E(g156, 'g', {'clip-path': 'url(#clip_117)'})
    x353 = E(g352, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f01']})
    S(x353, 't0082', x='653.59', y='-46.704', n=1)
    g354 = E(g156, 'g', {'clip-path': 'url(#clip_118)'})
    x355 = E(g354, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f01']})
    S(x355, 't0083', x='659.95', y='-46.704', n=1)
    g356 = E(g156, 'g', {'clip-path': 'url(#clip_119)'})
    E(g356, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'd': 'M707.51 64.62H709.01V40.412H707.51ZM678.23 64.62H679.73V40.412H678.23Z', 'fill-rule': 'evenodd'})
    g357 = E(g156, 'g', {'clip-path': 'url(#clip_120)'})
    x358 = E(g357, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f01']})
    S(x358, 't0084', x='687.19', y='-50.424', n=-1)
    g359 = E(g156, 'g', {'clip-path': 'url(#clip_121)'})
    x360 = E(g359, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f01']})
    S(x360, 't0085', x='682.27', y='-46.704', n=1, attrs={'y': '-46.704', 'x': '682.27', 'font-style': 'italic'})
    g361 = E(g156, 'g', {'clip-path': 'url(#clip_122)'})
    x362 = E(g361, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '14.64', 'font-family': F['f01']})
    S(x362, 't0086', x='698.71', y='-42.6', n=1)
    g363 = E(g156, 'g', {'clip-path': 'url(#clip_123)'})
    x364 = E(g363, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f01']})
    S(x364, 't0087', x='716.95', y='-46.704', n=1)
    g365 = E(g156, 'g', {'clip-path': 'url(#clip_124)'})
    x366 = E(g365, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f01']})
    S(x366, 't0088', x='737.47', y='-46.704', n=1)
    g367 = E(g156, 'g', {'clip-path': 'url(#clip_125)'})
    x368 = E(g367, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.064', 'font-family': F['f01']})
    S(x368, 't0089', x='749.35', y='-46.704', n=1)
    g369 = E(g156, 'g', {'clip-path': 'url(#clip_126)'})
    E(g369, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M633.6 .48004H774.48V39.12004H633.6Z'})
    g370 = E(g156, 'g', {'clip-path': 'url(#clip_127)'})
    x371 = E(g370, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x371, 't0090', x='653.71', y='-13.92', n=1)
    g372 = E(g156, 'g', {'clip-path': 'url(#clip_128)'})
    x373 = E(g372, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x373, 't0091', x='660.07', y='-13.92', n=1)
    g374 = E(g156, 'g', {'clip-path': 'url(#clip_129)'})
    x375 = E(g374, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x375, 't0092', x='671.59', y='-13.92', n=1)
    g376 = E(g156, 'g', {'clip-path': 'url(#clip_130)'})
    x377 = E(g376, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x377, 't0093', x='680.95', y='-17.64', n=-1)
    g378 = E(g156, 'g', {'clip-path': 'url(#clip_131)'})
    x379 = E(g378, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x379, 't0094', x='676.03', y='-13.92', n=1, attrs={'y': '-13.92', 'x': '676.03', 'font-style': 'italic'})
    g380 = E(g156, 'g', {'clip-path': 'url(#clip_132)'})
    x381 = E(g380, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '14.64', 'font-family': F['f01']})
    S(x381, 't0095', x='692.47', y='-9.84', n=1)
    g382 = E(g156, 'g', {'clip-path': 'url(#clip_133)'})
    x383 = E(g382, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f03']})
    S(x383, 't0096', x='698.95', y='-13.92', n=1)
    g384 = E(g156, 'g', {'clip-path': 'url(#clip_134)'})
    x385 = E(g384, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x385, 't0097', x='723.19', y='-13.92', n=1)
    g386 = E(g156, 'g', {'clip-path': 'url(#clip_135)'})
    x387 = E(g386, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x387, 't0098', x='742.75', y='-13.92', n=1)
    g388 = E(g156, 'g', {'clip-path': 'url(#clip_136)'})
    E(g388, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M584.64 44.4H608.28V68.76H584.64Z'})
    g389 = E(g156, 'g', {'clip-path': 'url(#clip_137)'})
    x390 = E(g389, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x390, 't0099', x='589.1', y='-50.016', n=1)
    g391 = E(g156, 'g', {'clip-path': 'url(#clip_138)'})
    E(g391, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M617.06 18.217C613.91 18.217 611.35 22.423 611.35 27.612V47.209C611.35 52.398 608.8 56.604 605.65 56.604 608.8 56.604 611.35 60.811 611.35 66V85.596C611.35 90.785 613.91 94.992 617.06 94.992'})
    g392 = E(g156, 'g', {'clip-path': 'url(#clip_139)'})
    E(g392, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M615.48 70.44H651.48V102.12H615.48Z'})
    g393 = E(g156, 'g', {'clip-path': 'url(#clip_140)'})
    x394 = E(g393, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x394, 't0100', x='625.97', y='-79.728', n=1)
    g395 = E(g156, 'g', {'clip-path': 'url(#clip_141)'})
    x396 = E(g395, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x396, 't0101', x='637.01', y='-79.728', n=1)
    g397 = E(g156, 'g', {'clip-path': 'url(#clip_142)'})
    E(g397, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M615.48 37.92H651.48V69.6H615.48Z'})
    g398 = E(g156, 'g', {'clip-path': 'url(#clip_143)'})
    x399 = E(g398, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x399, 't0102', x='625.97', y='-47.184', n=1)
    g400 = E(g156, 'g', {'clip-path': 'url(#clip_144)'})
    x401 = E(g400, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x401, 't0103', x='637.01', y='-47.184', n=1)
    g402 = E(g156, 'g', {'clip-path': 'url(#clip_145)'})
    E(g402, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M612.48 5.4H652.56V36.96H612.48Z'})
    g403 = E(g156, 'g', {'clip-path': 'url(#clip_146)'})
    x404 = E(g403, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x404, 't0104', x='619.82', y='-14.64', n=1)
    g405 = E(g156, 'g', {'clip-path': 'url(#clip_147)'})
    x406 = E(g405, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x406, 't0105', x='634.85', y='-14.64', n=1)
    g407 = E(g156, 'g', {'clip-path': 'url(#clip_148)'})
    x408 = E(g407, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x408, 't0106', x='646.01', y='-14.64', n=1)
    g409 = E(g156, 'g', {'clip-path': 'url(#clip_149)'})
    E(g409, 'path', {'transform': 'matrix(.48991,0,0,-.48991,-.47800447,134.12104)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M552.72 40.32H607.19998V72H552.72Z'})
    g410 = E(g156, 'g', {'clip-path': 'url(#clip_150)'})
    x411 = E(g410, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '20.04', 'font-family': F['f01']})
    S(x411, 't0107', x='571.92', y='-49.584', n=1)
    g412 = E(g156, 'g', {'clip-path': 'url(#clip_151)'})
    x413 = E(g412, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48991 0 -0 .48991 -.47800447 134.12104)', 'font-size': '14.64', 'font-family': F['f01']})
    S(x413, 't0108', x='581.64', y='-45.504', n=1)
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
