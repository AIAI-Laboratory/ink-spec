"""Dựng lại hình icml25-0014_fig1 dưới dạng SVG có thể chỉnh sửa.

Bifurcate then Alienate: Incomplete Multi-view Clustering via Coupled Distribution Learning with Linear Overhead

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
    'width': '487.68',
    'height': '203.99994',
    'viewBox': '0 0 487.68 203.99994',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#b8dbb3',
    'c03': '#000000',
    'c04': '#facccd',
    'c05': '#b380b3',
    'c06': '#172c51',
    'c07': '#7f7f7f',
    'c08': '#0d0d0d',
    'c09': '#f59a9b',
    'c10': '#cc9980',
    'c11': '#d6dce5',
    'c12': '#adb9ca',
    'c13': '#dbedd9',
    'c14': '#d9bfd9',
    'c15': '#fce5e6',
    'c16': '#2e75b6',
    'c17': '#8faadc',
    'c18': '#deebf7',
    'c19': '#f2f2f2',
    'c20': '#767171',
}
P = PALETTE

FONTS = {
    'f01': "'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: Cambria Math, sans-serif
    'f02': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: Calibri, Calibri, 'Segoe UI', sans-serif
}
F = FONTS

LABELS = {
    't0001': 'P',
    't0002': '1',
    't0003': 'P',
    't0004': '𝑟',
    't0005': 'P',
    't0006': '𝑣',
    't0007': 'V',
    't0008': 'iew',
    't0009': '1 Data',
    't0010': 'V',
    't0011': 'iew',
    't0012': '𝒓',
    't0013': ' ',
    't0014': 'Data',
    't0015': 'V',
    't0016': 'iew',
    't0017': '𝒗',
    't0018': '  ',
    't0019': 'Data',
    't0020': '…',
    't0021': '…',
    't0022': 'C',
    't0023': 'C',
    't0024': '1',
    't0025': 'C',
    't0026': '𝑣',
    't0027': 'C',
    't0028': '𝑟',
    't0029': 'Feature Clusters',
    't0030': 'Sample Clusters',
    't0031': 'Association',
    't0032': 'Results',
    't0033': 'Space 1',
    't0034': 'Space ',
    't0035': '𝒓',
    't0036': 'Space ',
    't0037': '𝒗',
    't0038': 'CSC',
    't0039': 'AW',
    't0040': 'VG',
    't0041': 'VG',
    't0042': 'VG',
    't0043': 'PDD',
    't0044': 'PCD',
    't0045': 'PCD',
    't0046': 'ME',
    't0047': 'ME',
    't0048': 'IV1SC',
    't0049': 'IVRSC',
    't0050': 'IVVSC',
    't0051': 'Embedding',
    't0052': 'PCD',
    't0053': '…',
    't0054': '…',
    't0055': '…',
    't0056': '…',
    't0057': 'D',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-55.08,725.04)', 'd': 'M55.08 521.04006H542.76V725.04H55.08Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M22.677 119.055H924.567V494.646H22.677Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M0 .000122H960V540.0001H0Z', 'clip-rule': 'evenodd'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M0 .000122H960V540.0001H0Z', 'clip-rule': 'evenodd'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g8 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g8, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M0 .000122H960V540.0001H0Z', 'clip-rule': 'evenodd'})
    g9 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g9, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g10 = E(g1, 'clipPath', {'id': 'clip_9'})
    E(g10, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g11 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g11, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M0 .000122H960V540.0001H0Z', 'clip-rule': 'evenodd'})
    g12 = E(g1, 'clipPath', {'id': 'clip_11'})
    E(g12, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g13 = E(g1, 'clipPath', {'id': 'clip_12'})
    E(g13, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g14 = E(g1, 'clipPath', {'id': 'clip_13'})
    E(g14, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M-.000061 540H960V0H-.000061', 'clip-rule': 'evenodd'})
    g15 = E(g1, 'clipPath', {'id': 'clip_14'})
    E(g15, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g16 = E(g1, 'clipPath', {'id': 'clip_15'})
    E(g16, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g17 = E(g1, 'clipPath', {'id': 'clip_16'})
    E(g17, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g18 = E(g1, 'clipPath', {'id': 'clip_17'})
    E(g18, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M0 .000122H960V540.0001H0Z', 'clip-rule': 'evenodd'})
    g19 = E(g1, 'clipPath', {'id': 'clip_18'})
    E(g19, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g20 = E(g1, 'clipPath', {'id': 'clip_19'})
    E(g20, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g21 = E(g1, 'clipPath', {'id': 'clip_20'})
    E(g21, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g22 = E(g1, 'clipPath', {'id': 'clip_21'})
    E(g22, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g23 = E(g1, 'clipPath', {'id': 'clip_22'})
    E(g23, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g24 = E(g1, 'clipPath', {'id': 'clip_23'})
    E(g24, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M0 .000122H960V540.0001H0Z', 'clip-rule': 'evenodd'})
    g25 = E(g1, 'clipPath', {'id': 'clip_24'})
    E(g25, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g26 = E(g1, 'clipPath', {'id': 'clip_25'})
    E(g26, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g27 = E(g1, 'clipPath', {'id': 'clip_26'})
    E(g27, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g28 = E(g1, 'clipPath', {'id': 'clip_27'})
    E(g28, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g29 = E(g1, 'clipPath', {'id': 'clip_28'})
    E(g29, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g30 = E(g1, 'clipPath', {'id': 'clip_29'})
    E(g30, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g31 = E(g1, 'clipPath', {'id': 'clip_30'})
    E(g31, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g32 = E(g1, 'clipPath', {'id': 'clip_31'})
    E(g32, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g33 = E(g1, 'clipPath', {'id': 'clip_32'})
    E(g33, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M0 .000122H960V540.0001H0Z', 'clip-rule': 'evenodd'})
    g34 = E(g1, 'clipPath', {'id': 'clip_33'})
    E(g34, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g35 = E(g1, 'clipPath', {'id': 'clip_34'})
    E(g35, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g36 = E(g1, 'clipPath', {'id': 'clip_35'})
    E(g36, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M0 .000122H960V540.0001H0Z', 'clip-rule': 'evenodd'})
    g37 = E(g1, 'clipPath', {'id': 'clip_36'})
    E(g37, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g38 = E(g1, 'clipPath', {'id': 'clip_37'})
    E(g38, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g39 = E(g1, 'clipPath', {'id': 'clip_38'})
    E(g39, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M0 .000122H960V540.0001H0Z', 'clip-rule': 'evenodd'})
    g40 = E(g1, 'clipPath', {'id': 'clip_39'})
    E(g40, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g41 = E(g1, 'clipPath', {'id': 'clip_40'})
    E(g41, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g42 = E(g1, 'clipPath', {'id': 'clip_41'})
    E(g42, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g43 = E(g1, 'clipPath', {'id': 'clip_42'})
    E(g43, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g44 = E(g1, 'clipPath', {'id': 'clip_43'})
    E(g44, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g45 = E(g1, 'clipPath', {'id': 'clip_44'})
    E(g45, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g46 = E(g1, 'clipPath', {'id': 'clip_45'})
    E(g46, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M-.000061 .000122H959.99996V540.0001H-.000061Z', 'clip-rule': 'evenodd'})
    g47 = E(g1, 'mask', {'id': 'mask_46'})
    g48 = E(g47, 'g', {'transform': 'matrix(.19556128,0,0,.19758933,351.75447,46.14466)'})
    E(g48, 'image', {'id': 'image_47', 'width': '62', 'height': '45', 'xlink:href': IMG('img_7b3c915c9f.png')})
    g49 = E(g1, 'clipPath', {'id': 'clip_49'})
    E(g49, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M-.000061 .000244H959.99996V540.00027H-.000061Z', 'clip-rule': 'evenodd'})
    g50 = E(g1, 'mask', {'id': 'mask_50'})
    g51 = E(g50, 'g', {'transform': 'matrix(.1893294,0,0,.19190425,355.3111,40.647554)'})
    E(g51, 'image', {'id': 'image_51', 'width': '62', 'height': '77', 'xlink:href': IMG('img_7636423803.png')})
    g52 = E(g1, 'clipPath', {'id': 'clip_53'})
    E(g52, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g53 = E(g1, 'clipPath', {'id': 'clip_54'})
    E(g53, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M-.000061 .000122H959.99996V540.0001H-.000061Z', 'clip-rule': 'evenodd'})
    g54 = E(g1, 'mask', {'id': 'mask_55'})
    g55 = E(g54, 'g', {'transform': 'matrix(.1965228,0,0,.19468472,352.07783,87.33665)'})
    E(g55, 'image', {'id': 'image_56', 'width': '64', 'height': '47', 'xlink:href': IMG('img_a2d1bbfbc0.png')})
    g56 = E(g1, 'clipPath', {'id': 'clip_58'})
    E(g56, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M-.000061 .000183H959.99996V540.0002H-.000061Z', 'clip-rule': 'evenodd'})
    g57 = E(g1, 'mask', {'id': 'mask_59'})
    g58 = E(g57, 'g', {'transform': 'matrix(.19042138,0,0,.19195725,355.82844,81.645549)'})
    E(g58, 'image', {'id': 'image_60', 'width': '63', 'height': '79', 'xlink:href': IMG('img_1b3f48f088.png')})
    g59 = E(g1, 'clipPath', {'id': 'clip_62'})
    E(g59, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M0 .000122H960V540.0001H0Z', 'clip-rule': 'evenodd'})
    g60 = E(g1, 'clipPath', {'id': 'clip_63'})
    E(g60, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g61 = E(g1, 'clipPath', {'id': 'clip_64'})
    E(g61, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g62 = E(g1, 'clipPath', {'id': 'clip_65'})
    E(g62, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M0 .000122H960V540.0001H0Z', 'clip-rule': 'evenodd'})
    g63 = E(g1, 'clipPath', {'id': 'clip_66'})
    E(g63, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g64 = E(g1, 'clipPath', {'id': 'clip_67'})
    E(g64, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g65 = E(g1, 'clipPath', {'id': 'clip_68'})
    E(g65, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M-.000061 .000122H959.99996V540.0001H-.000061Z', 'clip-rule': 'evenodd'})
    g66 = E(g1, 'mask', {'id': 'mask_69'})
    g67 = E(g66, 'g', {'transform': 'matrix(.1965228,0,0,.19468472,351.75447,130.46862)'})
    E(g67, 'image', {'id': 'image_70', 'width': '64', 'height': '47', 'xlink:href': IMG('img_a2d1bbfbc0.png')})
    g68 = E(g1, 'clipPath', {'id': 'clip_72'})
    E(g68, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M-.000122 .000122H959.9999V540.0001H-.000122Z', 'clip-rule': 'evenodd'})
    g69 = E(g1, 'mask', {'id': 'mask_73'})
    g70 = E(g69, 'g', {'transform': 'matrix(.19143927,0,0,.18957125,355.44044,124.77641)'})
    E(g70, 'image', {'id': 'image_74', 'width': '63', 'height': '80', 'xlink:href': IMG('img_1f903dd830.png')})
    g71 = E(g1, 'clipPath', {'id': 'clip_76'})
    E(g71, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g72 = E(g1, 'clipPath', {'id': 'clip_77'})
    E(g72, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g73 = E(g1, 'clipPath', {'id': 'clip_78'})
    E(g73, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g74 = E(g1, 'clipPath', {'id': 'clip_79'})
    E(g74, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g75 = E(g1, 'clipPath', {'id': 'clip_80'})
    E(g75, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g76 = E(g1, 'clipPath', {'id': 'clip_81'})
    E(g76, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g77 = E(g1, 'clipPath', {'id': 'clip_82'})
    E(g77, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g78 = E(g1, 'clipPath', {'id': 'clip_83'})
    E(g78, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g79 = E(g1, 'clipPath', {'id': 'clip_84'})
    E(g79, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g80 = E(g1, 'clipPath', {'id': 'clip_85'})
    E(g80, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g81 = E(g1, 'clipPath', {'id': 'clip_86'})
    E(g81, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g82 = E(g1, 'clipPath', {'id': 'clip_87'})
    E(g82, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g83 = E(g1, 'clipPath', {'id': 'clip_88'})
    E(g83, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g84 = E(g1, 'clipPath', {'id': 'clip_89'})
    E(g84, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g85 = E(g1, 'clipPath', {'id': 'clip_90'})
    E(g85, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g86 = E(g1, 'clipPath', {'id': 'clip_91'})
    E(g86, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M-.000061 .000122H959.99996V540.0001H-.000061Z', 'clip-rule': 'evenodd'})
    g87 = E(g1, 'mask', {'id': 'mask_92'})
    g88 = E(g87, 'g', {'transform': 'matrix(.19316164,0,0,.19340892,381.82398,129.49863)'})
    E(g88, 'image', {'id': 'image_93', 'width': '271', 'height': '165', 'xlink:href': IMG('img_e83b88ca30.png')})
    g89 = E(g1, 'clipPath', {'id': 'clip_95'})
    E(g89, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g90 = E(g1, 'clipPath', {'id': 'clip_96'})
    E(g90, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g91 = E(g1, 'clipPath', {'id': 'clip_97'})
    E(g91, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g92 = E(g1, 'clipPath', {'id': 'clip_98'})
    E(g92, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g93 = E(g1, 'clipPath', {'id': 'clip_99'})
    E(g93, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M.000014 0H960V540H.000014Z', 'clip-rule': 'evenodd'})
    g94 = E(root, 'g', {})
    g95 = E(g94, 'g', {'clip-path': 'url(#clip_1)'})
    g96 = E(g95, 'g', {})
    g97 = E(g96, 'g', {'clip-path': 'url(#clip_2)'})
    g98 = E(g97, 'g', {'clip-path': 'url(#clip_3)'})
    E(g98, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M0 .000061H960V540.00009H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M179.51 438.11C179.51 442.02 182.68 445.2 186.6 445.2H214.94C218.86 445.2 222.03 442.02 222.03 438.11V409.76C222.03 405.85 218.86 402.68 214.94 402.68H186.6C182.68 402.68 179.51 405.85 179.51 409.76V438.11Z', 'fill': P['c02'], 'fill-opacity': '.50196', 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M186.05 423.94C186.05 431.61 192.64 437.84 200.77 437.84 208.9 437.84 215.49 431.61 215.49 423.94 215.49 416.26 208.9 410.04 200.77 410.04 192.64 410.04 186.05 416.26 186.05 423.94Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g99 = E(g97, 'g', {'clip-path': 'url(#clip_4)'})
    E(g99, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M190.8 413.4H210.48001V432.72H190.8Z'})
    g100 = E(g97, 'g', {'clip-path': 'url(#clip_5)'})
    x101 = E(g100, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x101, 't0001', x='195.58', y='-419.47', n=1)
    g102 = E(g97, 'g', {'clip-path': 'url(#clip_6)'})
    x103 = E(g102, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '10.2', 'font-family': F['f01']})
    S(x103, 't0002', x='201.34', y='-416.59', n=1)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M179.14 311.44C179.14 315.35 182.31 318.53 186.22 318.53H214.57C218.48 318.53 221.66 315.35 221.66 311.44V283.09C221.66 279.18 218.48 276.01 214.57 276.01H186.22C182.31 276.01 179.14 279.18 179.14 283.09V311.44Z', 'fill': P['c04'], 'fill-opacity': '.50196', 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M185.67 297.27C185.67 304.94 192.27 311.17 200.4 311.17 208.53 311.17 215.12 304.94 215.12 297.27 215.12 289.59 208.53 283.36 200.4 283.36 192.27 283.36 185.67 289.59 185.67 297.27Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g104 = E(g97, 'g', {'clip-path': 'url(#clip_7)'})
    E(g104, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M190.44 287.88H209.16V306.6H190.44Z'})
    g105 = E(g97, 'g', {'clip-path': 'url(#clip_8)'})
    x106 = E(g105, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x106, 't0003', x='195.19', y='-293.23', n=1)
    g107 = E(g97, 'g', {'clip-path': 'url(#clip_9)'})
    x108 = E(g107, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '10.2', 'font-family': F['f01']})
    S(x108, 't0004', x='201.19', y='-290.35', n=1)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M175.44 187.11C175.44 191.02 178.61 194.2 182.52 194.2H210.87C214.78 194.2 217.96 191.02 217.96 187.11V158.76C217.96 154.85 214.78 151.68 210.87 151.68H182.52C178.61 151.68 175.44 154.85 175.44 158.76V187.11Z', 'fill': P['c05'], 'fill-opacity': '.50196', 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M181.98 172.94C181.98 180.61 188.57 186.84 196.7 186.84 204.83 186.84 211.42 180.61 211.42 172.94 211.42 165.26 204.83 159.03 196.7 159.03 188.57 159.03 181.98 165.26 181.98 172.94Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    g109 = E(g97, 'g', {'clip-path': 'url(#clip_10)'})
    E(g109, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M186.72 163.08H205.92V182.04001H186.72Z'})
    g110 = E(g97, 'g', {'clip-path': 'url(#clip_11)'})
    x111 = E(g110, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x111, 't0005', x='191.5', y='-168.65', n=1)
    g112 = E(g97, 'g', {'clip-path': 'url(#clip_12)'})
    x113 = E(g112, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '10.2', 'font-family': F['f01']})
    S(x113, 't0006', x='197.5', y='-165.77', n=1)
    g114 = E(g97, 'g', {'clip-path': 'url(#clip_13)'})
    E(g114, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M857.06 122.23C854.9 122.23 853.16 123.98 853.16 126.13V486.59C853.16 488.74 854.9 490.49 857.06 490.49H917.92C920.08 490.49 921.82 488.74 921.82 486.59V126.13C921.82 123.98 920.08 122.23 917.92 122.23H857.06Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M31.055 414.69H41.25V484.074H31.055Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M46.447 414.69H56.642V484.074H46.447Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M61.839 414.69H72.034V484.074H61.839Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M77.23 414.69H87.425V484.074H77.23Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M92.622 414.69H102.817V484.074H92.622Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M108.01 414.69H118.205V484.074H108.01Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M26.061 408.28H122.438999V490.485H26.061Z'})
    g115 = E(g97, 'g', {'clip-path': 'url(#clip_14)'})
    x116 = E(g115, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.064', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x116, 't0007', x='40.2', y='-394.34', n=1)
    g117 = E(g97, 'g', {'clip-path': 'url(#clip_15)'})
    x118 = E(g117, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.064', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x118, 't0008', x='48.48 51.939744 58.915487', y='-394.34', n=3)
    g119 = E(g97, 'g', {'clip-path': 'url(#clip_16)'})
    x120 = E(g119, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.064', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x120, 't0009', x='72.36 79.43419 82.65485 91.51517 98.3784 103.17423', y='-394.34', n=6)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M31.608 282.42H41.803V351.80403H31.608Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M62.382 282.42H72.576999V351.80403H62.382Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M47.008 282.42H57.203V351.80403H47.008Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M77.783 282.42H87.978V351.80403H77.783Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M93.174 282.42H103.369V351.80403H93.174Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M108.57 282.42H118.765V351.80403H108.57Z', 'fill': P['c09'], 'fill-opacity': '.50196', 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M26.613 276.01H122.991V358.21504H26.613Z'})
    g121 = E(g97, 'g', {'clip-path': 'url(#clip_17)'})
    E(g121, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M31.68 249.48H118.92V279H31.68Z'})
    g122 = E(g97, 'g', {'clip-path': 'url(#clip_18)'})
    x123 = E(g122, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x123, 't0010', x='40.2', y='-261.58', n=1)
    g124 = E(g97, 'g', {'clip-path': 'url(#clip_19)'})
    x125 = E(g124, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x125, 't0011', x='48.48 51.933839 58.925756', y='-261.58', n=3)
    g126 = E(g97, 'g', {'clip-path': 'url(#clip_20)'})
    x127 = E(g126, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x127, 't0012', x='72.36', y='-261.58', n=1)
    g128 = E(g97, 'g', {'clip-path': 'url(#clip_21)'})
    x129 = E(g128, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x129, 't0013', x='79.92', y='-261.58', n=1)
    g130 = E(g97, 'g', {'clip-path': 'url(#clip_22)'})
    x131 = E(g130, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x131, 't0014', x='83.04 91.8852 98.7648 103.56648', y='-261.58', n=4)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M62.57 148.21H72.765V217.59401H62.57Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M47.501 148.74H57.696V218.12401H47.501Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1.25', 'stroke-linecap': 'butt', 'stroke-dasharray': '5,3.75', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M32.022 149.14H42.217V218.524H32.022Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M93.676 148.74H103.871V218.12401H93.676Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M78.284 148.74H88.479V218.12401H78.284Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M109.07 148.74H119.265V218.12401H109.07Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M27.115 142.33H123.493V224.535H27.115Z'})
    g132 = E(g97, 'g', {'clip-path': 'url(#clip_23)'})
    E(g132, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M29.76 115.08H120.96V144.6H29.76Z'})
    g133 = E(g97, 'g', {'clip-path': 'url(#clip_24)'})
    x134 = E(g133, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.064', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x134, 't0015', x='38.232', y='-127.18', n=1)
    g135 = E(g97, 'g', {'clip-path': 'url(#clip_25)'})
    x136 = E(g135, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.064', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x136, 't0016', x='46.512 49.971746 56.947488', y='-127.18', n=3)
    g137 = E(g97, 'g', {'clip-path': 'url(#clip_26)'})
    x138 = E(g137, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.064', 'font-family': F['f01']})
    S(x138, 't0017', x='70.392', y='-127.18', n=1)
    g139 = E(g97, 'g', {'clip-path': 'url(#clip_27)'})
    x140 = E(g139, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.064', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x140, 't0018', x='78.792 81.911968', y='-127.18', n=2)
    g141 = E(g97, 'g', {'clip-path': 'url(#clip_28)'})
    x142 = E(g141, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.064', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x142, 't0019', x='85.032 93.89232 100.755558 105.551387', y='-127.18', n=4)
    g143 = E(g97, 'g', {'clip-path': 'url(#clip_29)'})
    x144 = E(g143, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .53888 -.53888 0 -11.860184 266.65437)', 'font-size': '18', 'font-family': F['f02']})
    S(x144, 't0020', x='-389.02', y='-74.496', n=1)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M330.14 478.45C330.14 480.13 331.51 481.5 333.2 481.5H380.85C382.54 481.5 383.91 480.13 383.91 478.45V149.3C383.91 147.62 382.54 146.25 380.85 146.25H333.2C331.51 146.25 330.14 147.62 330.14 149.3V478.45Z'})
    g145 = E(g97, 'g', {'clip-path': 'url(#clip_30)'})
    x146 = E(g145, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .53888 -.53888 0 -11.860184 266.65437)', 'font-size': '18', 'font-family': F['f02']})
    S(x146, 't0021', x='-252.65', y='-73.368', n=1)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M221.67 298.14 229.28 298 229.25 296.25 221.64 296.39 221.67 298.14ZM228.32 300.15 234.27 297.04 228.21 294.15 228.32 300.15Z', 'fill': P['c04']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M122.83 449.66H152.05V423.94L151.17 424.81H174.51V423.06H150.3V448.79L151.17 447.91H122.83V449.66ZM173.51 426.94 179.51 423.94 173.51 420.94V426.94Z', 'fill': P['c02']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M122.99 317.98H151.94V297.27L151.06 298.14H174.14V296.39H150.19V317.11L151.06 316.23H122.99V317.98ZM173.14 300.27 179.14 297.27 173.14 294.27V300.27Z', 'fill': P['c04']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M124.42 194.8H150.8V172.94L149.93 173.81H170.44V172.06H149.05V193.93L149.93 193.05H124.42V194.8ZM169.44 175.94 175.44 172.94 169.44 169.94V175.94Z', 'fill': P['c05']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M122.44 448.51H152.18V474.69L151.3 473.81H347.42L346.55 474.69V470.52H348.3V475.56H150.43V449.38L151.3 450.26H122.44V448.51ZM344.42 471.52 347.42 465.52 350.42 471.52H344.42Z', 'fill': P['c02']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M122.99 316.23H152.16V351.01L151.28 350.14H347.42L346.55 351.01V346.58H348.3V351.89H150.41V317.11L151.28 317.98H122.99V316.23ZM344.42 347.58 347.42 341.58 350.42 347.58H344.42Z', 'fill': P['c04']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M234.27 297.04C234.27 309.02 243.98 318.73 255.95 318.73 267.93 318.73 277.64 309.02 277.64 297.04 277.64 285.06 267.93 275.36 255.95 275.36 243.98 275.36 234.27 285.06 234.27 297.04Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M241.49 297.38C241.49 305.05 248.09 311.27 256.24 311.27 264.38 311.27 270.98 305.05 270.98 297.38 270.98 289.71 264.38 283.49 256.24 283.49 248.09 283.49 241.49 289.71 241.49 297.38Z', 'fill': P['c12'], 'fill-opacity': '.6', 'fill-rule': 'evenodd'})
    g147 = E(g97, 'g', {'clip-path': 'url(#clip_31)'})
    x148 = E(g147, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x148, 't0022', x='251.35', y='-292.87', n=1)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M334.97 453.07 347.42 465.52H365.04L377.49 453.07V435.45L365.04 423H347.42L334.97 435.45V453.07Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M341.42 449.92 349.56 458.06H362.76L370.9 449.92V438.41L362.76 430.28H349.56L341.42 438.41V449.92Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g149 = E(g97, 'g', {'clip-path': 'url(#clip_32)'})
    E(g149, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M344.52 434.04H366.12V453.48H344.52Z'})
    g150 = E(g97, 'g', {'clip-path': 'url(#clip_33)'})
    x151 = E(g150, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x151, 't0023', x='349.44', y='-440.14', n=1)
    g152 = E(g97, 'g', {'clip-path': 'url(#clip_34)'})
    x153 = E(g152, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '10.2', 'font-family': F['f01']})
    S(x153, 't0024', x='357', y='-437.26', n=1)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M334.97 206.08 347.42 218.53H365.04L377.49 206.08V188.47L365.04 176.02H347.42L334.97 188.47V206.08Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M341.42 202.93 349.56 211.07H362.76L370.9 202.93V191.43L362.76 183.29H349.56L341.42 191.43V202.93Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    g154 = E(g97, 'g', {'clip-path': 'url(#clip_35)'})
    E(g154, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M344.04 187.56H365.28V206.4H344.04Z'})
    g155 = E(g97, 'g', {'clip-path': 'url(#clip_36)'})
    x156 = E(g155, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x156, 't0025', x='348.98', y='-193.1', n=1)
    g157 = E(g97, 'g', {'clip-path': 'url(#clip_37)'})
    x158 = E(g157, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '10.2', 'font-family': F['f01']})
    S(x158, 't0026', x='356.9', y='-190.22', n=1)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M222.03 424.81H256.83V323.73H255.08V423.94L255.95 423.06H222.03V424.81ZM258.95 324.73 255.95 318.73 252.95 324.73H258.95Z', 'fill': P['c02']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M217.96 172.06H256.83V270.36H255.08V172.94L255.95 173.81H217.96V172.06ZM258.95 269.36 255.95 275.36 252.95 269.36H258.95Z', 'fill': P['c05']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M334.97 329.13 347.42 341.58H365.04L377.49 329.13V311.52L365.04 299.07H347.42L334.97 311.52V329.13Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M341.42 325.98 349.56 334.12H362.76L370.9 325.98V314.48L362.76 306.34H349.56L341.42 314.48V325.98Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g159 = E(g97, 'g', {'clip-path': 'url(#clip_38)'})
    E(g159, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M344.28 310.8H365.04V329.52H344.28Z'})
    g160 = E(g97, 'g', {'clip-path': 'url(#clip_39)'})
    x161 = E(g160, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x161, 't0027', x='349.18', y='-316.18', n=1)
    g162 = E(g97, 'g', {'clip-path': 'url(#clip_40)'})
    x163 = E(g162, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '10.2', 'font-family': F['f01']})
    S(x163, 't0028', x='357.1', y='-313.3', n=1)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M135.64 193.05H150.75V228.81L149.88 227.93H347.42L346.55 228.81V223.53H348.3V229.68H149V193.93L149.88 194.8H135.64V193.05ZM344.42 224.53 347.42 218.53 350.42 224.53H344.42Z', 'fill': P['c05']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c16'], 'd': 'M164.17 474.94C164.17 478.56 167.11 481.5 170.73 481.5H273.11C276.74 481.5 279.67 478.56 279.67 474.94V148.89C279.67 145.26 276.74 142.33 273.11 142.33H170.73C167.11 142.33 164.17 145.26 164.17 148.89V474.94Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M140.57 475.62C140.57 483.83 147.23 490.49 155.44 490.49H387.38C395.59 490.49 402.25 483.83 402.25 475.62V137.04C402.25 128.83 395.59 122.18 387.38 122.18H155.44C147.23 122.18 140.57 128.83 140.57 137.04V475.62Z'})
    g164 = E(g97, 'g', {'clip-path': 'url(#clip_41)'})
    x165 = E(g164, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.064', 'font-family': F['f02'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x165, 't0029', x='233.11 239.35443 246.18955 253.61534 258.53776 265.9495 270.90003 277.73515 280.61827 287.91749 291.37724 298.8452 304.24583 309.04167 315.87678 320.8273', y='-129.65', n=16)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M300.11 161.49H299.53V170.88H300.11V161.49ZM298.94 161.49H297.77V170.88H298.94V161.49ZM297.18 161.49H289.95V156.79L280.56 166.18 289.95 175.57V170.88H297.18V161.49Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c18'], 'd': 'M300.11 161.49H299.53V170.88H300.11V161.49ZM298.94 161.49H297.77V170.88H298.94V161.49ZM297.18 161.49H289.95V156.79L280.56 166.18 289.95 175.57V170.88H297.18V161.49Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M309.12 170.88H309.71V161.49H309.12V170.88ZM310.3 170.88H311.47V161.49H310.3V170.88ZM312.06 170.88H319.29V175.57L328.68 166.18 319.29 156.79V161.49H312.06V170.88Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c18'], 'd': 'M309.12 170.88H309.71V161.49H309.12V170.88ZM310.3 170.88H311.47V161.49H310.3V170.88ZM312.06 170.88H319.29V175.57L328.68 166.18 319.29 156.79V161.49H312.06V170.88Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M300.43 449.55H299.84V458.94H300.43V449.55ZM299.26 449.55H298.08V458.94H299.26V449.55ZM297.49 449.55H290.26V444.86L280.87 454.25 290.26 463.64V458.94H297.49V449.55Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c18'], 'd': 'M300.43 449.55H299.84V458.94H300.43V449.55ZM299.26 449.55H298.08V458.94H299.26V449.55ZM297.49 449.55H290.26V444.86L280.87 454.25 290.26 463.64V458.94H297.49V449.55Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M309.44 458.94H310.03V449.55H309.44V458.94ZM310.61 458.94H311.79V449.55H310.61V458.94ZM312.37 458.94H319.6V463.64L329 454.25 319.6 444.86V449.55H312.37V458.94Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c18'], 'd': 'M309.44 458.94H310.03V449.55H309.44V458.94ZM310.61 458.94H311.79V449.55H310.61V458.94ZM312.37 458.94H319.6V463.64L329 454.25 319.6 444.86V449.55H312.37V458.94Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M434.78 485.96C434.78 488.46 436.81 490.49 439.31 490.49H509.98C512.48 490.49 514.51 488.46 514.51 485.96V126.22C514.51 123.72 512.48 121.69 509.98 121.69H439.31C436.81 121.69 434.78 123.72 434.78 126.22V485.96Z'})
    g166 = E(g97, 'g', {'clip-path': 'url(#clip_42)'})
    x167 = E(g166, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.064', 'font-family': F['f02'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x167, 't0030', x='641.62 648.10348 655.52926 666.8367 674.26248 677.72219 684.5854 687.581 694.8802 698.3399 705.8079 711.2085 716.0043 722.83938 727.78988', y='-127.3', n=15)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-dasharray': '6,4.5', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M548.08 474.93C548.08 483.52 555.04 490.49 563.64 490.49H806.35C814.94 490.49 821.9 483.52 821.9 474.93V137.25C821.9 128.66 814.94 121.7 806.35 121.7H563.64C555.04 121.7 548.08 128.66 548.08 137.25V474.93Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M403.2 316.89H429.23V315.14H403.2V316.89ZM428.23 319.02 434.23 316.02 428.23 313.02V319.02Z', 'fill': P['c04']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M402.85 449.42H428.87V447.67H402.85V449.42ZM427.87 451.55 433.87 448.55 427.87 445.55V451.55Z', 'fill': P['c02']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M402.82 184.7H428.07V182.95H402.82V184.7ZM427.07 186.83 433.07 183.83 427.07 180.83V186.83Z', 'fill': P['c05']})
    g168 = E(g97, 'g', {'clip-path': 'url(#clip_43)'})
    x169 = E(g168, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x169, 't0031', x='440.95 449.45826 454.99003 460.5218 467.97703 473.7615 477.21534 484.67057 489.57054 493.02436 500.49363', y='-129.7', n=11)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M555.04 465.14H572.33499V474.1498H555.04Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M572.33 465.14H589.625V474.1498H572.33Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.63 465.14H606.925V474.1498H589.63Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.92 465.14H624.21499V474.1498H606.92Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M555.04 456.13H572.33499V465.1398H555.04Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M572.33 456.13H589.625V465.1398H572.33Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.63 456.13H606.925V465.1398H589.63Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.92 456.13H624.21499V465.1398H606.92Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M555.04 447.12H572.33499V456.1298H555.04Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M572.33 447.12H589.625V456.1298H572.33Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.63 447.12H606.925V456.1298H589.63Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.92 447.12H624.21499V456.1298H606.92Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M555.04 438.11H572.33499V447.11979H555.04Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M572.33 438.11H589.625V447.11979H572.33Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.63 438.11H606.925V447.11979H589.63Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.92 438.11H624.21499V447.11979H606.92Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M555.04 429.1H572.33499V438.1098H555.04Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M572.33 429.1H589.625V438.1098H572.33Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.63 429.1H606.925V438.1098H589.63Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.92 429.1H624.21499V438.1098H606.92Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M555.04 420.09H572.33499V429.0998H555.04Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M572.33 420.09H589.625V429.0998H572.33Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.63 420.09H606.925V429.0998H589.63Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.92 420.09H624.21499V429.0998H606.92Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M572.33 474.65V419.59'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M589.63 474.65V419.59'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M606.92 474.65V419.59'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.54 465.14H624.72'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.54 456.13H624.72'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.54 447.12H624.72'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.54 438.11H624.72'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.54 429.1H624.72'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M555.04 474.65V419.59'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M624.22 474.65V419.59'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.54 474.15H624.72'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.54 420.09H624.72'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M437.27 357.83C437.27 364.73 442.87 370.32 449.76 370.32H499.72C506.61 370.32 512.21 364.73 512.21 357.83V272.15C512.21 265.25 506.61 259.66 499.72 259.66H449.76C442.87 259.66 437.27 265.25 437.27 272.15V357.83Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M442.54 316.02C442.54 333.16 456.41 347.06 473.51 347.06 490.62 347.06 504.49 333.16 504.49 316.02 504.49 298.87 490.62 284.97 473.51 284.97 456.41 284.97 442.54 298.87 442.54 316.02Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M555.03 335H572.32107V344.0236H555.03Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M572.33 335H589.62106V344.0236H572.33Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.62 335H606.911V344.0236H589.62Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.91 335H624.201V344.0236H606.91Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M555.03 325.98H572.32107V335.0036H555.03Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M572.33 325.98H589.62106V335.0036H572.33Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.62 325.98H606.911V335.0036H589.62Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.91 325.98H624.201V335.0036H606.91Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M555.03 316.95H572.32107V325.9736H555.03Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M572.33 316.95H589.62106V325.9736H572.33Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.62 316.95H606.911V325.9736H589.62Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.91 316.95H624.201V325.9736H606.91Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M555.03 307.93H572.32107V316.95359H555.03Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M572.33 307.93H589.62106V316.95359H572.33Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.62 307.93H606.911V316.95359H589.62Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.91 307.93H624.201V316.95359H606.91Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M555.03 298.91H572.32107V307.9336H555.03Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M572.33 298.91H589.62106V307.9336H572.33Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.62 298.91H606.911V307.9336H589.62Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.91 298.91H624.201V307.9336H606.91Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M555.03 289.88H572.32107V298.9036H555.03Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M572.33 289.88H589.62106V298.9036H572.33Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.62 289.88H606.911V298.9036H589.62Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.91 289.88H624.201V298.9036H606.91Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M572.33 344.52V289.38'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M589.62 344.52V289.38'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M606.91 344.52V289.38'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.53 335H624.7'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.53 325.98H624.7'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.53 316.95H624.7'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.53 307.93H624.7'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.53 298.91H624.7'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M555.03 344.52V289.38'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M624.2 344.52V289.38'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.53 344.02H624.7'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.53 289.88H624.7'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M554.64 199.8H571.931V208.82361H554.64Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M571.93 199.8H589.221V208.82361H571.93Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.22 199.8H606.511V208.82361H589.22Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.51 199.8H623.801V208.82361H606.51Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M554.64 190.78H571.931V199.8036H554.64Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M571.93 190.78H589.221V199.8036H571.93Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.22 190.78H606.511V199.8036H589.22Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.51 190.78H623.801V199.8036H606.51Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M554.64 181.76H571.931V190.7836H554.64Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M571.93 181.76H589.221V190.7836H571.93Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.22 181.76H606.511V190.7836H589.22Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.51 181.76H623.801V190.7836H606.51Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M554.64 172.73H571.931V181.7536H554.64Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M571.93 172.73H589.221V181.7536H571.93Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.22 172.73H606.511V181.7536H589.22Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.51 172.73H623.801V181.7536H606.51Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M554.64 163.71H571.931V172.73361H554.64Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M571.93 163.71H589.221V172.73361H571.93Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.22 163.71H606.511V172.73361H589.22Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.51 163.71H623.801V172.73361H606.51Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M554.64 154.69H571.931V163.71361H554.64Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M571.93 154.69H589.221V163.71361H571.93Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M589.22 154.69H606.511V163.71361H589.22Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M606.51 154.69H623.801V163.71361H606.51Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M571.93 209.33V154.19'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M589.22 209.33V154.19'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M606.51 209.33V154.19'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.14 199.8H624.3'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.14 190.78H624.3'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.14 181.76H624.3'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.14 172.73H624.3'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.14 163.71H624.3'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.64 209.33V154.19'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M623.8 209.33V154.19'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.14 208.83H624.3'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M554.14 154.69H624.3'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M626.9 315.9 646.93 316.04 646.92 317.79 626.89 317.65 626.9 315.9ZM645.94 313.91 651.92 316.95 645.9 319.91 645.94 313.91Z', 'fill': P['c04']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M740.81 334.72H758.101V343.7436H740.81Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M758.1 334.72H775.391V343.7436H758.1Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M775.39 334.72H792.681V343.7436H775.39Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M792.68 334.72H809.971V343.7436H792.68Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M740.81 325.7H758.101V334.7236H740.81Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M758.1 325.7H775.391V334.7236H758.1Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M775.39 325.7H792.681V334.7236H775.39Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M792.68 325.7H809.971V334.7236H792.68Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M740.81 316.68H758.101V325.70359H740.81Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M758.1 316.68H775.391V325.70359H758.1Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M775.39 316.68H792.681V325.70359H775.39Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M792.68 316.68H809.971V325.70359H792.68Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M740.81 307.65H758.101V316.67359H740.81Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M758.1 307.65H775.391V316.67359H758.1Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M775.39 307.65H792.681V316.67359H775.39Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M792.68 307.65H809.971V316.67359H792.68Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M740.81 298.63H758.101V307.6536H740.81Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M758.1 298.63H775.391V307.6536H758.1Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M775.39 298.63H792.681V307.6536H775.39Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M792.68 298.63H809.971V307.6536H792.68Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M740.81 289.61H758.101V298.63359H740.81Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M758.1 289.61H775.391V298.63359H758.1Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M775.39 289.61H792.681V298.63359H775.39Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M792.68 289.61H809.971V298.63359H792.68Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M758.1 344.25V289.11'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M775.39 344.25V289.11'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M792.68 344.25V289.11'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M740.31 334.72H810.47'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M740.31 325.7H810.47'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M740.31 316.68H810.47'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M740.31 307.65H810.47'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M740.31 298.63H810.47'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M740.81 344.25V289.11'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M809.97 344.25V289.11'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M740.31 343.75H810.47'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M740.31 289.61H810.47'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M516.46 445.73H542.48V443.98H516.46V445.73ZM541.48 447.86 547.48 444.86 541.48 441.86V447.86Z', 'fill': P['c02']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M517.3 316.21H543.33V314.46H517.3V316.21ZM542.33 318.33 548.33 315.33 542.33 312.33V318.33Z', 'fill': P['c04']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M516.91 181.78H542.17V180.03H516.91V181.78ZM541.17 183.91 547.17 180.91 541.17 177.91V183.91Z', 'fill': P['c05']})
    g170 = E(g97, 'g', {'clip-path': 'url(#clip_44)'})
    x171 = E(g170, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x171, 't0032', x='866.93 874.60989 881.4473 886.97909 894.3782 897.87417 902.7741', y='-129.14', n=7)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M674.97 412.63 675.32 392.84 674.07 392.82 673.72 412.6 674.97 412.63ZM671.36 411.56 674.25 417.61 677.36 411.67 671.36 411.56Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M698.58 393.46H674.69V392.21H698.58V393.46ZM697.58 389.83 703.58 392.83 697.58 395.83V389.83Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M674.22 393.24 666.65 384.31 667.6 383.51 675.17 392.43 674.22 393.24ZM665.49 386.61 663.89 380.1 670.06 382.73 665.49 386.61Z'})
    g172 = E(g97, 'g', {'clip-path': 'url(#clip_45)'})
    g173 = E(g172, 'g', {'mask': 'url(#mask_46)'})
    g174 = E(g173, 'g', {'transform': 'matrix(.19556128,0,0,.19758933,351.75447,46.14466)'})
    E(g174, 'image', {'id': 'image_48', 'width': '62', 'height': '45', 'xlink:href': IMG('img_a940a07966.png')})
    g175 = E(g97, 'g', {'clip-path': 'url(#clip_49)'})
    g176 = E(g175, 'g', {'mask': 'url(#mask_50)'})
    g177 = E(g176, 'g', {'transform': 'matrix(.1893294,0,0,.19190425,355.3111,40.647554)'})
    E(g177, 'image', {'id': 'image_52', 'width': '62', 'height': '77', 'xlink:href': IMG('img_8c3881ceb4.png')})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M654.91 364.61H711.60299V421.30299H654.91Z'})
    g178 = E(g97, 'g', {'clip-path': 'url(#clip_53)'})
    x179 = E(g178, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '12', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x179, 't0033', x='664.97 670.646 677.08999 682.97 687.98599 694.022 696.75796', y='-369.29', n=7)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M675.57 336.6 675.94 315.87 674.69 315.85 674.32 336.57 675.57 336.6ZM671.97 335.53 674.86 341.58 677.97 335.64 671.97 335.53Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M700.3 316.49H675.32V315.24H700.3V316.49ZM699.3 312.86 705.3 315.86 699.3 318.86V312.86Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M674.84 316.27 666.87 306.86 667.82 306.06 675.8 315.46 674.84 316.27ZM665.7 309.16 664.11 302.65 670.28 305.28 665.7 309.16Z'})
    g180 = E(g97, 'g', {'clip-path': 'url(#clip_54)'})
    g181 = E(g180, 'g', {'mask': 'url(#mask_55)'})
    g182 = E(g181, 'g', {'transform': 'matrix(.1965228,0,0,.19468472,352.07783,87.33665)'})
    E(g182, 'image', {'id': 'image_57', 'width': '64', 'height': '47', 'xlink:href': IMG('img_0a98ddf341.png')})
    g183 = E(g97, 'g', {'clip-path': 'url(#clip_58)'})
    g184 = E(g183, 'g', {'mask': 'url(#mask_59)'})
    g185 = E(g184, 'g', {'transform': 'matrix(.19042138,0,0,.19195725,355.82844,81.645549)'})
    E(g185, 'image', {'id': 'image_61', 'width': '63', 'height': '79', 'xlink:href': IMG('img_1f9e091040.png')})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M655.14 288.1H711.833V344.793H655.14Z'})
    g186 = E(g97, 'g', {'clip-path': 'url(#clip_62)'})
    E(g186, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M657.24 281.88H712.92V307.32H657.24Z'})
    g187 = E(g97, 'g', {'clip-path': 'url(#clip_63)'})
    x188 = E(g187, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '12', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x188, 't0034', x='665.95 671.62606 678.07009 683.9501 688.96609 695.0021', y='-292.32', n=6)
    g189 = E(g97, 'g', {'clip-path': 'url(#clip_64)'})
    x190 = E(g189, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '12', 'font-family': F['f01']})
    S(x190, 't0035', x='697.75', y='-292.32', n=1)
    g191 = E(g97, 'g', {'clip-path': 'url(#clip_65)'})
    E(g191, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'stroke-opacity': '0', 'd': 'M656.16 203.16H716.63998V228.6H656.16Z'})
    g192 = E(g97, 'g', {'clip-path': 'url(#clip_66)'})
    x193 = E(g192, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '12', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x193, 't0036', x='666.91 672.586 679.03 684.91006 689.926 695.96206', y='-213.6', n=6)
    g194 = E(g97, 'g', {'clip-path': 'url(#clip_67)'})
    x195 = E(g194, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '12', 'font-family': F['f01']})
    S(x195, 't0037', x='698.71', y='-213.6', n=1)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M674.92 256.55 675.29 235.83 674.04 235.81 673.67 256.53 674.92 256.55ZM671.31 255.49 674.21 261.54 677.31 255.6 671.31 255.49Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M699.64 236.44H674.67V235.19H699.64V236.44ZM698.64 232.82 704.64 235.82 698.64 238.82V232.82Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M674.19 236.22 666.21 226.82 667.17 226.01 675.14 235.42 674.19 236.22ZM665.05 229.12 663.45 222.6 669.62 225.24 665.05 229.12Z'})
    g196 = E(g97, 'g', {'clip-path': 'url(#clip_68)'})
    g197 = E(g196, 'g', {'mask': 'url(#mask_69)'})
    g198 = E(g197, 'g', {'transform': 'matrix(.1965228,0,0,.19468472,351.75447,130.46862)'})
    E(g198, 'image', {'id': 'image_71', 'width': '64', 'height': '47', 'xlink:href': IMG('img_5261b1893b.png')})
    g199 = E(g97, 'g', {'clip-path': 'url(#clip_72)'})
    g200 = E(g199, 'g', {'mask': 'url(#mask_73)'})
    g201 = E(g200, 'g', {'transform': 'matrix(.19143927,0,0,.18957125,355.44044,124.77641)'})
    E(g201, 'image', {'id': 'image_75', 'width': '63', 'height': '80', 'xlink:href': IMG('img_208e2737ef.png')})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M655.41 209.63H712.10299V266.323H655.41Z'})
    g202 = E(g97, 'g', {'clip-path': 'url(#clip_76)'})
    x203 = E(g202, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x203, 't0038', x='784.06 791.4872 798.1281', y='-277.49', n=3)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M624.22 447.99H684.14V426.31H682.39V447.12L683.26 446.24H624.22V447.99ZM686.26 427.31 683.26 421.31 680.26 427.31H686.26Z', 'fill': P['c02']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M623.8 180.88H684.63V204.63H682.88V181.76L683.75 182.63H623.8V180.88ZM686.75 203.63 683.75 209.63 680.75 203.63H686.75Z', 'fill': P['c05']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M746.75 425.41C746.75 430.69 751.03 434.97 756.31 434.97H794.55C799.83 434.97 804.11 430.69 804.11 425.41V383.1C804.11 377.82 799.83 373.54 794.55 373.54H756.31C751.03 373.54 746.75 377.82 746.75 383.1V425.41Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M750.16 404.42C750.16 416.02 761.59 425.43 775.69 425.43 789.8 425.43 801.23 416.02 801.23 404.42 801.23 392.81 789.8 383.4 775.69 383.4 761.59 383.4 750.16 392.81 750.16 404.42Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    g204 = E(g97, 'g', {'clip-path': 'url(#clip_77)'})
    x205 = E(g204, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x205, 't0039', x='765.46 773.38027', y='-399.7', n=2)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M776.27 371.33V350.67H774.52V371.33H776.27ZM778.39 351.67 775.39 345.67 772.39 351.67H778.39Z', 'fill': P['c20']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M823.31 316.89H844.97V315.14H823.31V316.89ZM843.97 319.02 849.97 316.02 843.97 313.02V319.02Z', 'fill': P['c20']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M776.16 285.6V262.21H774.41V285.6H776.16ZM778.29 263.21 775.29 257.21 772.29 263.21H778.29Z', 'fill': P['c20']})
    g206 = E(g97, 'g', {'clip-path': 'url(#clip_78)'})
    x207 = E(g206, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x207, 't0040', x='191.74 199.77965', y='-391.66', n=2)
    g208 = E(g97, 'g', {'clip-path': 'url(#clip_79)'})
    x209 = E(g208, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x209, 't0041', x='191.62 199.65964', y='-260.88', n=2)
    g210 = E(g97, 'g', {'clip-path': 'url(#clip_80)'})
    x211 = E(g210, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x211, 't0042', x='222.34 230.37964', y='-157.13', n=2)
    g212 = E(g97, 'g', {'clip-path': 'url(#clip_81)'})
    x213 = E(g212, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x213, 't0043', x='225.67 233.13928 241.98448', y='-266.54', n=3)
    g214 = E(g97, 'g', {'clip-path': 'url(#clip_82)'})
    x215 = E(g214, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x215, 't0044', x='344.83 352.29927 359.7264', y='-408.26', n=3)
    g216 = E(g97, 'g', {'clip-path': 'url(#clip_83)'})
    x217 = E(g216, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x217, 't0045', x='346.2 353.66929 361.09645', y='-156.65', n=3)
    g218 = E(g97, 'g', {'clip-path': 'url(#clip_84)'})
    x219 = E(g218, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.064', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x219, 't0046', x='295.18 307.42005', y='-181.32', n=2)
    g220 = E(g97, 'g', {'clip-path': 'url(#clip_85)'})
    x221 = E(g220, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x221, 't0047', x='295.1 307.33998', y='-431.23', n=2)
    g222 = E(g97, 'g', {'clip-path': 'url(#clip_86)'})
    x223 = E(g222, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x223, 't0048', x='574.1 577.84866 586.1042 593.2225 599.7792', y='-405.65', n=5)
    g224 = E(g97, 'g', {'clip-path': 'url(#clip_87)'})
    x225 = E(g224, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x225, 't0049', x='573.84 577.5887 585.84426 593.6505 600.29147', y='-273.05', n=5)
    g226 = E(g97, 'g', {'clip-path': 'url(#clip_88)'})
    x227 = E(g226, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x227, 't0050', x='573.12 576.86868 585.1242 593.2815 599.9224', y='-141.12', n=5)
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M711.61 392.09H730.05V404.26L729.18 403.38H741.75V405.13H728.3V392.96L729.18 393.84H711.61V392.09ZM740.75 401.26 746.75 404.26 740.75 407.26V401.26Z', 'fill': P['c02']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M711.83 315.57H730.17V404.26L729.29 403.38H741.75V405.13H728.42V316.45L729.29 317.32H711.83V315.57ZM740.75 401.26 746.75 404.26 740.75 407.26V401.26Z', 'fill': P['c04']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M880.9 454.32H893.656V467.07603H880.9Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M869.19 432.1H881.946V444.85603H869.19Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M893.85 432.1H906.60598V444.85603H893.85Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M863.44 470.31C863.44 474.7 867 478.26 871.39 478.26H903.16C907.55 478.26 911.11 474.7 911.11 470.31V428.46C911.11 424.07 907.55 420.51 903.16 420.51H871.39C867 420.51 863.44 424.07 863.44 428.46V470.31Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M868.64 339.95H881.396V352.70603H868.64Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M893.85 340.4H906.60598V353.156H893.85Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M863.12 378.87C863.12 383.26 866.68 386.81 871.06 386.81H902.84C907.23 386.81 910.79 383.26 910.79 378.87V337.02C910.79 332.63 907.23 329.07 902.84 329.07H871.06C866.68 329.07 863.12 332.63 863.12 337.02V378.87Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M879.66 362.23H892.41598V374.98603H879.66Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M869.51 276.33H882.266V289.086H869.51Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M869.38 253.46H882.136V266.216H869.38Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M893.52 253.46H906.276V266.216H893.52Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M863.44 293.76C863.44 298.14 867 301.7 871.39 301.7H903.16C907.55 301.7 911.11 298.14 911.11 293.76V251.9C911.11 247.51 907.55 243.96 903.16 243.96H871.39C867 243.96 863.44 247.51 863.44 251.9V293.76Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M893.6 276.33H906.35598V289.086H893.6Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M869.64 189.44H882.396V202.196H869.64Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M869.75 167.47H882.506V180.226H869.75Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M893.89 169.28H906.646V182.036H893.89Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M863.82 207.77C863.82 212.16 867.37 215.71 871.76 215.71H903.54C907.93 215.71 911.48 212.16 911.48 207.77V165.92C911.48 161.53 907.93 157.97 903.54 157.97H871.76C867.37 157.97 863.82 161.53 863.82 165.92V207.77Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M894.23 189.89H906.98599V202.646H894.23Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    g228 = E(g97, 'g', {'clip-path': 'url(#clip_89)'})
    x229 = E(g228, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x229, 't0051', x='737.52 744.3715 755.786 763.3255 770.38766 777.9271 785.5087 788.9626 796.53018', y='-185.71', n=9)
    g230 = E(g97, 'g', {'clip-path': 'url(#clip_90)'})
    x231 = E(g230, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x231, 't0052', x='343.92 351.38929 358.81645', y='-281.88', n=3)
    g232 = E(g97, 'g', {'clip-path': 'url(#clip_91)'})
    g233 = E(g232, 'g', {'mask': 'url(#mask_92)'})
    g234 = E(g233, 'g', {'transform': 'matrix(.19316164,0,0,.19340892,381.82398,129.49863)'})
    E(g234, 'image', {'id': 'image_94', 'width': '271', 'height': '165', 'xlink:href': IMG('img_bff3d3520a.png')})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M761.71 249.22 762.12 227.49 760.87 227.47 760.46 249.19 761.71 249.22ZM758.11 248.15 760.99 254.21 764.1 248.26 758.11 248.15Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M789 228.11H761.49V226.86H789V228.11ZM788 224.48 794 227.48 788 230.48V224.48Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M761.02 227.9 752.18 217.91 753.12 217.08 761.96 227.07 761.02 227.9ZM751.07 220.23 749.33 213.75 755.56 216.25 751.07 220.23Z'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M712.1 237.1H730.3V404.26L729.43 403.38H741.75V405.13H728.55V237.98L729.43 238.85H712.1V237.1ZM740.75 401.26 746.75 404.26 740.75 407.26V401.26Z', 'fill': P['c05']})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M780.41 238.34H785.5124V243.4424H780.41Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M772.84 242.04H777.94247V247.1424H772.84Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M775.39 213.43H780.49246V218.5324H775.39Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M751.94 230.32H757.0424V235.42241H751.94Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M780.41 245.29H785.5124V250.3924H780.41Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M768.86 219.15H773.9624V224.2524H768.86Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M749.2 223.56H754.3024V228.6624H749.2Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g97, 'path', {'transform': 'matrix(.53888,0,0,-.53888,-11.860184,266.65437)', 'd': 'M776.05 220.86H781.1524V225.9624H776.05Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g235 = E(g97, 'g', {'clip-path': 'url(#clip_95)'})
    x236 = E(g235, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .53888 -.53888 0 -11.860184 266.65437)', 'font-size': '18', 'font-family': F['f02']})
    S(x236, 't0053', x='-389.02', y='-418.87', n=1)
    g237 = E(g97, 'g', {'clip-path': 'url(#clip_96)'})
    x238 = E(g237, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .53888 -.53888 0 -11.860184 266.65437)', 'font-size': '18', 'font-family': F['f02']})
    S(x238, 't0054', x='-389.02', y='-529.61', n=1)
    g239 = E(g97, 'g', {'clip-path': 'url(#clip_97)'})
    x240 = E(g239, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .53888 -.53888 0 -11.860184 266.65437)', 'font-size': '18', 'font-family': F['f02']})
    S(x240, 't0055', x='-252.65', y='-417.53', n=1)
    g241 = E(g97, 'g', {'clip-path': 'url(#clip_98)'})
    x242 = E(g241, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .53888 -.53888 0 -11.860184 266.65437)', 'font-size': '18', 'font-family': F['f02']})
    S(x242, 't0056', x='-252.05', y='-530.3', n=1)
    g243 = E(g97, 'g', {'clip-path': 'url(#clip_99)'})
    x244 = E(g243, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.53888 0 -0 .53888 -11.860184 266.65437)', 'font-size': '14.064', 'font-family': F['f01']})
    S(x244, 't0057', x='468.89', y='-312.02', n=1)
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
