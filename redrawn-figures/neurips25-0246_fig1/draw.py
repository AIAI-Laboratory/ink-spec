"""Dựng lại hình neurips25-0246_fig1 dưới dạng SVG có thể chỉnh sửa.

Hybrid-Balance GFlowNet for Solving Vehicle Routing Problems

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
    'width': '391.2',
    'height': '179.99997',
    'viewBox': '0 0 391.2 179.99997',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#f8d2c4',
    'c03': '#f8cbad',
    'c04': '#c55a11',
    'c05': '#f77703',
    'c06': '#ed7d31',
    'c07': '#c9daf6',
    'c08': '#a3c1f3',
    'c09': '#2e75b6',
    'c10': '#4a86e8',
    'c11': '#000000',
    'c12': '#4483c1',
    'c13': '#4472c4',
    'c14': '#203864',
    'c15': '#d9d1e9',
    'c16': '#b4a7d5',
    'c17': '#8167b5',
    'c18': '#cec3e3',
    'c19': '#7030a0',
    'c20': '#6a2d97',
    'c21': '#843c0c',
}
P = PALETTE

FONTS = {
    'f01': "'Nimbus Roman', 'Times New Roman', Times, 'Liberation Serif', 'TeX Gyre Termes', serif",  # PDF gốc: Nimbus Roman, sans-serif
    'f02': "'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: Times New Roman, 'Times New Roman', Times, serif
}
F = FONTS

LABELS = {
    't0001': 'HBG',
    't0002': 'Loss',
    't0003': 'Current State ',
    't0004': 'S',
    't0005': 't',
    't0006': 'Trajectory generation',
    't0007': 'Next State ',
    't0008': 'S',
    't0009': 't+1',
    't0010': 'Trajectory',
    't0011': 'Local Search',
    't0012': 'GFACS ',
    't0013': 'Energy ',
    't0014': 'Reshaping',
    't0015': 'GFACS ',
    't0016': 'TB Loss',
    't0017': 'Discriminator',
    't0018': 'AGFN ',
    't0019': 'TB Loss',
    't0020': 'GFACS',
    't0021': 'AGFN',
    't0022': 'TB Training',
    't0023': 'Node Embedding',
    't0024': 'v',
    't0025': '1',
    't0026': 'v',
    't0027': '2',
    't0028': '…',
    't0029': 'v',
    't0030': 'k',
    't0031': 'Linear Layer',
    't0032': 'Z',
    't0033': '(',
    't0034': 'S',
    't0035': 't+1',
    't0036': ')',
    't0037': 'R',
    't0038': '(',
    't0039': 'S',
    't0040': 't+1',
    't0041': ')',
    't0042': 'Pf',
    't0043': '(',
    't0044': 'S',
    't0045': 't+1',
    't0046': ')',
    't0047': 'Pb',
    't0048': '(',
    't0049': 'S',
    't0050': 't+1',
    't0051': ')',
    't0052': 'DB Loss',
    't0053': 'DB Training',
    't0054': 'Pheromone Map',
    't0055': 'GFACS',
    't0056': 'Ant',
    't0057': 'Colony Search',
    't0058': 'Edge Probability ',
    't0059': 'Distributio',
    't0060': 'n',
    't0061': 'AGFN',
    't0062': 'Generator',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-108.84,553.57998)', 'd': 'M108.84 373.58H500.04V553.57998H108.84Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,177.75495)', 'd': 'M0 0H818.266V369.92H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M0 0H960V540H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M0 .00012207H960V540.0001H0Z', 'clip-rule': 'evenodd'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g8 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g8, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g9 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g9, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g10 = E(g1, 'clipPath', {'id': 'clip_9'})
    E(g10, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g11 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g11, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g12 = E(g1, 'clipPath', {'id': 'clip_11'})
    E(g12, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g13 = E(g1, 'clipPath', {'id': 'clip_12'})
    E(g13, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g14 = E(g1, 'clipPath', {'id': 'clip_13'})
    E(g14, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g15 = E(g1, 'clipPath', {'id': 'clip_14'})
    E(g15, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g16 = E(g1, 'clipPath', {'id': 'clip_15'})
    E(g16, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g17 = E(g1, 'clipPath', {'id': 'clip_16'})
    E(g17, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g18 = E(g1, 'clipPath', {'id': 'clip_17'})
    E(g18, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g19 = E(g1, 'clipPath', {'id': 'clip_18'})
    E(g19, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g20 = E(g1, 'clipPath', {'id': 'clip_19'})
    E(g20, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g21 = E(g1, 'clipPath', {'id': 'clip_20'})
    E(g21, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g22 = E(g1, 'clipPath', {'id': 'clip_21'})
    E(g22, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g23 = E(g1, 'clipPath', {'id': 'clip_22'})
    E(g23, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g24 = E(g1, 'clipPath', {'id': 'clip_23'})
    E(g24, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g25 = E(g1, 'clipPath', {'id': 'clip_24'})
    E(g25, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g26 = E(g1, 'clipPath', {'id': 'clip_25'})
    E(g26, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g27 = E(g1, 'clipPath', {'id': 'clip_26'})
    E(g27, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g28 = E(g1, 'clipPath', {'id': 'clip_27'})
    E(g28, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g29 = E(g1, 'clipPath', {'id': 'clip_28'})
    E(g29, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g30 = E(g1, 'clipPath', {'id': 'clip_29'})
    E(g30, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g31 = E(g1, 'clipPath', {'id': 'clip_30'})
    E(g31, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g32 = E(g1, 'clipPath', {'id': 'clip_31'})
    E(g32, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g33 = E(g1, 'clipPath', {'id': 'clip_32'})
    E(g33, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g34 = E(g1, 'clipPath', {'id': 'clip_33'})
    E(g34, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g35 = E(g1, 'clipPath', {'id': 'clip_34'})
    E(g35, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g36 = E(g1, 'clipPath', {'id': 'clip_35'})
    E(g36, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g37 = E(g1, 'clipPath', {'id': 'clip_36'})
    E(g37, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g38 = E(g1, 'clipPath', {'id': 'clip_37'})
    E(g38, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g39 = E(g1, 'clipPath', {'id': 'clip_38'})
    E(g39, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g40 = E(g1, 'clipPath', {'id': 'clip_39'})
    E(g40, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g41 = E(g1, 'clipPath', {'id': 'clip_40'})
    E(g41, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g42 = E(g1, 'clipPath', {'id': 'clip_41'})
    E(g42, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g43 = E(g1, 'clipPath', {'id': 'clip_42'})
    E(g43, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g44 = E(g1, 'clipPath', {'id': 'clip_43'})
    E(g44, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g45 = E(g1, 'clipPath', {'id': 'clip_44'})
    E(g45, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g46 = E(g1, 'clipPath', {'id': 'clip_45'})
    E(g46, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g47 = E(g1, 'clipPath', {'id': 'clip_46'})
    E(g47, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g48 = E(g1, 'clipPath', {'id': 'clip_47'})
    E(g48, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g49 = E(g1, 'clipPath', {'id': 'clip_48'})
    E(g49, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g50 = E(g1, 'clipPath', {'id': 'clip_49'})
    E(g50, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g51 = E(g1, 'clipPath', {'id': 'clip_50'})
    E(g51, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g52 = E(g1, 'clipPath', {'id': 'clip_51'})
    E(g52, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g53 = E(g1, 'clipPath', {'id': 'clip_52'})
    E(g53, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g54 = E(g1, 'clipPath', {'id': 'clip_53'})
    E(g54, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g55 = E(g1, 'clipPath', {'id': 'clip_54'})
    E(g55, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g56 = E(g1, 'clipPath', {'id': 'clip_55'})
    E(g56, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g57 = E(g1, 'clipPath', {'id': 'clip_56'})
    E(g57, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g58 = E(g1, 'clipPath', {'id': 'clip_57'})
    E(g58, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g59 = E(g1, 'clipPath', {'id': 'clip_58'})
    E(g59, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M42.847 300.79H101.325V354.78703H42.847Z', 'clip-rule': 'evenodd'})
    g60 = E(g1, 'clipPath', {'id': 'clip_59'})
    E(g60, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g61 = E(g1, 'clipPath', {'id': 'clip_60'})
    E(g61, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g62 = E(g1, 'clipPath', {'id': 'clip_61'})
    E(g62, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g63 = E(g1, 'clipPath', {'id': 'clip_62'})
    E(g63, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g64 = E(g1, 'clipPath', {'id': 'clip_63'})
    E(g64, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M136.7 303.33H194.33899V354.03199H136.7Z', 'clip-rule': 'evenodd'})
    g65 = E(g1, 'clipPath', {'id': 'clip_64'})
    E(g65, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g66 = E(g1, 'clipPath', {'id': 'clip_65'})
    E(g66, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g67 = E(g1, 'clipPath', {'id': 'clip_66'})
    E(g67, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g68 = E(g1, 'clipPath', {'id': 'clip_67'})
    E(g68, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g69 = E(g1, 'clipPath', {'id': 'clip_68'})
    E(g69, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000014305 0H960V540H.000014305Z', 'clip-rule': 'evenodd'})
    g70 = E(g1, 'clipPath', {'id': 'clip_69'})
    E(g70, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M-.000007629 540H960V.00018311L0 .00012207', 'clip-rule': 'evenodd'})
    g71 = E(g1, 'clipPath', {'id': 'clip_70'})
    E(g71, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000015259 540H960V.00024414H.000030518', 'clip-rule': 'evenodd'})
    g72 = E(g1, 'clipPath', {'id': 'clip_71'})
    E(g72, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M.000007629 540H960V.00024414H.000015259', 'clip-rule': 'evenodd'})
    g73 = E(g1, 'clipPath', {'id': 'clip_72'})
    E(g73, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M0 540H960V.00018311H0', 'clip-rule': 'evenodd'})
    g74 = E(root, 'g', {})
    g75 = E(g74, 'g', {'clip-path': 'url(#clip_1)'})
    g76 = E(g75, 'g', {'clip-path': 'url(#clip_2)'})
    g77 = E(g76, 'g', {})
    g78 = E(g77, 'g', {'clip-path': 'url(#clip_3)'})
    g79 = E(g78, 'g', {'clip-path': 'url(#clip_4)'})
    E(g79, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M0 .000061035H960V540.00009H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M5.5456 495.56C5.5456 514.66 21.027 530.14 40.124 530.14H178.43C197.53 530.14 213.01 514.66 213.01 495.56V205.35C213.01 186.25 197.53 170.77 178.43 170.77H40.124C21.027 170.77 5.5456 186.25 5.5456 205.35Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M752.59 529.19C752.59 531.62 754.56 533.59 756.99 533.59H801C803.43 533.59 805.4 531.62 805.4 529.19V178.62C805.4 176.19 803.43 174.22 801 174.22H756.99C754.56 174.22 752.59 176.19 752.59 178.62Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g80 = E(g78, 'g', {'clip-path': 'url(#clip_5)'})
    x81 = E(g80, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '15.96', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x81, 't0001', x='761.33 773.68307 784.32839', y='-367.18', n=3)
    g82 = E(g78, 'g', {'clip-path': 'url(#clip_6)'})
    x83 = E(g82, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '15.96', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x83, 't0002', x='763.49 774.1353 782.19509 788.4035', y='-328.78', n=4)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M80.77 429.81H151.449V493.909H80.77Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M80.77 429.81H151.449V493.909H80.77Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M95.456 477.07C95.456 478.64 96.762 479.92 98.374 479.92 99.985 479.92 101.29 478.64 101.29 477.07 101.29 475.5 99.985 474.23 98.374 474.23 96.762 474.23 95.456 475.5 95.456 477.07Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M95.456 477.07C95.456 478.64 96.762 479.92 98.374 479.92 99.985 479.92 101.29 478.64 101.29 477.07 101.29 475.5 99.985 474.23 98.374 474.23 96.762 474.23 95.456 475.5 95.456 477.07Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M87.915 442.24C87.915 443.81 89.221 445.08 90.833 445.08 92.444 445.08 93.751 443.81 93.751 442.24 93.751 440.67 92.444 439.4 90.833 439.4 89.221 439.4 87.915 440.67 87.915 442.24Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M87.915 442.24C87.915 443.81 89.221 445.08 90.833 445.08 92.444 445.08 93.751 443.81 93.751 442.24 93.751 440.67 92.444 439.4 90.833 439.4 89.221 439.4 87.915 440.67 87.915 442.24Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M109.92 481.88C109.92 483.45 111.22 484.72 112.84 484.72 114.45 484.72 115.75 483.45 115.75 481.88 115.75 480.31 114.45 479.04 112.84 479.04 111.22 479.04 109.92 480.31 109.92 481.88Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M109.92 481.88C109.92 483.45 111.22 484.72 112.84 484.72 114.45 484.72 115.75 483.45 115.75 481.88 115.75 480.31 114.45 479.04 112.84 479.04 111.22 479.04 109.92 480.31 109.92 481.88Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M140.62 471.13C140.62 472.7 141.92 473.97 143.54 473.97 145.15 473.97 146.45 472.7 146.45 471.13 146.45 469.56 145.15 468.29 143.54 468.29 141.92 468.29 140.62 469.56 140.62 471.13Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M140.62 471.13C140.62 472.7 141.92 473.97 143.54 473.97 145.15 473.97 146.45 472.7 146.45 471.13 146.45 469.56 145.15 468.29 143.54 468.29 141.92 468.29 140.62 469.56 140.62 471.13Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M140.62 451.82C140.62 453.39 141.92 454.66 143.54 454.66 145.15 454.66 146.45 453.39 146.45 451.82 146.45 450.25 145.15 448.97 143.54 448.97 141.92 448.97 140.62 450.25 140.62 451.82Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M140.62 451.82C140.62 453.39 141.92 454.66 143.54 454.66 145.15 454.66 146.45 453.39 146.45 451.82 146.45 450.25 145.15 448.97 143.54 448.97 141.92 448.97 140.62 450.25 140.62 451.82Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M111.31 459.41C111.31 460.98 112.62 462.25 114.23 462.25 115.84 462.25 117.15 460.98 117.15 459.41 117.15 457.84 115.84 456.57 114.23 456.57 112.62 456.57 111.31 457.84 111.31 459.41Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M111.31 459.41C111.31 460.98 112.62 462.25 114.23 462.25 115.84 462.25 117.15 460.98 117.15 459.41 117.15 457.84 115.84 456.57 114.23 456.57 112.62 456.57 111.31 457.84 111.31 459.41Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M106.3 435.66C106.3 437.23 107.61 438.5 109.22 438.5 110.83 438.5 112.14 437.23 112.14 435.66 112.14 434.09 110.83 432.82 109.22 432.82 107.61 432.82 106.3 434.09 106.3 435.66Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M106.3 435.66C106.3 437.23 107.61 438.5 109.22 438.5 110.83 438.5 112.14 437.23 112.14 435.66 112.14 434.09 110.83 432.82 109.22 432.82 107.61 432.82 106.3 434.09 106.3 435.66Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M111.6 460.93 103.13 470.78 104.26 471.76 112.74 461.91ZM102.07 468.56 100.44 475.06 106.62 472.47Z', 'fill': P['c04']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M100.65 478.36 105.33 479.75 104.91 481.18 100.22 479.8ZM105.01 477.31 109.92 481.88 103.31 483.06Z', 'fill': P['c04']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M113.58 479.1 114.56 467.29 113.07 467.17 112.09 478.98ZM116.72 468.48 114.23 462.25 110.74 467.98Z', 'fill': P['c04']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M116.57 460.72 136.25 468.58 135.7 469.97 116.02 462.11ZM136.16 466.12 140.62 471.13 133.93 471.69Z', 'fill': P['c04']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M144.29 468.29V459.66H142.79V468.29ZM146.54 460.66 143.54 454.66 140.54 460.66Z', 'fill': P['c04']})
    g84 = E(g78, 'g', {'clip-path': 'url(#clip_7)'})
    x85 = E(g84, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x85, 't0003', x='79.968 87.996 93.996 97.992008 101.91601 107.196018 113.196018 116.53201 119.66402 126.37202 129.70803 135.03603 138.37203 143.65203', y='-414.96', n=14)
    g86 = E(g78, 'g', {'clip-path': 'url(#clip_8)'})
    x87 = E(g86, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x87, 't0004', x='146.83', y='-414.96', n=1)
    g88 = E(g78, 'g', {'clip-path': 'url(#clip_9)'})
    x89 = E(g88, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '8.04', 'font-family': F['f01']})
    S(x89, 't0005', x='153.55', y='-412.08', n=1)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M128.88 441.49C128.88 443.05 130.18 444.33 131.79 444.33 133.41 444.33 134.71 443.05 134.71 441.49 134.71 439.92 133.41 438.64 131.79 438.64 130.18 438.64 128.88 439.92 128.88 441.49Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M128.88 441.49C128.88 443.05 130.18 444.33 131.79 444.33 133.41 444.33 134.71 443.05 134.71 441.49 134.71 439.92 133.41 438.64 131.79 438.64 130.18 438.64 128.88 439.92 128.88 441.49Z'})
    g90 = E(g78, 'g', {'clip-path': 'url(#clip_10)'})
    x91 = E(g90, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '14.04', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x91, 't0006', x='47.352 55.6356 61.86936 68.94552 73.62084 79.8546 86.088359 90.76368 97.853878 104.08763 111.16379 114.40703 121.46915 127.7029 135.50914 141.7429 147.97667 155.05284 159.72817 163.6734 170.73552', y='-512.98', n=21)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M80.965 184.76H154.328V247.96799H80.965Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M80.965 184.76H154.328V247.96799H80.965Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M96.208 231.37C96.208 232.92 97.564 234.17 99.237 234.17 100.91 234.17 102.27 232.92 102.27 231.37 102.27 229.82 100.91 228.57 99.237 228.57 97.564 228.57 96.208 229.82 96.208 231.37Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M96.208 231.37C96.208 232.92 97.564 234.17 99.237 234.17 100.91 234.17 102.27 232.92 102.27 231.37 102.27 229.82 100.91 228.57 99.237 228.57 97.564 228.57 96.208 229.82 96.208 231.37Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M88.381 197.02C88.381 198.57 89.737 199.82 91.41 199.82 93.082 199.82 94.438 198.57 94.438 197.02 94.438 195.48 93.082 194.22 91.41 194.22 89.737 194.22 88.381 195.48 88.381 197.02Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M88.381 197.02C88.381 198.57 89.737 199.82 91.41 199.82 93.082 199.82 94.438 198.57 94.438 197.02 94.438 195.48 93.082 194.22 91.41 194.22 89.737 194.22 88.381 195.48 88.381 197.02Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M111.22 236.11C111.22 237.66 112.58 238.91 114.25 238.91 115.92 238.91 117.28 237.66 117.28 236.11 117.28 234.56 115.92 233.31 114.25 233.31 112.58 233.31 111.22 234.56 111.22 236.11Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M111.22 236.11C111.22 237.66 112.58 238.91 114.25 238.91 115.92 238.91 117.28 237.66 117.28 236.11 117.28 234.56 115.92 233.31 114.25 233.31 112.58 233.31 111.22 234.56 111.22 236.11Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M143.08 225.51C143.08 227.06 144.44 228.31 146.11 228.31 147.79 228.31 149.14 227.06 149.14 225.51 149.14 223.97 147.79 222.71 146.11 222.71 144.44 222.71 143.08 223.97 143.08 225.51Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M143.08 225.51C143.08 227.06 144.44 228.31 146.11 228.31 147.79 228.31 149.14 227.06 149.14 225.51 149.14 223.97 147.79 222.71 146.11 222.71 144.44 222.71 143.08 223.97 143.08 225.51Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M143.08 206.46C143.08 208.01 144.44 209.27 146.11 209.27 147.79 209.27 149.14 208.01 149.14 206.46 149.14 204.92 147.79 203.66 146.11 203.66 144.44 203.66 143.08 204.92 143.08 206.46Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M143.08 206.46C143.08 208.01 144.44 209.27 146.11 209.27 147.79 209.27 149.14 208.01 149.14 206.46 149.14 204.92 147.79 203.66 146.11 203.66 144.44 203.66 143.08 204.92 143.08 206.46Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M112.67 213.95C112.67 215.5 114.02 216.75 115.7 216.75 117.37 216.75 118.72 215.5 118.72 213.95 118.72 212.4 117.37 211.15 115.7 211.15 114.02 211.15 112.67 212.4 112.67 213.95Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M112.67 213.95C112.67 215.5 114.02 216.75 115.7 216.75 117.37 216.75 118.72 215.5 118.72 213.95 118.72 212.4 117.37 211.15 115.7 211.15 114.02 211.15 112.67 212.4 112.67 213.95Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M107.47 190.53C107.47 192.08 108.82 193.33 110.5 193.33 112.17 193.33 113.52 192.08 113.52 190.53 113.52 188.98 112.17 187.73 110.5 187.73 108.82 187.73 107.47 188.98 107.47 190.53Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M107.47 190.53C107.47 192.08 108.82 193.33 110.5 193.33 112.17 193.33 113.52 192.08 113.52 190.53 113.52 188.98 112.17 187.73 110.5 187.73 108.82 187.73 107.47 188.98 107.47 190.53Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M113 215.43 104.18 225.18 105.29 226.19 114.11 216.43ZM103.18 222.93 101.38 229.39 107.63 226.95Z', 'fill': P['c04']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M101.58 232.63 106.61 234.04 106.2 235.48 101.18 234.07ZM106.25 231.6 111.22 236.11 104.63 237.38Z', 'fill': P['c04']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M114.99 233.37 116.01 221.8 114.51 221.67 113.5 233.24ZM118.16 222.99 115.7 216.75 112.18 222.47Z', 'fill': P['c04']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M118.1 215.23 138.68 223.04 138.14 224.44 117.57 216.63ZM138.54 220.58 143.08 225.51 136.41 226.19Z', 'fill': P['c04']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M146.86 222.71V214.27H145.36V222.71ZM149.11 215.27 146.11 209.27 143.11 215.27Z', 'fill': P['c04']})
    g92 = E(g78, 'g', {'clip-path': 'url(#clip_11)'})
    x93 = E(g92, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x93, 't0007', x='85.344 94.008 99.26401 105.37201 108.70801 111.70801 118.44 121.776 127.104007 130.44 135.72', y='-174.7', n=11)
    g94 = E(g78, 'g', {'clip-path': 'url(#clip_12)'})
    x95 = E(g94, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x95, 't0008', x='138.86', y='-174.7', n=1)
    g96 = E(g78, 'g', {'clip-path': 'url(#clip_13)'})
    x97 = E(g96, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '8.04', 'font-family': F['f01']})
    S(x97, 't0009', x='145.58 147.85533 152.40598', y='-171.82', n=3)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M130.9 196.28C130.9 197.82 132.25 199.08 133.93 199.08 135.6 199.08 136.95 197.82 136.95 196.28 136.95 194.73 135.6 193.47 133.93 193.47 132.25 193.47 130.9 194.73 130.9 196.28Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M130.9 196.28C130.9 197.82 132.25 199.08 133.93 199.08 135.6 199.08 136.95 197.82 136.95 196.28 136.95 194.73 135.6 193.47 133.93 193.47 132.25 193.47 130.9 194.73 130.9 196.28Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M143.4 204.97 139.63 200.56 140.77 199.59 144.54 204ZM138.57 202.79 136.95 196.28 143.13 198.89Z', 'fill': P['c06']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M80.965 215.61H17.583V462.61H75.77V461.11H18.333L19.083 461.86V216.36L18.333 217.11H80.965ZM74.77 464.86 80.77 461.86 74.77 458.86Z', 'fill': P['c06']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M218.51 499.94C218.51 517.98 233.14 532.6 251.18 532.6H698.9C716.94 532.6 731.57 517.98 731.57 499.94V369.3C731.57 351.26 716.94 336.63 698.9 336.63H251.18C233.14 336.63 218.51 351.26 218.51 369.3Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M218.51 499.94C218.51 517.98 233.14 532.6 251.18 532.6H698.9C716.94 532.6 731.57 517.98 731.57 499.94V369.3C731.57 351.26 716.94 336.63 698.9 336.63H251.18C233.14 336.63 218.51 351.26 218.51 369.3Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M229.79 408.58H303.145V467.41099H229.79Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M229.79 408.58H303.145V467.41099H229.79Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M243.48 455.83C243.48 457.26 244.8 458.42 246.42 458.42 248.04 458.42 249.35 457.26 249.35 455.83 249.35 454.4 248.04 453.25 246.42 453.25 244.8 453.25 243.48 454.4 243.48 455.83Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M243.48 455.83C243.48 457.26 244.8 458.42 246.42 458.42 248.04 458.42 249.35 457.26 249.35 455.83 249.35 454.4 248.04 453.25 246.42 453.25 244.8 453.25 243.48 454.4 243.48 455.83Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M238.04 425.87C238.04 427.29 239.36 428.45 240.98 428.45 242.6 428.45 243.92 427.29 243.92 425.87 243.92 424.44 242.6 423.28 240.98 423.28 239.36 423.28 238.04 424.44 238.04 425.87Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M238.04 425.87C238.04 427.29 239.36 428.45 240.98 428.45 242.6 428.45 243.92 427.29 243.92 425.87 243.92 424.44 242.6 423.28 240.98 423.28 239.36 423.28 238.04 424.44 238.04 425.87Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M258.03 460.21C258.03 461.64 259.35 462.79 260.97 462.79 262.59 462.79 263.91 461.64 263.91 460.21 263.91 458.78 262.59 457.62 260.97 457.62 259.35 457.62 258.03 458.78 258.03 460.21Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M258.03 460.21C258.03 461.64 259.35 462.79 260.97 462.79 262.59 462.79 263.91 461.64 263.91 460.21 263.91 458.78 262.59 457.62 260.97 457.62 259.35 457.62 258.03 458.78 258.03 460.21Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M288.92 450.42C288.92 451.85 290.24 453.01 291.86 453.01 293.48 453.01 294.8 451.85 294.8 450.42 294.8 449 293.48 447.84 291.86 447.84 290.24 447.84 288.92 449 288.92 450.42Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M288.92 450.42C288.92 451.85 290.24 453.01 291.86 453.01 293.48 453.01 294.8 451.85 294.8 450.42 294.8 449 293.48 447.84 291.86 447.84 290.24 447.84 288.92 449 288.92 450.42Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M288.92 432.84C288.92 434.27 290.24 435.43 291.86 435.43 293.48 435.43 294.8 434.27 294.8 432.84 294.8 431.41 293.48 430.25 291.86 430.25 290.24 430.25 288.92 431.41 288.92 432.84Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M288.92 432.84C288.92 434.27 290.24 435.43 291.86 435.43 293.48 435.43 294.8 434.27 294.8 432.84 294.8 431.41 293.48 430.25 291.86 430.25 290.24 430.25 288.92 431.41 288.92 432.84Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M259.44 439.75C259.44 441.18 260.75 442.34 262.37 442.34 264 442.34 265.31 441.18 265.31 439.75 265.31 438.32 264 437.16 262.37 437.16 260.75 437.16 259.44 438.32 259.44 439.75Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M259.44 439.75C259.44 441.18 260.75 442.34 262.37 442.34 264 442.34 265.31 441.18 265.31 439.75 265.31 438.32 264 437.16 262.37 437.16 260.75 437.16 259.44 438.32 259.44 439.75Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M254.4 418.13C254.4 419.56 255.71 420.72 257.33 420.72 258.95 420.72 260.27 419.56 260.27 418.13 260.27 416.7 258.95 415.55 257.33 415.55 255.71 415.55 254.4 416.7 254.4 418.13Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M254.4 418.13C254.4 419.56 255.71 420.72 257.33 420.72 258.95 420.72 260.27 419.56 260.27 418.13 260.27 416.7 258.95 415.55 257.33 415.55 255.71 415.55 254.4 416.7 254.4 418.13Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M259.75 441.06 251.39 449.86 252.48 450.89 260.84 442.1ZM250.45 447.59 248.49 454 254.8 451.72Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M248.69 456.94 253.4 458.19 253.01 459.64 248.3 458.39ZM253.01 455.76 258.03 460.21 251.46 461.56Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M261.72 457.69 262.66 447.38 261.17 447.25 260.22 457.55ZM264.81 448.59 262.37 442.34 258.84 448.04Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M264.7 440.87 284.48 448.02 283.97 449.43 264.19 442.28ZM284.3 445.56 288.92 450.42 282.26 451.21Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M292.61 447.84V440.43H291.11V447.84ZM294.86 441.43 291.86 435.43 288.86 441.43Z', 'fill': P['c09']})
    g98 = E(g78, 'g', {'clip-path': 'url(#clip_14)'})
    x99 = E(g98, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x99, 't0010', x='241.25 248.21 252.20601 257.44999 260.78599 266.11399 271.37 274.706 280.706 284.798', y='-394.42', n=10)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M276.61 420.72C276.61 422.15 277.92 423.3 279.55 423.3 281.17 423.3 282.48 422.15 282.48 420.72 282.48 419.29 281.17 418.13 279.55 418.13 277.92 418.13 276.61 419.29 276.61 420.72Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M276.61 420.72C276.61 422.15 277.92 423.3 279.55 423.3 281.17 423.3 282.48 422.15 282.48 420.72 282.48 419.29 281.17 418.13 279.55 418.13 277.92 418.13 276.61 419.29 276.61 420.72Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M289.17 431.45 284.76 425.23 285.99 424.36 290.4 430.58ZM283.51 427.35 282.48 420.72 288.4 423.88Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M276.9 422.06 267.11 433.62 268.25 434.59 278.04 423.03ZM266.04 431.4 264.45 437.92 270.62 435.28Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M261.63 437.29 259.52 425.02 261 424.76 263.11 437.04ZM257.47 426.38 259.41 419.96 263.38 425.36Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M254.05 417.47 247.14 421.06 247.84 422.39 254.74 418.8ZM246.99 418.6 243.06 424.04 249.76 423.93Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M241.31 427.78 256.14 435.05 255.48 436.39 240.65 429.13ZM256.23 432.59 260.3 437.92 253.59 437.97Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M351.52 458.68H422.783V518.04299H351.52Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M351.52 458.68H422.783V518.04299H351.52Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M367.78 504.06C367.78 505.41 369.03 506.51 370.57 506.51 372.11 506.51 373.37 505.41 373.37 504.06 373.37 502.71 372.11 501.62 370.57 501.62 369.03 501.62 367.78 502.71 367.78 504.06Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M367.78 504.06C367.78 505.41 369.03 506.51 370.57 506.51 372.11 506.51 373.37 505.41 373.37 504.06 373.37 502.71 372.11 501.62 370.57 501.62 369.03 501.62 367.78 502.71 367.78 504.06Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M362.6 475.74C362.6 477.09 363.85 478.18 365.4 478.18 366.94 478.18 368.19 477.09 368.19 475.74 368.19 474.39 366.94 473.29 365.4 473.29 363.85 473.29 362.6 474.39 362.6 475.74Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M362.6 475.74C362.6 477.09 363.85 478.18 365.4 478.18 366.94 478.18 368.19 477.09 368.19 475.74 368.19 474.39 366.94 473.29 365.4 473.29 363.85 473.29 362.6 474.39 362.6 475.74Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M381.62 508.2C381.62 509.55 382.87 510.64 384.42 510.64 385.96 510.64 387.21 509.55 387.21 508.2 387.21 506.85 385.96 505.75 384.42 505.75 382.87 505.75 381.62 506.85 381.62 508.2Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M381.62 508.2C381.62 509.55 382.87 510.64 384.42 510.64 385.96 510.64 387.21 509.55 387.21 508.2 387.21 506.85 385.96 505.75 384.42 505.75 382.87 505.75 381.62 506.85 381.62 508.2Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M411.01 498.95C411.01 500.3 412.26 501.39 413.81 501.39 415.35 501.39 416.6 500.3 416.6 498.95 416.6 497.6 415.35 496.5 413.81 496.5 412.26 496.5 411.01 497.6 411.01 498.95Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M411.01 498.95C411.01 500.3 412.26 501.39 413.81 501.39 415.35 501.39 416.6 500.3 416.6 498.95 416.6 497.6 415.35 496.5 413.81 496.5 412.26 496.5 411.01 497.6 411.01 498.95Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M411.01 482.33C411.01 483.68 412.26 484.77 413.81 484.77 415.35 484.77 416.6 483.68 416.6 482.33 416.6 480.98 415.35 479.88 413.81 479.88 412.26 479.88 411.01 480.98 411.01 482.33Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M411.01 482.33C411.01 483.68 412.26 484.77 413.81 484.77 415.35 484.77 416.6 483.68 416.6 482.33 416.6 480.98 415.35 479.88 413.81 479.88 412.26 479.88 411.01 480.98 411.01 482.33Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M382.96 488.86C382.96 490.21 384.21 491.3 385.75 491.3 387.3 491.3 388.55 490.21 388.55 488.86 388.55 487.51 387.3 486.42 385.75 486.42 384.21 486.42 382.96 487.51 382.96 488.86Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M382.96 488.86C382.96 490.21 384.21 491.3 385.75 491.3 387.3 491.3 388.55 490.21 388.55 488.86 388.55 487.51 387.3 486.42 385.75 486.42 384.21 486.42 382.96 487.51 382.96 488.86Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M378.16 468.43C378.16 469.78 379.41 470.87 380.96 470.87 382.5 470.87 383.75 469.78 383.75 468.43 383.75 467.08 382.5 465.98 380.96 465.98 379.41 465.98 378.16 467.08 378.16 468.43Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M378.16 468.43C378.16 469.78 379.41 470.87 380.96 470.87 382.5 470.87 383.75 469.78 383.75 468.43 383.75 467.08 382.5 465.98 380.96 465.98 379.41 465.98 378.16 467.08 378.16 468.43Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M383.24 490.07 375.46 498.2 376.54 499.24 384.32 491.11ZM374.53 495.92 372.55 502.33 378.86 500.07Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M372.74 505.06 376.98 506.19 376.6 507.64 372.35 506.51ZM376.59 503.76 381.62 508.2 375.06 509.56Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M385.16 505.82 386.04 496.35 384.55 496.21 383.67 505.68ZM388.19 497.56 385.75 491.3 382.21 497Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M387.98 489.88 406.56 496.55 406.05 497.97 387.47 491.29ZM406.38 494.1 411.01 498.95 404.35 499.75Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M414.56 496.5V489.77H413.06V496.5ZM416.81 490.77 413.81 484.77 410.81 490.77Z', 'fill': P['c09']})
    g100 = E(g78, 'g', {'clip-path': 'url(#clip_15)'})
    x101 = E(g100, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x101, 't0011', x='357.1 364.18 370.18 375.46 380.74 384.076 387.568 394.276 399.556 404.836 408.832 414.076', y='-445.51', n=12)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M399.3 470.87C399.3 472.22 400.55 473.32 402.09 473.32 403.63 473.32 404.88 472.22 404.88 470.87 404.88 469.52 403.63 468.43 402.09 468.43 400.55 468.43 399.3 469.52 399.3 470.87Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M399.3 470.87C399.3 472.22 400.55 473.32 402.09 473.32 403.63 473.32 404.88 472.22 404.88 470.87 404.88 469.52 403.63 468.43 402.09 468.43 400.55 468.43 399.3 469.52 399.3 470.87Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M411.58 479.89 393.01 486.48 393.51 487.9 412.08 481.31ZM393.2 484.03 388.55 488.86 395.2 489.68Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M399.6 472.06 388.84 482.41 389.88 483.49 400.64 473.14ZM388 480.09 385.75 486.42 392.16 484.42Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M399.18 471.61 388.57 469.94 388.8 468.46 399.41 470.13ZM389.21 472.32 383.75 468.43 390.14 466.39Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M377.82 467.76 371.47 471.04 372.16 472.38 378.51 469.09ZM371.32 468.59 367.37 474.01 374.08 473.91Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M365.73 477.51 379.61 484.27 378.95 485.62 365.07 478.85ZM379.7 481.81 383.78 487.13 377.07 487.2Z', 'fill': P['c09']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M465.76 459.14H541.098V517.302H465.76Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M465.76 459.14H541.098V517.302H465.76Z'})
    g102 = E(g78, 'g', {'clip-path': 'url(#clip_16)'})
    x103 = E(g102, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x103, 't0012', x='484.58 493.244 498.97999 507.64399 515.648 522.368', y='-498.17', n=6)
    g104 = E(g78, 'g', {'clip-path': 'url(#clip_17)'})
    x105 = E(g104, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x105, 't0013', x='486.5 493.832 499.832 505.1 508.82 514.82 520.46', y='-483.77', n=7)
    g106 = E(g78, 'g', {'clip-path': 'url(#clip_18)'})
    x107 = E(g106, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x107, 't0014', x='478.2 486.252 491.532 496.2 502.2 507.492 513.492 516.828 522.828', y='-469.37', n=9)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M584.08 458.68H659.418V516.842H584.08Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M584.08 458.68H659.418V516.842H584.08Z'})
    g108 = E(g78, 'g', {'clip-path': 'url(#clip_19)'})
    x109 = E(g108, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x109, 't0015', x='602.9 611.564 617.30007 625.96408 633.9681 640.68807', y='-490.51', n=6)
    g110 = E(g78, 'g', {'clip-path': 'url(#clip_20)'})
    x111 = E(g110, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x111, 't0016', x='601.34 608.672 616.58 619.688 626.76797 632.76797 637.436', y='-476.11', n=7)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M350.15 363.42H420.551V422.251H350.15Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M350.15 363.42H420.551V422.251H350.15Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M350.88 391.35C350.88 393.9 352.94 395.96 355.47 395.96 358 395.96 360.06 393.9 360.06 391.35 360.06 388.81 358 386.74 355.47 386.74 352.94 386.74 350.88 388.81 350.88 391.35Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c12'], 'd': 'M350.88 391.35C350.88 393.9 352.94 395.96 355.47 395.96 358 395.96 360.06 393.9 360.06 391.35 360.06 388.81 358 386.74 355.47 386.74 352.94 386.74 350.88 388.81 350.88 391.35Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M381.77 401.16C381.77 403.71 383.83 405.77 386.36 405.77 388.89 405.77 390.95 403.71 390.95 401.16 390.95 398.62 388.89 396.55 386.36 396.55 383.83 396.55 381.77 398.62 381.77 401.16Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c12'], 'd': 'M381.77 401.16C381.77 403.71 383.83 405.77 386.36 405.77 388.89 405.77 390.95 403.71 390.95 401.16 390.95 398.62 388.89 396.55 386.36 396.55 383.83 396.55 381.77 398.62 381.77 401.16Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M381.77 384.81C381.77 387.35 383.83 389.42 386.36 389.42 388.89 389.42 390.95 387.35 390.95 384.81 390.95 382.26 388.89 380.2 386.36 380.2 383.83 380.2 381.77 382.26 381.77 384.81Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c12'], 'd': 'M381.77 384.81C381.77 387.35 383.83 389.42 386.36 389.42 388.89 389.42 390.95 387.35 390.95 384.81 390.95 382.26 388.89 380.2 386.36 380.2 383.83 380.2 381.77 382.26 381.77 384.81Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M380.99 369.46C380.99 372.01 383.04 374.07 385.57 374.07 388.11 374.07 390.16 372.01 390.16 369.46 390.16 366.92 388.11 364.85 385.57 364.85 383.04 364.85 380.99 366.92 380.99 369.46Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c12'], 'd': 'M380.99 369.46C380.99 372.01 383.04 374.07 385.57 374.07 388.11 374.07 390.16 372.01 390.16 369.46 390.16 366.92 388.11 364.85 385.57 364.85 383.04 364.85 380.99 366.92 380.99 369.46Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M381.77 416.93C381.77 419.48 383.83 421.54 386.36 421.54 388.89 421.54 390.95 419.48 390.95 416.93 390.95 414.39 388.89 412.32 386.36 412.32 383.83 412.32 381.77 414.39 381.77 416.93Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c12'], 'd': 'M381.77 416.93C381.77 419.48 383.83 421.54 386.36 421.54 388.89 421.54 390.95 419.48 390.95 416.93 390.95 414.39 388.89 412.32 386.36 412.32 383.83 412.32 381.77 414.39 381.77 416.93Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M360.06 391.35 381.77 416.93'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M360.06 391.35 381.77 401.16'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M360.06 391.35 381.77 384.81'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M360.06 391.35 380.99 369.46'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M350.4 408.75C350.4 411.3 352.45 413.36 354.98 413.36 357.52 413.36 359.57 411.3 359.57 408.75 359.57 406.21 357.52 404.14 354.98 404.14 352.45 404.14 350.4 406.21 350.4 408.75Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c12'], 'd': 'M350.4 408.75C350.4 411.3 352.45 413.36 354.98 413.36 357.52 413.36 359.57 411.3 359.57 408.75 359.57 406.21 357.52 404.14 354.98 404.14 352.45 404.14 350.4 406.21 350.4 408.75Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M359.57 408.75 381.77 416.93'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M359.57 408.75 381.77 401.16'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M359.57 408.75 381.77 384.81'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M359.57 408.75 380.99 369.46'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M351.12 374.21C351.12 376.76 353.18 378.82 355.71 378.82 358.25 378.82 360.3 376.76 360.3 374.21 360.3 371.67 358.25 369.6 355.71 369.6 353.18 369.6 351.12 371.67 351.12 374.21Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c12'], 'd': 'M351.12 374.21C351.12 376.76 353.18 378.82 355.71 378.82 358.25 378.82 360.3 376.76 360.3 374.21 360.3 371.67 358.25 369.6 355.71 369.6 353.18 369.6 351.12 371.67 351.12 374.21Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M360.3 374.21 381.77 416.93'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M360.3 374.21 381.77 401.16'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M360.3 374.21 381.77 384.81'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M360.3 374.21 380.99 369.46'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M410.88 404.16C410.88 406.7 412.93 408.77 415.46 408.77 418 408.77 420.05 406.7 420.05 404.16 420.05 401.61 418 399.55 415.46 399.55 412.93 399.55 410.88 401.61 410.88 404.16Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c12'], 'd': 'M410.88 404.16C410.88 406.7 412.93 408.77 415.46 408.77 418 408.77 420.05 406.7 420.05 404.16 420.05 401.61 418 399.55 415.46 399.55 412.93 399.55 410.88 401.61 410.88 404.16Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M410.88 378.82C410.88 381.37 412.93 383.43 415.46 383.43 418 383.43 420.05 381.37 420.05 378.82 420.05 376.28 418 374.21 415.46 374.21 412.93 374.21 410.88 376.28 410.88 378.82Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c12'], 'd': 'M410.88 378.82C410.88 381.37 412.93 383.43 415.46 383.43 418 383.43 420.05 381.37 420.05 378.82 420.05 376.28 418 374.21 415.46 374.21 412.93 374.21 410.88 376.28 410.88 378.82Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M390.95 416.93 410.88 404.16'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M390.95 401.16 410.88 404.16'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M390.95 384.81 410.88 404.16'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M390.16 369.46 410.88 404.16'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M390.95 416.93 410.88 378.82'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M390.95 401.16 410.88 378.82'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M390.95 384.81 410.88 378.82'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M390.16 369.46 410.88 378.82'})
    g112 = E(g78, 'g', {'clip-path': 'url(#clip_21)'})
    x113 = E(g112, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x113, 't0017', x='354.5 363.164 366.5 371.168 376.46 380.456 383.792 393.128 396.48799 402.48799 407.76799 411.10398 417.10398', y='-349.92', n=13)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M584.63 362.8H659.968V420.96199H584.63Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M584.63 362.8H659.968V420.96199H584.63Z'})
    g114 = E(g78, 'g', {'clip-path': 'url(#clip_22)'})
    x115 = E(g114, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x115, 't0018', x='606.1 614.764 623.38 629.98 638.644', y='-394.61', n=5)
    g116 = E(g78, 'g', {'clip-path': 'url(#clip_23)'})
    x117 = E(g116, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x117, 't0019', x='601.9 609.232 617.14 620.248 627.32797 633.32797 637.996', y='-380.21', n=7)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M303.15 437.24H328.65V488.36L327.9 487.61H346.52V489.11H327.15V437.99L327.9 438.74H303.15ZM345.52 485.36 351.52 488.36 345.52 491.36Z', 'fill': P['c13']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M303.15 438.74H328.89V391.35L328.14 392.1H345.88V390.6H327.39V437.99L328.14 437.24H303.15ZM344.88 394.35 350.88 391.35 344.88 388.35Z', 'fill': P['c13']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M422.78 489.11H445.02V488.22L444.27 488.97H460.76V487.47H443.52V488.36L444.27 487.61H422.78ZM459.76 491.22 465.76 488.22 459.76 485.22Z', 'fill': P['c13']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M541.1 488.97 579.08 488.56 579.07 487.06 541.09 487.47ZM578.11 490.82 584.08 487.76 578.04 484.82Z', 'fill': P['c13']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M420.56 393.59 579.63 392.67V391.17L420.55 392.09ZM578.65 394.92 584.63 391.89 578.61 388.92Z', 'fill': P['c13']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M339.29 441.35H710.7V527.69406H339.29Z'})
    g118 = E(g78, 'g', {'clip-path': 'url(#clip_24)'})
    x119 = E(g118, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12.024', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x119, 't0020', x='667.85 677.0844 683.4451 692.0904 700.73568', y='-515.5', n=5)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M339.13 344.94H710.54006V431.284H339.13Z'})
    g120 = E(g78, 'g', {'clip-path': 'url(#clip_25)'})
    x121 = E(g120, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12.024', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x121, 't0021', x='670.82 679.4653 688.6997 695.9021', y='-417.77', n=4)
    g122 = E(g78, 'g', {'clip-path': 'url(#clip_26)'})
    x123 = E(g122, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '14.04', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x123, 't0022', x='234.36 243.72469 253.08937 256.31858 264.60218 270.83595 277.91209 281.8573 289.66355 293.60877 301.415', y='-514.85', n=11)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M213.01 349.71H222.15V437.99L221.4 437.24H224.79V438.74H220.65V350.46L221.4 351.21H213.01ZM223.79 434.99 229.79 437.99 223.79 440.99Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M219.18 304.62C219.18 319.07 230.89 330.79 245.34 330.79H705.4C719.85 330.79 731.57 319.07 731.57 304.62V199.98C731.57 185.53 719.85 173.81 705.4 173.81H245.34C230.89 173.81 219.18 185.53 219.18 199.98Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    g124 = E(g78, 'g', {'clip-path': 'url(#clip_27)'})
    x125 = E(g124, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12.024', 'font-family': F['f01']})
    S(x125, 't0023', x='227.35 236.03134 242.04334 248.01926 253.29779 256.4 263.74665 273.10133 279.1133 284.40388 290.41587 296.42787 299.77055 305.78254', y='-250.58', n=14)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M249.09 308.42H278.94V324.12803H249.09Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M249.09 308.42H278.94V324.12803H249.09Z'})
    g126 = E(g78, 'g', {'clip-path': 'url(#clip_28)'})
    x127 = E(g126, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x127, 't0024', x='259.01', y='-311.78', n=1)
    g128 = E(g78, 'g', {'clip-path': 'url(#clip_29)'})
    x129 = E(g128, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '8.04', 'font-family': F['f01']})
    S(x129, 't0025', x='265.01', y='-308.9', n=1)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M249.09 292.71H278.94V308.418H249.09Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M249.09 292.71H278.94V308.418H249.09Z'})
    g130 = E(g78, 'g', {'clip-path': 'url(#clip_30)'})
    x131 = E(g130, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x131, 't0026', x='259.01', y='-296.06', n=1)
    g132 = E(g78, 'g', {'clip-path': 'url(#clip_31)'})
    x133 = E(g132, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '8.04', 'font-family': F['f01']})
    S(x133, 't0027', x='265.01', y='-293.18', n=1)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M249.09 277.41H278.94V293.042H249.09Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M249.09 277.41H278.94V293.042H249.09Z'})
    g134 = E(g78, 'g', {'clip-path': 'url(#clip_32)'})
    x135 = E(g134, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '8.04', 'font-family': F['f02']})
    S(x135, 't0028', x='259.97', y='-279.41', n=1)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M249.09 262.02H278.94V277.65199H249.09Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M249.09 262.02H278.94V277.65199H249.09Z'})
    g136 = E(g78, 'g', {'clip-path': 'url(#clip_33)'})
    x137 = E(g136, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12.024', 'font-family': F['f01']})
    S(x137, 't0029', x='259.01', y='-265.34', n=1)
    g138 = E(g78, 'g', {'clip-path': 'url(#clip_34)'})
    x139 = E(g138, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '8.04', 'font-family': F['f01']})
    S(x139, 't0030', x='265.01', y='-262.46', n=1)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M354.66 263.9H426.032V326.009H354.66Z', 'fill': P['c18'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c19'], 'd': 'M354.66 263.9H426.032V326.009H354.66Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M357.55 293.66C357.55 296.22 359.79 298.29 362.54 298.29 365.3 298.29 367.53 296.22 367.53 293.66 367.53 291.1 365.3 289.03 362.54 289.03 359.79 289.03 357.55 291.1 357.55 293.66Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c19'], 'd': 'M357.55 293.66C357.55 296.22 359.79 298.29 362.54 298.29 365.3 298.29 367.53 296.22 367.53 293.66 367.53 291.1 365.3 289.03 362.54 289.03 359.79 289.03 357.55 291.1 357.55 293.66Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M410.23 301.76C410.23 304.32 412.46 306.39 415.22 306.39 417.97 306.39 420.2 304.32 420.2 301.76 420.2 299.21 417.97 297.13 415.22 297.13 412.46 297.13 410.23 299.21 410.23 301.76Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c19'], 'd': 'M410.23 301.76C410.23 304.32 412.46 306.39 415.22 306.39 417.97 306.39 420.2 304.32 420.2 301.76 420.2 299.21 417.97 297.13 415.22 297.13 412.46 297.13 410.23 299.21 410.23 301.76Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M410.03 285.35C410.03 287.91 412.26 289.99 415.01 289.99 417.77 289.99 420 287.91 420 285.35 420 282.8 417.77 280.72 415.01 280.72 412.26 280.72 410.03 282.8 410.03 285.35Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c19'], 'd': 'M410.03 285.35C410.03 287.91 412.26 289.99 415.01 289.99 417.77 289.99 420 287.91 420 285.35 420 282.8 417.77 280.72 415.01 280.72 412.26 280.72 410.03 282.8 410.03 285.35Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M410.03 270.71C410.03 273.27 412.26 275.34 415.01 275.34 417.77 275.34 420 273.27 420 270.71 420 268.15 417.77 266.08 415.01 266.08 412.26 266.08 410.03 268.15 410.03 270.71Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c19'], 'd': 'M410.03 270.71C410.03 273.27 412.26 275.34 415.01 275.34 417.77 275.34 420 273.27 420 270.71 420 268.15 417.77 266.08 415.01 266.08 412.26 266.08 410.03 268.15 410.03 270.71Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M410.99 319.36C410.99 321.92 413.22 323.99 415.98 323.99 418.73 323.99 420.97 321.92 420.97 319.36 420.97 316.8 418.73 314.73 415.98 314.73 413.22 314.73 410.99 316.8 410.99 319.36Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c19'], 'd': 'M410.99 319.36C410.99 321.92 413.22 323.99 415.98 323.99 418.73 323.99 420.97 321.92 420.97 319.36 420.97 316.8 418.73 314.73 415.98 314.73 413.22 314.73 410.99 316.8 410.99 319.36Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c19'], 'd': 'M367.53 293.66 410.99 319.36'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c19'], 'd': 'M367.53 293.66 410.23 301.76'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c19'], 'd': 'M367.53 293.66 410.03 285.35'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c19'], 'd': 'M367.53 293.66 410.03 270.71'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M357.02 311.14C357.02 313.7 359.26 315.77 362.01 315.77 364.77 315.77 367 313.7 367 311.14 367 308.58 364.77 306.51 362.01 306.51 359.26 306.51 357.02 308.58 357.02 311.14Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c19'], 'd': 'M357.02 311.14C357.02 313.7 359.26 315.77 362.01 315.77 364.77 315.77 367 313.7 367 311.14 367 308.58 364.77 306.51 362.01 306.51 359.26 306.51 357.02 308.58 357.02 311.14Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c19'], 'd': 'M367 311.14 410.99 319.36'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c19'], 'd': 'M367 311.14 410.23 301.76'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c19'], 'd': 'M367 311.14 410.03 285.35'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c19'], 'd': 'M367 311.14 410.03 270.71'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M357.82 276.44C357.82 279 360.05 281.07 362.8 281.07 365.56 281.07 367.79 279 367.79 276.44 367.79 273.88 365.56 271.81 362.8 271.81 360.05 271.81 357.82 273.88 357.82 276.44Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c19'], 'd': 'M357.82 276.44C357.82 279 360.05 281.07 362.8 281.07 365.56 281.07 367.79 279 367.79 276.44 367.79 273.88 365.56 271.81 362.8 271.81 360.05 271.81 357.82 273.88 357.82 276.44Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c19'], 'd': 'M367.79 276.44 410.99 319.36'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c19'], 'd': 'M367.79 276.44 410.23 301.76'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c19'], 'd': 'M367.79 276.44 410.03 285.35'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c19'], 'd': 'M367.79 276.44 410.03 270.71'})
    g140 = E(g78, 'g', {'clip-path': 'url(#clip_35)'})
    x141 = E(g140, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12.024', 'font-family': F['f01']})
    S(x141, 't0031', x='359.02 366.1021 369.4448 375.4568 380.74736 386.02589 389.98179 393.4447 400.52684 405.91358 411.7933 417.07185', y='-250.58', n=12)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M485.69 265.07H560.478V323.232H485.69Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M485.69 265.07H560.478V323.232H485.69Z'})
    g142 = E(g78, 'g', {'clip-path': 'url(#clip_36)'})
    x143 = E(g142, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x143, 't0032', x='506.76', y='-289.66', n=1)
    g144 = E(g78, 'g', {'clip-path': 'url(#clip_37)'})
    x145 = E(g144, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x145, 't0033', x='513.96', y='-289.66', n=1)
    g146 = E(g78, 'g', {'clip-path': 'url(#clip_38)'})
    x147 = E(g146, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x147, 't0034', x='517.92', y='-289.66', n=1)
    g148 = E(g78, 'g', {'clip-path': 'url(#clip_39)'})
    x149 = E(g148, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '8.04', 'font-family': F['f01']})
    S(x149, 't0035', x='524.64 526.91537 531.46597', y='-286.78', n=3)
    g150 = E(g78, 'g', {'clip-path': 'url(#clip_40)'})
    x151 = E(g150, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x151, 't0036', x='535.56', y='-289.66', n=1)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M485.84 184.18H561.031V244.07199H485.84Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M485.84 184.18H561.031V244.07199H485.84Z'})
    g152 = E(g78, 'g', {'clip-path': 'url(#clip_41)'})
    x153 = E(g152, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x153, 't0037', x='506.69', y='-224.02', n=1)
    g154 = E(g78, 'g', {'clip-path': 'url(#clip_42)'})
    x155 = E(g154, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x155, 't0038', x='514.73', y='-224.02', n=1)
    g156 = E(g78, 'g', {'clip-path': 'url(#clip_43)'})
    x157 = E(g156, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x157, 't0039', x='518.69', y='-224.02', n=1)
    g158 = E(g78, 'g', {'clip-path': 'url(#clip_44)'})
    x159 = E(g158, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '8.04', 'font-family': F['f01']})
    S(x159, 't0040', x='525.41 527.6853 532.2359', y='-221.14', n=3)
    g160 = E(g78, 'g', {'clip-path': 'url(#clip_45)'})
    x161 = E(g160, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x161, 't0041', x='536.33', y='-224.02', n=1)
    g162 = E(g78, 'g', {'clip-path': 'url(#clip_46)'})
    x163 = E(g162, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x163, 't0042', x='505.37 512.08999', y='-209.62', n=2)
    g164 = E(g78, 'g', {'clip-path': 'url(#clip_47)'})
    x165 = E(g164, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x165, 't0043', x='516.05', y='-209.62', n=1)
    g166 = E(g78, 'g', {'clip-path': 'url(#clip_48)'})
    x167 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x167, 't0044', x='520.01', y='-209.62', n=1)
    g168 = E(g78, 'g', {'clip-path': 'url(#clip_49)'})
    x169 = E(g168, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '8.04', 'font-family': F['f01']})
    S(x169, 't0045', x='526.73 529.0053 533.5559', y='-206.74', n=3)
    g170 = E(g78, 'g', {'clip-path': 'url(#clip_50)'})
    x171 = E(g170, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x171, 't0046', x='537.65', y='-209.62', n=1)
    g172 = E(g78, 'g', {'clip-path': 'url(#clip_51)'})
    x173 = E(g172, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12.024', 'font-family': F['f01']})
    S(x173, 't0047', x='504.29 511.01005', y='-195.22', n=2)
    g174 = E(g78, 'g', {'clip-path': 'url(#clip_52)'})
    x175 = E(g174, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12.024', 'font-family': F['f01']})
    S(x175, 't0048', x='517.01', y='-195.22', n=1)
    g176 = E(g78, 'g', {'clip-path': 'url(#clip_53)'})
    x177 = E(g176, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12.024', 'font-family': F['f01']})
    S(x177, 't0049', x='520.97', y='-195.22', n=1)
    g178 = E(g78, 'g', {'clip-path': 'url(#clip_54)'})
    x179 = E(g178, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '8.04', 'font-family': F['f01']})
    S(x179, 't0050', x='527.69 529.96536 534.5159', y='-192.31', n=3)
    g180 = E(g78, 'g', {'clip-path': 'url(#clip_55)'})
    x181 = E(g180, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12.024', 'font-family': F['f01']})
    S(x181, 't0051', x='538.61', y='-195.22', n=1)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M626.45 218.75H701.23806V276.912H626.45Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M626.45 218.75H701.23806V276.912H626.45Z'})
    g182 = E(g78, 'g', {'clip-path': 'url(#clip_56)'})
    x183 = E(g182, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '12', 'font-family': F['f01']})
    S(x183, 't0052', x='642.86 651.524 659.42007 662.528 669.608 675.608 680.276', y='-243.31', n=7)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M154.33 215.61H223.27V285.22L222.52 284.47H244.09V285.97H221.77V216.36L222.52 217.11H154.33ZM243.09 282.22 249.09 285.22 243.09 288.22Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M283.21 295.7H349.66V294.2H283.21ZM348.66 297.95 354.66 294.95 348.66 291.95Z', 'fill': P['c20']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M426.04 295.7 480.7 294.96 480.68 293.46 426.02 294.2ZM479.73 297.23 485.69 294.15 479.65 291.23Z', 'fill': P['c20']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M560.48 294.9H594.22V247.83L593.47 248.58H621.45V247.08H592.72V294.15L593.47 293.4H560.48ZM620.45 250.83 626.45 247.83 620.45 244.83Z', 'fill': P['c20']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M561.03 213.37H594.49V247.83L593.74 247.08H621.45V248.58H592.99V214.12L593.74 214.87H561.03ZM620.45 244.83 626.45 247.83 620.45 250.83Z', 'fill': P['c20']})
    g184 = E(g78, 'g', {'clip-path': 'url(#clip_57)'})
    x185 = E(g184, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '14.04', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x185, 't0053', x='235.01 245.09072 254.4554 257.81095 266.09455 272.3283 279.40446 283.34968 291.1559 295.10115 302.90739', y='-180.79', n=11)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M731.57 435.37H742.83V353.9L742.08 354.65H747.59V353.15H741.33V434.62L742.08 433.87H731.57ZM746.59 356.9 752.59 353.9 746.59 350.9Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M731.57 251.55H742.83V353.9L742.08 353.15H747.59V354.65H741.33V252.3L742.08 253.05H731.57ZM746.59 350.9 752.59 353.9 746.59 356.9Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M26.902 276.26H113.802V389.54H26.902Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'd': 'M26.902 276.26H113.802V389.54H26.902Z'})
    g186 = E(g78, 'g', {'clip-path': 'url(#clip_58)'})
    E(g186, 'image', {'x': '19', 'y': '88', 'width': '30', 'height': '27', 'xlink:href': IMG('img_ae8af1e9fa.png')})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M42.847 300.79H101.325V354.78703H42.847Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M42.847 345.08H101.33'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M42.847 334.3H101.33'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M42.847 321.86H101.33'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M42.847 310.16H101.33'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M54.551 354.79V300.79'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M68.085 354.79V300.79'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M78.471 354.79V300.79'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M89.606 354.79V300.79'})
    g187 = E(g78, 'g', {'clip-path': 'url(#clip_59)'})
    x188 = E(g187, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '9.96', 'font-family': F['f01']})
    S(x188, 't0054', x='39.624 45.251405 50.171644 54.593885 57.960367 62.990167 70.549808 75.579608 80.49985 84.92209 87.69096 96.5454 100.99752', y='-288.86', n=13)
    g189 = E(g78, 'g', {'clip-path': 'url(#clip_60)'})
    x190 = E(g189, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '9.96', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x190, 't0055', x='53.256 60.93516 67.04064 74.231769 81.42289', y='-376.3', n=5)
    g191 = E(g78, 'g', {'clip-path': 'url(#clip_61)'})
    x192 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '9.96', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x192, 't0056', x='29.616 36.80712 42.344884', y='-364.3', n=3)
    g193 = E(g78, 'g', {'clip-path': 'url(#clip_62)'})
    x194 = E(g193, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '9.96', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x194, 't0057', x='48.216 55.40712 60.44688 63.21576 68.2356 73.77336 78.78324 81.1836 86.72136 91.1436 96.1734 100.59564 105.04776', y='-364.3', n=13)
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M120.95 276.26H207.85V388.05003H120.95Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'd': 'M120.95 276.26H207.85V388.05003H120.95Z'})
    g195 = E(g78, 'g', {'clip-path': 'url(#clip_63)'})
    E(g195, 'image', {'x': '65', 'y': '88', 'width': '29', 'height': '26', 'xlink:href': IMG('img_1033b8e63a.png')})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M136.7 303.33H194.33899V354.03199H136.7Z'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M136.7 344.92H194.34'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M136.7 334.8H194.34'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M136.7 323.12 194.34 323.11'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M136.7 312.13H194.34'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M148.23 354.03V303.33'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M161.57 354.03V303.33'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M171.81 354.03V303.33'})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M182.78 354.03V303.33'})
    g196 = E(g78, 'g', {'clip-path': 'url(#clip_64)'})
    x197 = E(g196, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '9.96', 'font-family': F['f01']})
    S(x197, 't0058', x='136.08 142.18547 147.21527 152.13552 156.55776 159.20713 164.83454 168.18109 173.21089 178.24069 182.66294 187.71265 190.48152 193.2504 196.01927 198.7483 203.54903', y='-292.94', n=17)
    g198 = E(g78, 'g', {'clip-path': 'url(#clip_65)'})
    x199 = E(g198, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '9.96', 'font-family': F['f01']})
    S(x199, 't0059', x='145.8 152.99112 155.76 159.60456 162.37343 165.71002 168.4789 173.49874 178.41898 181.18785 183.95673', y='-280.94', n=11)
    g200 = E(g78, 'g', {'clip-path': 'url(#clip_66)'})
    x201 = E(g200, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '9.96', 'font-family': F['f01']})
    S(x201, 't0060', x='189', y='-280.94', n=1)
    g202 = E(g78, 'g', {'clip-path': 'url(#clip_67)'})
    x203 = E(g202, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '9.96', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x203, 't0061', x='152.3 159.49112 167.18025 173.28572', y='-373.92', n=4)
    g204 = E(g78, 'g', {'clip-path': 'url(#clip_68)'})
    x205 = E(g204, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.48396 0 -0 .48396 -.83999636 260.0659)', 'font-size': '9.96', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x205, 't0062', x='144.14 151.81917 156.24141 161.77918 166.20142 170.65354 175.68334 179.02989 184.0597', y='-361.92', n=9)
    g206 = E(g78, 'g', {'clip-path': 'url(#clip_69)'})
    E(g206, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M69.602 276.26V261.36H117.65L116.9 262.11V252.97H118.4V262.86H70.352L71.102 262.11V276.26ZM114.65 253.97 117.65 247.97 120.65 253.97Z', 'fill': P['c06']})
    g207 = E(g78, 'g', {'clip-path': 'url(#clip_70)'})
    E(g207, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M170.62 276.91V261.69H117.65L118.4 262.44V252.97H116.9V263.19H169.87L169.12 262.44V276.91ZM120.65 253.97 117.65 247.97 114.65 253.97Z', 'fill': P['c06']})
    E(g78, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M154.33 217.11 480.85 214.91 480.84 213.41 154.32 215.61ZM479.86 217.16 485.84 214.12 479.82 211.16Z'})
    g208 = E(g78, 'g', {'clip-path': 'url(#clip_71)'})
    E(g208, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M118.66 408.42V398.23H70.19L70.94 398.98V394.54H69.44V399.73H117.91L117.16 398.98V408.42ZM73.19 395.54 70.19 389.54 67.19 395.54Z', 'fill': P['c06']})
    g209 = E(g78, 'g', {'clip-path': 'url(#clip_72)'})
    E(g209, 'path', {'transform': 'matrix(.48396,0,0,-.48396,-.83999636,260.0659)', 'd': 'M117.16 408.42V398.16H166.39L165.64 398.91V392.15H167.14V399.66H117.91L118.66 398.91V408.42ZM163.39 393.15 166.39 387.15 169.39 393.15Z', 'fill': P['c06']})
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
