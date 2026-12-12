"""Dựng lại hình neurips23-0080_fig2 dưới dạng SVG có thể chỉnh sửa.

Language Quantized AutoEncoders: Towards Unsupervised Text-Image Alignment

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
    'width': '450.24003',
    'height': '238.08002',
    'viewBox': '0 0 450.24003 238.08002',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#000000',
    'c02': '#ffffff',
    'c03': '#7f7f7f',
    'c04': '#ed7d31',
    'c05': '#d0cece',
    'c06': '#44546a',
    'c07': '#a5a5a5',
    'c08': '#ffc000',
    'c09': '#e7e6e6',
    'c10': '#00b0f0',
    'c11': '#7030a0',
    'c12': '#5b9bd5',
    'c13': '#c00000',
}
P = PALETTE

FONTS = {
    'f01': "'Nimbus Roman No9 L', 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: Nimbus Roman No9 L, sans-serif
    'f02': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAC+Calibri, Calibri, 'Segoe UI', sans-serif
    'f03': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAE+Calibri, Calibri, 'Segoe UI', sans-serif
    'f04': "AppleColorEmoji, 'Apple Color Emoji', Palatino, 'Palatino Linotype', 'TeX Gyre Pagella', P052, serif",  # PDF gốc: AAAAAG+AppleColorEmoji, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'LanguageQuantizedAutoEncoders:TowardsUnsupervisedText-ImageAlignment',
    't0002': 'RoBERTa',
    't0003': 'codebook',
    't0004': '[mask] token embed',
    't0005': 'quantization',
    't0006': 'Frozen ',
    't0007': 'RoBERTa',
    't0008': '❄',
    't0009': 'high ratio masking',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-75.9,745.88)', 'd': 'M75.9 507.8H526.14V745.88H75.9Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M138.0009 116.0108H875.8401V478.2623H138.0009Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M0 .00001206994H959.76V540H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M0 0H960V540H0Z'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M486.9795 279.5852H531.7839V290.02003H486.9795Z'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M486.9795 279.5852H531.7839V290.02003H486.9795Z'})
    g8 = E(g1, 'g', {'id': 'pattern_tile_7'})
    g9 = E(g8, 'g', {'transform': 'matrix(.08068875,0,0,.08068875,203.91979,141.17334)'})
    E(g9, 'image', {'id': 'image_8', 'width': '64', 'height': '64', 'xlink:href': IMG('img_19cfe9d932.png')})
    g10 = E(g1, 'pattern', {'id': 'pattern_7', 'patternUnits': 'userSpaceOnUse', 'patternContentUnits': 'userSpaceOnUse', 'x': '0', 'y': '0', 'width': '64', 'height': '64'})
    g11 = E(g10, 'g', {'transform': 'matrix(12.393301,0,0,-12.393301,-2527.2393,1813.6036)'})
    E(g11, 'use', {'x': '0', 'y': '0', 'xlink:href': '#pattern_tile_7'})
    g12 = E(g1, 'clipPath', {'id': 'clip_9'})
    E(g12, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M0 0H960V540H0Z'})
    g13 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g13, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M486.9795 248.2808H531.7839V258.7156H486.9795Z'})
    g14 = E(g1, 'clipPath', {'id': 'clip_11'})
    E(g14, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M486.9795 248.2808H531.7839V258.7156H486.9795Z'})
    g15 = E(g1, 'g', {'id': 'pattern_tile_12'})
    g16 = E(g15, 'g', {'transform': 'matrix(.08068875,0,0,.08068875,203.91979,161.82967)'})
    E(g16, 'use', {'xlink:href': '#image_8', 'x': '0', 'y': '0', 'width': '64', 'height': '64'})
    g17 = E(g1, 'pattern', {'id': 'pattern_12', 'patternUnits': 'userSpaceOnUse', 'patternContentUnits': 'userSpaceOnUse', 'x': '0', 'y': '0', 'width': '64', 'height': '64'})
    g18 = E(g17, 'g', {'transform': 'matrix(12.393301,0,0,-12.393301,-2527.2393,2069.6038)'})
    E(g18, 'use', {'x': '0', 'y': '0', 'xlink:href': '#pattern_tile_12'})
    g19 = E(g1, 'clipPath', {'id': 'clip_13'})
    E(g19, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M0 0H960V540H0Z'})
    g20 = E(g1, 'clipPath', {'id': 'clip_14'})
    E(g20, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M486.9795 237.846H531.7839V248.28079H486.9795Z'})
    g21 = E(g1, 'clipPath', {'id': 'clip_15'})
    E(g21, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M486.9795 237.846H531.7839V248.28079H486.9795Z'})
    g22 = E(g1, 'g', {'id': 'pattern_tile_16'})
    g23 = E(g22, 'g', {'transform': 'matrix(.08068875,0,0,.08068875,203.91979,166.99375)'})
    E(g23, 'use', {'xlink:href': '#image_8', 'x': '0', 'y': '0', 'width': '64', 'height': '64'})
    g24 = E(g1, 'pattern', {'id': 'pattern_16', 'patternUnits': 'userSpaceOnUse', 'patternContentUnits': 'userSpaceOnUse', 'x': '0', 'y': '0', 'width': '64', 'height': '64'})
    g25 = E(g24, 'g', {'transform': 'matrix(12.393301,0,0,-12.393301,-2527.2393,2133.6038)'})
    E(g25, 'use', {'x': '0', 'y': '0', 'xlink:href': '#pattern_tile_16'})
    g26 = E(g1, 'clipPath', {'id': 'clip_17'})
    E(g26, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M0 0H960V540H0Z'})
    g27 = E(g1, 'clipPath', {'id': 'clip_18'})
    E(g27, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M457.0039 379.115H467.43873V423.9194H457.0039Z'})
    g28 = E(g1, 'clipPath', {'id': 'clip_19'})
    E(g28, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M457.0039 379.115H467.43864V423.9194H457.0039Z'})
    g29 = E(g1, 'g', {'id': 'pattern_tile_20'})
    g30 = E(g29, 'g', {'transform': 'matrix(.08068875,0,0,.08068875,188.42754,53.383985)'})
    E(g30, 'use', {'xlink:href': '#image_8', 'x': '0', 'y': '0', 'width': '64', 'height': '64'})
    g31 = E(g1, 'pattern', {'id': 'pattern_20', 'patternUnits': 'userSpaceOnUse', 'patternContentUnits': 'userSpaceOnUse', 'x': '0', 'y': '0', 'width': '64', 'height': '64'})
    g32 = E(g31, 'g', {'transform': 'matrix(12.393301,0,0,-12.393301,-2335.2393,725.6038)'})
    E(g32, 'use', {'x': '0', 'y': '0', 'xlink:href': '#pattern_tile_20'})
    g33 = E(g1, 'clipPath', {'id': 'clip_21'})
    E(g33, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M0 0H960V540H0Z'})
    g34 = E(g1, 'mask', {'id': 'mask_22'})
    g35 = E(g34, 'g', {'transform': 'matrix(.12103313,0,0,.12103313,279.90736,213.31554)'})
    E(g35, 'image', {'id': 'image_23', 'width': '160', 'height': '160', 'xlink:href': IMG('img_98b19ea6be.png')})
    g36 = E(g1, 'clipPath', {'id': 'clip_25'})
    E(g36, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M168.7332 221.7398H253.1194V306.1261H168.7332Z'})
    g37 = E(g1, 'clipPath', {'id': 'clip_27'})
    E(g37, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M0 0H960V540H0Z'})
    g38 = E(g1, 'clipPath', {'id': 'clip_28'})
    E(g38, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M771.8554 221.8218H856.2417V306.2081H771.8554Z'})
    g39 = E(g1, 'clipPath', {'id': 'clip_29'})
    E(g39, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M0 0H960V540H0Z'})
    g40 = E(root, 'g', {})
    g41 = E(g40, 'g', {'clip-path': 'url(#clip_1)'})
    x42 = E(g41, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1 0 -0 1 -75.9 745.88)', 'font-size': '8.9664', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x42, 't0001', x='139.41 145.3906 149.8738 154.85912 159.34232 164.32764 168.81084 173.29404 179.51673 186.49259 191.4779 195.9611 200.94643 203.93224 206.4249 210.40598 214.38706 221.61399 227.6394 232.62473 235.61054 240.09374 246.07433 251.05965 255.04073 259.52394 264.50926 268.49034 272.4714 275.95933 281.7247 286.88038 291.27394 297.74769 302.2309 306.21199 311.1973 316.92683 323.40058 328.3859 331.8738 336.85914 341.84446 345.82554 349.71696 354.20014 356.69279 360.1807 364.16178 371.3887 376.54438 380.52546 385.00868 387.99449 390.9803 394.4682 401.93724 406.4204 410.90364 417.1263 423.60008 426.0927 428.58537 433.06855 438.05387 445.5229 449.50398 454.4893', y='-737.891', n=68)
    E(g41, 'path', {'transform': 'matrix(1,0,0,-1,-20.460003,11.476013)', 'stroke-width': '.996', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H486'})
    g43 = E(g41, 'g', {'clip-path': 'url(#clip_2)'})
    g44 = E(g43, 'g', {'clip-path': 'url(#clip_3)'})
    E(g44, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M0 .00001206994H959.76V540H0Z', 'fill': P['c02']})
    g45 = E(g43, 'g', {'clip-path': 'url(#clip_4)'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M0 .0000140816H960V540H0Z', 'fill': P['c02']})
    E(g45, 'path', {'transform': 'matrix(.000050827564,0,0,.000050827564,43.554109,32.578279)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 197586.8C0 88462.61 88462.51 0 197586.5 0H2957504C3066629 0 3155091 88462.61 3155091 197586.8V987906.2C3155091 1097030 3066629 1185493 2957504 1185493H197586.5C88462.51 1185493 0 1097030 0 987906.2Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M260.2068 379.0172H270.6416V423.82173H260.2068Z', 'fill': P['c04']})
    E(g45, 'path', {'transform': 'matrix(.000050827564,0,0,.000050827564,62.04106,56.081117)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M273.7721 379.0498H284.2068V423.8543H273.7721Z', 'fill': P['c06']})
    E(g45, 'path', {'transform': 'matrix(.000050827564,0,0,.000050827564,70.79759,56.06006)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M287.3372 379.0172H297.772V423.82173H287.3372Z', 'fill': P['c07']})
    E(g45, 'path', {'transform': 'matrix(.000050827564,0,0,.000050827564,79.554,56.081117)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M300.9024 379.0498H311.3371V423.8543H300.9024Z', 'fill': P['c08']})
    E(g45, 'path', {'transform': 'matrix(.000050827564,0,0,.000050827564,88.310489,56.06006)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M345.1309 406.5172H345.1409C347.9023 406.5172 350.1409 404.2787 350.1409 401.5172 350.1409 398.7558 347.9023 396.5172 345.1409 396.5172H345.1309C342.3694 396.5173 340.1309 398.7558 340.1309 401.5173 340.1309 404.2787 342.3694 406.5173 345.1309 406.5172ZM365.1409 406.5172H365.1509C367.9123 406.5172 370.1509 404.2786 370.1509 401.5172 370.1509 398.7558 367.9123 396.5172 365.1509 396.5172H365.1409C362.3794 396.5172 360.1409 398.7558 360.1409 401.5172 360.1409 404.2786 362.3794 406.5172 365.1409 406.5172ZM385.1509 406.5172H385.1609C387.9223 406.5172 390.1609 404.2786 390.1609 401.5172 390.1609 398.7557 387.9223 396.5172 385.1609 396.5172H385.1509C382.3894 396.5172 380.1509 398.7558 380.1509 401.5172 380.1509 404.2786 382.3894 406.5172 385.1509 406.5172Z', 'fill': P['c09']})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M314.9894 379.115H325.4241V423.9194H314.9894Z', 'fill': P['c10']})
    E(g45, 'path', {'transform': 'matrix(.000050827564,0,0,.000050827564,97.40379,56.018037)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M412.8158 378.6585H423.2505V423.46293H412.8158Z', 'fill': P['c11']})
    E(g45, 'path', {'transform': 'matrix(.000050827564,0,0,.000050827564,160.55171,56.312715)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M426.3809 378.6911H436.8157V423.4955H426.3809Z', 'fill': P['c12']})
    E(g45, 'path', {'transform': 'matrix(.000050827564,0,0,.000050827564,169.30809,56.291658)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M440.4679 378.7563H450.9026V423.5607H440.4679Z', 'fill': P['c13']})
    E(g45, 'path', {'transform': 'matrix(.000050827564,0,0,.000050827564,178.40142,56.249574)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M358.1874 340.1065H360.5352V360.3892H365.2309V340.1065H367.5787L362.8831 335.4109Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g45, 'path', {'transform': 'matrix(.000050827564,0,0,.000050827564,125.28853,97.027439)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 257590.2H29817.59V0H89452.41V257590.2H119270L59635.17 317225Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M345.1309 356.9725H342.783V336.6898H338.0874V356.9725H335.7395L340.4352 361.6681Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g45, 'path', {'transform': 'matrix(-.000050827564,-0,0,-.000050827564,116.86041,112.32564)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 257590.2H29817.59V0H89452.41V257590.2H119270L59635.17 317225Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M292.713 290.0199H337.51744V300.4546H292.713Z', 'fill': P['c09']})
    E(g45, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,83.024158,142.4515)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M292.713 279.5851H337.51744V290.0198H292.713Z', 'fill': P['c09']})
    E(g45, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,83.024158,149.18727)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M292.713 269.1503H337.51744V279.585H292.713Z', 'fill': P['c09']})
    E(g45, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,83.024158,155.92305)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M292.713 258.7155H337.51744V269.1502H292.713Z', 'fill': P['c09']})
    E(g45, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,83.024158,162.6588)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M292.7131 249.0879H337.51753V259.5227H292.7131Z', 'fill': P['c09']})
    E(g45, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,83.0242,168.87352)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M292.713 238.703H337.51744V249.1378H292.713Z', 'fill': P['c09']})
    E(g45, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,83.024158,175.57709)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M292.713 228.2682H337.51744V238.703H292.713Z', 'fill': P['c09']})
    E(g45, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,83.024158,182.31285)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M378.6608 290.0199H423.4652V300.4546H378.6608Z', 'fill': P['c12']})
    E(g45, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,138.5043,142.4515)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M378.6608 279.5851H423.4652V290.0198H378.6608Z', 'fill': P['c10']})
    E(g45, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,138.5043,149.18727)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M378.6608 269.1503H423.4652V279.585H378.6608Z', 'fill': P['c08']})
    E(g45, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,138.5043,155.92305)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M378.6608 258.7155H423.4652V269.1502H378.6608Z', 'fill': P['c04']})
    E(g45, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,138.5043,162.6588)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M378.6608 248.2807H423.4652V258.7154H378.6608Z', 'fill': P['c11']})
    E(g45, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,138.5043,169.39458)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M378.6608 237.8459H423.4652V248.28061H378.6608Z', 'fill': P['c12']})
    E(g45, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,138.5043,176.13036)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M378.6608 227.4111H423.4652V237.8458H378.6608Z', 'fill': P['c04']})
    E(g45, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,138.5043,182.86612)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    x46 = E(g45, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1549224 0 -0 .1549224 79.797168 397.82814)', 'font-size': '75', 'font-family': F['f02']})
    S(x46, 't0002', x='0 39.060007 78.645008 119.28001 155.71501 195.82503 226.56003', y='-2250', n=7)
    x47 = E(g45, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1549224 0 -0 .1549224 123.12697 397.82814)', 'font-size': '75', 'font-family': F['f02']})
    S(x47, 't0003', x='0 31.2525 70.83 110.40751 147.88501 187.46251 227.04001 266.6175', y='-2250', n=8)
    E(g45, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M486.9795 290.0201H531.7839V300.4548H486.9795Z', 'fill': P['c12']})
    E(g45, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,208.4251,142.45137)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    g48 = E(g43, 'g', {'clip-path': 'url(#clip_5)'})
    g49 = E(g48, 'g', {'clip-path': 'url(#clip_6)'})
    E(g49, 'rect', {'transform': 'matrix(.08068875,0,0,-.08068875,203.91979,146.33742)', 'fill': 'url(#pattern_7)', 'x': '55.835695', 'y': '-35.31836', 'width': '358.4353', 'height': '83.478519'})
    g50 = E(g43, 'g', {'clip-path': 'url(#clip_9)'})
    E(g50, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,208.4251,149.18721)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g50, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M486.9795 269.1504H531.7839V279.5852H486.9795Z', 'fill': P['c08']})
    E(g50, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,208.4251,155.92299)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g50, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M486.9795 258.7156H531.7839V269.15043H486.9795Z', 'fill': P['c04']})
    E(g50, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,208.4251,162.65876)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    g51 = E(g43, 'g', {'clip-path': 'url(#clip_10)'})
    g52 = E(g51, 'g', {'clip-path': 'url(#clip_11)'})
    E(g52, 'rect', {'transform': 'matrix(.08068875,0,0,-.08068875,203.91979,166.99375)', 'fill': 'url(#pattern_12)', 'x': '55.835695', 'y': '-29.753418', 'width': '358.4353', 'height': '83.47827'})
    g53 = E(g43, 'g', {'clip-path': 'url(#clip_13)'})
    E(g53, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,208.4251,169.39452)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    g54 = E(g43, 'g', {'clip-path': 'url(#clip_14)'})
    g55 = E(g54, 'g', {'clip-path': 'url(#clip_15)'})
    E(g55, 'rect', {'transform': 'matrix(.08068875,0,0,-.08068875,203.91979,172.15782)', 'fill': 'url(#pattern_16)', 'x': '55.835695', 'y': '-49.231935', 'width': '358.4353', 'height': '83.478519'})
    g56 = E(g43, 'g', {'clip-path': 'url(#clip_17)'})
    E(g56, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,208.4251,176.1303)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g56, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M486.9795 227.4112H531.7839V237.846H486.9795Z', 'fill': P['c04']})
    E(g56, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,208.4251,182.86606)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    g57 = E(g43, 'g', {'clip-path': 'url(#clip_18)'})
    g58 = E(g57, 'g', {'clip-path': 'url(#clip_19)'})
    E(g58, 'rect', {'transform': 'matrix(.08068875,0,0,-.08068875,188.42754,58.548067)', 'fill': 'url(#pattern_20)', 'x': '8.03125', 'y': '-327.08003', 'width': '83.47778', 'height': '358.4355'})
    g59 = E(g43, 'g', {'clip-path': 'url(#clip_21)'})
    E(g59, 'path', {'transform': 'matrix(.000050827564,0,0,.000050827564,189.07558,56.018037)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H132521V569016H0Z'})
    x60 = E(g59, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1549224 0 -0 .1549224 217.56978 414.09498)', 'font-size': '75', 'font-family': F['f02']})
    S(x60, 't0004', x='0 22.920002 82.815 118.78501 147.93003 181.80004 204.72003 221.94004 246.21004 285.78004 317.25004 354.72004 394.29005 411.51005 448.98005 508.87507 548.44509 585.91506', y='-2250', n=18)
    E(g59, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M684.6776 290.02H729.482V300.45469H684.6776Z', 'fill': P['c12']})
    E(g59, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,336.0412,142.45145)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g59, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M684.6776 279.5852H729.482V290.0199H684.6776Z', 'fill': P['c10']})
    E(g59, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,336.0412,149.18721)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g59, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M684.6776 269.1504H729.482V279.58509H684.6776Z', 'fill': P['c08']})
    E(g59, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,336.0412,155.92299)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g59, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M684.6776 258.7156H729.482V269.1503H684.6776Z', 'fill': P['c04']})
    E(g59, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,336.0412,162.65876)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g59, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M684.6776 248.2808H729.482V258.7155H684.6776Z', 'fill': P['c11']})
    E(g59, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,336.0412,169.39452)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g59, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M684.6776 237.846H729.482V248.2807H684.6776Z', 'fill': P['c12']})
    E(g59, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,336.0412,176.1303)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g59, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M684.6776 227.4111H729.482V237.8459H684.6776Z', 'fill': P['c04']})
    E(g59, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,336.0412,182.86612)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
    E(g59, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M493.9313 405.7634 491.4451 405.7268 489.0223 405.6225 486.7532 405.4603 484.7167 405.2495 483.7987 405.1273 482.9673 404.996 482.2247 404.8551 481.5741 404.7032 481.0116 404.5348 480.5122 404.3275 479.9906 403.9727 479.7981 403.5879 479.722 403.4359 480.0539 403.8152 479.8322 403.6645 480.0113 403.7612 479.6538 403.6128 479.7503 403.6472 479.2665 403.5024 479.3261 403.5182 478.7259 403.3781 478.7667 403.3868 478.0597 403.2526 478.0901 403.2579 477.286 403.1309 477.3101 403.1344 476.4186 403.0157 476.4476 403.0192 474.4415 402.8115 474.4895 402.8153 472.3804 402.6993 472.4902 400.7023 474.6234 400.8197 476.6681 401.0313 477.5861 401.1535 478.4174 401.2848 479.1601 401.4257 479.8107 401.5776 480.3731 401.746 480.8725 401.9533 481.3941 402.3081 481.5867 402.6929 481.6627 402.8449 481.3309 402.4656 481.5525 402.6163 481.3734 402.5196 481.731 402.668 481.6344 402.6336 482.1182 402.7784 482.0586 402.7626 482.6589 402.9027 482.618 402.894 483.325 403.0281 483.2946 403.0229 484.0987 403.1499 484.0747 403.1464 484.9661 403.2651 484.9371 403.2616 486.9433 403.4693 486.9116 403.4665 489.1508 403.6266 489.1225 403.625 491.5169 403.728 491.4887 403.7272 493.9608 403.7637ZM473.3245 404.7355 467.4387 401.5172 473.5447 398.7395Z', 'fill': P['c05']})
    x61 = E(g59, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1549224 0 -0 .1549224 93.993228 473.43025)', 'font-size': '75', 'font-family': F['f02']})
    S(x61, 't0005', x='0 39.585004 79.170009 115.08001 153.615 195.3 223.41 258.795 300.48005 340.06504', y='-2250', n=-1)
    E(g59, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M533.478 261.8902 565.4507 262.3726 565.4055 265.3722 533.4328 264.8898ZM563.9961 259.3503 572.9272 263.9855 563.8604 268.3492Z', 'fill': P['c05']})
    E(g59, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M585.9219 145.6671C578.7451 145.6671 572.9272 151.485 572.9272 158.6617V370.3951C572.9272 377.5718 578.7451 383.3897 585.9219 383.3897H637.8986C645.0754 383.3897 650.8933 377.5718 650.8933 370.3951V158.6617C650.8933 151.485 645.0754 145.6671 637.8986 145.6671Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g59, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,263.9052,235.63269)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 165032.6C0 73887.6 73887.51 0 165032.4 0H2854046C2945190 0 3019078 73887.6 3019078 165032.6V825136.4C3019078 916281.4 2945190 990169 2854046 990169H165032.4C73887.51 990169 0 916281.4 0 825136.4Z'})
    x62 = E(g59, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 -.1549224 .1549224 0 642.5503 208.66786)', 'font-size': '100', 'font-family': F['f03']})
    S(x62, 't0006', x='0 45.83 79.16 130.69 168.22 218.25002 270.88005', y='-2250', n=7)
    x63 = E(g59, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 -.1549224 .1549224 0 642.5503 163.27559)', 'font-size': '100', 'font-family': F['f03']})
    S(x63, 't0007', x='0 52.080007 104.66001 158.84001 207.82 260.90003 302.08006', y='-2250', n=7)
    g64 = E(g59, 'g', {'mask': 'url(#mask_22)'})
    g65 = E(g64, 'g', {'transform': 'matrix(.12103313,0,0,.12103313,279.90736,213.31554)'})
    E(g65, 'image', {'id': 'image_24', 'width': '160', 'height': '160', 'xlink:href': IMG('img_01314bc5f8.jpg')})
    x66 = E(g59, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.1549224 0 -0 .1549224 279.90736 581.2562)', 'font-size': '125', 'font-family': F['f04']})
    S(x66, 't0008', x='0', y='-2250', n=1)
    E(g59, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M650.8956 265.4854 677.18 265.4446 677.1753 262.4446 650.891 262.4854ZM675.6846 268.4469 684.6776 263.9329 675.6706 259.4469Z', 'fill': P['c05']})
    E(g59, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M461.0527 234.3046H458.7049V214.0219H454.0092V234.3046H451.6614L456.3571 239.0003Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g59, 'path', {'transform': 'matrix(-.000050827564,-0,0,-.000050827564,191.6891,191.50899)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 257590.2H29817.59V0H89452.41V257590.2H119270L59635.17 317225Z'})
    x67 = E(g59, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.1549224 0 -0 .1549224 145.58768 555.3842)', 'font-size': '75', 'font-family': F['f02']})
    S(x67, 't0009', x='0 39.585004 56.745008 92.130008 131.71501 148.87502 173.38501 208.77002 250.45502 290.04 307.2 367.11003 403.02003 432.18003 466.065 483.225 522.81', y='-2250', n=-1)
    g68 = E(g43, 'g', {'clip-path': 'url(#clip_25)'})
    g69 = E(g68, 'g', {'transform': 'matrix(.21278204,0,0,.21278204,2.9939347,132.0548)'})
    E(g69, 'image', {'id': 'image_26', 'width': '256', 'height': '256', 'xlink:href': IMG('img_039f2d7e04.jpg')})
    g70 = E(g43, 'g', {'clip-path': 'url(#clip_27)'})
    E(g70, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M729.482 264.89H764.3554V261.89H729.482ZM762.8554 267.89 771.8554 263.3899 762.8554 258.89Z', 'fill': P['c05']})
    g71 = E(g43, 'g', {'clip-path': 'url(#clip_28)'})
    g72 = E(g71, 'g', {'transform': 'matrix(.21278204,0,0,.21278204,392.31538,132.00188)'})
    E(g72, 'use', {'xlink:href': '#image_26', 'x': '0', 'y': '0', 'width': '256', 'height': '256'})
    g73 = E(g43, 'g', {'clip-path': 'url(#clip_29)'})
    E(g73, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M337.5175 264.8901 371.1608 264.89V261.89L337.5175 261.8901ZM369.6608 267.89 378.6608 263.39 369.6608 258.89Z', 'fill': P['c05']})
    E(g73, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M251.5774 261.89 285.2209 262.0622 285.2055 265.0622 251.5621 264.89ZM283.7362 259.0546 292.7131 263.6006 283.6902 268.0545Z', 'fill': P['c05']})
    E(g73, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M423.478 261.8901 479.4926 262.3689 479.467 265.3688 423.4524 264.89ZM478.0183 259.3562 486.9795 263.933 477.9414 268.3559Z', 'fill': P['c05']})
    E(g73, 'path', {'transform': 'matrix(.64551,0,0,-.64551,-105.92503,329.66227)', 'd': 'M292.7131 259.9064H337.51753V270.3411H292.7131Z', 'fill': P['c09']})
    E(g73, 'path', {'transform': 'matrix(0,-.000050827564,.000050827564,0,83.0242,161.89008)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H132521V569016H0Z'})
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
