"""Dựng lại hình neurips23-0001_fig1 dưới dạng SVG có thể chỉnh sửa.

A Deep Instance Generative Framework for MILP Solvers Under Limited Data Availability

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
    'width': '394.56',
    'height': '220.32',
    'viewBox': '0 0 394.56 220.32',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#f9cfd9',
    'c03': '#000000',
    'c04': '#548235',
    'c05': '#c55a11',
    'c06': '#e2f0d9',
    'c07': '#fbe5d6',
    'c08': '#bf9000',
    'c09': '#2e75b6',
    'c10': '#fff2cc',
    'c11': '#dae3f3',
    'c12': '#d4d0cf',
    'c13': '#f8cbad',
    'c14': '#c5e0b4',
    'c15': '#bdd7ee',
    'c16': '#ffe699',
    'c17': '#7c7c7c',
    'c18': '#c00000',
}
P = PALETTE

FONTS = {
    'f01': "'Nimbus Roman', 'Times New Roman', Times, 'Liberation Serif', 'TeX Gyre Termes', serif",  # PDF gốc: Nimbus Roman, sans-serif
    'f02': "'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: Cambria Math, sans-serif
    'f03': "Consolas, 'Courier New', Courier, 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: Consolas, sans-serif
    'f04': "sans, Georgia, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: serif
}
F = FONTS

LABELS = {
    't0001': 'Masking',
    't0002': 'Process',
    't0003': '𝒢',
    't0004': 'variables',
    't0005': 'constraints',
    't0006': '𝑤',
    't0007': '1',
    't0008': '𝑤',
    't0009': '2',
    't0010': '𝑣',
    't0011': '1',
    't0012': '𝑤',
    't0013': '𝑚',
    't0014': '𝑣',
    't0015': '𝑛',
    't0016': '',
    't0017': '𝒢̃',
    't0018': '',
    't0019': '𝑝̃',
    't0020': '(',
    't0021': '',
    't0022': '𝒢̃',
    't0023': '|',
    't0024': '𝒢',
    't0025': ')',
    't0026': 'variables',
    't0027': 'constraints',
    't0028': '𝑤',
    't0029': '1',
    't0030': '𝑤',
    't0031': '2',
    't0032': '',
    't0033': '𝑣̃',
    't0034': '𝑤',
    't0035': '𝑚',
    't0036': '𝑣',
    't0037': '𝑛',
    't0038': '[mask]',
    't0039': '𝐆𝐍𝐍',
    't0040': '𝝓',
    't0041': '𝛍',
    't0042': '𝛍',
    't0043': '𝝓',
    't0044': '𝜮',
    't0045': '𝝓',
    't0046': '𝒛',
    't0047': '𝑤',
    't0048': '1',
    't0049': '𝒛',
    't0050': '𝑤',
    't0051': '2',
    't0052': '𝒛',
    't0053': '𝑣',
    't0054': '1',
    't0055': '𝒛',
    't0056': '𝑤',
    't0057': '𝑚',
    't0058': '𝒛',
    't0059': '𝑣',
    't0060': '𝑛',
    't0061': '𝒛',
    't0062': '𝑣',
    't0063': '𝑖',
    't0064': '𝒛',
    't0065': '𝑤',
    't0066': '𝑗',
    't0067': '𝒉',
    't0068': '𝑤',
    't0069': '1',
    't0070': '𝒉',
    't0071': '𝑤',
    't0072': '2',
    't0073': '𝒉',
    't0074': '',
    't0075': '𝑣̃',
    't0076': '𝒉',
    't0077': '𝑤',
    't0078': '𝑚',
    't0079': '𝒉',
    't0080': '𝑣',
    't0081': '𝑛',
    't0082': '[mask]',
    't0083': '𝒉',
    't0084': '',
    't0085': '𝑣̃',
    't0086': '𝒉',
    't0087': '𝑤',
    't0088': '𝑗',
    't0089': '𝐆𝐍𝐍',
    't0090': '𝜽',
    't0091': '①',
    't0092': '①',
    't0093': 'Bias Predictor',
    't0094': '𝑝',
    't0095': '𝜽',
    't0096': '(',
    't0097': '𝑏',
    't0098': '',
    't0099': '𝑣̃',
    't0100': '|',
    't0101': '',
    't0102': '𝒢̃',
    't0103': ',',
    't0104': '𝒁',
    't0105': ')',
    't0106': '𝐌𝐋𝐏',
    't0107': '𝜽',
    't0108': '𝐛𝐢𝐚𝐬',
    't0109': '',
    't0110': '𝑏̂',
    't0111': '',
    't0112': '𝑣̃',
    't0113': '②',
    't0114': '②',
    't0115': 'Degree',
    't0116': 'Predictor',
    't0117': '𝑝',
    't0118': '𝜽',
    't0119': '(',
    't0120': '𝑑',
    't0121': '',
    't0122': '𝑣̃',
    't0123': '|',
    't0124': '',
    't0125': '𝒢̃',
    't0126': ',',
    't0127': '𝒁',
    't0128': ')',
    't0129': '𝐌𝐋𝐏',
    't0130': '𝜽',
    't0131': '𝐝𝐞𝐠',
    't0132': '',
    't0133': '𝑑̂',
    't0134': '',
    't0135': '𝑣̃',
    't0136': '③',
    't0137': '③',
    't0138': 'Logits',
    't0139': 'Predictor',
    't0140': '𝑝',
    't0141': '𝜽',
    't0142': '(',
    't0143': '𝛿',
    't0144': '',
    't0145': '𝑣̃',
    't0146': ',',
    't0147': '𝑢',
    't0148': '|',
    't0149': '',
    't0150': '𝒢̃',
    't0151': ',',
    't0152': '𝒁',
    't0153': ',',
    't0154': '𝑑',
    't0155': '',
    't0156': '𝑣̃',
    't0157': ')',
    't0158': '𝐌𝐋𝐏',
    't0159': '𝜽',
    't0160': '𝐥𝐨𝐠𝐢𝐭𝐬',
    't0161': '',
    't0162': '𝛿̂',
    't0163': '',
    't0164': '𝑣̃',
    't0165': ',',
    't0166': '𝑢',
    't0167': '④',
    't0168': '④',
    't0169': 'Weights',
    't0170': 'Predictor',
    't0171': '𝑝',
    't0172': '𝜽',
    't0173': '(',
    't0174': '𝑒',
    't0175': '',
    't0176': '𝑣̃',
    't0177': ',',
    't0178': '𝑢',
    't0179': '|',
    't0180': '',
    't0181': '𝒢̃',
    't0182': ',',
    't0183': '𝒁',
    't0184': ',',
    't0185': '𝑑',
    't0186': '',
    't0187': '𝑣̃',
    't0188': ')',
    't0189': '𝐌𝐋𝐏',
    't0190': '𝜽',
    't0191': '𝐰𝐞𝐢𝐠𝐡𝐭𝐬',
    't0192': '',
    't0193': '𝑒̂',
    't0194': '',
    't0195': '𝑣̃',
    't0196': ',',
    't0197': '𝑢',
    't0198': '',
    't0199': '𝑏̂',
    't0200': '',
    't0201': '𝑣̃',
    't0202': '',
    't0203': '𝑏̂',
    't0204': '',
    't0205': '𝑣̃',
    't0206': '',
    't0207': '𝑒̂',
    't0208': '',
    't0209': '𝑣̃',
    't0210': ',',
    't0211': '𝑤',
    't0212': '1',
    't0213': '',
    't0214': '𝑒̂',
    't0215': '',
    't0216': '𝑣̃',
    't0217': ',',
    't0218': '𝑤',
    't0219': '2',
    't0220': '',
    't0221': '𝑏̂',
    't0222': '',
    't0223': '𝑣̃',
    't0224': '1',
    't0225': '1',
    't0226': '0',
    't0227': '(a)',
    't0228': '(b) Encoder ',
    't0229': '𝑞',
    't0230': '𝝓',
    't0231': '(',
    't0232': '𝒁',
    't0233': '|',
    't0234': '𝒢',
    't0235': ')',
    't0236': '(c) Decoder',
    't0237': '𝑝',
    't0238': '𝜽',
    't0239': '(',
    't0240': '𝒢',
    't0241': '|',
    't0242': '',
    't0243': '𝒢̃',
    't0244': ',',
    't0245': '𝒁',
    't0246': ')',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-109.26,718.88)', 'd': 'M109.26 498.56H503.82V718.88H109.26Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M52.336 50.446H864.756V505.223H52.336Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M0 .00012207H960V540.0001H0Z', 'clip-rule': 'evenodd'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g8 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g8, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g9 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g9, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g10 = E(g1, 'clipPath', {'id': 'clip_9'})
    E(g10, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g11 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g11, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g12 = E(g1, 'clipPath', {'id': 'clip_11'})
    E(g12, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g13 = E(g1, 'clipPath', {'id': 'clip_12'})
    E(g13, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g14 = E(g1, 'clipPath', {'id': 'clip_13'})
    E(g14, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g15 = E(g1, 'clipPath', {'id': 'clip_14'})
    E(g15, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g16 = E(g1, 'clipPath', {'id': 'clip_15'})
    E(g16, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g17 = E(g1, 'clipPath', {'id': 'clip_16'})
    E(g17, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g18 = E(g1, 'clipPath', {'id': 'clip_17'})
    E(g18, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g19 = E(g1, 'clipPath', {'id': 'clip_18'})
    E(g19, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g20 = E(g1, 'clipPath', {'id': 'clip_19'})
    E(g20, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g21 = E(g1, 'clipPath', {'id': 'clip_20'})
    E(g21, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g22 = E(g1, 'clipPath', {'id': 'clip_21'})
    E(g22, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g23 = E(g1, 'clipPath', {'id': 'clip_22'})
    E(g23, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g24 = E(g1, 'clipPath', {'id': 'clip_23'})
    E(g24, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g25 = E(g1, 'clipPath', {'id': 'clip_24'})
    E(g25, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g26 = E(g1, 'clipPath', {'id': 'clip_25'})
    E(g26, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g27 = E(g1, 'clipPath', {'id': 'clip_26'})
    E(g27, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g28 = E(g1, 'clipPath', {'id': 'clip_27'})
    E(g28, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g29 = E(g1, 'clipPath', {'id': 'clip_28'})
    E(g29, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g30 = E(g1, 'clipPath', {'id': 'clip_29'})
    E(g30, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g31 = E(g1, 'clipPath', {'id': 'clip_30'})
    E(g31, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g32 = E(g1, 'clipPath', {'id': 'clip_31'})
    E(g32, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g33 = E(g1, 'clipPath', {'id': 'clip_32'})
    E(g33, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g34 = E(g1, 'clipPath', {'id': 'clip_33'})
    E(g34, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g35 = E(g1, 'clipPath', {'id': 'clip_34'})
    E(g35, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g36 = E(g1, 'clipPath', {'id': 'clip_35'})
    E(g36, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g37 = E(g1, 'clipPath', {'id': 'clip_36'})
    E(g37, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g38 = E(g1, 'clipPath', {'id': 'clip_37'})
    E(g38, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g39 = E(g1, 'clipPath', {'id': 'clip_38'})
    E(g39, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g40 = E(g1, 'clipPath', {'id': 'clip_39'})
    E(g40, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g41 = E(g1, 'clipPath', {'id': 'clip_40'})
    E(g41, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g42 = E(g1, 'clipPath', {'id': 'clip_41'})
    E(g42, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g43 = E(g1, 'clipPath', {'id': 'clip_42'})
    E(g43, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g44 = E(g1, 'clipPath', {'id': 'clip_43'})
    E(g44, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g45 = E(g1, 'clipPath', {'id': 'clip_44'})
    E(g45, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g46 = E(g1, 'clipPath', {'id': 'clip_45'})
    E(g46, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g47 = E(g1, 'clipPath', {'id': 'clip_46'})
    E(g47, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g48 = E(g1, 'clipPath', {'id': 'clip_47'})
    E(g48, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g49 = E(g1, 'clipPath', {'id': 'clip_48'})
    E(g49, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g50 = E(g1, 'clipPath', {'id': 'clip_49'})
    E(g50, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g51 = E(g1, 'clipPath', {'id': 'clip_50'})
    E(g51, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g52 = E(g1, 'clipPath', {'id': 'clip_51'})
    E(g52, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g53 = E(g1, 'clipPath', {'id': 'clip_52'})
    E(g53, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g54 = E(g1, 'clipPath', {'id': 'clip_53'})
    E(g54, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g55 = E(g1, 'clipPath', {'id': 'clip_54'})
    E(g55, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g56 = E(g1, 'clipPath', {'id': 'clip_55'})
    E(g56, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g57 = E(g1, 'clipPath', {'id': 'clip_56'})
    E(g57, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g58 = E(g1, 'clipPath', {'id': 'clip_57'})
    E(g58, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g59 = E(g1, 'clipPath', {'id': 'clip_58'})
    E(g59, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g60 = E(g1, 'clipPath', {'id': 'clip_59'})
    E(g60, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g61 = E(g1, 'clipPath', {'id': 'clip_60'})
    E(g61, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g62 = E(g1, 'clipPath', {'id': 'clip_61'})
    E(g62, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g63 = E(g1, 'clipPath', {'id': 'clip_62'})
    E(g63, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g64 = E(g1, 'clipPath', {'id': 'clip_63'})
    E(g64, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g65 = E(g1, 'clipPath', {'id': 'clip_64'})
    E(g65, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g66 = E(g1, 'clipPath', {'id': 'clip_65'})
    E(g66, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g67 = E(g1, 'clipPath', {'id': 'clip_66'})
    E(g67, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g68 = E(g1, 'clipPath', {'id': 'clip_67'})
    E(g68, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g69 = E(g1, 'clipPath', {'id': 'clip_68'})
    E(g69, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g70 = E(g1, 'clipPath', {'id': 'clip_69'})
    E(g70, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g71 = E(g1, 'clipPath', {'id': 'clip_70'})
    E(g71, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g72 = E(g1, 'clipPath', {'id': 'clip_71'})
    E(g72, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g73 = E(g1, 'clipPath', {'id': 'clip_72'})
    E(g73, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g74 = E(g1, 'clipPath', {'id': 'clip_73'})
    E(g74, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g75 = E(g1, 'clipPath', {'id': 'clip_74'})
    E(g75, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g76 = E(g1, 'clipPath', {'id': 'clip_75'})
    E(g76, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g77 = E(g1, 'clipPath', {'id': 'clip_76'})
    E(g77, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g78 = E(g1, 'clipPath', {'id': 'clip_77'})
    E(g78, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g79 = E(g1, 'clipPath', {'id': 'clip_78'})
    E(g79, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g80 = E(g1, 'clipPath', {'id': 'clip_79'})
    E(g80, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g81 = E(g1, 'clipPath', {'id': 'clip_80'})
    E(g81, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g82 = E(g1, 'clipPath', {'id': 'clip_81'})
    E(g82, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g83 = E(g1, 'clipPath', {'id': 'clip_82'})
    E(g83, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g84 = E(g1, 'clipPath', {'id': 'clip_83'})
    E(g84, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g85 = E(g1, 'clipPath', {'id': 'clip_84'})
    E(g85, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g86 = E(g1, 'clipPath', {'id': 'clip_85'})
    E(g86, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g87 = E(g1, 'clipPath', {'id': 'clip_86'})
    E(g87, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g88 = E(g1, 'clipPath', {'id': 'clip_87'})
    E(g88, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g89 = E(g1, 'clipPath', {'id': 'clip_88'})
    E(g89, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g90 = E(g1, 'clipPath', {'id': 'clip_89'})
    E(g90, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g91 = E(g1, 'clipPath', {'id': 'clip_90'})
    E(g91, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g92 = E(g1, 'clipPath', {'id': 'clip_91'})
    E(g92, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g93 = E(g1, 'clipPath', {'id': 'clip_92'})
    E(g93, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g94 = E(g1, 'clipPath', {'id': 'clip_93'})
    E(g94, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g95 = E(g1, 'clipPath', {'id': 'clip_94'})
    E(g95, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g96 = E(g1, 'clipPath', {'id': 'clip_95'})
    E(g96, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g97 = E(g1, 'clipPath', {'id': 'clip_96'})
    E(g97, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g98 = E(g1, 'clipPath', {'id': 'clip_97'})
    E(g98, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g99 = E(g1, 'clipPath', {'id': 'clip_98'})
    E(g99, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g100 = E(g1, 'clipPath', {'id': 'clip_99'})
    E(g100, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g101 = E(g1, 'clipPath', {'id': 'clip_100'})
    E(g101, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g102 = E(g1, 'clipPath', {'id': 'clip_101'})
    E(g102, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g103 = E(g1, 'clipPath', {'id': 'clip_102'})
    E(g103, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g104 = E(g1, 'clipPath', {'id': 'clip_103'})
    E(g104, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g105 = E(g1, 'clipPath', {'id': 'clip_104'})
    E(g105, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g106 = E(g1, 'clipPath', {'id': 'clip_105'})
    E(g106, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g107 = E(g1, 'clipPath', {'id': 'clip_106'})
    E(g107, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g108 = E(g1, 'clipPath', {'id': 'clip_107'})
    E(g108, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g109 = E(g1, 'clipPath', {'id': 'clip_108'})
    E(g109, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g110 = E(g1, 'clipPath', {'id': 'clip_109'})
    E(g110, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g111 = E(g1, 'clipPath', {'id': 'clip_110'})
    E(g111, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g112 = E(g1, 'clipPath', {'id': 'clip_111'})
    E(g112, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g113 = E(g1, 'clipPath', {'id': 'clip_112'})
    E(g113, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g114 = E(g1, 'clipPath', {'id': 'clip_113'})
    E(g114, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g115 = E(g1, 'clipPath', {'id': 'clip_114'})
    E(g115, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g116 = E(g1, 'clipPath', {'id': 'clip_115'})
    E(g116, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g117 = E(g1, 'clipPath', {'id': 'clip_116'})
    E(g117, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g118 = E(g1, 'clipPath', {'id': 'clip_117'})
    E(g118, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g119 = E(g1, 'clipPath', {'id': 'clip_118'})
    E(g119, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g120 = E(g1, 'clipPath', {'id': 'clip_119'})
    E(g120, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g121 = E(g1, 'clipPath', {'id': 'clip_120'})
    E(g121, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g122 = E(g1, 'clipPath', {'id': 'clip_121'})
    E(g122, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g123 = E(g1, 'clipPath', {'id': 'clip_122'})
    E(g123, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g124 = E(g1, 'clipPath', {'id': 'clip_123'})
    E(g124, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g125 = E(g1, 'clipPath', {'id': 'clip_124'})
    E(g125, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g126 = E(g1, 'clipPath', {'id': 'clip_125'})
    E(g126, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g127 = E(g1, 'clipPath', {'id': 'clip_126'})
    E(g127, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g128 = E(g1, 'clipPath', {'id': 'clip_127'})
    E(g128, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g129 = E(g1, 'clipPath', {'id': 'clip_128'})
    E(g129, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g130 = E(g1, 'clipPath', {'id': 'clip_129'})
    E(g130, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g131 = E(g1, 'clipPath', {'id': 'clip_130'})
    E(g131, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g132 = E(g1, 'clipPath', {'id': 'clip_131'})
    E(g132, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g133 = E(g1, 'clipPath', {'id': 'clip_132'})
    E(g133, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g134 = E(g1, 'clipPath', {'id': 'clip_133'})
    E(g134, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g135 = E(g1, 'clipPath', {'id': 'clip_134'})
    E(g135, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g136 = E(g1, 'clipPath', {'id': 'clip_135'})
    E(g136, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g137 = E(g1, 'clipPath', {'id': 'clip_136'})
    E(g137, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g138 = E(g1, 'clipPath', {'id': 'clip_137'})
    E(g138, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g139 = E(g1, 'clipPath', {'id': 'clip_138'})
    E(g139, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g140 = E(g1, 'clipPath', {'id': 'clip_139'})
    E(g140, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g141 = E(g1, 'clipPath', {'id': 'clip_140'})
    E(g141, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g142 = E(g1, 'clipPath', {'id': 'clip_141'})
    E(g142, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g143 = E(g1, 'clipPath', {'id': 'clip_142'})
    E(g143, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g144 = E(g1, 'clipPath', {'id': 'clip_143'})
    E(g144, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g145 = E(g1, 'clipPath', {'id': 'clip_144'})
    E(g145, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g146 = E(g1, 'clipPath', {'id': 'clip_145'})
    E(g146, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g147 = E(g1, 'clipPath', {'id': 'clip_146'})
    E(g147, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g148 = E(g1, 'clipPath', {'id': 'clip_147'})
    E(g148, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g149 = E(g1, 'clipPath', {'id': 'clip_148'})
    E(g149, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g150 = E(g1, 'clipPath', {'id': 'clip_149'})
    E(g150, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g151 = E(g1, 'clipPath', {'id': 'clip_150'})
    E(g151, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g152 = E(g1, 'clipPath', {'id': 'clip_151'})
    E(g152, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g153 = E(g1, 'clipPath', {'id': 'clip_152'})
    E(g153, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g154 = E(g1, 'clipPath', {'id': 'clip_153'})
    E(g154, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g155 = E(g1, 'clipPath', {'id': 'clip_154'})
    E(g155, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g156 = E(g1, 'clipPath', {'id': 'clip_155'})
    E(g156, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g157 = E(g1, 'clipPath', {'id': 'clip_156'})
    E(g157, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g158 = E(g1, 'clipPath', {'id': 'clip_157'})
    E(g158, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g159 = E(g1, 'clipPath', {'id': 'clip_158'})
    E(g159, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g160 = E(g1, 'clipPath', {'id': 'clip_159'})
    E(g160, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g161 = E(g1, 'clipPath', {'id': 'clip_160'})
    E(g161, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g162 = E(g1, 'clipPath', {'id': 'clip_161'})
    E(g162, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g163 = E(g1, 'clipPath', {'id': 'clip_162'})
    E(g163, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g164 = E(g1, 'clipPath', {'id': 'clip_163'})
    E(g164, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g165 = E(g1, 'clipPath', {'id': 'clip_164'})
    E(g165, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g166 = E(g1, 'clipPath', {'id': 'clip_165'})
    E(g166, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g167 = E(g1, 'clipPath', {'id': 'clip_166'})
    E(g167, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g168 = E(g1, 'clipPath', {'id': 'clip_167'})
    E(g168, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g169 = E(g1, 'clipPath', {'id': 'clip_168'})
    E(g169, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g170 = E(g1, 'clipPath', {'id': 'clip_169'})
    E(g170, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g171 = E(g1, 'clipPath', {'id': 'clip_170'})
    E(g171, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g172 = E(g1, 'clipPath', {'id': 'clip_171'})
    E(g172, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g173 = E(g1, 'clipPath', {'id': 'clip_172'})
    E(g173, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g174 = E(g1, 'clipPath', {'id': 'clip_173'})
    E(g174, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g175 = E(g1, 'clipPath', {'id': 'clip_174'})
    E(g175, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g176 = E(g1, 'clipPath', {'id': 'clip_175'})
    E(g176, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g177 = E(g1, 'clipPath', {'id': 'clip_176'})
    E(g177, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g178 = E(g1, 'clipPath', {'id': 'clip_177'})
    E(g178, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g179 = E(g1, 'clipPath', {'id': 'clip_178'})
    E(g179, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g180 = E(g1, 'clipPath', {'id': 'clip_179'})
    E(g180, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g181 = E(g1, 'clipPath', {'id': 'clip_180'})
    E(g181, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g182 = E(g1, 'clipPath', {'id': 'clip_181'})
    E(g182, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g183 = E(g1, 'clipPath', {'id': 'clip_182'})
    E(g183, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g184 = E(g1, 'clipPath', {'id': 'clip_183'})
    E(g184, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g185 = E(g1, 'clipPath', {'id': 'clip_184'})
    E(g185, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g186 = E(g1, 'clipPath', {'id': 'clip_185'})
    E(g186, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g187 = E(g1, 'clipPath', {'id': 'clip_186'})
    E(g187, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g188 = E(g1, 'clipPath', {'id': 'clip_187'})
    E(g188, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g189 = E(g1, 'clipPath', {'id': 'clip_188'})
    E(g189, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g190 = E(g1, 'clipPath', {'id': 'clip_189'})
    E(g190, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g191 = E(g1, 'clipPath', {'id': 'clip_190'})
    E(g191, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g192 = E(g1, 'clipPath', {'id': 'clip_191'})
    E(g192, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g193 = E(g1, 'clipPath', {'id': 'clip_192'})
    E(g193, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g194 = E(g1, 'clipPath', {'id': 'clip_193'})
    E(g194, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g195 = E(g1, 'clipPath', {'id': 'clip_194'})
    E(g195, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g196 = E(g1, 'clipPath', {'id': 'clip_195'})
    E(g196, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g197 = E(g1, 'clipPath', {'id': 'clip_196'})
    E(g197, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g198 = E(g1, 'clipPath', {'id': 'clip_197'})
    E(g198, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g199 = E(g1, 'clipPath', {'id': 'clip_198'})
    E(g199, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g200 = E(g1, 'clipPath', {'id': 'clip_199'})
    E(g200, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g201 = E(g1, 'clipPath', {'id': 'clip_200'})
    E(g201, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g202 = E(g1, 'clipPath', {'id': 'clip_201'})
    E(g202, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g203 = E(g1, 'clipPath', {'id': 'clip_202'})
    E(g203, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g204 = E(g1, 'clipPath', {'id': 'clip_203'})
    E(g204, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g205 = E(g1, 'clipPath', {'id': 'clip_204'})
    E(g205, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g206 = E(g1, 'clipPath', {'id': 'clip_205'})
    E(g206, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g207 = E(g1, 'clipPath', {'id': 'clip_206'})
    E(g207, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g208 = E(g1, 'clipPath', {'id': 'clip_207'})
    E(g208, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g209 = E(g1, 'clipPath', {'id': 'clip_208'})
    E(g209, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g210 = E(g1, 'clipPath', {'id': 'clip_209'})
    E(g210, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g211 = E(g1, 'clipPath', {'id': 'clip_210'})
    E(g211, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g212 = E(g1, 'clipPath', {'id': 'clip_211'})
    E(g212, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g213 = E(g1, 'clipPath', {'id': 'clip_212'})
    E(g213, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g214 = E(g1, 'clipPath', {'id': 'clip_213'})
    E(g214, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g215 = E(g1, 'clipPath', {'id': 'clip_214'})
    E(g215, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g216 = E(g1, 'clipPath', {'id': 'clip_215'})
    E(g216, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g217 = E(g1, 'clipPath', {'id': 'clip_216'})
    E(g217, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g218 = E(g1, 'clipPath', {'id': 'clip_217'})
    E(g218, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g219 = E(g1, 'clipPath', {'id': 'clip_218'})
    E(g219, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g220 = E(g1, 'clipPath', {'id': 'clip_219'})
    E(g220, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g221 = E(g1, 'clipPath', {'id': 'clip_220'})
    E(g221, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g222 = E(g1, 'clipPath', {'id': 'clip_221'})
    E(g222, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g223 = E(g1, 'clipPath', {'id': 'clip_222'})
    E(g223, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g224 = E(g1, 'clipPath', {'id': 'clip_223'})
    E(g224, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g225 = E(g1, 'clipPath', {'id': 'clip_224'})
    E(g225, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g226 = E(g1, 'clipPath', {'id': 'clip_225'})
    E(g226, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g227 = E(g1, 'clipPath', {'id': 'clip_226'})
    E(g227, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g228 = E(g1, 'clipPath', {'id': 'clip_227'})
    E(g228, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g229 = E(g1, 'clipPath', {'id': 'clip_228'})
    E(g229, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g230 = E(g1, 'clipPath', {'id': 'clip_229'})
    E(g230, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g231 = E(g1, 'clipPath', {'id': 'clip_230'})
    E(g231, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g232 = E(g1, 'clipPath', {'id': 'clip_231'})
    E(g232, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g233 = E(g1, 'clipPath', {'id': 'clip_232'})
    E(g233, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g234 = E(g1, 'clipPath', {'id': 'clip_233'})
    E(g234, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g235 = E(g1, 'clipPath', {'id': 'clip_234'})
    E(g235, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g236 = E(g1, 'clipPath', {'id': 'clip_235'})
    E(g236, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g237 = E(g1, 'clipPath', {'id': 'clip_236'})
    E(g237, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g238 = E(g1, 'clipPath', {'id': 'clip_237'})
    E(g238, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g239 = E(g1, 'clipPath', {'id': 'clip_238'})
    E(g239, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g240 = E(g1, 'clipPath', {'id': 'clip_239'})
    E(g240, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g241 = E(g1, 'clipPath', {'id': 'clip_240'})
    E(g241, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g242 = E(g1, 'clipPath', {'id': 'clip_241'})
    E(g242, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g243 = E(g1, 'clipPath', {'id': 'clip_242'})
    E(g243, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g244 = E(g1, 'clipPath', {'id': 'clip_243'})
    E(g244, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g245 = E(g1, 'clipPath', {'id': 'clip_244'})
    E(g245, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g246 = E(root, 'g', {})
    g247 = E(g246, 'g', {'clip-path': 'url(#clip_1)'})
    g248 = E(g247, 'g', {})
    g249 = E(g248, 'g', {'clip-path': 'url(#clip_2)'})
    g250 = E(g249, 'g', {'clip-path': 'url(#clip_3)'})
    E(g250, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M0 .000061035H960V540.00009H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M83.16 297.44C83.16 301.97 86.831 305.64 91.36 305.64H218.36C222.89 305.64 226.56 301.97 226.56 297.44V264.64C226.56 260.11 222.89 256.44 218.36 256.44H91.36C86.831 256.44 83.16 260.11 83.16 264.64Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g251 = E(g249, 'g', {'clip-path': 'url(#clip_4)'})
    x252 = E(g251, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f01']})
    S(x252, 't0001', x='91.632 105.82044 112.906688 119.11513 127.14301 131.5799 139.60778', y='-284.5', n=7)
    g253 = E(g249, 'g', {'clip-path': 'url(#clip_5)'})
    x254 = E(g253, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f01']})
    S(x254, 't0002', x='95.232 104.10577 109.42045 117.40045 124.486698 131.57294 137.8133', y='-265.3', n=7)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M59.4 393.84H94.2V429.96H59.4Z'})
    g255 = E(g249, 'g', {'clip-path': 'url(#clip_6)'})
    x256 = E(g255, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x256, 't0003', x='70.752', y='-406.9', n=1)
    g257 = E(g249, 'g', {'clip-path': 'url(#clip_7)'})
    x258 = E(g257, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f01']})
    S(x258, 't0004', x='167.52 175.54788 182.63413 187.9488 192.38568 199.47193 207.45192 211.8888 218.97504', y='-309.5', n=9)
    g259 = E(g249, 'g', {'clip-path': 'url(#clip_8)'})
    x260 = E(g259, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f01']})
    S(x260, 't0005', x='82.392 89.47824 97.490169 105.51805 111.726497 116.163379 121.47806 128.5643 133.00118 141.02906 145.46593', y='-309.5', n=11)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M173.4 487.18C173.4 491.37 176.79 494.76 180.98 494.76H211.3C215.49 494.76 218.88 491.37 218.88 487.18V332.66C218.88 328.47 215.49 325.08 211.3 325.08H180.98C176.79 325.08 173.4 328.47 173.4 332.66Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M93.84 485.86C93.84 490.05 97.234 493.44 101.42 493.44H131.74C135.93 493.44 139.32 490.05 139.32 485.86V331.22C139.32 327.03 135.93 323.64 131.74 323.64H101.42C97.234 323.64 93.84 327.03 93.84 331.22Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M134.58 446.86 177.75 465.9'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M134.7 381.87 177.68 465.9'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M134.7 381.9 177.74 356.01'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M134.58 446.82 177.75 422.53'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M177.66 465.9C177.66 475.77 185.67 483.78 195.54 483.78 205.41 483.78 213.42 475.77 213.42 465.9 213.42 456.03 205.41 448.02 195.54 448.02 185.67 448.02 177.66 456.03 177.66 465.9Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M182.64 454.32H207.84V476.28H182.64Z'})
    g261 = E(g249, 'g', {'clip-path': 'url(#clip_9)'})
    x262 = E(g261, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x262, 't0006', x='186.53', y='-461.28', n=1)
    g263 = E(g249, 'g', {'clip-path': 'url(#clip_10)'})
    x264 = E(g263, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x264, 't0007', x='197.45', y='-458.04', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M177.66 422.58C177.66 432.45 185.67 440.46 195.54 440.46 205.41 440.46 213.42 432.45 213.42 422.58 213.42 412.71 205.41 404.7 195.54 404.7 185.67 404.7 177.66 412.71 177.66 422.58Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M182.28 410.4H207.84V432.36H182.28Z'})
    g265 = E(g249, 'g', {'clip-path': 'url(#clip_11)'})
    x266 = E(g265, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x266, 't0008', x='186.14', y='-417.29', n=1)
    g267 = E(g249, 'g', {'clip-path': 'url(#clip_12)'})
    x268 = E(g267, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x268, 't0009', x='197.42', y='-414.05', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M98.82 446.82C98.82 456.69 106.83 464.7 116.7 464.7 126.57 464.7 134.58 456.69 134.58 446.82 134.58 436.95 126.57 428.94 116.7 428.94 106.83 428.94 98.82 436.95 98.82 446.82Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M105.96 435.84H128.4V457.8H105.96Z'})
    g269 = E(g249, 'g', {'clip-path': 'url(#clip_13)'})
    x270 = E(g269, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.984', 'font-family': F['f02']})
    S(x270, 't0010', x='109.82', y='-442.78', n=1)
    g271 = E(g249, 'g', {'clip-path': 'url(#clip_14)'})
    x272 = E(g271, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.664', 'font-family': F['f02']})
    S(x272, 't0011', x='117.98', y='-439.54', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M177.78 355.98C177.78 365.85 185.76 373.86 195.6 373.86 205.44 373.86 213.42 365.85 213.42 355.98 213.42 346.11 205.44 338.1 195.6 338.1 185.76 338.1 177.78 346.11 177.78 355.98Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M182.16 344.76H210.96V366.12H182.16Z'})
    g273 = E(g249, 'g', {'clip-path': 'url(#clip_15)'})
    x274 = E(g273, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x274, 't0012', x='186.05', y='-351.12', n=1)
    g275 = E(g249, 'g', {'clip-path': 'url(#clip_16)'})
    x276 = E(g275, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x276, 't0013', x='196.85', y='-347.88', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M99.06 381.84C99.06 391.68 107.04 399.66 116.88 399.66 126.72 399.66 134.7 391.68 134.7 381.84 134.7 372 126.72 364.02 116.88 364.02 107.04 364.02 99.06 372 99.06 381.84Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M105.6 371.4H128.04V392.76H105.6Z'})
    g277 = E(g249, 'g', {'clip-path': 'url(#clip_17)'})
    x278 = E(g277, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.984', 'font-family': F['f02']})
    S(x278, 't0014', x='109.49', y='-377.78', n=1)
    g279 = E(g249, 'g', {'clip-path': 'url(#clip_18)'})
    x280 = E(g279, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x280, 't0015', x='117.17', y='-374.52', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M117.18 422.46V405.96'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M195.66 397.26V380.76'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M59.4 137.88H96.600009V174.6H59.4Z'})
    g281 = E(g249, 'g', {'clip-path': 'url(#clip_19)'})
    x282 = E(g281, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x282, 't0016', x='71.112', y='-154.75', n=1)
    g283 = E(g249, 'g', {'clip-path': 'url(#clip_20)'})
    x284 = E(g283, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x284, 't0017', x='68.232', y='-150.91', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M164.88 262.56H232.32V295.68H164.88Z'})
    g285 = E(g249, 'g', {'clip-path': 'url(#clip_21)'})
    x286 = E(g285, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x286, 't0018', x='173.98', y='-274.9', n=1)
    g287 = E(g249, 'g', {'clip-path': 'url(#clip_22)'})
    x288 = E(g287, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x288, 't0019', x='171.1', y='-274.9', n=1)
    g289 = E(g249, 'g', {'clip-path': 'url(#clip_23)'})
    x290 = E(g289, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x290, 't0020', x='181.42', y='-274.9', n=1)
    g291 = E(g249, 'g', {'clip-path': 'url(#clip_24)'})
    x292 = E(g291, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x292, 't0021', x='193.18', y='-278.5', n=1)
    g293 = E(g249, 'g', {'clip-path': 'url(#clip_25)'})
    x294 = E(g293, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x294, 't0022', x='188.86', y='-274.9', n=1)
    g295 = E(g249, 'g', {'clip-path': 'url(#clip_26)'})
    x296 = E(g295, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x296, 't0023', x='199.78', y='-274.9', n=1)
    g297 = E(g249, 'g', {'clip-path': 'url(#clip_27)'})
    x298 = E(g297, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x298, 't0024', x='205.54', y='-274.9', n=1)
    g299 = E(g249, 'g', {'clip-path': 'url(#clip_28)'})
    x300 = E(g299, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x300, 't0025', x='216.46', y='-274.9', n=1)
    g301 = E(g249, 'g', {'clip-path': 'url(#clip_29)'})
    x302 = E(g301, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.984', 'font-family': F['f01']})
    S(x302, 't0026', x='167.93 175.95397 183.05086 188.3096 192.75316 199.85005 207.84206 212.28562 219.3825', y='-242.23', n=9)
    g303 = E(g249, 'g', {'clip-path': 'url(#clip_30)'})
    x304 = E(g303, 'text', {'fill': P['c09'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f01']})
    S(x304, 't0027', x='86.736 93.82224 101.83417 109.86205 116.070499 120.50738 125.82206 132.9083 137.34517 145.37305 149.80992', y='-242.42', n=11)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M173.88 230.98C173.88 235.17 177.27 238.56 181.46 238.56H211.78C215.97 238.56 219.36 235.17 219.36 230.98V76.34C219.36 72.154 215.97 68.76 211.78 68.76H181.46C177.27 68.76 173.88 72.154 173.88 76.34Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M95.04 229.66C95.04 233.85 98.434 237.24 102.62 237.24H132.94C137.13 237.24 140.52 233.85 140.52 229.66V75.02C140.52 70.834 137.13 67.44 132.94 67.44H102.62C98.434 67.44 95.04 70.834 95.04 75.02Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.25,2.25', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M135.78 190.66 178.95 209.7'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M135.9 125.67 178.88 209.7'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M135.9 125.7 178.94 99.812'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.25,2.25', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M135.78 190.62 178.95 166.33'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M178.98 209.7C178.98 219.57 186.96 227.58 196.8 227.58 206.64 227.58 214.62 219.57 214.62 209.7 214.62 199.83 206.64 191.82 196.8 191.82 186.96 191.82 178.98 199.83 178.98 209.7Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M183.84 198.12H209.04V220.07999H183.84Z'})
    g305 = E(g249, 'g', {'clip-path': 'url(#clip_31)'})
    x306 = E(g305, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x306, 't0028', x='187.75', y='-205.01', n=1)
    g307 = E(g249, 'g', {'clip-path': 'url(#clip_32)'})
    x308 = E(g307, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x308, 't0029', x='198.67', y='-201.77', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M178.98 166.38C178.98 176.25 186.96 184.26 196.8 184.26 206.64 184.26 214.62 176.25 214.62 166.38 214.62 156.51 206.64 148.5 196.8 148.5 186.96 148.5 178.98 156.51 178.98 166.38Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M183.48 154.2H209.04V176.16H183.48Z'})
    g309 = E(g249, 'g', {'clip-path': 'url(#clip_33)'})
    x310 = E(g309, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x310, 't0030', x='187.37', y='-161.02', n=1)
    g311 = E(g249, 'g', {'clip-path': 'url(#clip_34)'})
    x312 = E(g311, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x312, 't0031', x='198.65', y='-157.78', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.25,2.25', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M100.02 190.62C100.02 200.49 108.03 208.5 117.9 208.5 127.77 208.5 135.78 200.49 135.78 190.62 135.78 180.75 127.77 172.74 117.9 172.74 108.03 172.74 100.02 180.75 100.02 190.62Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M110.16 179.04H133.92V198.95999H110.16Z'})
    g313 = E(g249, 'g', {'clip-path': 'url(#clip_35)'})
    x314 = E(g313, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x314, 't0032', x='116.38', y='-183.31', n=1)
    g315 = E(g249, 'g', {'clip-path': 'url(#clip_36)'})
    x316 = E(g315, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x316, 't0033', x='114.1', y='-183.31', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M178.98 99.78C178.98 109.65 186.99 117.66 196.86 117.66 206.73 117.66 214.74 109.65 214.74 99.78 214.74 89.905 206.73 81.9 196.86 81.9 186.99 81.9 178.98 89.905 178.98 99.78Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M183.36 88.56H212.16V109.92H183.36Z'})
    g317 = E(g249, 'g', {'clip-path': 'url(#clip_37)'})
    x318 = E(g317, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x318, 't0034', x='187.27', y='-94.848', n=1)
    g319 = E(g249, 'g', {'clip-path': 'url(#clip_38)'})
    x320 = E(g319, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x320, 't0035', x='198.07', y='-91.608', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M100.26 125.64C100.26 135.48 108.24 143.46 118.08 143.46 127.92 143.46 135.9 135.48 135.9 125.64 135.9 115.8 127.92 107.82 118.08 107.82 108.24 107.82 100.26 115.8 100.26 125.64Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M106.8 115.2H129.36V136.56H106.8Z'})
    g321 = E(g249, 'g', {'clip-path': 'url(#clip_39)'})
    x322 = E(g321, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x322, 't0036', x='110.71', y='-121.51', n=1)
    g323 = E(g249, 'g', {'clip-path': 'url(#clip_40)'})
    x324 = E(g323, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x324, 't0037', x='118.39', y='-118.27', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M118.5 166.26V149.76'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M196.86 141.06V124.56'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.25,2.25', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M135.78 190.62 179.01 99.736'})
    g325 = E(g249, 'g', {'clip-path': 'url(#clip_41)'})
    x326 = E(g325, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '14.04', 'font-family': F['f03']})
    S(x326, 't0038', x='94.872 102.594 110.316 118.038 125.81616 133.53816', y='-213', n=6)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M161.13 315.3 161.51 253.02H160.01L159.63 315.3ZM163.76 254.04 160.79 248.02 157.76 254Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M223.02 414.33H241.24V412.83H223.02ZM240.24 416.58 246.24 413.58 240.24 410.58Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M59.46 56.1H235.13999V497.94H59.46Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M223.26 157.89H241.48V156.39H223.26ZM240.48 160.14 246.48 157.14 240.48 154.14Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M247.62 282.9H512.1V497.7H247.62Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M255.24 426.06C255.24 430 258.44 433.2 262.38 433.2H325.02C328.96 433.2 332.16 430 332.16 426.06V397.5C332.16 393.56 328.96 390.36 325.02 390.36H262.38C258.44 390.36 255.24 393.56 255.24 397.5Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    g327 = E(g249, 'g', {'clip-path': 'url(#clip_42)'})
    x328 = E(g327, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x328, 't0039', x='267.19 279.07 291.544', y='-406.32', n=3)
    g329 = E(g249, 'g', {'clip-path': 'url(#clip_43)'})
    x330 = E(g329, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x330, 't0040', x='304.03', y='-402.6', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M288.12 377.24C288.12 380.11 290.45 382.44 293.32 382.44H327.08C329.95 382.44 332.28 380.11 332.28 377.24V356.44C332.28 353.57 329.95 351.24 327.08 351.24H293.32C290.45 351.24 288.12 353.57 288.12 356.44Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    g331 = E(g249, 'g', {'clip-path': 'url(#clip_44)'})
    x332 = E(g331, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -.16246374 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x332, 't0041', x='180.02535', y='-360.17', n=1)
    x333 = E(g331, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -.16246374 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x333, 't0042', x='180.02535', y='-360.17', n=1)
    g334 = E(g249, 'g', {'clip-path': 'url(#clip_45)'})
    x335 = E(g334, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '12', 'font-family': F['f02']})
    S(x335, 't0043', x='311.23', y='-355.73', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M288.84 336.92C288.84 339.79 291.17 342.12 294.04 342.12H326.48C329.35 342.12 331.68 339.79 331.68 336.92V316.12C331.68 313.25 329.35 310.92 326.48 310.92H294.04C291.17 310.92 288.84 313.25 288.84 316.12Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    g336 = E(g249, 'g', {'clip-path': 'url(#clip_46)'})
    x337 = E(g336, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x337, 't0044', x='297.29', y='-319.99', n=1)
    g338 = E(g249, 'g', {'clip-path': 'url(#clip_47)'})
    x339 = E(g338, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '12', 'font-family': F['f02']})
    S(x339, 't0045', x='308.69', y='-315.55', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M282.55 365.66H273.93L275.05 366.78V326.51L273.93 327.63H283.38V325.38H272.8V367.91H282.55ZM281.43 370.16 288.18 366.78 281.43 363.41ZM282.26 329.88 289.01 326.51 282.26 323.13Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M262.74 390.3V346.25'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M261.78 347.1H274.16'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M341.46 414.33H359.68V412.83H341.46ZM358.68 416.58 364.68 413.58 358.68 410.58Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M450.72 487.32C450.72 491.5 454.1 494.88 458.28 494.88H488.52C492.69 494.88 496.07 491.5 496.07 487.32V332.64C496.07 328.46 492.69 325.08 488.52 325.08H458.28C454.1 325.08 450.72 328.46 450.72 332.64Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M371.16 485.88C371.16 490.06 374.54 493.44 378.72 493.44H408.96C413.13 493.44 416.51 490.06 416.51 485.88V331.2C416.51 327.02 413.13 323.64 408.96 323.64H378.72C374.54 323.64 371.16 327.02 371.16 331.2Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M411.78 446.86 454.95 465.9'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M412.02 381.87 455 465.9'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M412.02 381.9 455.06 356.01'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M411.78 446.82 454.95 422.53'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M454.98 465.9C454.98 475.77 462.96 483.78 472.8 483.78 482.64 483.78 490.62 475.77 490.62 465.9 490.62 456.03 482.64 448.02 472.8 448.02 462.96 448.02 454.98 456.03 454.98 465.9Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M458.52 452.64H489.12V476.28004H458.52Z'})
    g340 = E(g249, 'g', {'clip-path': 'url(#clip_48)'})
    x341 = E(g340, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x341, 't0046', x='462.41', y='-461.04', n=1)
    g342 = E(g249, 'g', {'clip-path': 'url(#clip_49)'})
    x343 = E(g342, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x343, 't0047', x='470.69', y='-457.8', n=1)
    g344 = E(g249, 'g', {'clip-path': 'url(#clip_50)'})
    x345 = E(g344, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '9.6', 'font-family': F['f02']})
    S(x345, 't0048', x='479.95', y='-455.4', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M454.98 422.58C454.98 432.45 462.96 440.46 472.8 440.46 482.64 440.46 490.62 432.45 490.62 422.58 490.62 412.71 482.64 404.7 472.8 404.7 462.96 404.7 454.98 412.71 454.98 422.58Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M459.48 409.44H490.08003V433.2H459.48Z'})
    g346 = E(g249, 'g', {'clip-path': 'url(#clip_51)'})
    x347 = E(g346, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x347, 't0049', x='463.42', y='-417.89', n=1)
    g348 = E(g249, 'g', {'clip-path': 'url(#clip_52)'})
    x349 = E(g348, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x349, 't0050', x='471.7', y='-414.65', n=1)
    g350 = E(g249, 'g', {'clip-path': 'url(#clip_53)'})
    x351 = E(g350, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '9.6', 'font-family': F['f02']})
    S(x351, 't0051', x='480.94', y='-412.25', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M376.02 446.88C376.02 456.72 384.03 464.7 393.9 464.7 403.77 464.7 411.78 456.72 411.78 446.88 411.78 437.04 403.77 429.06 393.9 429.06 384.03 429.06 376.02 437.04 376.02 446.88Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M381.12 435.6H405.36V456.36003H381.12Z'})
    g352 = E(g249, 'g', {'clip-path': 'url(#clip_54)'})
    x353 = E(g352, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '14.04', 'font-family': F['f02']})
    S(x353, 't0052', x='384.67', y='-443.06', n=1)
    g354 = E(g249, 'g', {'clip-path': 'url(#clip_55)'})
    x355 = E(g354, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '10.2', 'font-family': F['f02']})
    S(x355, 't0053', x='391.87', y='-440.18', n=1)
    g356 = E(g249, 'g', {'clip-path': 'url(#clip_56)'})
    x357 = E(g356, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '8.4', 'font-family': F['f02']})
    S(x357, 't0054', x='397.27', y='-438.14', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M454.98 355.98C454.98 365.85 462.99 373.86 472.86 373.86 482.73 373.86 490.74 365.85 490.74 355.98 490.74 346.11 482.73 338.1 472.86 338.1 462.99 338.1 454.98 346.11 454.98 355.98Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M456.48 343.32H491.16V366.96003H456.48Z'})
    g358 = E(g249, 'g', {'clip-path': 'url(#clip_57)'})
    x359 = E(g358, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x359, 't0055', x='460.49', y='-351.67', n=1)
    g360 = E(g249, 'g', {'clip-path': 'url(#clip_58)'})
    x361 = E(g360, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x361, 't0056', x='468.77', y='-348.43', n=1)
    g362 = E(g249, 'g', {'clip-path': 'url(#clip_59)'})
    x363 = E(g362, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '9.6', 'font-family': F['f02']})
    S(x363, 't0057', x='478.01', y='-346.03', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M376.26 381.9C376.26 391.77 384.27 399.78 394.14 399.78 404.01 399.78 412.02 391.77 412.02 381.9 412.02 372.03 404.01 364.02 394.14 364.02 384.27 364.02 376.26 372.03 376.26 381.9Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M394.5 422.46V405.96'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M472.86 397.26V380.76'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M379.56 370.08H408.12V393.59999H379.56Z'})
    g364 = E(g249, 'g', {'clip-path': 'url(#clip_60)'})
    x365 = E(g364, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x365, 't0058', x='383.45', y='-378.36', n=1)
    g366 = E(g249, 'g', {'clip-path': 'url(#clip_61)'})
    x367 = E(g366, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x367, 't0059', x='391.73', y='-375.12', n=1)
    g368 = E(g249, 'g', {'clip-path': 'url(#clip_62)'})
    x369 = E(g368, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '9.6', 'font-family': F['f02']})
    S(x369, 't0060', x='397.97', y='-372.72', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M370.92 293.52H396.84004V318.36H370.92Z'})
    g370 = E(g249, 'g', {'clip-path': 'url(#clip_63)'})
    x371 = E(g370, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x371, 't0061', x='374.9', y='-302.93', n=1)
    g372 = E(g249, 'g', {'clip-path': 'url(#clip_64)'})
    x373 = E(g372, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x373, 't0062', x='383.18', y='-299.69', n=1)
    g374 = E(g249, 'g', {'clip-path': 'url(#clip_65)'})
    x375 = E(g374, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '9.6', 'font-family': F['f02']})
    S(x375, 't0063', x='389.81', y='-297.17', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M397.32 313.78C397.32 315.51 398.73 316.92 400.46 316.92H413.38C415.11 316.92 416.52 315.51 416.52 313.78V301.22C416.52 299.49 415.11 298.08 413.38 298.08H400.46C398.73 298.08 397.32 299.49 397.32 301.22Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M397.32 313.78C397.32 315.51 398.73 316.92 400.46 316.92H413.38C415.11 316.92 416.52 315.51 416.52 313.78V301.22C416.52 299.49 415.11 298.08 413.38 298.08H400.46C398.73 298.08 397.32 299.49 397.32 301.22Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M446.88 290.64H477.72V318.24003H446.88Z'})
    g376 = E(g249, 'g', {'clip-path': 'url(#clip_66)'})
    x377 = E(g376, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x377, 't0064', x='450.82', y='-302.86', n=1)
    g378 = E(g249, 'g', {'clip-path': 'url(#clip_67)'})
    x379 = E(g378, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x379, 't0065', x='459.1', y='-299.62', n=1)
    g380 = E(g249, 'g', {'clip-path': 'url(#clip_68)'})
    x381 = E(g380, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '9.6', 'font-family': F['f02']})
    S(x381, 't0066', x='468.58', y='-297.1', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M476.76 312.94C476.76 314.67 478.17 316.08 479.9 316.08H492.82C494.55 316.08 495.96 314.67 495.96 312.94V300.38C495.96 298.65 494.55 297.24 492.82 297.24H479.9C478.17 297.24 476.76 298.65 476.76 300.38Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M476.76 312.94C476.76 314.67 478.17 316.08 479.9 316.08H492.82C494.55 316.08 495.96 314.67 495.96 312.94V300.38C495.96 298.65 494.55 297.24 492.82 297.24H479.9C478.17 297.24 476.76 298.65 476.76 300.38Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M451.92 231.1C451.92 235.29 455.31 238.68 459.5 238.68H489.82C494.01 238.68 497.4 235.29 497.4 231.1V76.58C497.4 72.394 494.01 69 489.82 69H459.5C455.31 69 451.92 72.394 451.92 76.58Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M372.36 229.78C372.36 233.97 375.75 237.36 379.94 237.36H410.26C414.45 237.36 417.84 233.97 417.84 229.78V75.14C417.84 70.954 414.45 67.56 410.26 67.56H379.94C375.75 67.56 372.36 70.954 372.36 75.14Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.25,2.25', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M413.1 190.78 456.27 209.82'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M413.22 125.79 456.2 209.82'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M413.22 125.82 456.26 99.932'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.25,2.25', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M413.1 190.74 456.27 166.45'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M456.18 209.82C456.18 219.69 464.19 227.7 474.06 227.7 483.93 227.7 491.94 219.69 491.94 209.82 491.94 199.95 483.93 191.94 474.06 191.94 464.19 191.94 456.18 199.95 456.18 209.82Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M457.2 196.44H491.52003V220.08H457.2Z'})
    g382 = E(g249, 'g', {'clip-path': 'url(#clip_69)'})
    x383 = E(g382, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x383, 't0067', x='462.94', y='-204.82', n=1)
    g384 = E(g249, 'g', {'clip-path': 'url(#clip_70)'})
    x385 = E(g384, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x385, 't0068', x='473.14', y='-201.58', n=1)
    g386 = E(g249, 'g', {'clip-path': 'url(#clip_71)'})
    x387 = E(g386, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '9.6', 'font-family': F['f02']})
    S(x387, 't0069', x='482.38', y='-199.18', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M456.18 166.5C456.18 176.37 464.19 184.38 474.06 184.38 483.93 184.38 491.94 176.37 491.94 166.5 491.94 156.63 483.93 148.62 474.06 148.62 464.19 148.62 456.18 156.63 456.18 166.5Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M456.12 152.52H490.44V176.28H456.12Z'})
    g388 = E(g249, 'g', {'clip-path': 'url(#clip_72)'})
    x389 = E(g388, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x389, 't0070', x='461.86', y='-160.94', n=1)
    g390 = E(g249, 'g', {'clip-path': 'url(#clip_73)'})
    x391 = E(g390, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x391, 't0071', x='472.06', y='-157.7', n=1)
    g392 = E(g249, 'g', {'clip-path': 'url(#clip_74)'})
    x393 = E(g392, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '9.6', 'font-family': F['f02']})
    S(x393, 't0072', x='481.32', y='-155.3', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.25,2.25', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M377.34 190.74C377.34 200.61 385.35 208.62 395.22 208.62 405.09 208.62 413.1 200.61 413.1 190.74 413.1 180.87 405.09 172.86 395.22 172.86 385.35 172.86 377.34 180.87 377.34 190.74Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M382.8 177.72H421.08V199.08H382.8Z'})
    g394 = E(g249, 'g', {'clip-path': 'url(#clip_75)'})
    x395 = E(g394, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x395, 't0073', x='388.51', y='-183.96', n=1)
    g396 = E(g249, 'g', {'clip-path': 'url(#clip_76)'})
    x397 = E(g396, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x397, 't0074', x='399.91', y='-180.96', n=1)
    g398 = E(g249, 'g', {'clip-path': 'url(#clip_77)'})
    x399 = E(g398, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x399, 't0075', x='398.59', y='-180.72', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M456.3 99.9C456.3 109.77 464.28 117.78 474.12 117.78 483.96 117.78 491.94 109.77 491.94 99.9 491.94 90.025 483.96 82.02 474.12 82.02 464.28 82.02 456.3 90.025 456.3 99.9Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M455.4 87.24H493.68V110.88H455.4Z'})
    g400 = E(g249, 'g', {'clip-path': 'url(#clip_78)'})
    x401 = E(g400, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x401, 't0076', x='461.14', y='-95.496', n=1)
    g402 = E(g249, 'g', {'clip-path': 'url(#clip_79)'})
    x403 = E(g402, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x403, 't0077', x='471.34', y='-92.256', n=1)
    g404 = E(g249, 'g', {'clip-path': 'url(#clip_80)'})
    x405 = E(g404, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '9.6', 'font-family': F['f02']})
    S(x405, 't0078', x='480.58', y='-89.856', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M377.58 125.76C377.58 135.6 385.56 143.58 395.4 143.58 405.24 143.58 413.22 135.6 413.22 125.76 413.22 115.92 405.24 107.94 395.4 107.94 385.56 107.94 377.58 115.92 377.58 125.76Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M379.44 113.04H411.84V136.56H379.44Z'})
    g406 = E(g249, 'g', {'clip-path': 'url(#clip_81)'})
    x407 = E(g406, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x407, 't0079', x='385.2', y='-121.27', n=1)
    g408 = E(g249, 'g', {'clip-path': 'url(#clip_82)'})
    x409 = E(g408, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x409, 't0080', x='395.4', y='-118.03', n=1)
    g410 = E(g249, 'g', {'clip-path': 'url(#clip_83)'})
    x411 = E(g410, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '9.6', 'font-family': F['f02']})
    S(x411, 't0081', x='401.64', y='-115.63', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M395.82 166.38V149.88'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M474.18 141.18V124.68'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.25,2.25', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M413.1 190.74 456.33 99.856'})
    g412 = E(g249, 'g', {'clip-path': 'url(#clip_84)'})
    x413 = E(g412, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '14.04', 'font-family': F['f03']})
    S(x413, 't0082', x='372.22 379.94203 387.664 395.386 403.16413 410.8861', y='-213.12', n=6)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M368.52 242.52H406.91999V264.48H368.52Z'})
    g414 = E(g249, 'g', {'clip-path': 'url(#clip_85)'})
    x415 = E(g414, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x415, 't0083', x='374.26', y='-248.83', n=1)
    g416 = E(g249, 'g', {'clip-path': 'url(#clip_86)'})
    x417 = E(g416, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x417, 't0084', x='385.78', y='-245.83', n=1)
    g418 = E(g249, 'g', {'clip-path': 'url(#clip_87)'})
    x419 = E(g418, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x419, 't0085', x='384.46', y='-245.59', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M397.32 258.94C397.32 260.67 398.73 262.08 400.46 262.08H413.38C415.11 262.08 416.52 260.67 416.52 258.94V246.38C416.52 244.65 415.11 243.24 413.38 243.24H400.46C398.73 243.24 397.32 244.65 397.32 246.38Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M397.32 258.94C397.32 260.67 398.73 262.08 400.46 262.08H413.38C415.11 262.08 416.52 260.67 416.52 258.94V246.38C416.52 244.65 415.11 243.24 413.38 243.24H400.46C398.73 243.24 397.32 244.65 397.32 246.38Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M444.12 236.16H478.56V263.76H444.12Z'})
    g420 = E(g249, 'g', {'clip-path': 'url(#clip_88)'})
    x421 = E(g420, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x421, 't0086', x='449.88', y='-248.38', n=1)
    g422 = E(g249, 'g', {'clip-path': 'url(#clip_89)'})
    x423 = E(g422, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x423, 't0087', x='459.96', y='-245.14', n=1)
    g424 = E(g249, 'g', {'clip-path': 'url(#clip_90)'})
    x425 = E(g424, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '9.6', 'font-family': F['f02']})
    S(x425, 't0088', x='469.44', y='-242.62', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M476.76 258.94C476.76 260.67 478.17 262.08 479.9 262.08H492.82C494.55 262.08 495.96 260.67 495.96 258.94V246.38C495.96 244.65 494.55 243.24 492.82 243.24H479.9C478.17 243.24 476.76 244.65 476.76 246.38Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M476.76 258.94C476.76 260.67 478.17 262.08 479.9 262.08H492.82C494.55 262.08 495.96 260.67 495.96 258.94V246.38C495.96 244.65 494.55 243.24 492.82 243.24H479.9C478.17 243.24 476.76 244.65 476.76 246.38Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M255.72 170C255.72 173.93 258.91 177.12 262.84 177.12H325.52C329.45 177.12 332.64 173.93 332.64 170V141.52C332.64 137.59 329.45 134.4 325.52 134.4H262.84C258.91 134.4 255.72 137.59 255.72 141.52Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    g426 = E(g249, 'g', {'clip-path': 'url(#clip_91)'})
    x427 = E(g426, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x427, 't0089', x='268.58 280.48399 292.98197', y='-149.18', n=3)
    g428 = E(g249, 'g', {'clip-path': 'url(#clip_92)'})
    x429 = E(g428, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x429, 't0090', x='305.45', y='-145.46', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M340.26 157.89H358.48V156.39H340.26ZM357.48 160.14 363.48 157.14 357.48 154.14Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M503.46 414.33H521.68V412.83H503.46ZM520.68 416.58 526.68 413.58 520.68 410.58Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M503.46 154.77H521.68V153.27H503.46ZM520.68 157.02 526.68 154.02 520.68 151.02Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '4.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M536.58 392.46H727.74V491.82H536.58Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M534.84 441.6H670.2V492.24H534.84Z'})
    g430 = E(g249, 'g', {'clip-path': 'url(#clip_93)'})
    x431 = E(g430, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f04']})
    S(x431, 't0091', x='544.54', y='-471.86', n=1)
    x432 = E(g430, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f04']})
    S(x432, 't0092', x='544.54', y='-471.86', n=1)
    g433 = E(g249, 'g', {'clip-path': 'url(#clip_94)'})
    x434 = E(g433, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x434, 't0093', x='562.78 573.42538 577.86227 585.922 592.13046 596.1204 605.872 612.68698 619.7732 628.647 633.08389 640.1701 645.4848 653.4648', y='-471.86', n=14)
    g435 = E(g249, 'g', {'clip-path': 'url(#clip_95)'})
    x436 = E(g435, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x436, 't0094', x='562.06', y='-452.54', n=1)
    g437 = E(g249, 'g', {'clip-path': 'url(#clip_96)'})
    x438 = E(g437, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x438, 't0095', x='570.46', y='-449.3', n=1)
    g439 = E(g249, 'g', {'clip-path': 'url(#clip_97)'})
    x440 = E(g439, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x440, 't0096', x='578.5', y='-452.54', n=1)
    g441 = E(g249, 'g', {'clip-path': 'url(#clip_98)'})
    x442 = E(g441, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x442, 't0097', x='585.1', y='-452.54', n=1)
    g443 = E(g249, 'g', {'clip-path': 'url(#clip_99)'})
    x444 = E(g443, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x444, 't0098', x='594.46', y='-449.54', n=1)
    g445 = E(g249, 'g', {'clip-path': 'url(#clip_100)'})
    x446 = E(g445, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x446, 't0099', x='593.14', y='-449.3', n=1)
    g447 = E(g249, 'g', {'clip-path': 'url(#clip_101)'})
    x448 = E(g447, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x448, 't0100', x='600.72', y='-452.54', n=1)
    g449 = E(g249, 'g', {'clip-path': 'url(#clip_102)'})
    x450 = E(g449, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x450, 't0101', x='609.72', y='-455.78', n=1)
    g451 = E(g249, 'g', {'clip-path': 'url(#clip_103)'})
    x452 = E(g451, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x452, 't0102', x='605.76', y='-452.54', n=1)
    g453 = E(g249, 'g', {'clip-path': 'url(#clip_104)'})
    x454 = E(g453, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x454, 't0103', x='615.48', y='-452.54', n=1)
    g455 = E(g249, 'g', {'clip-path': 'url(#clip_105)'})
    x456 = E(g455, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x456, 't0104', x='621.48', y='-452.54', n=1)
    g457 = E(g249, 'g', {'clip-path': 'url(#clip_106)'})
    x458 = E(g457, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x458, 't0105', x='631.56', y='-452.54', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M680.7 418.89H691.91V417.39H680.7ZM690.91 421.14 696.91 418.14 690.91 415.14Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M582.6 433.98C582.6 437.92 585.8 441.12 589.74 441.12H672.06C676 441.12 679.2 437.92 679.2 433.98V405.42C679.2 401.48 676 398.28 672.06 398.28H589.74C585.8 398.28 582.6 401.48 582.6 405.42Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    g459 = E(g249, 'g', {'clip-path': 'url(#clip_107)'})
    x460 = E(g459, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18.024', 'font-family': F['f02']})
    S(x460, 't0106', x='596.28 611.7987 621.98226', y='-412.3', n=3)
    g461 = E(g249, 'g', {'clip-path': 'url(#clip_108)'})
    x462 = E(g461, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.224', 'font-family': F['f02']})
    S(x462, 't0107', x='631.92', y='-407.86', n=1)
    g463 = E(g249, 'g', {'clip-path': 'url(#clip_109)'})
    x464 = E(g463, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x464, 't0108', x='633.84 641.76 646.1028 653.28359', y='-419.62', n=4)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M543.96 437.74C543.96 439.47 545.37 440.88 547.1 440.88H560.02C561.75 440.88 563.16 439.47 563.16 437.74V425.18C563.16 423.45 561.75 422.04 560.02 422.04H547.1C545.37 422.04 543.96 423.45 543.96 425.18Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M543.96 437.74C543.96 439.47 545.37 440.88 547.1 440.88H560.02C561.75 440.88 563.16 439.47 563.16 437.74V425.18C563.16 423.45 561.75 422.04 560.02 422.04H547.1C545.37 422.04 543.96 423.45 543.96 425.18Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M543.96 415.06C543.96 416.79 545.37 418.2 547.1 418.2H560.02C561.75 418.2 563.16 416.79 563.16 415.06V402.5C563.16 400.77 561.75 399.36 560.02 399.36H547.1C545.37 399.36 543.96 400.77 543.96 402.5Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M543.96 415.06C543.96 416.79 545.37 418.2 547.1 418.2H560.02C561.75 418.2 563.16 416.79 563.16 415.06V402.5C563.16 400.77 561.75 399.36 560.02 399.36H547.1C545.37 399.36 543.96 400.77 543.96 402.5Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M565.74 420.45H576.95V418.95H565.74ZM575.95 422.7 581.95 419.7 575.95 416.7Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M691.92 400.8H718.44V432.12H691.92Z'})
    g465 = E(g249, 'g', {'clip-path': 'url(#clip_110)'})
    x466 = E(g465, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x466, 't0109', x='700.18', y='-413.42', n=1)
    g467 = E(g249, 'g', {'clip-path': 'url(#clip_111)'})
    x468 = E(g467, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x468, 't0110', x='698.38', y='-409.34', n=1)
    g469 = E(g249, 'g', {'clip-path': 'url(#clip_112)'})
    x470 = E(g469, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x470, 't0111', x='709.18', y='-405.98', n=1)
    g471 = E(g249, 'g', {'clip-path': 'url(#clip_113)'})
    x472 = E(g471, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x472, 't0112', x='707.62', y='-405.62', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '4.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M536.58 283.02H727.74V382.74H536.58Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M534.96 332.64H688.68008V383.16H534.96Z'})
    g473 = E(g249, 'g', {'clip-path': 'url(#clip_114)'})
    x474 = E(g473, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f04']})
    S(x474, 't0113', x='544.68', y='-362.83', n=1)
    x475 = E(g473, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f04']})
    S(x475, 't0114', x='544.68', y='-362.83', n=1)
    g476 = E(g249, 'g', {'clip-path': 'url(#clip_115)'})
    x477 = E(g476, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x477, 't0115', x='562.94 574.46316 581.5494 589.5613 596.40817 603.4944', y='-362.83', n=6)
    g478 = E(g249, 'g', {'clip-path': 'url(#clip_116)'})
    x479 = E(g478, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x479, 't0116', x='614.66 624.41159 631.2265 638.31277 647.1865 651.6234 658.70968 664.02438 672.00436', y='-362.83', n=9)
    g480 = E(g249, 'g', {'clip-path': 'url(#clip_117)'})
    x481 = E(g480, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x481, 't0117', x='562.22', y='-343.51', n=1)
    g482 = E(g249, 'g', {'clip-path': 'url(#clip_118)'})
    x483 = E(g482, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x483, 't0118', x='570.62', y='-340.27', n=1)
    g484 = E(g249, 'g', {'clip-path': 'url(#clip_119)'})
    x485 = E(g484, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x485, 't0119', x='578.66', y='-343.51', n=1)
    g486 = E(g249, 'g', {'clip-path': 'url(#clip_120)'})
    x487 = E(g486, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x487, 't0120', x='585.26', y='-343.51', n=1)
    g488 = E(g249, 'g', {'clip-path': 'url(#clip_121)'})
    x489 = E(g488, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x489, 't0121', x='595.82', y='-340.51', n=1)
    g490 = E(g249, 'g', {'clip-path': 'url(#clip_122)'})
    x491 = E(g490, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x491, 't0122', x='594.5', y='-340.27', n=1)
    g492 = E(g249, 'g', {'clip-path': 'url(#clip_123)'})
    x493 = E(g492, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x493, 't0123', x='602.06', y='-343.51', n=1)
    g494 = E(g249, 'g', {'clip-path': 'url(#clip_124)'})
    x495 = E(g494, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x495, 't0124', x='611.06', y='-346.75', n=1)
    g496 = E(g249, 'g', {'clip-path': 'url(#clip_125)'})
    x497 = E(g496, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x497, 't0125', x='607.1', y='-343.51', n=1)
    g498 = E(g249, 'g', {'clip-path': 'url(#clip_126)'})
    x499 = E(g498, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x499, 't0126', x='616.82', y='-343.51', n=1)
    g500 = E(g249, 'g', {'clip-path': 'url(#clip_127)'})
    x501 = E(g500, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x501, 't0127', x='622.7', y='-343.51', n=1)
    g502 = E(g249, 'g', {'clip-path': 'url(#clip_128)'})
    x503 = E(g502, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x503, 't0128', x='632.78', y='-343.51', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M680.7 310.17H691.91V308.67H680.7ZM690.91 312.42 696.91 309.42 690.91 306.42Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M582.6 325.26C582.6 329.2 585.8 332.4 589.74 332.4H672.06C676 332.4 679.2 329.2 679.2 325.26V296.7C679.2 292.76 676 289.56 672.06 289.56H589.74C585.8 289.56 582.6 292.76 582.6 296.7Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    g504 = E(g249, 'g', {'clip-path': 'url(#clip_129)'})
    x505 = E(g504, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x505, 't0129', x='598.15 613.648 623.818', y='-303.14', n=3)
    g506 = E(g249, 'g', {'clip-path': 'url(#clip_130)'})
    x507 = E(g506, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x507, 't0130', x='633.79', y='-297.26', n=1)
    g508 = E(g249, 'g', {'clip-path': 'url(#clip_131)'})
    x509 = E(g508, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x509, 't0131', x='635.71 643.63009 650.8241', y='-312.74', n=3)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M544.08 329.02C544.08 330.75 545.49 332.16 547.22 332.16H560.02C561.75 332.16 563.16 330.75 563.16 329.02V316.46C563.16 314.73 561.75 313.32 560.02 313.32H547.22C545.49 313.32 544.08 314.73 544.08 316.46Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M544.08 329.02C544.08 330.75 545.49 332.16 547.22 332.16H560.02C561.75 332.16 563.16 330.75 563.16 329.02V316.46C563.16 314.73 561.75 313.32 560.02 313.32H547.22C545.49 313.32 544.08 314.73 544.08 316.46Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M544.08 306.36C544.08 308.08 545.48 309.48 547.2 309.48H560.04C561.76 309.48 563.16 308.08 563.16 306.36V293.88C563.16 292.16 561.76 290.76 560.04 290.76H547.2C545.48 290.76 544.08 292.16 544.08 293.88Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M544.08 306.36C544.08 308.08 545.48 309.48 547.2 309.48H560.04C561.76 309.48 563.16 308.08 563.16 306.36V293.88C563.16 292.16 561.76 290.76 560.04 290.76H547.2C545.48 290.76 544.08 292.16 544.08 293.88Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M565.74 311.73H576.95V310.23H565.74ZM575.95 313.98 581.95 310.98 575.95 307.98Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M691.32 292.2H719.04V323.76H691.32Z'})
    g510 = E(g249, 'g', {'clip-path': 'url(#clip_132)'})
    x511 = E(g510, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18.024', 'font-family': F['f02']})
    S(x511, 't0132', x='702.29', y='-304.75', n=1)
    g512 = E(g249, 'g', {'clip-path': 'url(#clip_133)'})
    x513 = E(g512, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18.024', 'font-family': F['f02']})
    S(x513, 't0133', x='697.85', y='-300.67', n=1)
    g514 = E(g249, 'g', {'clip-path': 'url(#clip_134)'})
    x515 = E(g514, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x515, 't0134', x='709.85', y='-297.29', n=1)
    g516 = E(g249, 'g', {'clip-path': 'url(#clip_135)'})
    x517 = E(g516, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x517, 't0135', x='708.29', y='-296.93', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '4.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M538.38 172.14H727.86V271.86H538.38Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M536.52 221.88H685.32V273H536.52Z'})
    g518 = E(g249, 'g', {'clip-path': 'url(#clip_136)'})
    x519 = E(g518, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f04']})
    S(x519, 't0136', x='546.29', y='-252.62', n=1)
    x520 = E(g518, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f04']})
    S(x520, 't0137', x='546.29', y='-252.62', n=1)
    g521 = E(g249, 'g', {'clip-path': 'url(#clip_137)'})
    x522 = E(g521, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x522, 't0138', x='564.53 575.17538 583.2351 591.26296 595.6998 601.0145', y='-252.62', n=6)
    g523 = E(g249, 'g', {'clip-path': 'url(#clip_138)'})
    x524 = E(g523, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x524, 't0139', x='611.33 621.0816 627.89657 634.9828 643.85659 648.29348 655.3797 660.6944 668.6744', y='-252.62', n=9)
    g525 = E(g249, 'g', {'clip-path': 'url(#clip_139)'})
    x526 = E(g525, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x526, 't0140', x='562.25', y='-232.7', n=1)
    g527 = E(g249, 'g', {'clip-path': 'url(#clip_140)'})
    x528 = E(g527, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x528, 't0141', x='570.65', y='-229.46', n=1)
    g529 = E(g249, 'g', {'clip-path': 'url(#clip_141)'})
    x530 = E(g529, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x530, 't0142', x='578.69', y='-232.7', n=1)
    g531 = E(g249, 'g', {'clip-path': 'url(#clip_142)'})
    x532 = E(g531, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x532, 't0143', x='585.29', y='-232.7', n=1)
    g533 = E(g249, 'g', {'clip-path': 'url(#clip_143)'})
    x534 = E(g533, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x534, 't0144', x='594.77', y='-229.7', n=1)
    g535 = E(g249, 'g', {'clip-path': 'url(#clip_144)'})
    x536 = E(g535, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x536, 't0145', x='593.45', y='-229.46', n=1)
    g537 = E(g249, 'g', {'clip-path': 'url(#clip_145)'})
    x538 = E(g537, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x538, 't0146', x='600.29', y='-229.46', n=1)
    g539 = E(g249, 'g', {'clip-path': 'url(#clip_146)'})
    x540 = E(g539, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x540, 't0147', x='602.69', y='-229.46', n=1)
    g541 = E(g249, 'g', {'clip-path': 'url(#clip_147)'})
    x542 = E(g541, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x542, 't0148', x='611.21', y='-232.7', n=1)
    g543 = E(g249, 'g', {'clip-path': 'url(#clip_148)'})
    x544 = E(g543, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x544, 't0149', x='620.21', y='-235.94', n=1)
    g545 = E(g249, 'g', {'clip-path': 'url(#clip_149)'})
    x546 = E(g545, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x546, 't0150', x='616.25', y='-232.7', n=1)
    g547 = E(g249, 'g', {'clip-path': 'url(#clip_150)'})
    x548 = E(g547, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x548, 't0151', x='625.97', y='-232.7', n=1)
    g549 = E(g249, 'g', {'clip-path': 'url(#clip_151)'})
    x550 = E(g549, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x550, 't0152', x='631.85', y='-232.7', n=1)
    g551 = E(g249, 'g', {'clip-path': 'url(#clip_152)'})
    x552 = E(g551, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x552, 't0153', x='642.05', y='-232.7', n=1)
    g553 = E(g249, 'g', {'clip-path': 'url(#clip_153)'})
    x554 = E(g553, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x554, 't0154', x='647.93', y='-232.7', n=1)
    g555 = E(g249, 'g', {'clip-path': 'url(#clip_154)'})
    x556 = E(g555, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x556, 't0155', x='658.49', y='-229.7', n=1)
    g557 = E(g249, 'g', {'clip-path': 'url(#clip_155)'})
    x558 = E(g557, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x558, 't0156', x='657.17', y='-229.46', n=1)
    g559 = E(g249, 'g', {'clip-path': 'url(#clip_156)'})
    x560 = E(g559, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x560, 't0157', x='664.85', y='-232.7', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M682.5 198.57H693.71V197.07H682.5ZM692.71 200.82 698.71 197.82 692.71 194.82Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M584.4 213.66C584.4 217.6 587.6 220.8 591.54 220.8H673.86C677.8 220.8 681 217.6 681 213.66V185.1C681 181.16 677.8 177.96 673.86 177.96H591.54C587.6 177.96 584.4 181.16 584.4 185.1Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    g561 = E(g249, 'g', {'clip-path': 'url(#clip_157)'})
    x562 = E(g561, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x562, 't0158', x='598.85 614.34799 624.51797', y='-191.52', n=3)
    g563 = E(g249, 'g', {'clip-path': 'url(#clip_158)'})
    x564 = E(g563, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x564, 't0159', x='634.49', y='-185.64', n=1)
    g565 = E(g249, 'g', {'clip-path': 'url(#clip_159)'})
    x566 = E(g565, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x566, 't0160', x='636.41 640.7132 648.2768 655.352 659.69479 664.71078', y='-201.12', n=6)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M545.88 217.42C545.88 219.15 547.29 220.56 549.02 220.56H561.82C563.55 220.56 564.96 219.15 564.96 217.42V204.86C564.96 203.13 563.55 201.72 561.82 201.72H549.02C547.29 201.72 545.88 203.13 545.88 204.86Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M545.88 217.42C545.88 219.15 547.29 220.56 549.02 220.56H561.82C563.55 220.56 564.96 219.15 564.96 217.42V204.86C564.96 203.13 563.55 201.72 561.82 201.72H549.02C547.29 201.72 545.88 203.13 545.88 204.86Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M545.88 194.76C545.88 196.48 547.28 197.88 549 197.88H561.84C563.56 197.88 564.96 196.48 564.96 194.76V182.28C564.96 180.56 563.56 179.16 561.84 179.16H549C547.28 179.16 545.88 180.56 545.88 182.28Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M545.88 194.76C545.88 196.48 547.28 197.88 549 197.88H561.84C563.56 197.88 564.96 196.48 564.96 194.76V182.28C564.96 180.56 563.56 179.16 561.84 179.16H549C547.28 179.16 545.88 180.56 545.88 182.28Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M567.54 200.13H578.75V198.63H567.54ZM577.75 202.38 583.75 199.38 577.75 196.38Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M692.28 179.04H730.32V211.44H692.28Z'})
    g567 = E(g249, 'g', {'clip-path': 'url(#clip_160)'})
    x568 = E(g567, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x568, 't0161', x='703.13', y='-192.36', n=1)
    g569 = E(g249, 'g', {'clip-path': 'url(#clip_161)'})
    x570 = E(g569, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x570, 't0162', x='698.81', y='-188.28', n=1)
    g571 = E(g249, 'g', {'clip-path': 'url(#clip_162)'})
    x572 = E(g571, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x572, 't0163', x='709.49', y='-184.92', n=1)
    g573 = E(g249, 'g', {'clip-path': 'url(#clip_163)'})
    x574 = E(g573, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x574, 't0164', x='708.05', y='-184.56', n=1)
    g575 = E(g249, 'g', {'clip-path': 'url(#clip_164)'})
    x576 = E(g575, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x576, 't0165', x='715.73', y='-184.56', n=1)
    g577 = E(g249, 'g', {'clip-path': 'url(#clip_165)'})
    x578 = E(g577, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x578, 't0166', x='718.49', y='-184.56', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '4.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M537.66 61.26H727.13998V160.98H537.66Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M535.92 110.64H696.83999V161.88H535.92Z'})
    g579 = E(g249, 'g', {'clip-path': 'url(#clip_166)'})
    x580 = E(g579, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f04']})
    S(x580, 't0167', x='545.64', y='-141.38', n=1)
    x581 = E(g579, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f04']})
    S(x581, 't0168', x='545.64', y='-141.38', n=1)
    g582 = E(g249, 'g', {'clip-path': 'url(#clip_167)'})
    x583 = E(g582, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x583, 't0169', x='563.64 578.7861 585.8723 590.3092 598.38497 607.2587 612.5734', y='-141.38', n=7)
    g584 = E(g249, 'g', {'clip-path': 'url(#clip_168)'})
    x585 = E(g584, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x585, 't0170', x='622.82 632.5716 639.38656 646.4728 655.34658 659.78347 666.8697 672.1844 680.16439', y='-141.38', n=9)
    g586 = E(g249, 'g', {'clip-path': 'url(#clip_169)'})
    x587 = E(g586, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x587, 't0171', x='563.16', y='-121.46', n=1)
    g588 = E(g249, 'g', {'clip-path': 'url(#clip_170)'})
    x589 = E(g588, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x589, 't0172', x='571.58', y='-118.22', n=1)
    g590 = E(g249, 'g', {'clip-path': 'url(#clip_171)'})
    x591 = E(g590, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x591, 't0173', x='579.62', y='-121.46', n=1)
    g592 = E(g249, 'g', {'clip-path': 'url(#clip_172)'})
    x593 = E(g592, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x593, 't0174', x='586.22', y='-121.46', n=1)
    g594 = E(g249, 'g', {'clip-path': 'url(#clip_173)'})
    x595 = E(g594, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x595, 't0175', x='594.98', y='-118.46', n=1)
    g596 = E(g249, 'g', {'clip-path': 'url(#clip_174)'})
    x597 = E(g596, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x597, 't0176', x='593.66', y='-118.22', n=1)
    g598 = E(g249, 'g', {'clip-path': 'url(#clip_175)'})
    x599 = E(g598, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x599, 't0177', x='600.5', y='-118.22', n=1)
    g600 = E(g249, 'g', {'clip-path': 'url(#clip_176)'})
    x601 = E(g600, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x601, 't0178', x='602.9', y='-118.22', n=1)
    g602 = E(g249, 'g', {'clip-path': 'url(#clip_177)'})
    x603 = E(g602, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x603, 't0179', x='611.42', y='-121.46', n=1)
    g604 = E(g249, 'g', {'clip-path': 'url(#clip_178)'})
    x605 = E(g604, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x605, 't0180', x='620.42', y='-124.7', n=1)
    g606 = E(g249, 'g', {'clip-path': 'url(#clip_179)'})
    x607 = E(g606, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x607, 't0181', x='616.46', y='-121.46', n=1)
    g608 = E(g249, 'g', {'clip-path': 'url(#clip_180)'})
    x609 = E(g608, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x609, 't0182', x='626.18', y='-121.46', n=1)
    g610 = E(g249, 'g', {'clip-path': 'url(#clip_181)'})
    x611 = E(g610, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x611, 't0183', x='632.18', y='-121.46', n=1)
    g612 = E(g249, 'g', {'clip-path': 'url(#clip_182)'})
    x613 = E(g612, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x613, 't0184', x='642.26', y='-121.46', n=1)
    g614 = E(g249, 'g', {'clip-path': 'url(#clip_183)'})
    x615 = E(g614, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x615, 't0185', x='648.14', y='-121.46', n=1)
    g616 = E(g249, 'g', {'clip-path': 'url(#clip_184)'})
    x617 = E(g616, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x617, 't0186', x='658.7', y='-118.46', n=1)
    g618 = E(g249, 'g', {'clip-path': 'url(#clip_185)'})
    x619 = E(g618, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x619, 't0187', x='657.38', y='-118.22', n=1)
    g620 = E(g249, 'g', {'clip-path': 'url(#clip_186)'})
    x621 = E(g620, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x621, 't0188', x='665.06', y='-121.46', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M681.3 87.69H692.51V86.19H681.3ZM691.51 89.94 697.51 86.94 691.51 83.94Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M583.2 102.78C583.2 106.72 586.4 109.92 590.34 109.92H672.66C676.6 109.92 679.8 106.72 679.8 102.78V74.22C679.8 70.277 676.6 67.08 672.66 67.08H590.34C586.4 67.08 583.2 70.277 583.2 74.22Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    g622 = E(g249, 'g', {'clip-path': 'url(#clip_187)'})
    x623 = E(g622, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x623, 't0189', x='592.56 608.058 618.22799', y='-80.592', n=3)
    g624 = E(g249, 'g', {'clip-path': 'url(#clip_188)'})
    x625 = E(g624, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x625, 't0190', x='628.2', y='-74.712', n=1)
    g626 = E(g249, 'g', {'clip-path': 'url(#clip_189)'})
    x627 = E(g626, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.224', 'font-family': F['f02']})
    S(x627, 't0191', x='629.88 640.446 647.6531 652.0038 659.0521 667.0923 672.11746', y='-90.216', n=7)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M544.56 106.54C544.56 108.27 545.97 109.68 547.7 109.68H560.62C562.35 109.68 563.76 108.27 563.76 106.54V93.98C563.76 92.246 562.35 90.84 560.62 90.84H547.7C545.97 90.84 544.56 92.246 544.56 93.98Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M544.56 106.54C544.56 108.27 545.97 109.68 547.7 109.68H560.62C562.35 109.68 563.76 108.27 563.76 106.54V93.98C563.76 92.246 562.35 90.84 560.62 90.84H547.7C545.97 90.84 544.56 92.246 544.56 93.98Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M544.56 83.86C544.56 85.594 545.97 87 547.7 87H560.62C562.35 87 563.76 85.594 563.76 83.86V71.3C563.76 69.566 562.35 68.16 560.62 68.16H547.7C545.97 68.16 544.56 69.566 544.56 71.3Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M544.56 83.86C544.56 85.594 545.97 87 547.7 87H560.62C562.35 87 563.76 85.594 563.76 83.86V71.3C563.76 69.566 562.35 68.16 560.62 68.16H547.7C545.97 68.16 544.56 69.566 544.56 71.3Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M566.34 89.25H577.55V87.75H566.34ZM576.55 91.5 582.55 88.5 576.55 85.5Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M693.48 69.84H728.76V99.96H693.48Z'})
    g628 = E(g249, 'g', {'clip-path': 'url(#clip_190)'})
    x629 = E(g628, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x629, 't0192', x='706.1', y='-79.032', n=1)
    g630 = E(g249, 'g', {'clip-path': 'url(#clip_191)'})
    x631 = E(g630, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x631, 't0193', x='697.94', y='-79.032', n=1)
    g632 = E(g249, 'g', {'clip-path': 'url(#clip_192)'})
    x633 = E(g632, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x633, 't0194', x='707.9', y='-75.672', n=1)
    g634 = E(g249, 'g', {'clip-path': 'url(#clip_193)'})
    x635 = E(g634, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x635, 't0195', x='706.34', y='-75.312', n=1)
    g636 = E(g249, 'g', {'clip-path': 'url(#clip_194)'})
    x637 = E(g636, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x637, 't0196', x='714.14', y='-75.312', n=1)
    g638 = E(g249, 'g', {'clip-path': 'url(#clip_195)'})
    x639 = E(g638, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x639, 't0197', x='716.9', y='-75.312', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.25,2.25', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M788.94 464.16 826.68 479.94'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M789.06 410.29 826.63 479.94'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M789.06 410.34 826.68 388.88'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.25,2.25', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M788.94 464.22 826.68 444.09'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.25,2.25', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M826.73 388.89 788.94 464.22'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M826.74 480C826.74 488.18 833.72 494.82 842.34 494.82 850.96 494.82 857.94 488.18 857.94 480 857.94 471.82 850.96 465.18 842.34 465.18 833.72 465.18 826.74 471.82 826.74 480Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M826.74 480C826.74 488.18 833.72 494.82 842.34 494.82 850.96 494.82 857.94 488.18 857.94 480 857.94 471.82 850.96 465.18 842.34 465.18 833.72 465.18 826.74 471.82 826.74 480Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M826.74 444.06C826.74 452.21 833.72 458.82 842.34 458.82 850.96 458.82 857.94 452.21 857.94 444.06 857.94 435.91 850.96 429.3 842.34 429.3 833.72 429.3 826.74 435.91 826.74 444.06Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M826.74 444.06C826.74 452.21 833.72 458.82 842.34 458.82 850.96 458.82 857.94 452.21 857.94 444.06 857.94 435.91 850.96 429.3 842.34 429.3 833.72 429.3 826.74 435.91 826.74 444.06Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M757.74 464.16C757.74 472.34 764.72 478.98 773.34 478.98 781.96 478.98 788.94 472.34 788.94 464.16 788.94 455.98 781.96 449.34 773.34 449.34 764.72 449.34 757.74 455.98 757.74 464.16Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c18'], 'd': 'M757.74 464.16C757.74 472.34 764.72 478.98 773.34 478.98 781.96 478.98 788.94 472.34 788.94 464.16 788.94 455.98 781.96 449.34 773.34 449.34 764.72 449.34 757.74 455.98 757.74 464.16Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M826.74 388.86C826.74 397.01 833.72 403.62 842.34 403.62 850.96 403.62 857.94 397.01 857.94 388.86 857.94 380.71 850.96 374.1 842.34 374.1 833.72 374.1 826.74 380.71 826.74 388.86Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M826.74 388.86C826.74 397.01 833.72 403.62 842.34 403.62 850.96 403.62 857.94 397.01 857.94 388.86 857.94 380.71 850.96 374.1 842.34 374.1 833.72 374.1 826.74 380.71 826.74 388.86Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M757.86 410.28C757.86 418.46 764.84 425.1 773.46 425.1 782.08 425.1 789.06 418.46 789.06 410.28 789.06 402.1 782.08 395.46 773.46 395.46 764.84 395.46 757.86 402.1 757.86 410.28Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M757.86 410.28C757.86 418.46 764.84 425.1 773.46 425.1 782.08 425.1 789.06 418.46 789.06 410.28 789.06 402.1 782.08 395.46 773.46 395.46 764.84 395.46 757.86 402.1 757.86 410.28Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M773.82 443.94V430.26'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M842.34 423.06V409.38'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M760.8 450.36H784.32V478.68H760.8Z'})
    g640 = E(g249, 'g', {'clip-path': 'url(#clip_196)'})
    x641 = E(g640, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x641, 't0198', x='768.17', y='-461.98', n=1)
    g642 = E(g249, 'g', {'clip-path': 'url(#clip_197)'})
    x643 = E(g642, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x643, 't0199', x='766.61', y='-458.38', n=1)
    g644 = E(g249, 'g', {'clip-path': 'url(#clip_198)'})
    x645 = E(g644, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x645, 't0200', x='776.09', y='-455.38', n=1)
    g646 = E(g249, 'g', {'clip-path': 'url(#clip_199)'})
    x647 = E(g646, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x647, 't0201', x='774.77', y='-455.14', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M717.9 415.4 758.9 449.98 757.94 451.13 716.94 416.54ZM759.59 447.62 762.24 453.78 755.72 452.2Z', 'fill': P['c18']})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c18'], 'd': 'M789.54 153.24 827.28 169.02'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M789.66 99.367 827.23 169.02'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M789.66 99.3 827.28 77.842'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c18'], 'd': 'M789.54 153.18 827.28 133.05'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M827.22 168.96C827.22 177.14 834.23 183.78 842.88 183.78 851.53 183.78 858.54 177.14 858.54 168.96 858.54 160.78 851.53 154.14 842.88 154.14 834.23 154.14 827.22 160.78 827.22 168.96Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M827.22 168.96C827.22 177.14 834.23 183.78 842.88 183.78 851.53 183.78 858.54 177.14 858.54 168.96 858.54 160.78 851.53 154.14 842.88 154.14 834.23 154.14 827.22 160.78 827.22 168.96Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M827.22 133.08C827.22 141.26 834.23 147.9 842.88 147.9 851.53 147.9 858.54 141.26 858.54 133.08 858.54 124.9 851.53 118.26 842.88 118.26 834.23 118.26 827.22 124.9 827.22 133.08Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M827.22 133.08C827.22 141.26 834.23 147.9 842.88 147.9 851.53 147.9 858.54 141.26 858.54 133.08 858.54 124.9 851.53 118.26 842.88 118.26 834.23 118.26 827.22 124.9 827.22 133.08Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M758.34 153.24C758.34 161.42 765.32 168.06 773.94 168.06 782.56 168.06 789.54 161.42 789.54 153.24 789.54 145.06 782.56 138.42 773.94 138.42 765.32 138.42 758.34 145.06 758.34 153.24Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M758.34 153.24C758.34 161.42 765.32 168.06 773.94 168.06 782.56 168.06 789.54 161.42 789.54 153.24 789.54 145.06 782.56 138.42 773.94 138.42 765.32 138.42 758.34 145.06 758.34 153.24Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M827.34 77.88C827.34 86.065 834.32 92.7 842.94 92.7 851.56 92.7 858.54 86.065 858.54 77.88 858.54 69.695 851.56 63.06 842.94 63.06 834.32 63.06 827.34 69.695 827.34 77.88Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M827.34 77.88C827.34 86.065 834.32 92.7 842.94 92.7 851.56 92.7 858.54 86.065 858.54 77.88 858.54 69.695 851.56 63.06 842.94 63.06 834.32 63.06 827.34 69.695 827.34 77.88Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M758.46 99.36C758.46 107.54 765.44 114.18 774.06 114.18 782.68 114.18 789.66 107.54 789.66 99.36 789.66 91.175 782.68 84.54 774.06 84.54 765.44 84.54 758.46 91.175 758.46 99.36Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M758.46 99.36C758.46 107.54 765.44 114.18 774.06 114.18 782.68 114.18 789.66 107.54 789.66 99.36 789.66 91.175 782.68 84.54 774.06 84.54 765.44 84.54 758.46 91.175 758.46 99.36Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M774.42 132.9V119.22'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M842.94 112.14V98.465'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M761.4 139.44H784.80007V167.76001H761.4Z'})
    g648 = E(g249, 'g', {'clip-path': 'url(#clip_200)'})
    x649 = E(g648, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.984', 'font-family': F['f02']})
    S(x649, 't0202', x='768.74', y='-150.94', n=1)
    g650 = E(g249, 'g', {'clip-path': 'url(#clip_201)'})
    x651 = E(g650, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.984', 'font-family': F['f02']})
    S(x651, 't0203', x='767.18', y='-147.34', n=1)
    g652 = E(g249, 'g', {'clip-path': 'url(#clip_202)'})
    x653 = E(g652, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.664', 'font-family': F['f02']})
    S(x653, 't0204', x='776.66', y='-144.34', n=1)
    g654 = E(g249, 'g', {'clip-path': 'url(#clip_203)'})
    x655 = E(g654, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.664', 'font-family': F['f02']})
    S(x655, 't0205', x='775.34', y='-144.1', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M772.8 161.04H825.12V189.35999H772.8Z'})
    g656 = E(g249, 'g', {'clip-path': 'url(#clip_204)'})
    x657 = E(g656, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x657, 't0206', x='789.74', y='-170.47', n=1)
    g658 = E(g249, 'g', {'clip-path': 'url(#clip_205)'})
    x659 = E(g658, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x659, 't0207', x='782.54', y='-170.47', n=1)
    g660 = E(g249, 'g', {'clip-path': 'url(#clip_206)'})
    x661 = E(g660, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x661, 't0208', x='791.42', y='-167.47', n=1)
    g662 = E(g249, 'g', {'clip-path': 'url(#clip_207)'})
    x663 = E(g662, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x663, 't0209', x='790.1', y='-167.23', n=1)
    g664 = E(g249, 'g', {'clip-path': 'url(#clip_208)'})
    x665 = E(g664, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x665, 't0210', x='796.94', y='-167.23', n=1)
    g666 = E(g249, 'g', {'clip-path': 'url(#clip_209)'})
    x667 = E(g666, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x667, 't0211', x='799.34', y='-167.23', n=1)
    g668 = E(g249, 'g', {'clip-path': 'url(#clip_210)'})
    x669 = E(g668, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '9.6', 'font-family': F['f02']})
    S(x669, 't0212', x='808.58', y='-164.83', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M794.64 105.6H846.84V133.92H794.64Z'})
    g670 = E(g249, 'g', {'clip-path': 'url(#clip_211)'})
    x671 = E(g670, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x671, 't0213', x='811.54', y='-114.94', n=1)
    g672 = E(g249, 'g', {'clip-path': 'url(#clip_212)'})
    x673 = E(g672, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x673, 't0214', x='804.34', y='-114.94', n=1)
    g674 = E(g249, 'g', {'clip-path': 'url(#clip_213)'})
    x675 = E(g674, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x675, 't0215', x='813.22', y='-111.94', n=1)
    g676 = E(g249, 'g', {'clip-path': 'url(#clip_214)'})
    x677 = E(g676, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x677, 't0216', x='811.9', y='-111.7', n=1)
    g678 = E(g249, 'g', {'clip-path': 'url(#clip_215)'})
    x679 = E(g678, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x679, 't0217', x='818.74', y='-111.7', n=1)
    g680 = E(g249, 'g', {'clip-path': 'url(#clip_216)'})
    x681 = E(g680, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x681, 't0218', x='821.14', y='-111.7', n=1)
    g682 = E(g249, 'g', {'clip-path': 'url(#clip_217)'})
    x683 = E(g682, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '9.6', 'font-family': F['f02']})
    S(x683, 't0219', x='830.38', y='-109.3', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M722.67 84.189 790.5 116.85 789.85 118.21 722.01 85.54ZM790.57 114.39 794.68 119.7 787.97 119.8Z', 'fill': P['c18']})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c18'], 'd': 'M789.54 307.56 827.28 323.34'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M789.66 253.69 827.23 323.34'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M789.66 253.62 827.28 232.16'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c18'], 'd': 'M789.54 307.5 827.28 287.37'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.25,2.25', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c18'], 'd': 'M827.33 232.17 789.54 307.5'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M827.34 323.34C827.34 331.49 834.32 338.1 842.94 338.1 851.56 338.1 858.54 331.49 858.54 323.34 858.54 315.19 851.56 308.58 842.94 308.58 834.32 308.58 827.34 315.19 827.34 323.34Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M827.34 323.34C827.34 331.49 834.32 338.1 842.94 338.1 851.56 338.1 858.54 331.49 858.54 323.34 858.54 315.19 851.56 308.58 842.94 308.58 834.32 308.58 827.34 315.19 827.34 323.34Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M827.34 287.4C827.34 295.58 834.32 302.22 842.94 302.22 851.56 302.22 858.54 295.58 858.54 287.4 858.54 279.22 851.56 272.58 842.94 272.58 834.32 272.58 827.34 279.22 827.34 287.4Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M827.34 287.4C827.34 295.58 834.32 302.22 842.94 302.22 851.56 302.22 858.54 295.58 858.54 287.4 858.54 279.22 851.56 272.58 842.94 272.58 834.32 272.58 827.34 279.22 827.34 287.4Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M758.34 307.56C758.34 315.74 765.32 322.38 773.94 322.38 782.56 322.38 789.54 315.74 789.54 307.56 789.54 299.38 782.56 292.74 773.94 292.74 765.32 292.74 758.34 299.38 758.34 307.56Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M758.34 307.56C758.34 315.74 765.32 322.38 773.94 322.38 782.56 322.38 789.54 315.74 789.54 307.56 789.54 299.38 782.56 292.74 773.94 292.74 765.32 292.74 758.34 299.38 758.34 307.56Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M827.34 232.2C827.34 240.38 834.32 247.02 842.94 247.02 851.56 247.02 858.54 240.38 858.54 232.2 858.54 224.02 851.56 217.38 842.94 217.38 834.32 217.38 827.34 224.02 827.34 232.2Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M827.34 232.2C827.34 240.38 834.32 247.02 842.94 247.02 851.56 247.02 858.54 240.38 858.54 232.2 858.54 224.02 851.56 217.38 842.94 217.38 834.32 217.38 827.34 224.02 827.34 232.2Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M758.46 253.68C758.46 261.86 765.44 268.5 774.06 268.5 782.68 268.5 789.66 261.86 789.66 253.68 789.66 245.5 782.68 238.86 774.06 238.86 765.44 238.86 758.46 245.5 758.46 253.68Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M758.46 253.68C758.46 261.86 765.44 268.5 774.06 268.5 782.68 268.5 789.66 261.86 789.66 253.68 789.66 245.5 782.68 238.86 774.06 238.86 765.44 238.86 758.46 245.5 758.46 253.68Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M774.42 287.34V273.66'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '1.5,1.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M842.94 266.46V252.78'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M761.4 293.76H784.92007V322.08003H761.4Z'})
    g684 = E(g249, 'g', {'clip-path': 'url(#clip_218)'})
    x685 = E(g684, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x685, 't0220', x='768.77', y='-305.3', n=1)
    g686 = E(g249, 'g', {'clip-path': 'url(#clip_219)'})
    x687 = E(g686, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x687, 't0221', x='767.21', y='-301.7', n=1)
    g688 = E(g249, 'g', {'clip-path': 'url(#clip_220)'})
    x689 = E(g688, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x689, 't0222', x='776.69', y='-298.7', n=1)
    g690 = E(g249, 'g', {'clip-path': 'url(#clip_221)'})
    x691 = E(g690, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '11.64', 'font-family': F['f02']})
    S(x691, 't0223', x='775.37', y='-298.46', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M796.92 316.92H816.72V337.44H796.92Z'})
    g692 = E(g249, 'g', {'clip-path': 'url(#clip_222)'})
    x693 = E(g692, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x693, 't0224', x='802.42', y='-322.39', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M808.68 273.48H828.48V294H808.68Z'})
    g694 = E(g249, 'g', {'clip-path': 'url(#clip_223)'})
    x695 = E(g694, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x695, 't0225', x='814.25', y='-278.93', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M812.52 247.08H832.44V267.72H812.52Z'})
    g696 = E(g249, 'g', {'clip-path': 'url(#clip_224)'})
    x697 = E(g696, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '15.96', 'font-family': F['f02']})
    S(x697, 't0226', x='818.14', y='-252.65', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M808.53 375.42V355.37H807.03V375.42ZM810.78 356.37 807.78 350.37 804.78 356.37Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M807.81 215.82V195.77H806.31V215.82ZM810.06 196.77 807.06 190.77 804.06 196.77Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M526.29 498.06H738.61V268.74H738.78V56.1H247.62V268.74H526.29Z'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M724.1 194.2 802.82 250.58 801.94 251.8 723.22 195.42ZM803.32 248.17 806.45 254.1 799.82 253.05Z', 'fill': P['c18']})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M717.8 307.96 791.66 280.09 791.13 278.69 717.28 306.56ZM791.52 282.55 796.08 277.62 789.4 276.93Z', 'fill': P['c18']})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M64.56 488.16C64.56 490.41 66.387 492.24 68.64 492.24H84.96C87.213 492.24 89.04 490.41 89.04 488.16V470.76C89.04 468.51 87.213 466.68 84.96 466.68H68.64C66.387 466.68 64.56 468.51 64.56 470.76Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g698 = E(g249, 'g', {'clip-path': 'url(#clip_225)'})
    x699 = E(g698, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f01']})
    S(x699, 't0227', x='66.744 72.73801 80.73001', y='-474.43', n=3)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M253.2 484.86C253.2 490.06 257.42 494.28 262.62 494.28H342.18C347.38 494.28 351.6 490.06 351.6 484.86V447.18C351.6 441.98 347.38 437.76 342.18 437.76H262.62C257.42 437.76 253.2 441.98 253.2 447.18Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M247.44 439.56H359.16V496.2H247.44Z'})
    g700 = E(g249, 'g', {'clip-path': 'url(#clip_226)'})
    x701 = E(g700, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f01']})
    S(x701, 't0228', x='258.29 264.284 273.284 279.27799 283.77799 294.77598 303.77598 311.76799 320.76799 329.76799 337.83198 343.82597', y='-473.33', n=12)
    g702 = E(g249, 'g', {'clip-path': 'url(#clip_227)'})
    x703 = E(g702, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x703, 't0229', x='269.57', y='-451.97', n=1)
    g704 = E(g249, 'g', {'clip-path': 'url(#clip_228)'})
    x705 = E(g704, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x705, 't0230', x='278.93', y='-448.25', n=1)
    g706 = E(g249, 'g', {'clip-path': 'url(#clip_229)'})
    x707 = E(g706, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x707, 't0231', x='289.73', y='-451.97', n=1)
    g708 = E(g249, 'g', {'clip-path': 'url(#clip_230)'})
    x709 = E(g708, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x709, 't0232', x='297.17', y='-451.97', n=1)
    g710 = E(g249, 'g', {'clip-path': 'url(#clip_231)'})
    x711 = E(g710, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x711, 't0233', x='308.57', y='-451.97', n=1)
    g712 = E(g249, 'g', {'clip-path': 'url(#clip_232)'})
    x713 = E(g712, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x713, 't0234', x='314.33', y='-451.97', n=1)
    g714 = E(g249, 'g', {'clip-path': 'url(#clip_233)'})
    x715 = E(g714, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x715, 't0235', x='325.25', y='-451.97', n=1)
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'd': 'M253.68 255.16C253.68 260.37 257.91 264.6 263.12 264.6H342.52C347.73 264.6 351.96 260.37 351.96 255.16V217.4C351.96 212.19 347.73 207.96 342.52 207.96H263.12C257.91 207.96 253.68 212.19 253.68 217.4Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g249, 'path', {'transform': 'matrix(.48744,0,0,-.48744,-26.77066,245.1464)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M248.16 210H355.44V267.36H248.16Z'})
    g716 = E(g249, 'g', {'clip-path': 'url(#clip_234)'})
    x717 = E(g716, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f01']})
    S(x717, 't0236', x='259.08 265.07398 273.06599 279.09599 283.542 296.538 304.53 312.558 321.558 330.558 338.55003', y='-244.42', n=11)
    g718 = E(g249, 'g', {'clip-path': 'url(#clip_235)'})
    x719 = E(g718, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x719, 't0237', x='262.32', y='-222.34', n=1)
    g720 = E(g249, 'g', {'clip-path': 'url(#clip_236)'})
    x721 = E(g720, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '13.2', 'font-family': F['f02']})
    S(x721, 't0238', x='271.8', y='-218.62', n=1)
    g722 = E(g249, 'g', {'clip-path': 'url(#clip_237)'})
    x723 = E(g722, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x723, 't0239', x='280.8', y='-222.34', n=1)
    g724 = E(g249, 'g', {'clip-path': 'url(#clip_238)'})
    x725 = E(g724, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x725, 't0240', x='288.24', y='-222.34', n=1)
    g726 = E(g249, 'g', {'clip-path': 'url(#clip_239)'})
    x727 = E(g726, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x727, 't0241', x='299.16', y='-222.34', n=1)
    g728 = E(g249, 'g', {'clip-path': 'url(#clip_240)'})
    x729 = E(g728, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x729, 't0242', x='309.24', y='-225.94', n=1)
    g730 = E(g249, 'g', {'clip-path': 'url(#clip_241)'})
    x731 = E(g730, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x731, 't0243', x='304.92', y='-222.34', n=1)
    g732 = E(g249, 'g', {'clip-path': 'url(#clip_242)'})
    x733 = E(g732, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x733, 't0244', x='315.84', y='-222.34', n=1)
    g734 = E(g249, 'g', {'clip-path': 'url(#clip_243)'})
    x735 = E(g734, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x735, 't0245', x='322.56', y='-222.34', n=1)
    g736 = E(g249, 'g', {'clip-path': 'url(#clip_244)'})
    x737 = E(g736, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48744 0 -0 .48744 -26.77066 245.1464)', 'font-size': '18', 'font-family': F['f02']})
    S(x737, 't0246', x='333.96', y='-222.34', n=1)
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
