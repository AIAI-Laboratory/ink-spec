"""Dựng lại hình cvpr23-0059_fig1 dưới dạng SVG có thể chỉnh sửa.

X-Pruner: eXplainable Pruning for Vision Transformers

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
    'width': '350.4',
    'height': '230.4',
    'viewBox': '0 0 350.4 230.4',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#c9b3de',
    'c02': '#9467bd',
    'c03': '#d9d9d9',
    'c04': '#bfbfbf',
    'c05': '#000000',
    'c06': '#1f77b4',
    'c07': '#dfd1eb',
    'c08': '#d4c2e5',
    'c09': '#bfa4d7',
    'c10': '#b495d1',
    'c11': '#c0e3c0',
    'c12': '#2ca02c',
    'c13': '#abd9ab',
    'c14': '#96cf96',
    'c15': '#80c680',
    'c16': '#6bbd6b',
    'c17': '#bcd6e8',
    'c18': '#a5c9e1',
    'c19': '#8fbbd9',
    'c20': '#79add2',
    'c21': '#62a0cb',
    'c22': '#f3bebf',
    'c23': '#d62728',
    'c24': '#efa9a9',
    'c25': '#ea9393',
    'c26': '#e67d7e',
    'c27': '#e26868',
    'c28': '#dacae8',
    'c29': '#b5deb5',
    'c30': '#b1cfe5',
    'c31': '#f1b3b4',
    'c32': '#f2f2f2',
    'c33': '#7f807f',
    'c34': '#e5e6e5',
    'c35': '#cccccc',
    'c36': '#b2b3b2',
    'c37': '#f4f0f8',
    'c38': '#d5ecd5',
    'c39': '#ffffff',
    'c40': '#ffd9b7',
    'c41': '#ff7f0e',
    'c42': '#ffcc9f',
    'c43': '#ffbf86',
    'c44': '#ffb26e',
    'c45': '#ffa556',
}
P = PALETTE

FONTS = {
    'f01': "'Computer Modern', 'CMU Serif', 'Latin Modern Roman', 'LM Roman 10', serif",  # PDF gốc: Computer Modern, sans-serif
    'f02': "'Nimbus Roman No9 L', 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: Nimbus Roman No9 L, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'W',
    't0002': 'W',
    't0003': 'W',
    't0004': 'W',
    't0005': 'W',
    't0006': 'W',
    't0007': 'M',
    't0008': ':',
    't0009': ',',
    't0010': '0',
    't0011': 'M',
    't0012': ':',
    't0013': ',',
    't0014': '1',
    't0015': 'M',
    't0016': ':',
    't0017': ',',
    't0018': '2',
    't0019': 'M',
    't0020': ':',
    't0021': ',',
    't0022': '3',
    't0023': 'Indexedby',
    't0024': 'y',
    't0025': 'k',
    't0026': 'Matrixmultiplication',
    't0027': 'x',
    't0028': 'l',
    't0029': 'j',
    't0030': 'x',
    't0031': 'l',
    't0032': '+',
    't0033': '1',
    't0034': 'j',
    't0035': 'W',
    't0036': 'ij',
    't0037': 'M',
    't0038': ':',
    't0039': ',',
    't0040': 'y',
    't0041': 'k',
    't0042': 'R',
    't0043': 'Sumreduction',
    't0044': 'W',
    't0045': 'Pruning',
    't0046': 'Pruned',
    't0047': 'W',
    't0048': 'Batch',
    't0049': 'x',
    't0050': 'Training',
    't0051': 'Testing',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-122.46,712.48)', 'd': 'M122.46 482.08H472.86V712.48H122.46Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,1.9029999,228.60297)', 'd': 'M0 0H195.989V133.555H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(1,0,0,-1,-122.46,712.48)', 'd': 'M0 0H612V792H0Z'})
    g5 = E(root, 'g', {'clip-path': 'url(#clip_1)'})
    g6 = E(g5, 'g', {'clip-path': 'url(#clip_2)'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M14.17339 14.17339H76.53629L42.5202-14.1734H14.17339', 'fill': P['c01'], 'fill-opacity': '.6'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M14.17339 14.17339V42.5202H70.867V14.17339ZM70.867 42.5202'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M14.17339 14.17339V42.5202H42.5202V14.17339ZM42.5202 42.5202', 'fill': P['c03']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M14.17339 14.17339H42.5202M14.17339 19.84267H42.5202M14.17339 25.51193H42.5202M14.17339 31.18121H42.5202M14.17339 36.85048H42.5202M14.17339 42.51976H42.5202M14.17339 14.17339V42.5202M19.84267 14.17339V42.5202M25.51193 14.17339V42.5202M31.18121 14.17339V42.5202M36.85048 14.17339V42.5202M42.51976 14.17339V42.5202M42.5202 42.5202'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M14.1734 14.1734H42.52019V42.52019H14.1734Z'})
    x7 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029989 228.60297)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x7, 't0001', x='26.906', y='-97.796', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M11.33855 11.33855V39.68535H39.68535V11.33855ZM39.68535 39.68535', 'fill': P['c03']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M11.33855 11.33855H39.68535M11.33855 17.00781H39.68535M11.33855 22.6771H39.68535M11.33855 28.34636H39.68535M11.33855 34.01564H39.68535M11.33855 39.6849H39.68535M11.33855 11.33855V39.68535M17.00781 11.33855V39.68535M22.6771 11.33855V39.68535M28.34636 11.33855V39.68535M34.01564 11.33855V39.68535M39.6849 11.33855V39.68535M39.68535 39.68535'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M11.33855 11.33855H39.68534V39.68534H11.33855Z'})
    x8 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9030023 228.60297)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x8, 't0002', x='24.071', y='-94.961', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M8.50412 8.50412V36.85092H36.85092V8.50412ZM36.85092 36.85092', 'fill': P['c03']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M8.50412 8.50412H36.85092M8.50412 14.17339H36.85092M8.50412 19.84267H36.85092M8.50412 25.51193H36.85092M8.50412 31.18121H36.85092M8.50412 36.85048H36.85092M8.50412 8.50412V36.85092M14.17339 8.50412V36.85092M19.84267 8.50412V36.85092M25.51193 8.50412V36.85092M31.18121 8.50412V36.85092M36.85048 8.50412V36.85092M36.85092 36.85092'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M8.50412 8.50412H36.85091V36.85091H8.50412Z'})
    x9 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029989 228.60297)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x9, 't0003', x='21.236', y='-92.127', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M5.66927 5.66927V34.01608H34.01608V5.66927ZM34.01608 34.01608', 'fill': P['c03']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M5.66927 5.66927H34.01608M5.66927 11.33855H34.01608M5.66927 17.00781H34.01608M5.66927 22.6771H34.01608M5.66927 28.34636H34.01608M5.66927 34.01564H34.01608M5.66927 5.66927V34.01608M11.33855 5.66927V34.01608M17.00781 5.66927V34.01608M22.6771 5.66927V34.01608M28.34636 5.66927V34.01608M34.01564 5.66927V34.01608M34.01608 34.01608'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M5.66927 5.66927H34.01606V34.01606H5.66927Z'})
    x10 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029989 228.60297)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x10, 't0004', x='18.402', y='-89.292', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M2.83484 2.83484V31.18166H31.18166V2.83484ZM31.18166 31.18166', 'fill': P['c03']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M2.83484 2.83484H31.18166M2.83484 8.50412H31.18166M2.83484 14.17339H31.18166M2.83484 19.84267H31.18166M2.83484 25.51193H31.18166M2.83484 31.18121H31.18166M2.83484 2.83484V31.18166M8.50412 2.83484V31.18166M14.17339 2.83484V31.18166M19.84267 2.83484V31.18166M25.51193 2.83484V31.18166M31.18121 2.83484V31.18166M31.18166 31.18166'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M2.83484 2.83484H31.181632V31.181632H2.83484Z'})
    x11 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029989 228.60297)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x11, 't0005', x='15.567', y='-86.458', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M0 0V28.3468H28.3468V0ZM28.3468 28.3468', 'fill': P['c03']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H28.3468M0 5.66927H28.3468M0 11.33855H28.3468M0 17.00781H28.3468M0 22.6771H28.3468M0 28.34636H28.3468M0 0V28.3468M5.66927 0V28.3468M11.33855 0V28.3468M17.00781 0V28.3468M22.6771 0V28.3468M28.34636 0V28.3468M28.3468 28.3468'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0H28.34679V28.34679H0Z'})
    x12 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029989 228.60297)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x12, 't0006', x='12.732', y='-83.623', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0V28.3468H56.69362V0ZM56.69362 28.3468'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M70.867 14.17339V19.84267H76.53629V14.17339ZM76.53629 19.84267', 'fill': P['c07']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M70.867 14.17339V19.84267H76.53629V14.17339ZM76.53629 19.84267'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M70.867 19.84267V25.51193H76.53629V19.84267ZM76.53629 25.51193', 'fill': P['c08']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M70.867 19.84267V25.51193H76.53629V19.84267ZM76.53629 25.51193'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M70.867 25.51193V31.18121H76.53629V25.51193ZM76.53629 31.18121', 'fill': P['c01']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M70.867 25.51193V31.18121H76.53629V25.51193ZM76.53629 31.18121'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M70.867 31.18164V36.8509H76.53629V31.18164ZM76.53629 36.8509', 'fill': P['c09']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M70.867 31.18164V36.8509H76.53629V31.18164ZM76.53629 36.8509'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M70.867 36.8509V42.52019H76.53629V36.8509ZM76.53629 42.52019', 'fill': P['c10']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M70.867 36.8509V42.52019H76.53629V36.8509ZM76.53629 42.52019'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M70.86722 14.17339H76.53649V42.52018H70.86722Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M68.03217 11.33855V17.00781H73.70143V11.33855ZM73.70143 17.00781', 'fill': P['c11']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M68.03217 11.33855V17.00781H73.70143V11.33855ZM73.70143 17.00781'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M68.03217 17.00781V22.6771H73.70143V17.00781ZM73.70143 22.6771', 'fill': P['c13']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M68.03217 17.00781V22.6771H73.70143V17.00781ZM73.70143 22.6771'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M68.03217 22.6771V28.34636H73.70143V22.6771ZM73.70143 28.34636', 'fill': P['c14']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M68.03217 22.6771V28.34636H73.70143V22.6771ZM73.70143 28.34636'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M68.03217 28.34679V34.01607H73.70143V28.34679ZM73.70143 34.01607', 'fill': P['c15']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M68.03217 28.34679V34.01607H73.70143V28.34679ZM73.70143 34.01607'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M68.03217 34.01607V39.68533H73.70143V34.01607ZM73.70143 39.68533', 'fill': P['c16']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M68.03217 34.01607V39.68533H73.70143V34.01607ZM73.70143 39.68533'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M68.03238 11.33855H73.70165V39.68534H68.03238Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M65.19774 8.50412V14.17339H70.867V8.50412ZM70.867 14.17339', 'fill': P['c17']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M65.19774 8.50412V14.17339H70.867V8.50412ZM70.867 14.17339'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M65.19774 14.17339V19.84267H70.867V14.17339ZM70.867 19.84267', 'fill': P['c18']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M65.19774 14.17339V19.84267H70.867V14.17339ZM70.867 19.84267'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M65.19774 19.84267V25.51193H70.867V19.84267ZM70.867 25.51193', 'fill': P['c19']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M65.19774 19.84267V25.51193H70.867V19.84267ZM70.867 25.51193'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M65.19774 25.51236V31.18164H70.867V25.51236ZM70.867 31.18164', 'fill': P['c20']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M65.19774 25.51236V31.18164H70.867V25.51236ZM70.867 31.18164'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M65.19774 31.18164V36.8509H70.867V31.18164ZM70.867 36.8509', 'fill': P['c21']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M65.19774 31.18164V36.8509H70.867V31.18164ZM70.867 36.8509'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M65.19795 8.50412H70.867229V36.85091H65.19795Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M62.36288 5.66927V11.33855H68.03217V5.66927ZM68.03217 11.33855', 'fill': P['c11']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M62.36288 5.66927V11.33855H68.03217V5.66927ZM68.03217 11.33855'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M62.36288 11.33855V17.00781H68.03217V11.33855ZM68.03217 17.00781', 'fill': P['c13']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M62.36288 11.33855V17.00781H68.03217V11.33855ZM68.03217 17.00781'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M62.36288 17.00781V22.6771H68.03217V17.00781ZM68.03217 22.6771', 'fill': P['c14']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M62.36288 17.00781V22.6771H68.03217V17.00781ZM68.03217 22.6771'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M62.36288 22.67752V28.34679H68.03217V22.67752ZM68.03217 28.34679', 'fill': P['c15']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M62.36288 22.67752V28.34679H68.03217V22.67752ZM68.03217 28.34679'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M62.36288 28.34679V34.01607H68.03217V28.34679ZM68.03217 34.01607', 'fill': P['c16']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M62.36288 28.34679V34.01607H68.03217V28.34679ZM68.03217 34.01607'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M62.3631 5.66927H68.03237V34.01606H62.3631Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M59.52846 2.83484V8.50412H65.19774V2.83484ZM65.19774 8.50412', 'fill': P['c22']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c23'], 'd': 'M59.52846 2.83484V8.50412H65.19774V2.83484ZM65.19774 8.50412'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M59.52846 8.50412V14.17339H65.19774V8.50412ZM65.19774 14.17339', 'fill': P['c24']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c23'], 'd': 'M59.52846 8.50412V14.17339H65.19774V8.50412ZM65.19774 14.17339'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M59.52846 14.17339V19.84267H65.19774V14.17339ZM65.19774 19.84267', 'fill': P['c25']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c23'], 'd': 'M59.52846 14.17339V19.84267H65.19774V14.17339ZM65.19774 19.84267'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M59.52846 19.8431V25.51236H65.19774V19.8431ZM65.19774 25.51236', 'fill': P['c26']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c23'], 'd': 'M59.52846 19.8431V25.51236H65.19774V19.8431ZM65.19774 25.51236'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M59.52846 25.51236V31.18164H65.19774V25.51236ZM65.19774 31.18164', 'fill': P['c27']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c23'], 'd': 'M59.52846 25.51236V31.18164H65.19774V25.51236ZM65.19774 31.18164'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c23'], 'd': 'M59.52867 2.83484H65.197948V31.181632H59.52867Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M56.69362 0V5.66927H62.36288V0ZM62.36288 5.66927', 'fill': P['c17']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M56.69362 0V5.66927H62.36288V0ZM62.36288 5.66927'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M56.69362 5.66927V11.33855H62.36288V5.66927ZM62.36288 11.33855', 'fill': P['c18']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M56.69362 5.66927V11.33855H62.36288V5.66927ZM62.36288 11.33855'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M56.69362 11.33855V17.00781H62.36288V11.33855ZM62.36288 17.00781', 'fill': P['c19']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M56.69362 11.33855V17.00781H62.36288V11.33855ZM62.36288 17.00781'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M56.69362 17.00824V22.67752H62.36288V17.00824ZM62.36288 22.67752', 'fill': P['c20']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M56.69362 17.00824V22.67752H62.36288V17.00824ZM62.36288 22.67752'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M56.69362 22.67752V28.34679H62.36288V22.67752ZM62.36288 28.34679', 'fill': P['c21']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M56.69362 22.67752V28.34679H62.36288V22.67752ZM62.36288 28.34679'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M56.69383 0H62.3631V28.34679H56.69383Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M85.04042 14.17339V19.84267H90.7097V14.17339ZM90.7097 19.84267', 'fill': P['c07']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M85.04042 14.17339V19.84267H90.7097V14.17339ZM90.7097 19.84267'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M85.04042 19.84267V25.51193H90.7097V19.84267ZM90.7097 25.51193', 'fill': P['c08']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M85.04042 19.84267V25.51193H90.7097V19.84267ZM90.7097 25.51193'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M85.04042 25.51193V31.18121H90.7097V25.51193ZM90.7097 31.18121', 'fill': P['c01']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M85.04042 25.51193V31.18121H90.7097V25.51193ZM90.7097 31.18121'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M85.04042 31.18164V36.8509H90.7097V31.18164ZM90.7097 36.8509', 'fill': P['c09']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M85.04042 31.18164V36.8509H90.7097V31.18164ZM90.7097 36.8509'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M85.04042 36.8509V42.52019H90.7097V36.8509ZM90.7097 42.52019', 'fill': P['c10']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M85.04042 36.8509V42.52019H90.7097V36.8509ZM90.7097 42.52019'})
    x13 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -116.098209 36.847719)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x13, 't0007', x='82.925', y='-125.796', n=1)
    x14 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -116.098209 36.847719)', 'font-size': '4.9813', 'font-family': F['f02']})
    S(x14, 't0008', x='90.975009', y='-124.52', n=1)
    x15 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -116.098209 36.847719)', 'font-size': '4.9813', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x15, 't0009', x='92.36001', y='-124.52', n=1)
    x16 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -116.098209 36.847719)', 'font-size': '4.9813', 'font-family': F['f02']})
    S(x16, 't0010', x='93.739009', y='-124.52', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M90.7097 14.17339V19.84267H96.37897V14.17339ZM96.37897 19.84267', 'fill': P['c11']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M90.7097 14.17339V19.84267H96.37897V14.17339ZM96.37897 19.84267'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M90.7097 19.84267V25.51193H96.37897V19.84267ZM96.37897 25.51193', 'fill': P['c13']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M90.7097 19.84267V25.51193H96.37897V19.84267ZM96.37897 25.51193'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M90.7097 25.51193V31.18121H96.37897V25.51193ZM96.37897 31.18121', 'fill': P['c14']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M90.7097 25.51193V31.18121H96.37897V25.51193ZM96.37897 31.18121'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M90.7097 31.18164V36.8509H96.37897V31.18164ZM96.37897 36.8509', 'fill': P['c15']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M90.7097 31.18164V36.8509H96.37897V31.18164ZM96.37897 36.8509'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M90.7097 36.8509V42.52019H96.37897V36.8509ZM96.37897 42.52019', 'fill': P['c16']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M90.7097 36.8509V42.52019H96.37897V36.8509ZM96.37897 42.52019'})
    x17 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -112.51797 29.169907)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x17, 't0011', x='88.594', y='-125.796', n=1)
    x18 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -112.51797 29.169907)', 'font-size': '4.9813', 'font-family': F['f02']})
    S(x18, 't0012', x='96.644008', y='-124.52', n=1)
    x19 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -112.51797 29.169907)', 'font-size': '4.9813', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x19, 't0013', x='98.02901', y='-124.52', n=1)
    x20 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -112.51797 29.169907)', 'font-size': '4.9813', 'font-family': F['f02']})
    S(x20, 't0014', x='99.409008', y='-124.52', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M96.37897 14.17339V19.84267H102.04825V14.17339ZM102.04825 19.84267', 'fill': P['c17']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M96.37897 14.17339V19.84267H102.04825V14.17339ZM102.04825 19.84267'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M96.37897 19.84267V25.51193H102.04825V19.84267ZM102.04825 25.51193', 'fill': P['c18']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M96.37897 19.84267V25.51193H102.04825V19.84267ZM102.04825 25.51193'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M96.37897 25.51193V31.18121H102.04825V25.51193ZM102.04825 31.18121', 'fill': P['c19']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M96.37897 25.51193V31.18121H102.04825V25.51193ZM102.04825 31.18121'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M96.37897 31.18164V36.8509H102.04825V31.18164ZM102.04825 36.8509', 'fill': P['c20']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M96.37897 31.18164V36.8509H102.04825V31.18164ZM102.04825 36.8509'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M96.37897 36.8509V42.52019H102.04825V36.8509ZM102.04825 42.52019', 'fill': P['c21']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M96.37897 36.8509V42.52019H102.04825V36.8509ZM102.04825 42.52019'})
    x21 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -108.93711 21.490738)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x21, 't0015', x='94.264', y='-125.796', n=1)
    x22 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -108.93711 21.490738)', 'font-size': '4.9813', 'font-family': F['f02']})
    S(x22, 't0016', x='102.313', y='-124.52', n=1)
    x23 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -108.93711 21.490738)', 'font-size': '4.9813', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x23, 't0017', x='103.698009', y='-124.52', n=1)
    x24 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -108.93711 21.490738)', 'font-size': '4.9813', 'font-family': F['f02']})
    S(x24, 't0018', x='105.078', y='-124.52', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M102.04868 14.17339V19.84267H107.71794V14.17339ZM107.71794 19.84267', 'fill': P['c22']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c23'], 'd': 'M102.04868 14.17339V19.84267H107.71794V14.17339ZM107.71794 19.84267'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M102.04868 19.84267V25.51193H107.71794V19.84267ZM107.71794 25.51193', 'fill': P['c24']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c23'], 'd': 'M102.04868 19.84267V25.51193H107.71794V19.84267ZM107.71794 25.51193'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M102.04868 25.51193V31.18121H107.71794V25.51193ZM107.71794 31.18121', 'fill': P['c25']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c23'], 'd': 'M102.04868 25.51193V31.18121H107.71794V25.51193ZM107.71794 31.18121'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M102.04868 31.18164V36.8509H107.71794V31.18164ZM107.71794 36.8509', 'fill': P['c26']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c23'], 'd': 'M102.04868 31.18164V36.8509H107.71794V31.18164ZM107.71794 36.8509'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M102.04868 36.8509V42.52019H107.71794V36.8509ZM107.71794 42.52019', 'fill': P['c27']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c23'], 'd': 'M102.04868 36.8509V42.52019H107.71794V36.8509ZM107.71794 42.52019'})
    x25 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -105.3569 13.812927)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x25, 't0019', x='99.933', y='-125.796', n=1)
    x26 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -105.3569 13.812927)', 'font-size': '4.9813', 'font-family': F['f02']})
    S(x26, 't0020', x='107.983', y='-124.52', n=1)
    x27 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -105.3569 13.812927)', 'font-size': '4.9813', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x27, 't0021', x='109.368007', y='-124.52', n=1)
    x28 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.1364464 1.354351 -1.354351 1.1364464 -105.3569 13.812927)', 'font-size': '4.9813', 'font-family': F['f02']})
    S(x28, 't0022', x='110.747', y='-124.52', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M99.21382 14.17339C92.32951 5.96913 82.99446 9.07118 76.24501 9.07118'})
    E(g6, 'path', {'transform': 'matrix(-1.76799,-0,0,1.76799,142.06749,86.15392)', 'd': 'M3.7613 0C3.2994 .1127 1.26901 .75136 0 1.44638V-1.44638C1.26901-.75136 3.2994-.1127 3.7613 0Z', 'fill': P['c06']})
    E(g6, 'path', {'transform': 'matrix(-1.76799,-0,0,1.76799,142.06749,86.15392)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M3.7613 0C3.2994 .1127 1.26901 .75136 0 1.44638V-1.44638C1.26901-.75136 3.2994-.1127 3.7613 0Z'})
    x29 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029864 228.60297)', 'font-size': '5.9776', 'font-family': F['f02']})
    S(x29, 't0023', x='76.998 78.98854 81.97734 84.96614 87.53053 90.42967 93.083728 97.566928 100.555728', y='-73.011', n=9)
    x30 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029864 228.60297)', 'font-size': '5.9776', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x30, 't0024', x='105.039', y='-73.011', n=1)
    x31 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029864 228.60297)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x31, 't0025', x='107.693', y='-71.638', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M14.17339-42.52023V-14.17342H42.5202V-42.52023ZM42.5202-14.17342', 'fill': P['c28']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M14.17339-42.52023H42.5202M14.17339-36.85095H42.5202M14.17339-31.18169H42.5202M14.17339-25.5124H42.5202M14.17339-19.84314H42.5202M14.17339-14.17386H42.5202M14.17339-42.52023V-14.17342M19.84267-42.52023V-14.17342M25.51193-42.52023V-14.17342M31.18121-42.52023V-14.17342M36.85048-42.52023V-14.17342M42.51976-42.52023V-14.17342M42.5202-14.17342'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M14.1734-42.52022H42.52019V-14.173431H14.1734Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M11.33855-45.35509V-17.00827H39.68535V-45.35509ZM39.68535-17.00827', 'fill': P['c29']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M11.33855-45.35509H39.68535M11.33855-39.6858H39.68535M11.33855-34.01653H39.68535M11.33855-28.34726H39.68535M11.33855-22.67798H39.68535M11.33855-17.00871H39.68535M11.33855-45.35509V-17.00827M17.00781-45.35509V-17.00827M22.6771-45.35509V-17.00827M28.34636-45.35509V-17.00827M34.01564-45.35509V-17.00827M39.6849-45.35509V-17.00827M39.68535-17.00827'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M11.33855-45.35509H39.68534V-17.0083H11.33855Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M8.50412-48.1895V-19.8427H36.85092V-48.1895ZM36.85092-19.8427', 'fill': P['c30']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M8.50412-48.1895H36.85092M8.50412-42.52023H36.85092M8.50412-36.85095H36.85092M8.50412-31.18169H36.85092M8.50412-25.5124H36.85092M8.50412-19.84314H36.85092M8.50412-48.1895V-19.8427M14.17339-48.1895V-19.8427M19.84267-48.1895V-19.8427M25.51193-48.1895V-19.8427M31.18121-48.1895V-19.8427M36.85048-48.1895V-19.8427M36.85092-19.8427'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M8.50412-48.1895H36.85091V-19.842709H8.50412Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M5.66927-51.02435V-22.67754H34.01608V-51.02435ZM34.01608-22.67754', 'fill': P['c29']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M5.66927-51.02435H34.01608M5.66927-45.35509H34.01608M5.66927-39.6858H34.01608M5.66927-34.01653H34.01608M5.66927-28.34726H34.01608M5.66927-22.67798H34.01608M5.66927-51.02435V-22.67754M11.33855-51.02435V-22.67754M17.00781-51.02435V-22.67754M22.6771-51.02435V-22.67754M28.34636-51.02435V-22.67754M34.01564-51.02435V-22.67754M34.01608-22.67754'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M5.66927-51.02435H34.01606V-22.677559H5.66927Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M2.83484-53.85878V-25.51196H31.18166V-53.85878ZM31.18166-25.51196', 'fill': P['c31']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M2.83484-53.85878H31.18166M2.83484-48.1895H31.18166M2.83484-42.52023H31.18166M2.83484-36.85095H31.18166M2.83484-31.18169H31.18166M2.83484-25.5124H31.18166M2.83484-53.85878V-25.51196M8.50412-53.85878V-25.51196M14.17339-53.85878V-25.51196M19.84267-53.85878V-25.51196M25.51193-53.85878V-25.51196M31.18121-53.85878V-25.51196M31.18166-25.51196'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M2.83484-53.85878H31.181632V-25.51199H2.83484Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M0-56.69363V-28.34682H28.3468V-56.69363ZM28.3468-28.34682', 'fill': P['c30']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0-56.69363H28.3468M0-51.02435H28.3468M0-45.35509H28.3468M0-39.6858H28.3468M0-34.01653H28.3468M0-28.34726H28.3468M0-56.69363V-28.34682M5.66927-56.69363V-28.34682M11.33855-56.69363V-28.34682M17.00781-56.69363V-28.34682M22.6771-56.69363V-28.34682M28.34636-56.69363V-28.34682M28.3468-28.34682'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0-56.69363H28.34679V-28.34684H0Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M70.86722-42.52023H76.53649V-14.173439H70.86722Z', 'fill': P['c32']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M70.86722-42.52023H76.53649V-14.173439H70.86722Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c33'], 'd': 'M70.867-42.52023H76.53629M70.867-36.85095H76.53629M70.867-31.18169H76.53629M70.867-25.5124H76.53629M70.867-19.84314H76.53629M70.867-14.17386H76.53629M70.867-42.52023V-14.17342M76.52632-42.52023V-14.17342M76.53629-14.17342'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M68.03238-45.35509H73.70165V-17.0083H68.03238Z', 'fill': P['c34']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M68.03238-45.35509H73.70165V-17.0083H68.03238Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c33'], 'd': 'M68.03217-45.35509H73.70143M68.03217-39.6858H73.70143M68.03217-34.01653H73.70143M68.03217-28.34726H73.70143M68.03217-22.67798H73.70143M68.03217-17.00871H73.70143M68.03217-45.35509V-17.00827M73.69148-45.35509V-17.00827M73.70143-17.00827'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M65.19795-48.1895H70.867229V-19.842709H65.19795Z', 'fill': P['c03']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M65.19795-48.1895H70.867229V-19.842709H65.19795Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c33'], 'd': 'M65.19774-48.1895H70.867M65.19774-42.52023H70.867M65.19774-36.85095H70.867M65.19774-31.18169H70.867M65.19774-25.5124H70.867M65.19774-19.84314H70.867M65.19774-48.1895V-19.8427M70.85706-48.1895V-19.8427M70.867-19.8427'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M62.3631-51.02435H68.03237V-22.677559H62.3631Z', 'fill': P['c35']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M62.3631-51.02435H68.03237V-22.677559H62.3631Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c33'], 'd': 'M62.36288-51.02435H68.03217M62.36288-45.35509H68.03217M62.36288-39.6858H68.03217M62.36288-34.01653H68.03217M62.36288-28.34726H68.03217M62.36288-22.67798H68.03217M62.36288-51.02435V-22.67754M68.0222-51.02435V-22.67754M68.03217-22.67754'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M59.52867-53.85878H65.197948V-25.51199H59.52867Z', 'fill': P['c04']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M59.52867-53.85878H65.197948V-25.51199H59.52867Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c33'], 'd': 'M59.52846-53.85878H65.19774M59.52846-48.1895H65.19774M59.52846-42.52023H65.19774M59.52846-36.85095H65.19774M59.52846-31.18169H65.19774M59.52846-25.5124H65.19774M59.52846-53.85878V-25.51196M65.18777-53.85878V-25.51196M65.19774-25.51196'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M56.69383-56.69363H62.3631V-28.34684H56.69383Z', 'fill': P['c36']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M56.69383-56.69363H62.3631V-28.34684H56.69383Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c33'], 'd': 'M56.69362-56.69363H62.36288M56.69362-51.02435H62.36288M56.69362-45.35509H62.36288M56.69362-39.6858H62.36288M56.69362-34.01653H62.36288M56.69362-28.34726H62.36288M56.69362-56.69363V-28.34682M62.35294-56.69363V-28.34682M62.36288-28.34682'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M99.21404-42.52023H104.883319V-14.173439H99.21404Z', 'fill': P['c37']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M99.21404-42.52023H104.883319V-14.173439H99.21404Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c33'], 'd': 'M99.21382-42.52023H104.88309M99.21382-36.85095H104.88309M99.21382-31.18169H104.88309M99.21382-25.5124H104.88309M99.21382-19.84314H104.88309M99.21382-14.17386H104.88309M99.21382-42.52023V-14.17342M104.87314-42.52023V-14.17342M104.88309-14.17342'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M96.37918-45.35509H102.048458V-17.0083H96.37918Z', 'fill': P['c38']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M96.37918-45.35509H102.048458V-17.0083H96.37918Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c33'], 'd': 'M96.37897-45.35509H102.04825M96.37897-39.6858H102.04825M96.37897-34.01653H102.04825M96.37897-28.34726H102.04825M96.37897-22.67798H102.04825M96.37897-17.00871H102.04825M96.37897-45.35509V-17.00827M102.03828-45.35509V-17.00827M102.04825-17.00827'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M93.54475-48.1895H99.21402V-19.842709H93.54475Z', 'fill': P['c17']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M93.54475-48.1895H99.21402V-19.842709H93.54475Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c33'], 'd': 'M93.54454-48.1895H99.21382M93.54454-42.52023H99.21382M93.54454-36.85095H99.21382M93.54454-31.18169H99.21382M93.54454-25.5124H99.21382M93.54454-19.84314H99.21382M93.54454-48.1895V-19.8427M99.20386-48.1895V-19.8427M99.21382-19.8427'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M90.70992-51.02435H96.379199V-22.677559H90.70992Z', 'fill': P['c13']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M90.70992-51.02435H96.379199V-22.677559H90.70992Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c33'], 'd': 'M90.7097-51.02435H96.37897M90.7097-45.35509H96.37897M90.7097-39.6858H96.37897M90.7097-34.01653H96.37897M90.7097-28.34726H96.37897M90.7097-22.67798H96.37897M90.7097-51.02435V-22.67754M96.36902-51.02435V-22.67754M96.37897-22.67754'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M87.87549-53.85878H93.54476V-25.51199H87.87549Z', 'fill': P['c25']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M87.87549-53.85878H93.54476V-25.51199H87.87549Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c33'], 'd': 'M87.87527-53.85878H93.54454M87.87527-48.1895H93.54454M87.87527-42.52023H93.54454M87.87527-36.85095H93.54454M87.87527-31.18169H93.54454M87.87527-25.5124H93.54454M87.87527-53.85878V-25.51196M93.53459-53.85878V-25.51196M93.54454-25.51196'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M85.04063-56.69363H90.7099V-28.34684H85.04063Z', 'fill': P['c20']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M85.04063-56.69363H90.7099V-28.34684H85.04063Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c33'], 'd': 'M85.04042-56.69363H90.7097M85.04042-51.02435H90.7097M85.04042-45.35509H90.7097M85.04042-39.6858H90.7097M85.04042-34.01653H90.7097M85.04042-28.34726H90.7097M85.04042-56.69363V-28.34682M90.69974-56.69363V-28.34682M90.7097-28.34682'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0-68.03218H62.36288V-28.34682H0Z'})
    x32 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029989 228.60297)', 'font-size': '5.9776', 'font-family': F['f02']})
    S(x32, 't0026', x='8.56 13.874087 16.528141 18.189915 20.180457 21.84223 26.32543 30.976004 33.964807 35.62658 37.288354 38.950128 41.938928 43.6007 45.262475 47.916528 50.57058 52.232355 53.894128 56.882928', y='-7.747', n=20)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M62.36288-55.27621H81.07983'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,150.6154,199.91947)', 'd': 'M3.7613 0C3.2994 .1127 1.26901 .75136 0 1.44638V-1.44638C1.26901-.75136 3.2994-.1127 3.7613 0Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,150.6154,199.91947)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M3.7613 0C3.2994 .1127 1.26901 .75136 0 1.44638V-1.44638C1.26901-.75136 3.2994-.1127 3.7613 0Z'})
    x33 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9030056 228.60297)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x33, 't0027', x='73.001', y='-61.754', n=1)
    x34 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9030056 228.60297)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x34, 't0028', x='77.715', y='-63.924005', n=1)
    x35 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9030056 228.60297)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x35, 't0029', x='78.462', y='-59.680006', n=1)
    x36 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9030056 228.60297)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x36, 't0030', x='98.475', y='-61.637', n=1)
    x37 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9030056 228.60297)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x37, 't0031', x='103.19', y='-64.099', n=1)
    x38 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9030056 228.60297)', 'font-size': '4.9813', 'font-family': F['f01']})
    S(x38, 't0032', x='104.828', y='-64.099', n=1)
    x39 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9030056 228.60297)', 'font-size': '4.9813', 'font-family': F['f02']})
    S(x39, 't0033', x='108.699008', y='-64.099', n=1)
    x40 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9030056 228.60297)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x40, 't0034', x='103.937007', y='-59.503999', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M0 0H62.36288L28.3468-28.3468H0', 'fill': P['c19'], 'fill-opacity': '.6'})
    x41 = E(g6, 'text', {'fill': P['c02'], 'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029999 228.60297)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x41, 't0035', x='42.749', y='-117.555', n=1)
    x42 = E(g6, 'text', {'fill': P['c02'], 'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029999 228.60297)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x42, 't0036', x='50.578 52.709997', y='-116.378', n=2)
    x43 = E(g6, 'text', {'fill': P['c02'], 'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029999 228.60297)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x43, 't0037', x='54.717', y='-117.555', n=1)
    x44 = E(g6, 'text', {'fill': P['c02'], 'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029999 228.60297)', 'font-size': '4.9813', 'font-family': F['f02']})
    S(x44, 't0038', x='62.767', y='-116.658', n=1)
    x45 = E(g6, 'text', {'fill': P['c02'], 'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029999 228.60297)', 'font-size': '4.9813', 'font-family': F['f01'], 'font-style': 'italic'})
    S(x45, 't0039', x='64.151', y='-116.658', n=1)
    x46 = E(g6, 'text', {'fill': P['c02'], 'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029999 228.60297)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x46, 't0040', x='65.531', y='-116.658', n=1)
    S(x46, 't0041', x='67.743', y='-114.94199', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M107.71802 28.34679H123.60011'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,225.79084,52.07484)', 'd': 'M3.7613 0C3.2994 .1127 1.26901 .75136 0 1.44638V-1.44638C1.26901-.75136 3.2994-.1127 3.7613 0Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,225.79084,52.07484)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M3.7613 0C3.2994 .1127 1.26901 .75136 0 1.44638V-1.44638C1.26901-.75136 3.2994-.1127 3.7613 0Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M119.04582 28.34679C119.04582 29.90627 117.78162 31.17046 116.22214 31.17046 114.66266 31.17046 113.39847 29.90627 113.39847 28.34679 113.39847 26.78731 114.66266 25.52312 116.22214 25.52312 117.78162 25.52312 119.04582 26.78731 119.04582 28.34679ZM116.22214 28.34679', 'fill': P['c39']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M119.04582 28.34679C119.04582 29.90627 117.78162 31.17046 116.22214 31.17046 114.66266 31.17046 113.39847 29.90627 113.39847 28.34679 113.39847 26.78731 114.66266 25.52312 116.22214 25.52312 117.78162 25.52312 119.04582 26.78731 119.04582 28.34679ZM116.22214 28.34679'})
    x47 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029923 228.60297)', 'font-size': '5.9776', 'font-family': F['f02']})
    S(x47, 't0042', x='117.261', y='-97.85', n=1)
    x48 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9030056 228.60297)', 'font-size': '5.9776', 'font-family': F['f02']})
    S(x48, 't0043', x='130.084 133.40755 136.39635 142.54132 144.53186 147.18592 150.17472 153.16352 155.81757 157.47934 159.14112 162.12992', y='-117.693', n=12)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M122.89175 48.18947H116.22214V31.36972'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,224.53845,16.99318)', 'd': 'M3.7613 0C3.2994 .1127 1.26901 .75136 0 1.44638V-1.44638C1.26901-.75136 3.2994-.1127 3.7613 0Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,224.53845,16.99318)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M3.7613 0C3.2994 .1127 1.26901 .75136 0 1.44638V-1.44638C1.26901-.75136 3.2994-.1127 3.7613 0Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M127.56068 14.17339V19.84267H133.22997V14.17339ZM133.22997 19.84267', 'fill': P['c40']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c41'], 'd': 'M127.56068 14.17339V19.84267H133.22997V14.17339ZM133.22997 19.84267'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M127.56068 19.84267V25.51193H133.22997V19.84267ZM133.22997 25.51193', 'fill': P['c42']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c41'], 'd': 'M127.56068 19.84267V25.51193H133.22997V19.84267ZM133.22997 25.51193'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M127.56068 25.51193V31.18121H133.22997V25.51193ZM133.22997 31.18121', 'fill': P['c43']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c41'], 'd': 'M127.56068 25.51193V31.18121H133.22997V25.51193ZM133.22997 31.18121'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M127.56068 31.18164V36.8509H133.22997V31.18164ZM133.22997 36.8509', 'fill': P['c44']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c41'], 'd': 'M127.56068 31.18164V36.8509H133.22997V31.18164ZM133.22997 36.8509'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M127.56068 36.8509V42.52019H133.22997V36.8509ZM133.22997 42.52019', 'fill': P['c45']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c41'], 'd': 'M127.56068 36.8509V42.52019H133.22997V36.8509ZM133.22997 42.52019'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M155.9075 14.17339V42.5202H184.2543V14.17339ZM184.2543 42.5202', 'fill': P['c03']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M155.9075 14.17339H184.2543M155.9075 19.84267H184.2543M155.9075 25.51193H184.2543M155.9075 31.18121H184.2543M155.9075 36.85048H184.2543M155.9075 42.51976H184.2543M155.9075 14.17339V42.5202M161.57677 14.17339V42.5202M167.24605 14.17339V42.5202M172.91532 14.17339V42.5202M178.5846 14.17339V42.5202M184.25388 14.17339V42.5202M184.2543 42.5202'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M155.9075 14.17339H184.25429V42.52018H155.9075Z'})
    x49 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9030056 228.60297)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x49, 't0044', x='168.638', y='-97.796', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c41'], 'd': 'M127.56068 14.17339H184.2543V42.5202H127.56068Z'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M127.56068 14.17339H184.2543L155.9075-14.1734H127.56068Z', 'fill': P['c43'], 'fill-opacity': '.6'})
    x50 = E(g6, 'text', {'fill': P['c41'], 'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029789 228.60297)', 'font-size': '5.9776', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x50, 't0045', x='142.807 146.45932 149.11338 152.43692 155.76047 157.42224 160.74579', y='-75.718', n=7)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'd': 'M127.56068-31.18166V-14.1734H155.9075V-31.18166ZM155.9075-14.1734', 'fill': P['c03']})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M127.56068-31.18166H155.9075M127.56068-25.51237H155.9075M127.56068-19.84311H155.9075M127.56068-14.17383H155.9075M127.56068-31.18166V-14.1734M133.22997-31.18166V-14.1734M138.89923-31.18166V-14.1734M144.56851-31.18166V-14.1734M150.23778-31.18166V-14.1734M155.90706-31.18166V-14.1734M155.9075-14.1734'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M127.56068-31.18166H155.90747V-14.17342H127.56068Z'})
    x51 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9030056 228.60297)', 'font-size': '5.9776', 'font-family': F['f02']})
    S(x51, 't0046', x='131.077 134.40055 136.39109 139.37989 142.36869 145.02274', y='-46.807', n=6)
    x52 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9030056 228.60297)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x52, 't0047', x='149.506', y='-46.807', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M161.57677-42.52022H189.92359M161.57677-36.85094H189.92359M161.57677-31.18167H189.92359M161.57677-25.51239H189.92359M161.57677-19.84312H189.92359M161.57677-14.17384H189.92359M161.57677-42.52022V-14.1734M167.24605-42.52022V-14.1734M172.91532-42.52022V-14.1734M178.5846-42.52022V-14.1734M184.25388-42.52022V-14.1734M189.92314-42.52022V-14.1734M189.92359-14.1734'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M161.57677-42.5202H189.92356V-14.1734089H161.57677Z'})
    x53 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9030056 228.60297)', 'font-size': '5.9776', 'font-family': F['f02']})
    S(x53, 't0048', x='168.705 172.69207 175.34612 177.00789 179.66194', y='-41.15', n=5)
    x54 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9030056 228.60297)', 'font-size': '5.9776', 'font-family': F['f01'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x54, 't0049', x='184.145', y='-41.15', n=1)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c33'], 'd': 'M-2.83487-70.86702H110.5524V56.69365H-2.83487Z'})
    x55 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029999 228.60297)', 'font-size': '5.9776', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x55, 't0050', x='88.338 91.88271 94.536769 97.525569 99.18734 102.51089 104.17266 107.49621', y='-4.852', n=8)
    x56 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.76799 0 -0 1.76799 1.9029864 228.60297)', 'font-size': '5.9776', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x56, 't0051', x='118.568 122.00512 124.65917 126.98446 128.975 130.63678 133.96033', y='-4.852', n=7)
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c33'], 'd': 'M107.71794 56.69362H192.75838V-70.867H107.71794'})
    E(g6, 'path', {'transform': 'matrix(1.76799,0,0,-1.76799,7.2670814,102.19168)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c33'], 'd': 'M110.55237 0H192.75794'})
    E(g5, 'g', {'clip-path': 'url(#clip_3)'})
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
