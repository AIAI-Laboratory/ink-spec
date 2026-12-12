"""Dựng lại hình icml26-0186_fig1 dưới dạng SVG có thể chỉnh sửa.

HELIX: Hybrid Encoding with Learnable Identity and Cross-dimensional Synthesis for Time Series Imputation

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
    'width': '487.2',
    'height': '267.36003',
    'viewBox': '0 0 487.2 267.36003',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#7f807f',
    'c02': '#ffffff',
    'c03': '#bfbfbf',
    'c04': '#f2f2f2',
    'c05': '#cccccc',
    'c06': '#f9f9f9',
    'c07': '#666666',
    'c08': '#e6ffe6',
    'c09': '#009900',
    'c10': '#4c4d4c',
    'c11': '#737373',
    'c12': '#e6e6ff',
    'c13': '#000099',
    'c14': '#fff2e6',
    'c15': '#994d00',
    'c16': '#bfffbf',
    'c17': '#ccccff',
    'c18': '#ffcc99',
    'c19': '#cc6600',
    'c20': '#e5e6e5',
    'c21': '#000000',
    'c22': '#bfbfff',
    'c23': '#efbfcf',
    'c24': '#fffac2',
    'c25': '#999999',
    'c26': '#b2b3b2',
}
P = PALETTE

FONTS = {
    'f01': "'Nimbus Sans L', Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: Nimbus Sans L, sans-serif
    'f02': "'Computer Modern', 'CMU Serif', 'Latin Modern Roman', 'LM Roman 10', serif",  # PDF gốc: Computer Modern, sans-serif
    'f03': "'Nimbus Roman No9 L', 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: Nimbus Roman No9 L, sans-serif
    'f04': "Euler, Constantia, Georgia, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: Euler, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Input',
    't0002': '˜',
    't0003': 'X',
    't0004': ',',
    't0005': 'M',
    't0006': 'EmbeddingLayer',
    't0007': 'Projection',
    't0008': 'H',
    't0009': '(0)',
    't0010': 'HybridEncoding',
    't0011': 'Layer',
    't0012': '×',
    't0013': 'L',
    't0014': '{',
    't0015': 'H',
    't0016': '(',
    't0017': 'l',
    't0018': ')',
    't0019': '}',
    't0020': 'L',
    't0021': 'l',
    't0022': '=1',
    't0023': 'Multi-levelFusion',
    't0024': 'LayerNorm',
    't0025': 'Projection',
    't0026': 'Output',
    't0027': 'ˆ',
    't0028': 'X',
    't0029': '(a)OverallArchitecture',
    't0030': 'Value',
    't0031': '˜',
    't0032': 'x',
    't0033': 't,i',
    't0034': 'Sinusoidal',
    't0035': 'PE',
    't0036': 'Feature',
    't0037': 'ID',
    't0038': 'Mask',
    't0039': 'm',
    't0040': 't,i',
    't0041': '˜',
    't0042': 'x',
    't0043': '···',
    't0044': '···',
    't0045': 'm',
    't0046': 'ℝ',
    't0047': 'B',
    't0048': '×',
    't0049': 'T',
    't0050': '×',
    't0051': 'F',
    't0052': '×',
    't0053': 'd',
    't0054': 'e',
    't0055': '(b)EmbeddingDetails',
    't0056': 'H',
    't0057': '(',
    't0058': 'l',
    't0059': '−',
    't0060': '1)',
    't0061': 'Time',
    't0062': 'MHA',
    't0063': 'Feat',
    't0064': 'MHA',
    't0065': 'Feat',
    't0066': 'MHA',
    't0067': 'Time',
    't0068': 'MHA',
    't0069': 'H',
    't0070': 'T',
    't0071': 'H',
    't0072': 'F',
    't0073': 'H',
    't0074': 'TF',
    't0075': 'H',
    't0076': 'FT',
    't0077': 'Avg',
    't0078': 'H',
    't0079': '(',
    't0080': 'l',
    't0081': ')',
    't0082': 'Stage1:Parallel',
    't0083': 'Stage2:Cross',
    't0084': '(c)Double-HelixEncoding',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-55.74,723.46)', 'd': 'M55.74 456.1H542.94V723.46H55.74Z', 'clip-rule': 'evenodd'})
    g3 = E(root, 'g', {'clip-path': 'url(#clip_1)'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,95.704608,258.12663)', 'd': 'M384.7873 94.23552H68.76163C66.01045 94.23552 63.78024 92.00531 63.78024 89.25414V-2.1669C63.78024-4.91808 66.01045-7.14828 68.76163-7.14828H384.7873C387.53849-7.14828 389.76869-4.91808 389.76869-2.1669V89.25414C389.76869 92.00531 387.53849 94.23552 384.7873 94.23552ZM63.78024-7.14828', 'fill': P['c01'], 'fill-opacity': '.15'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M384.7873 94.23552H68.76163C66.01045 94.23552 63.78024 92.00531 63.78024 89.25414V-2.1669C63.78024-4.91808 66.01045-7.14828 68.76163-7.14828H384.7873C387.53849-7.14828 389.76869-4.91808 389.76869-2.1669V89.25414C389.76869 92.00531 387.53849 94.23552 384.7873 94.23552ZM63.78024-7.14828', 'fill': P['c02']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.98883,2.98883', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M384.7873 94.23552H68.76163C66.01045 94.23552 63.78024 92.00531 63.78024 89.25414V-2.1669C63.78024-4.91808 66.01045-7.14828 68.76163-7.14828H384.7873C387.53849-7.14828 389.76869-4.91808 389.76869-2.1669V89.25414C389.76869 92.00531 387.53849 94.23552 384.7873 94.23552ZM63.78024-7.14828'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,95.704608,258.12663)', 'd': 'M384.02415 252.79712H67.9985C65.24733 252.79712 63.01712 250.56693 63.01712 247.81574V115.02348C63.01712 112.27231 65.24733 110.0421 67.9985 110.0421H384.02415C386.77534 110.0421 389.00556 112.27231 389.00556 115.02348V247.81574C389.00556 250.56693 386.77534 252.79712 384.02415 252.79712ZM63.01712 110.0421', 'fill': P['c01'], 'fill-opacity': '.15'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M384.02415 252.79712H67.9985C65.24733 252.79712 63.01712 250.56693 63.01712 247.81574V115.02348C63.01712 112.27231 65.24733 110.0421 67.9985 110.0421H384.02415C386.77534 110.0421 389.00556 112.27231 389.00556 115.02348V247.81574C389.00556 250.56693 386.77534 252.79712 384.02415 252.79712ZM63.01712 110.0421', 'fill': P['c02']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.98883,2.98883', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M384.02415 252.79712H67.9985C65.24733 252.79712 63.01712 250.56693 63.01712 247.81574V115.02348C63.01712 112.27231 65.24733 110.0421 67.9985 110.0421H384.02415C386.77534 110.0421 389.00556 112.27231 389.00556 115.02348V247.81574C389.00556 250.56693 386.77534 252.79712 384.02415 252.79712ZM63.01712 110.0421'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M38.62973 38.04642 63.581 94.43477V-7.34753L38.62973 20.24117Z', 'fill': P['c04'], 'fill-opacity': '.3'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.98883,2.98883', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M38.62973 38.04642 63.581 94.43477'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.98883,2.98883', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M38.62973 20.24117 63.581-7.34753'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M36.67499 124.68086 62.81787 252.99639V109.84285L36.67499 78.52878Z', 'fill': P['c04'], 'fill-opacity': '.3'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.98883,2.98883', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M36.67499 124.68086 62.81787 252.99639'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.98883,2.98883', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M36.67499 78.52878 62.81787 109.84285'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M32.02354 8.50412H-32.02354C-33.12401 8.50412-34.0161 7.61203-34.0161 6.51157V-6.51157C-34.0161-7.61203-33.12401-8.50412-32.02354-8.50412H32.02354C33.12401-8.50412 34.0161-7.61203 34.0161-6.51157V6.51157C34.0161 7.61203 33.12401 8.50412 32.02354 8.50412ZM-34.0161-8.50412', 'fill': P['c06']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M32.02354 8.50412H-32.02354C-33.12401 8.50412-34.0161 7.61203-34.0161 6.51157V-6.51157C-34.0161-7.61203-33.12401-8.50412-32.02354-8.50412H32.02354C33.12401-8.50412 34.0161-7.61203 34.0161-6.51157V6.51157C34.0161 7.61203 33.12401 8.50412 32.02354 8.50412ZM-34.0161-8.50412'})
    x4 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739995 723.46)', 'font-size': '8.9664', 'font-family': F['f01']})
    S(x4, 't0001', x='126.907 129.39966 134.38498 139.3703 144.35562', y='-464.364', n=5)
    x5 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739995 723.46)', 'font-size': '8.9664', 'font-family': F['f02']})
    S(x5, 't0002', x='151.04', y='-466.656', n=1)
    x6 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739995 723.46)', 'font-size': '8.9664', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x6, 't0003', x='149.34099', y='-464.364', n=1)
    x7 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739995 723.46)', 'font-size': '8.9664', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x7, 't0004', x='157.34799', y='-464.364', n=1)
    x8 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739995 723.46)', 'font-size': '8.9664', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x8, 't0005', x='161.44564', y='-464.364', n=1)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M36.23866 37.64792H-36.23866C-37.33914 37.64792-38.23122 36.75584-38.23122 35.65536V22.63223C-38.23122 21.53175-37.33914 20.63968-36.23866 20.63968H36.23866C37.33914 20.63968 38.23122 21.53175 38.23122 22.63223V35.65536C38.23122 36.75584 37.33914 37.64792 36.23866 37.64792ZM-38.23122 20.63968', 'fill': P['c08']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M36.23866 37.64792H-36.23866C-37.33914 37.64792-38.23122 36.75584-38.23122 35.65536V22.63223C-38.23122 21.53175-37.33914 20.63968-36.23866 20.63968H36.23866C37.33914 20.63968 38.23122 21.53175 38.23122 22.63223V35.65536C38.23122 36.75584 37.33914 37.64792 36.23866 37.64792ZM-38.23122 20.63968'})
    x9 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.45999)', 'font-size': '8.9664', 'font-family': F['f01']})
    S(x9, 't0006', x='114.293 120.27359 127.7426 132.72792 137.71324 142.69857 147.68389 149.67443 154.65975 162.13773 167.12305 171.83937 176.14325 181.12857', y='-494.477', n=14)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 8.90262V16.13081'})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,93.463,242.21927)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,93.463,242.21927)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M32.02354 66.79172H-32.02354C-33.12401 66.79172-34.0161 65.89964-34.0161 64.79916V51.77603C-34.0161 50.67555-33.12401 49.78348-32.02354 49.78348H32.02354C33.12401 49.78348 34.0161 50.67555 34.0161 51.77603V64.79916C34.0161 65.89964 33.12401 66.79172 32.02354 66.79172ZM-34.0161 49.78348', 'fill': P['c02']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M32.02354 66.79172H-32.02354C-33.12401 66.79172-34.0161 65.89964-34.0161 64.79916V51.77603C-34.0161 50.67555-33.12401 49.78348-32.02354 49.78348H32.02354C33.12401 49.78348 34.0161 50.67555 34.0161 51.77603V64.79916C34.0161 65.89964 33.12401 66.79172 32.02354 66.79172ZM-34.0161 49.78348'})
    x10 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '8.9664', 'font-family': F['f01']})
    S(x10, 't0007', x='129.271 135.25159 138.2374 143.22272 145.21326 150.19858 154.68178 157.17444 159.16498 164.1503', y='-523.558', n=10)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 38.04642V45.27461'})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,93.463,213.07547)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,93.463,213.07547)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M-52.19724 63.65146H-68.46985C-69.57033 63.65146-70.4624 62.75937-70.4624 61.6589V54.9163C-70.4624 53.81583-69.57033 52.92375-68.46985 52.92375H-52.19724C-51.09676 52.92375-50.20468 53.81583-50.20468 54.9163V61.6589C-50.20468 62.75937-51.09676 63.65146-52.19724 63.65146ZM-70.4624 52.92375', 'fill': P['c04']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M-52.19724 63.65146H-68.46985C-69.57033 63.65146-70.4624 62.75937-70.4624 61.6589V54.9163C-70.4624 53.81583-69.57033 52.92375-68.46985 52.92375H-52.19724C-51.09676 52.92375-50.20468 53.81583-50.20468 54.9163V61.6589C-50.20468 62.75937-51.09676 63.65146-52.19724 63.65146ZM-70.4624 52.92375'})
    x11 = E(g3, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x11, 't0008', x='80.734', y='-522.491', n=1)
    x12 = E(g3, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '4.9813', 'font-family': F['f02']})
    S(x12, 't0009', x='87.722 90.42187 93.81413', y='-525.497', n=3)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M34.28394 124.28235H-34.28394C-35.3844 124.28235-36.27649 123.39027-36.27649 122.2898V80.91983C-36.27649 79.81937-35.3844 78.92728-34.28394 78.92728H34.28394C35.3844 78.92728 36.27649 79.81937 36.27649 80.91983V122.2898C36.27649 123.39027 35.3844 124.28235 34.28394 124.28235ZM-36.27649 78.92728', 'fill': P['c12']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M34.28394 124.28235H-34.28394C-35.3844 124.28235-36.27649 123.39027-36.27649 122.2898V80.91983C-36.27649 79.81937-35.3844 78.92728-34.28394 78.92728H34.28394C35.3844 78.92728 36.27649 79.81937 36.27649 80.91983V122.2898C36.27649 123.39027 35.3844 124.28235 34.28394 124.28235ZM-36.27649 78.92728'})
    x13 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '8.9664', 'font-family': F['f01']})
    S(x13, 't0010', x='116.247 122.72074 127.20394 132.18926 135.30956 137.3001 144.77808 150.75867 155.74399 160.22719 165.21251 170.19783 172.18837 177.17369', y='-571.88', n=14)
    x14 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '8.9664', 'font-family': F['f01']})
    S(x14, 't0011', x='130.24901 135.23433 139.95066 144.25453 149.23986', y='-561.918', n=5)
    x15 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '8.9664', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x15, 't0012', x='154.71833', y='-561.918', n=1)
    x16 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '8.9664', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x16, 't0013', x='161.88248', y='-561.918', n=1)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 67.19023V74.41843'})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,93.463,183.93167)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,93.463,183.93167)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M-54.45763 107.96494H-89.29758C-90.39806 107.96494-91.29013 107.07285-91.29013 105.97238V97.23726C-91.29013 96.13678-90.39806 95.2447-89.29758 95.2447H-54.45763C-53.35716 95.2447-52.46507 96.13678-52.46507 97.23726V105.97238C-52.46507 107.07285-53.35716 107.96494-54.45763 107.96494ZM-91.29013 95.2447', 'fill': P['c04']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M-54.45763 107.96494H-89.29758C-90.39806 107.96494-91.29013 107.07285-91.29013 105.97238V97.23726C-91.29013 96.13678-90.39806 95.2447-89.29758 95.2447H-54.45763C-53.35716 95.2447-52.46507 96.13678-52.46507 97.23726V105.97238C-52.46507 107.07285-53.35716 107.96494-54.45763 107.96494ZM-91.29013 95.2447'})
    x17 = E(g3, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739999 723.46)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x17, 't0014', x='59.907', y='-566.804', n=1)
    x18 = E(g3, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739999 723.46)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x18, 't0015', x='63.986677', y='-566.804', n=1)
    x19 = E(g3, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739999 723.46)', 'font-size': '4.9813', 'font-family': F['f02']})
    S(x19, 't0016', x='70.976', y='-569.81', n=1)
    x20 = E(g3, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739999 723.46)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x20, 't0017', x='73.675868', y='-569.81', n=1)
    x21 = E(g3, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739999 723.46)', 'font-size': '4.9813', 'font-family': F['f02']})
    S(x21, 't0018', x='76.06689', y='-569.81', n=1)
    x22 = E(g3, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739999 723.46)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x22, 't0019', x='79.263', y='-566.804', n=1)
    x23 = E(g3, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739999 723.46)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x23, 't0020', x='83.345', y='-569.81', n=1)
    x24 = E(g3, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739999 723.46)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x24, 't0021', x='83.345', y='-564.811', n=1)
    x25 = E(g3, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739999 723.46)', 'font-size': '4.9813', 'font-family': F['f02']})
    S(x25, 't0022', x='85.73602 90.8568', y='-564.811', n=2)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M35.9562 153.42617H-35.9562C-37.05669 153.42617-37.94876 152.53408-37.94876 151.43361V138.41046C-37.94876 137.31-37.05669 136.41791-35.9562 136.41791H35.9562C37.05669 136.41791 37.94876 137.31 37.94876 138.41046V151.43361C37.94876 152.53408 37.05669 153.42617 35.9562 153.42617ZM-37.94876 136.41791', 'fill': P['c14']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c15'], 'd': 'M35.9562 153.42617H-35.9562C-37.05669 153.42617-37.94876 152.53408-37.94876 151.43361V138.41046C-37.94876 137.31-37.05669 136.41791-35.9562 136.41791H35.9562C37.05669 136.41791 37.94876 137.31 37.94876 138.41046V151.43361C37.94876 152.53408 37.05669 153.42617 35.9562 153.42617ZM-37.94876 136.41791'})
    x26 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739995 723.46)', 'font-size': '8.9664', 'font-family': F['f01']})
    S(x26, 't0023', x='114.575 122.04401 127.02933 129.01987 131.51253 133.50307 136.48888 138.47942 143.19574 147.45478 152.4401 156.9233 162.40177 167.38709 171.87029 173.86083 178.84615', y='-609.33', n=17)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 124.68086V131.90904'})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,93.463,126.44104)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,93.463,126.44104)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M32.02354 182.56996H-32.02354C-33.12401 182.56996-34.0161 181.67787-34.0161 180.57741V167.55426C-34.0161 166.4538-33.12401 165.5617-32.02354 165.5617H32.02354C33.12401 165.5617 34.0161 166.4538 34.0161 167.55426V180.57741C34.0161 181.67787 33.12401 182.56996 32.02354 182.56996ZM-34.0161 165.5617', 'fill': P['c02']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M32.02354 182.56996H-32.02354C-33.12401 182.56996-34.0161 181.67787-34.0161 180.57741V167.55426C-34.0161 166.4538-33.12401 165.5617-32.02354 165.5617H32.02354C33.12401 165.5617 34.0161 166.4538 34.0161 167.55426V180.57741C34.0161 181.67787 33.12401 182.56996 32.02354 182.56996ZM-34.0161 165.5617'})
    x27 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '8.9664', 'font-family': F['f01']})
    S(x27, 't0024', x='127.146 132.13132 136.84764 141.15152 146.13684 149.12265 155.59639 160.58171 163.79169', y='-639.359', n=9)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M32.02354 208.87934H-32.02354C-33.12401 208.87934-34.0161 207.98726-34.0161 206.88678V193.86365C-34.0161 192.76319-33.12401 191.8711-32.02354 191.8711H32.02354C33.12401 191.8711 34.0161 192.76319 34.0161 193.86365V206.88678C34.0161 207.98726 33.12401 208.87934 32.02354 208.87934ZM-34.0161 191.8711', 'fill': P['c02']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M32.02354 208.87934H-32.02354C-33.12401 208.87934-34.0161 207.98726-34.0161 206.88678V193.86365C-34.0161 192.76319-33.12401 191.8711-32.02354 191.8711H32.02354C33.12401 191.8711 34.0161 192.76319 34.0161 193.86365V206.88678C34.0161 207.98726 33.12401 208.87934 32.02354 208.87934ZM-34.0161 191.8711'})
    x28 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '8.9664', 'font-family': F['f01']})
    S(x28, 't0025', x='129.271 135.25159 138.2374 143.22272 145.21326 150.19858 154.68178 157.17444 159.16498 164.1503', y='-665.643', n=10)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M32.02354 235.20928H-32.02354C-33.12401 235.20928-34.0161 234.31719-34.0161 233.21672V220.17304C-34.0161 219.07256-33.12401 218.18048-32.02354 218.18048H32.02354C33.12401 218.18048 34.0161 219.07256 34.0161 220.17304V233.21672C34.0161 234.31719 33.12401 235.20928 32.02354 235.20928ZM-34.0161 218.18048', 'fill': P['c06']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M32.02354 235.20928H-32.02354C-33.12401 235.20928-34.0161 234.31719-34.0161 233.21672V220.17304C-34.0161 219.07256-33.12401 218.18048-32.02354 218.18048H32.02354C33.12401 218.18048 34.0161 219.07256 34.0161 220.17304V233.21672C34.0161 234.31719 33.12401 235.20928 32.02354 235.20928ZM-34.0161 218.18048'})
    x29 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '8.9664', 'font-family': F['f01']})
    S(x29, 't0026', x='130.495 137.47086 142.45618 144.94884 149.93416 154.91948', y='-690.943', n=6)
    x30 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '8.9664', 'font-family': F['f02']})
    S(x30, 't0027', x='161.60399', y='-693.234', n=1)
    x31 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '8.9664', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x31, 't0028', x='159.90499', y='-690.943', n=1)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 153.82466V161.05286'})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,93.463,97.29724)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,93.463,97.29724)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 182.96846V187.36223'})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,93.463,70.987857)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,93.463,70.987857)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 209.27785V213.67162'})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,93.463,44.678468)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,93.463,44.678468)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.98883,2.98883', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M-34.4146 58.2876H-45.75314V142.08719H-41.41118'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,50.33362,113.79782)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z', 'fill': P['c01']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,50.33362,113.79782)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.98883,2.98883', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M-36.67499 101.60481H-48.01353V147.75688H-41.41118'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,50.33362,108.12813)', 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z', 'fill': P['c01']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,50.33362,108.12813)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M4.21463 0 .64343 1.34572 1.8178 0 .64343-1.34572Z'})
    x32 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '8.9664', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x32, 't0029', x='104.135 107.12081 112.10613 117.5846 124.56046 129.54578 134.5311 138.01903 143.00435 145.49701 150.48233 156.95607 160.26468 165.16034 170.63881 173.13147 176.11728 181.1026 186.08792 189.07373 194.5522 198.04013', y='-714.975', n=22)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M175.175 67.35979H147.97846C146.87798 67.35979 145.9859 66.46771 145.9859 65.36723V48.01999C145.9859 46.91951 146.87798 46.02744 147.97846 46.02744H175.175C176.27548 46.02744 177.16756 46.91951 177.16756 48.01999V65.36723C177.16756 66.46771 176.27548 67.35979 175.175 67.35979ZM145.9859 46.02744', 'fill': P['c16']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M175.175 67.35979H147.97846C146.87798 67.35979 145.9859 66.46771 145.9859 65.36723V48.01999C145.9859 46.91951 146.87798 46.02744 147.97846 46.02744H175.175C176.27548 46.02744 177.16756 46.91951 177.16756 48.01999V65.36723C177.16756 66.46771 176.27548 67.35979 175.175 67.35979ZM145.9859 46.02744'})
    x33 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '6.9738', 'font-family': F['f03']})
    S(x33, 't0030', x='302.838 307.09904 310.1954 312.13414 315.62104', y='-526.857', n=5)
    x34 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '6.9738', 'font-family': F['f02']})
    S(x34, 't0031', x='304.88304', y='-518.887', n=1)
    x35 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x35, 't0032', x='304.40184', y='-518.887', n=1)
    x36 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x36, 't0033', x='308.91304 311.72248 314.0039', y='-517.89108', n=3)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M223.00374 66.37735H190.89717C189.79669 66.37735 188.90462 65.48526 188.90462 64.3848V49.00243C188.90462 47.90196 189.79669 47.00987 190.89717 47.00987H223.00374C224.10422 47.00987 224.99629 47.90196 224.99629 49.00243V64.3848C224.99629 65.48526 224.10422 66.37735 223.00374 66.37735ZM188.90462 47.00987', 'fill': P['c17']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M223.00374 66.37735H190.89717C189.79669 66.37735 188.90462 65.48526 188.90462 64.3848V49.00243C188.90462 47.90196 189.79669 47.00987 190.89717 47.00987H223.00374C224.10422 47.00987 224.99629 47.90196 224.99629 49.00243V64.3848C224.99629 65.48526 224.10422 66.37735 223.00374 66.37735ZM188.90462 47.00987'})
    x37 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.73997 723.46)', 'font-size': '6.9738', 'font-family': F['f03']})
    S(x37, 't0034', x='341.426 345.30345 347.24217 350.72908 354.21598 356.92878 360.41569 362.3544 365.8413 368.93769', y='-525.875', n=10)
    x38 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.73997 723.46)', 'font-size': '6.9738', 'font-family': F['f03']})
    S(x38, 't0035', x='352.082 355.95945', y='-517.905', n=2)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M266.1217 66.32858H238.92516C237.82468 66.32858 236.9326 65.4365 236.9326 64.33603V49.0512C236.9326 47.95073 237.82468 47.05864 238.92516 47.05864H266.1217C267.22218 47.05864 268.11427 47.95073 268.11427 49.0512V64.33603C268.11427 65.4365 267.22218 66.32858 266.1217 66.32858ZM236.9326 47.05864', 'fill': P['c18']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c19'], 'd': 'M266.1217 66.32858H238.92516C237.82468 66.32858 236.9326 65.4365 236.9326 64.33603V49.0512C236.9326 47.95073 237.82468 47.05864 238.92516 47.05864H266.1217C267.22218 47.05864 268.11427 47.95073 268.11427 49.0512V64.33603C268.11427 65.4365 267.22218 66.32858 266.1217 66.32858ZM236.9326 47.05864'})
    x39 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.45999)', 'font-size': '6.9738', 'font-family': F['f03']})
    S(x39, 't0036', x='391.266 395.14344 398.2398 401.33619 403.2749 406.7618 409.08409', y='-525.924', n=7)
    x40 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.45999)', 'font-size': '6.9738', 'font-family': F['f03']})
    S(x40, 't0037', x='398.044 400.36628', y='-517.95407', n=2)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M309.2397 67.35979H282.04313C280.94264 67.35979 280.05058 66.46771 280.05058 65.36723V48.01999C280.05058 46.91951 280.94264 46.02744 282.04313 46.02744H309.2397C310.34016 46.02744 311.2322 46.91951 311.2322 48.01999V65.36723C311.2322 66.46771 310.34016 67.35979 309.2397 67.35979ZM280.05058 46.02744', 'fill': P['c20']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M309.2397 67.35979H282.04313C280.94264 67.35979 280.05058 66.46771 280.05058 65.36723V48.01999C280.05058 46.91951 280.94264 46.02744 282.04313 46.02744H309.2397C310.34016 46.02744 311.2322 46.91951 311.2322 48.01999V65.36723C311.2322 66.46771 310.34016 67.35979 309.2397 67.35979ZM280.05058 46.02744'})
    x41 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.73997 723.46)', 'font-size': '6.9738', 'font-family': F['f03']})
    S(x41, 't0038', x='437.093 443.2927 446.38908 449.10188', y='-526.857', n=4)
    x42 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.73997 723.46)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x42, 't0039', x='437.18199', y='-518.887', n=1)
    x43 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.73997 723.46)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x43, 't0040', x='444.25199 447.06144 449.34288', y='-517.89108', n=3)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M141.73404 18.00453V27.35052C141.73404 27.90076 142.18009 28.3468 142.73032 28.3468H163.41529C163.96552 28.3468 164.41156 27.90076 164.41156 27.35052V18.00453C164.41156 17.4543 163.96552 17.00826 163.41529 17.00826H142.73032C142.18009 17.00826 141.73404 17.4543 141.73404 18.00453ZM164.41156 28.3468', 'fill': P['c16']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'd': 'M141.73404 18.00453V27.35052C141.73404 27.90076 142.18009 28.3468 142.73032 28.3468H163.41529C163.96552 28.3468 164.41156 27.90076 164.41156 27.35052V18.00453C164.41156 17.4543 163.96552 17.00826 163.41529 17.00826H142.73032C142.18009 17.00826 141.73404 17.4543 141.73404 18.00453ZM164.41156 28.3468'})
    x44 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '5.9776', 'font-family': F['f02']})
    S(x44, 't0041', x='300.641', y='-488.234', n=1)
    x45 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '5.9776', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x45, 't0042', x='300.1867', y='-488.234', n=1)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M164.41156 18.00453V27.35052C164.41156 27.90076 164.8576 28.3468 165.40784 28.3468H225.77819C226.32842 28.3468 226.77446 27.90076 226.77446 27.35052V18.00453C226.77446 17.4543 226.32842 17.00826 225.77819 17.00826H165.40784C164.8576 17.00826 164.41156 17.4543 164.41156 18.00453ZM226.77446 28.3468', 'fill': P['c17']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'd': 'M164.41156 18.00453V27.35052C164.41156 27.90076 164.8576 28.3468 165.40784 28.3468H225.77819C226.32842 28.3468 226.77446 27.90076 226.77446 27.35052V18.00453C226.77446 17.4543 226.32842 17.00826 225.77819 17.00826H165.40784C164.8576 17.00826 164.41156 17.4543 164.41156 18.00453ZM226.77446 28.3468'})
    x46 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x46, 't0043', x='339.203 342.927 346.651', y='-488.63', n=3)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M226.77446 18.00453V27.35052C226.77446 27.90076 227.2205 28.3468 227.77074 28.3468H288.14109C288.6913 28.3468 289.13734 27.90076 289.13734 27.35052V18.00453C289.13734 17.4543 288.6913 17.00826 288.14109 17.00826H227.77074C227.2205 17.00826 226.77446 17.4543 226.77446 18.00453ZM289.13734 28.3468', 'fill': P['c18']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '1.19553', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c19'], 'd': 'M226.77446 18.00453V27.35052C226.77446 27.90076 227.2205 28.3468 227.77074 28.3468H288.14109C288.6913 28.3468 289.13734 27.90076 289.13734 27.35052V18.00453C289.13734 17.4543 288.6913 17.00826 288.14109 17.00826H227.77074C227.2205 17.00826 226.77446 17.4543 226.77446 18.00453ZM289.13734 28.3468'})
    x47 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '6.9738', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x47, 't0044', x='401.565 405.289 409.013', y='-488.63', n=3)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M289.13734 18.00453V27.35052C289.13734 27.90076 289.5834 28.3468 290.1336 28.3468H310.8186C311.36885 28.3468 311.81489 27.90076 311.81489 27.35052V18.00453C311.81489 17.4543 311.36885 17.00826 310.8186 17.00826H290.1336C289.5834 17.00826 289.13734 17.4543 289.13734 18.00453ZM311.81489 28.3468', 'fill': P['c20']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'd': 'M289.13734 18.00453V27.35052C289.13734 27.90076 289.5834 28.3468 290.1336 28.3468H310.8186C311.36885 28.3468 311.81489 27.90076 311.81489 27.35052V18.00453C311.81489 17.4543 311.36885 17.00826 310.8186 17.00826H290.1336C289.5834 17.00826 289.13734 17.4543 289.13734 18.00453ZM311.81489 28.3468'})
    x48 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '5.9776', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x48, 't0045', x='446.406', y='-488.966', n=1)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M161.57672 45.82819V40.1589H153.07259V32.45715'})
    E(g3, 'path', {'transform': 'matrix(0,1,1,0,246.53559,220.96277)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(0,1,1,0,246.53559,220.96277)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M206.95046 46.81062V36.88907H195.59279V32.45715'})
    E(g3, 'path', {'transform': 'matrix(0,1,1,0,289.0558,220.96277)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(0,1,1,0,289.0558,220.96277)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M252.52344 46.66014V36.73859H257.95567V32.45715'})
    E(g3, 'path', {'transform': 'matrix(0,1,1,0,351.41865,220.96277)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(0,1,1,0,351.41865,220.96277)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M295.6414 45.82819V40.1589H300.4759V32.45715'})
    E(g3, 'path', {'transform': 'matrix(0,1,1,0,393.9389,220.96277)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(0,1,1,0,393.9389,220.96277)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    x49 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.73997 723.46)', 'font-size': '6.9738', 'font-family': F['f04']})
    S(x49, 't0046', x='353.538', y='-468.928', n=1)
    x50 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.73997 723.46)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x50, 't0047', x='358.574', y='-471.935', n=1)
    x51 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.73997 723.46)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x51, 't0048', x='363.97377', y='-471.935', n=1)
    x52 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.73997 723.46)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x52, 't0049', x='369.3685', y='-471.935', n=1)
    x53 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.73997 723.46)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x53, 't0050', x='374.3747', y='-471.935', n=1)
    x54 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.73997 723.46)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x54, 't0051', x='379.76945', y='-471.935', n=1)
    x55 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.73997 723.46)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x55, 't0052', x='384.955', y='-471.935', n=1)
    x56 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.73997 723.46)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x56, 't0053', x='390.34974', y='-471.935', n=1)
    x57 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.73997 723.46)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x57, 't0054', x='394.043', y='-470.938', n=1)
    x58 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739988 723.46)', 'font-size': '8.9664', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x58, 't0055', x='216.303 219.2888 224.76728 230.24575 236.22634 244.19747 249.67594 254.66126 260.05009 265.52857 268.0212 273.4997 281.47084 287.94459 292.9299 295.9157 300.90104 303.39369 305.88633', y='-551.948', n=19)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M127.89156 178.58498H98.8829C97.78242 178.58498 96.89035 177.69289 96.89035 176.59243V163.56928C96.89035 162.46881 97.78242 161.57672 98.8829 161.57672H127.89156C128.99204 161.57672 129.88411 162.46881 129.88411 163.56928V176.59243C129.88411 177.69289 128.99204 178.58498 127.89156 178.58498ZM96.89035 161.57672', 'fill': P['c02']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M127.89156 178.58498H98.8829C97.78242 178.58498 96.89035 177.69289 96.89035 176.59243V163.56928C96.89035 162.46881 97.78242 161.57672 98.8829 161.57672H127.89156C128.99204 161.57672 129.88411 162.46881 129.88411 163.56928V176.59243C129.88411 177.69289 128.99204 178.58498 127.89156 178.58498ZM96.89035 161.57672'})
    x59 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '8.9664', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x59, 't0056', x='249.413', y='-633.508', n=1)
    x60 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '5.9776', 'font-family': F['f02']})
    S(x60, 't0057', x='257.701', y='-637.317', n=1)
    x61 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '5.9776', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x61, 't0058', x='260.58219', y='-637.317', n=1)
    x62 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '5.9776', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x62, 't0059', x='262.98518', y='-637.317', n=1)
    x63 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '5.9776', 'font-family': F['f02']})
    S(x63, 't0060', x='268.7416 272.39393', y='-637.317', n=2)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M183.67913 213.78067H156.48258C155.38211 213.78067 154.49002 212.8886 154.49002 211.78812V196.40575C154.49002 195.30529 155.38211 194.4132 156.48258 194.4132H183.67913C184.7796 194.4132 185.67168 195.30529 185.67168 196.40575V211.78812C185.67168 212.8886 184.7796 213.78067 183.67913 213.78067ZM154.49002 194.4132', 'fill': P['c22']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M183.67913 213.78067H156.48258C155.38211 213.78067 154.49002 212.8886 154.49002 211.78812V196.40575C154.49002 195.30529 155.38211 194.4132 156.48258 194.4132H183.67913C184.7796 194.4132 185.67168 195.30529 185.67168 196.40575V211.78812C185.67168 212.8886 184.7796 213.78067 183.67913 213.78067ZM154.49002 194.4132'})
    x64 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '6.9738', 'font-family': F['f03']})
    S(x64, 't0061', x='312.043 316.0599 317.99864 323.42427', y='-673.276', n=4)
    x65 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '6.9738', 'font-family': F['f03']})
    S(x65, 't0062', x='311.147 317.3467 322.3818', y='-665.306', n=3)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M183.67913 145.69974H156.48258C155.38211 145.69974 154.49002 144.80765 154.49002 143.70719V128.42235C154.49002 127.32188 155.38211 126.4298 156.48258 126.4298H183.67913C184.7796 126.4298 185.67168 127.32188 185.67168 128.42235V143.70719C185.67168 144.80765 184.7796 145.69974 183.67913 145.69974ZM154.49002 126.4298', 'fill': P['c23']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M183.67913 145.69974H156.48258C155.38211 145.69974 154.49002 144.80765 154.49002 143.70719V128.42235C154.49002 127.32188 155.38211 126.4298 156.48258 126.4298H183.67913C184.7796 126.4298 185.67168 127.32188 185.67168 128.42235V143.70719C185.67168 144.80765 184.7796 145.69974 183.67913 145.69974ZM154.49002 126.4298'})
    x66 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '6.9738', 'font-family': F['f03']})
    S(x66, 't0063', x='313.277 317.15446 320.25083 323.3472', y='-605.294', n=4)
    x67 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '6.9738', 'font-family': F['f03']})
    S(x67, 't0064', x='311.147 317.3467 322.3818', y='-597.32406', n=3)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M248.87686 213.7319H221.6803C220.57984 213.7319 219.68775 212.83983 219.68775 211.73935V196.45452C219.68775 195.35405 220.57984 194.46196 221.6803 194.46196H248.87686C249.97733 194.46196 250.86942 195.35405 250.86942 196.45452V211.73935C250.86942 212.83983 249.97733 213.7319 248.87686 213.7319ZM219.68775 194.46196', 'fill': P['c23']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M248.87686 213.7319H221.6803C220.57984 213.7319 219.68775 212.83983 219.68775 211.73935V196.45452C219.68775 195.35405 220.57984 194.46196 221.6803 194.46196H248.87686C249.97733 194.46196 250.86942 195.35405 250.86942 196.45452V211.73935C250.86942 212.83983 249.97733 213.7319 248.87686 213.7319ZM219.68775 194.46196'})
    x68 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '6.9738', 'font-family': F['f03']})
    S(x68, 't0065', x='378.474 382.35145 385.4478 388.5442', y='-673.325', n=4)
    x69 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '6.9738', 'font-family': F['f03']})
    S(x69, 't0066', x='376.344 382.5437 387.5788', y='-665.35507', n=3)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M248.87686 145.7485H221.6803C220.57984 145.7485 219.68775 144.85642 219.68775 143.75595V128.37358C219.68775 127.27312 220.57984 126.38103 221.6803 126.38103H248.87686C249.97733 126.38103 250.86942 127.27312 250.86942 128.37358V143.75595C250.86942 144.85642 249.97733 145.7485 248.87686 145.7485ZM219.68775 126.38103', 'fill': P['c22']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M248.87686 145.7485H221.6803C220.57984 145.7485 219.68775 144.85642 219.68775 143.75595V128.37358C219.68775 127.27312 220.57984 126.38103 221.6803 126.38103H248.87686C249.97733 126.38103 250.86942 127.27312 250.86942 128.37358V143.75595C250.86942 144.85642 249.97733 145.7485 248.87686 145.7485ZM219.68775 126.38103'})
    x70 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '6.9738', 'font-family': F['f03']})
    S(x70, 't0067', x='377.24 381.2569 383.19563 388.62126', y='-605.245', n=4)
    x71 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '6.9738', 'font-family': F['f03']})
    S(x71, 't0068', x='376.344 382.5437 387.5788', y='-597.275', n=3)
    x72 = E(g3, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.740034 723.45999)', 'font-size': '5.9776', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x72, 't0069', x='340.584', y='-677.384', n=1)
    x73 = E(g3, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.740034 723.45999)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x73, 't0070', x='346.949', y='-676.039', n=1)
    x74 = E(g3, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.740034 723.46)', 'font-size': '5.9776', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x74, 't0071', x='340.584', y='-595.167', n=1)
    x75 = E(g3, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.740034 723.46)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x75, 't0072', x='346.949', y='-593.822', n=1)
    x76 = E(g3, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.45999)', 'font-size': '5.9776', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x76, 't0073', x='405.781', y='-677.384', n=1)
    x77 = E(g3, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.45999)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x77, 't0074', x='412.146 417.1572', y='-676.039', n=2)
    x78 = E(g3, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '5.9776', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x78, 't0075', x='405.781', y='-595.167', n=1)
    x79 = E(g3, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '4.9813', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x79, 't0076', x='412.146 417.33155', y='-593.822', n=2)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M308.98027 170.08086C308.98027 176.34316 303.9038 181.41962 297.6415 181.41962 291.37919 181.41962 286.30274 176.34316 286.30274 170.08086 286.30274 163.81855 291.37919 158.7421 297.6415 158.7421 303.9038 158.7421 308.98027 163.81855 308.98027 170.08086ZM297.6415 170.08086', 'fill': P['c24']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c15'], 'd': 'M308.98027 170.08086C308.98027 176.34316 303.9038 181.41962 297.6415 181.41962 291.37919 181.41962 286.30274 176.34316 286.30274 170.08086 286.30274 163.81855 291.37919 158.7421 297.6415 158.7421 303.9038 158.7421 308.98027 163.81855 308.98027 170.08086ZM297.6415 170.08086'})
    x80 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '8.9664', 'font-family': F['f01']})
    S(x80, 't0077', x='439.295 444.91697 449.40016', y='-635.412', n=3)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'd': 'M353.13978 178.58498H328.77809C327.6776 178.58498 326.78553 177.69289 326.78553 176.59243V163.56928C326.78553 162.46881 327.6776 161.57672 328.77809 161.57672H353.13978C354.24024 161.57672 355.13233 162.46881 355.13233 163.56928V176.59243C355.13233 177.69289 354.24024 178.58498 353.13978 178.58498ZM326.78553 161.57672', 'fill': P['c02']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M353.13978 178.58498H328.77809C327.6776 178.58498 326.78553 177.69289 326.78553 176.59243V163.56928C326.78553 162.46881 327.6776 161.57672 328.77809 161.57672H353.13978C354.24024 161.57672 355.13233 162.46881 355.13233 163.56928V176.59243C355.13233 177.69289 354.24024 178.58498 353.13978 178.58498ZM326.78553 161.57672'})
    x81 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '8.9664', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x81, 't0078', x='481.686', y='-633.508', n=1)
    x82 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '5.9776', 'font-family': F['f02']})
    S(x82, 't0079', x='489.974', y='-637.317', n=1)
    x83 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '5.9776', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x83, 't0080', x='492.8552', y='-637.317', n=1)
    x84 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '5.9776', 'font-family': F['f02']})
    S(x84, 't0081', x='495.25819', y='-637.317', n=1)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M130.28263 170.08086H138.78675V204.09694H150.18042'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,241.17833,51.78807)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,241.17833,51.78807)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M130.28263 170.08086H138.78675V136.06478H150.18042'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,241.17833,119.82024)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,241.17833,119.82024)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M185.87094 204.09694H215.37815'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,306.37608,51.78807)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,306.37608,51.78807)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M185.87094 136.06478H215.37815'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,306.37608,119.82024)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,306.37608,119.82024)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M251.06867 204.09694H297.6415V185.92847'})
    E(g3, 'path', {'transform': 'matrix(0,1,1,0,391.1045,67.491458)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(0,1,1,0,391.1045,67.491458)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M251.06867 136.06478H297.6415V154.23323'})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,391.1045,104.11685)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(0,-1,-1,-0,391.1045,104.11685)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.98883,2.98883', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c25'], 'd': 'M170.08086 194.21395V177.2057H271.73085V170.08086H281.79389'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,372.7918,85.80415)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c25']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,372.7918,85.80415)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c25'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.98883,2.98883', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c25'], 'd': 'M170.08086 145.89899V162.90724H271.73085V170.08086H281.79389'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,372.7918,85.80415)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c25']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,372.7918,85.80415)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c25'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M309.37876 170.08086H322.27668'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,413.2746,85.80415)', 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z', 'fill': P['c10']})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,413.2746,85.80415)', 'stroke-width': '.79701', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M5.44046 0 1.28699 1.5706 2.66432 0 1.28699-1.5706Z'})
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.98883,2.98883', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c26'], 'd': 'M186.86722 217.96503H153.2945C151.64379 217.96503 150.30567 216.6269 150.30567 214.9762V125.23427C150.30567 123.58356 151.64379 122.24544 153.2945 122.24544H186.86722C188.51792 122.24544 189.85605 123.58356 189.85605 125.23427V214.9762C189.85605 216.6269 188.51792 217.96503 186.86722 217.96503ZM150.30567 122.24544'})
    x85 = E(g3, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.46)', 'font-size': '6.9738', 'font-family': F['f03'], 'font-weight': 'bold'})
    S(x85, 't0082', x='294.703 298.58045 300.9027 304.38963 307.87654 312.71635 316.20326 320.68739 324.87864 328.36555 331.4619 334.94883 336.88755 338.82627 341.92265', y='-691.672', n=15)
    E(g3, 'path', {'transform': 'matrix(1,0,0,-1,93.463,255.88501)', 'stroke-width': '.3985', 'stroke-linecap': 'butt', 'stroke-dasharray': '2.98883,2.98883', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c26'], 'd': 'M252.06494 217.91626H218.49222C216.8415 217.91626 215.50339 216.57814 215.50339 214.92743V125.1855C215.50339 123.53479 216.8415 122.19667 218.49222 122.19667H252.06494C253.71566 122.19667 255.05377 123.53479 255.05377 125.1855V214.92743C255.05377 216.57814 253.71566 217.91626 252.06494 217.91626ZM215.50339 122.19667'})
    x86 = E(g3, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.74 723.45999)', 'font-size': '6.9738', 'font-family': F['f03'], 'font-weight': 'bold'})
    S(x86, 't0083', x='363.027 366.90446 369.2267 372.71363 376.20054 381.04035 384.52726 389.01139 394.04649 397.01734 400.50425 403.21705', y='-691.623', n=12)
    x87 = E(g3, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -55.739988 723.46)', 'font-size': '8.9664', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x87, 't0084', x='215.54 218.5258 223.51113 228.9896 235.46334 240.9418 246.42028 251.80908 254.30175 259.28706 262.27287 268.7466 273.73194 276.22459 278.71723 286.1952 292.17579 297.65428 302.6396 308.11808 313.59657 316.0892 321.5677', y='-710.507', n=23)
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
