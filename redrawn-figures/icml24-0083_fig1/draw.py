"""Dựng lại hình icml24-0083_fig1 dưới dạng SVG có thể chỉnh sửa.

A Circuit Domain Generalization Framework for Efficient Logic Synthesis in Chip Design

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
    'width': '252.95999',
    'height': '134.88',
    'viewBox': '0 0 252.95999 134.88',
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
    'c03': '#8faadc',
    'c04': '#303030',
    'c05': '#f4b183',
    'c06': '#a9d18e',
    'c07': '#70ad47',
    'c08': '#172c51',
}
P = PALETTE

FONTS = {
    'f01': "ArialMT, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: LGHZVH+ArialMT, Helvetica, Arial, sans-serif
    'f02': "Arial-BoldMT, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: QYSDNX+Arial-BoldMT, Helvetica, Arial, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Y',
    't0002': 'N',
    't0003': 'Y',
    't0004': 'N',
    't0005': 'Input: ',
    't0006': 'Original Circuit',
    't0007': 'Node Index ',
    't0008': 'i',
    't0009': '=N[0]',
    't0010': 'i',
    't0011': '=|N|',
    't0012': '?',
    't0013': 'Transform Node N[',
    't0014': 'i',
    't0015': ']',
    't0016': 'Gain>0?',
    't0017': 'Update Circuit',
    't0018': 'i',
    't0019': '+=1',
    't0020': 'Out: ',
    't0021': 'Optimized Circuit',
    't0022': 'Extract Node Id Set N',
    't0023': 'Node Features ',
    't0024': 'E',
    't0025': 'xtraction',
    't0026': 'Node Pruning ',
    't0027': 'M',
    't0028': 'odel',
    't0029': 'Effective Node ',
    't0030': 'I',
    't0031': 'd ',
    't0032': 'S',
    't0033': 'et N',
    't0034': 'Our PruneXHeuristic',
    't0035': 'Get All Nodes',
    't0036': 'Default Heuristic',
    't0037': 'Full Node Id Set N',
    't0038': 'Start',
    't0039': 'End',
    't0040': 'Optimization For Loop',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-56.16,725.52)', 'd': 'M56.16 590.64H309.12V725.52H56.16Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'd': 'M124.101 127.448H794.916V507.13H124.101Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'd': 'M0 0H960V540H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'd': 'M0 0H960V540H0Z'})
    g6 = E(root, 'g', {'clip-path': 'url(#clip_1)'})
    g7 = E(g6, 'g', {'clip-path': 'url(#clip_2)'})
    g8 = E(g7, 'g', {'inkscape:groupmode': 'layer', 'inkscape:label': '背景'})
    E(g8, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'd': 'M0 0H960V540H0Z', 'fill': P['c01']})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '.75', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c01'], 'd': 'M627.12 269.4H671.52V247.68H627.12Z'})
    x9 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '12', 'font-family': F['f01']})
    S(x9, 't0001', x='634.3691', y='-254.2088', n=1)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '.75', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c01'], 'd': 'M569.16 287.28H613.43997V265.44H569.16Z'})
    x10 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '12', 'font-family': F['f01']})
    S(x10, 't0002', x='576.3146', y='-272.0309', n=1)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '.75', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c01'], 'd': 'M284.04 259.56H328.32V237.72H284.04Z'})
    x11 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '12', 'font-family': F['f01']})
    S(x11, 't0003', x='291.2445', y='-244.3041', n=1)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '.75', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c01'], 'd': 'M406.32 285.72H450.6V263.88H406.32Z'})
    x12 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '12', 'font-family': F['f01']})
    S(x12, 't0004', x='413.4738', y='-270.4989', n=1)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M329.52 456.6H486.12V432.36003H329.52Z'})
    x13 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x13, 't0005', x='340.5874 344.5481 353.07038 361.59266 370.11494 374.79588 379.35609', y='-439.3662', n=7)
    x14 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x14, 't0006', x='383.07246 393.99559 398.6709 401.78779 409.59403 412.7109 420.51716 428.31639 431.43327 435.03453 445.11384 448.2307 452.90605 459.985 467.79124 470.9081', y='-439.3662', n=16)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M329.52 361.2H486.12V336.96003H329.52Z'})
    x15 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x15, 't0007', x='351.6274 361.70814 369.50035 377.30097 385.1016 388.82218 392.78285 400.57505 408.37568 416.1763 423.01518', y='-343.9218', n=11)
    x16 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x16, 't0008', x='426.86778', y='-343.9218', n=1)
    x17 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x17, 't0009', x='429.98466 438.14469 448.2254 452.1847 459.98533', y='-343.9218', n=5)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,71.075458,72.52562)', 'd': 'M0 0 78.3 17.04 156.6 0 78.3-17.04Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,71.075458,72.52562)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0 78.3 17.04 156.6 0 78.3-17.04 0 0Z'})
    x18 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x18, 't0010', x='389.7374', y='-295.0816', n=1)
    x19 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x19, 't0011', x='392.85429 401.01435 404.49629 414.5756', y='-295.0816', n=4)
    x20 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x20, 't0012', x='418.05754', y='-295.0816', n=1)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,98.28346,59.75624)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0V-14.715'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,97.24007,64.525699)', 'd': 'M0 0 3-6 6 0Z', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M329.52 259.92H486.12V235.68001H329.52Z'})
    x21 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x21, 't0013', x='345.1474 353.1881 357.86766 365.66828 373.46049 380.54084 384.5015 392.18138 396.8609 408.50148 411.98338 422.06269 429.8633 437.65553 445.45616 449.29609 459.3768', y='-242.6512', n=17)
    x22 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x22, 't0014', x='463.35017', y='-242.6512', n=1)
    x23 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x23, 't0015', x='466.46705', y='-242.6512', n=1)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,98.28343,78.45128)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0V-18.305'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,99.32678,84.46924)', 'd': 'M0 0-3-6-6 0Z', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,131.54224,90.76163)', 'd': 'M0 0 63.78 17.04 127.56 0 63.78-17.04Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,131.54224,90.76163)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0 63.78 17.04 127.56 0 63.78-17.04 0 0Z'})
    x24 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x24, 't0016', x='540.6389 551.5592 559.3514 562.4725 570.26467 578.30538 586.10598', y='-242.6512', n=7)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M653.16 259.92H780.72V235.68001H653.16Z'})
    x25 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x25, 't0017', x='672.5913 682.67208 690.46426 698.26486 706.057 710.0177 717.8183 721.41818 731.4975 734.6186 739.2981 746.3785 754.17068 757.29177', y='-242.6512', n=14)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,125.53311,90.761669)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0H12.33'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,129.4733,91.804988)', 'd': 'M0 0 6 3 0 6Z', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,175.90123,90.76163)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0H17.115'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,181.50516,89.71831)', 'd': 'M0 0 6-3 0-6Z', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M503.4 312.24H630.95999V288H503.4Z'})
    x26 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x26, 't0018', x='553.5986', y='-294.9422', n=1)
    x27 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x27, 't0019', x='556.71548 564.8727 573.0299', y='-294.9422', n=3)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,131.5597,72.574108)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0-12.33 .099'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,127.611087,73.5857)', 'd': 'M0 0-5.976 3.048 .049 6Z', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,205.7773,86.53776)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0V40.174H-80.913'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,177.98769,71.5241)', 'd': 'M0 0-6-3 0-6Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M329.52 199.08H486.12V174.84H329.52Z'})
    x28 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x28, 't0020', x='338.1874 349.11054 357.63 362.30534 366.8641', y='-181.8078', n=5)
    x29 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x29, 't0021', x='370.70405 381.62718 389.4264 393.38706 396.50395 408.1445 411.26139 418.34175 426.14097 433.9472 437.4291 447.50984 450.6267 455.30204 462.3824 470.18864 473.3055', y='-181.8078', n=17)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,71.4232,72.52562)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H-28.558V-113.274H-6'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,68.98889,112.95973)', 'd': 'M0 0 6 3 0 6Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,153.74266,84.83799)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0V18.166'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,152.69928,78.868549)', 'd': 'M0 0 3 6 6 0Z', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M329.52 407.76H486.12V383.28H329.52Z'})
    x30 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x30, 't0022', x='336.75 346.11048 353.90269 358.58363 364.10273 371.90336 379.70399 384.3835 387.98338 398.0641 406.58357 415.10444 422.89665 426.7436 430.70286 439.22373 442.9429 452.30339 460.104 464.78355 468.62348', y='-390.3683', n=21)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,98.28343,26.580887)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0V-19.692'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,99.32678,33.080965)', 'd': 'M0 0-3-6-6 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,98.28343,43.648454)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0V-17.14'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,99.32678,49.261323)', 'd': 'M0 0-3-6-6 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'd': 'M517.8 454.32H697.56V430.08003H517.8Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M517.8 454.32H697.56V430.08003H517.8Z'})
    x31 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x31, 't0023', x='528.4332 538.514 546.30618 554.10678 561.8989 565.61959 574.13906 581.93966 589.74026 593.6995 601.5001 606.1796 613.9802 621.0606', y='-437.0409', n=14)
    x32 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x32, 't0024', x='624.5511', y='-437.0409', n=1)
    x33 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x33, 't0025', x='633.9158 640.75466 644.7139 649.3935 657.19418 664.2703 668.2296 671.3507 679.14999', y='-437.0409', n=9)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'd': 'M517.8 415.8H697.56V391.56H517.8Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M517.8 415.8H697.56V391.56H517.8Z'})
    x34 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x34, 't0026', x='543.9131 553.99386 561.786 569.5866 577.3788 581.0994 590.4599 595.1394 602.94 610.7406 613.8603 621.65249 629.45309', y='-398.4869', n=13)
    x35 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x35, 't0027', x='633.1737', y='-398.4869', n=1)
    x36 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x36, 't0028', x='644.83267 652.63327 660.4254 668.226', y='-398.4869', n=4)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'd': 'M517.8 377.64H697.56V353.40003H517.8Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M517.8 377.64H697.56V353.40003H517.8Z'})
    x37 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x37, 't0029', x='535.1556 544.51608 548.2353 552.196 559.9966 567.07559 571.03628 574.15597 580.9963 588.7969 592.3967 602.4775 610.26968 618.07028 625.8624', y='-360.3771', n=15)
    x38 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x38, 't0030', x='629.5886', y='-360.3771', n=1)
    x39 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x39, 't0031', x='633.5479 641.3485', y='-360.3771', n=2)
    x40 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x40, 't0032', x='645.1871', y='-360.3771', n=1)
    x41 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x41, 't0033', x='654.55178 662.34396 666.3046 670.02529', y='-360.3771', n=4)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,163.25702,40.226594)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0V-11.331'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,164.30039,43.8192)', 'd': 'M0 0-3-6-6 0Z', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '2.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M507.9 464.58H703.02V342.3H507.9Z'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'd': 'M516 482.64H695.64V456H516Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    x42 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '15.96', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x42, 't0034', x='523.142 535.50308 545.22268 551.463 556.14736 566.82778 573.0665 582.7862 592.50588 601.38607 616.50808 628.0312 636.90499 646.62466 652.865 657.3019 666.17568 671.45529 675.89218', y='-463.4465', n=19)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,163.25702,27.248566)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0V-11.331'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,164.30039,30.841172)', 'd': 'M0 0-3-6-6 0Z', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'd': 'M139.56 443.16H292.91999V421.32H139.56Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M139.56 443.16H292.91999V421.32H139.56Z'})
    x43 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '12.96', 'font-family': F['f01']})
    S(x43, 't0035', x='176.5863 186.66919 193.86847 197.47135 200.47158 209.11589 211.99301 214.87014 218.47042 227.82753 235.0333 242.23258 249.43834', y='-428.2155', n=13)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '2.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M132.06 464.58H303.66V342.3H132.06Z'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'd': 'M137.64 479.76H272.16V453.12H137.64Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    x44 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '15.96', 'font-family': F['f01']})
    S(x44, 't0036', x='144.7941 156.31722 165.19098 169.62786 178.50162 187.37538 190.97437 195.41124 199.84812 211.37123 220.245 229.11876 234.39833 237.9989 246.03955 250.47643 254.07541', y='-460.5642', n=17)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'd': 'M139.56 392.76H292.91999V370.92H139.56Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M139.56 392.76H292.91999V370.92H139.56Z'})
    x45 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '12.96', 'font-family': F['f01']})
    S(x45, 't0037', x='163.0262 170.94477 178.15053 181.02765 183.90477 187.62429 196.9814 204.18068 211.38645 218.58573 222.42577 226.02864 233.2344 236.95392 245.59824 252.79752 256.4004 260.00068', y='-377.83', n=18)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,31.682339,30.420044)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0V-23.559'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,32.72569,38.264909)', 'd': 'M0 0-3-6-6 0Z', 'fill-rule': 'evenodd'})
    g46 = E(g7, 'g', {'clip-path': 'url(#clip_3)'})
    E(g46, 'path', {'transform': 'matrix(.34775,0,0,-.34775,71.075458,3.3720856)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0C0 2.242 1.818 4.06 4.06 4.06H152.54C154.782 4.06 156.6 2.242 156.6 0V-16.24C156.6-18.482 154.782-20.3 152.54-20.3H4.06C1.818-20.3 0-18.482 0-16.24Z'})
    x47 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x47, 't0038', x='392.9599 402.3246 406.28385 414.0901 418.7654', y='-485.8128', n=5)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,98.28343,10.431381)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0V-17.14'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,99.32678,16.044281)', 'd': 'M0 0-3-6-6 0Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g48 = E(g7, 'g', {'clip-path': 'url(#clip_4)'})
    E(g48, 'path', {'transform': 'matrix(.34775,0,0,-.34775,71.11719,123.8883)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0C0 2.242 1.818 4.06 4.06 4.06H152.42C154.662 4.06 156.48 2.242 156.48 0V-16.24C156.48-18.482 154.662-20.3 152.42-20.3H4.06C1.818-20.3 0-18.482 0-16.24Z'})
    x49 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '14.04', 'font-family': F['f01']})
    S(x49, 't0039', x='395.453 404.81349 412.60569', y='-139.2098', n=3)
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,98.28343,116.13347)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 .069-13.292'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,99.349109,120.40259)', 'd': 'M0 0-2.969-6.015-6-.031Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,124.719379,42.6678)', 'stroke-width': '2', 'stroke-linecap': 'butt', 'stroke-dasharray': '8,6', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 24.34-43.853'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,124.719379,35.072175)', 'stroke-width': '2', 'stroke-linecap': 'butt', 'stroke-dasharray': '8,6', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 24.34 57.238'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,70.46324,42.87645)', 'stroke-width': '2', 'stroke-linecap': 'butt', 'stroke-dasharray': '8,6', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0-24.34-43.853'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,70.46324,35.280839)', 'stroke-width': '2', 'stroke-linecap': 'butt', 'stroke-dasharray': '8,6', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0-24.34 57.238'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M132.06 325.98H788.1V219.66H132.06Z'})
    E(g7, 'path', {'transform': 'matrix(.34775,0,0,-.34775,-43.515127,176.93408)', 'd': 'M144.48 337.44H320.88V310.8H144.48Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    x50 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34775 0 -0 .34775 -43.515127 176.93408)', 'font-size': '15.96', 'font-family': F['f01']})
    S(x50, 't0040', x='151.7342 164.09365 172.9674 177.40428 181.00485 194.32508 197.92406 205.9647 214.83847 219.27535 222.87433 231.7481 240.62186 245.05873 254.77837 263.65214 268.9333 273.61277 282.4865 291.36027 300.234', y='-318.2197', n=21)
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
