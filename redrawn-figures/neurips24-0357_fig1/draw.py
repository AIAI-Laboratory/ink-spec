"""Dựng lại hình neurips24-0357_fig1 dưới dạng SVG có thể chỉnh sửa.

Towards Universal Mesh Movement Networks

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
    'width': '231.35999',
    'height': '88.79999',
    'viewBox': '0 0 231.35999 88.79999',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#0e2841',
    'c03': '#c1e5f5',
    'c04': '#042433',
    'c05': '#fbe3d6',
    'c06': '#000000',
    'c07': '#f6c6ad',
    'c08': '#a6caec',
    'c09': '#f2aa84',
    'c10': '#d1d1d1',
    'c11': '#83cbeb',
    'c12': '#b4e5a2',
    'c13': '#d9d9d9',
}
P = PALETTE

FONTS = {
    'f01': "Optima-Regular, Optima, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAB+Optima-Regular, sans-serif
    'f02': "Optima-Bold, Optima, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAC+Optima-Bold, sans-serif
    'f03': "Optima-Regular, Optima, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAD+Optima-Regular, sans-serif
    'f04': "Optima-Regular, Optima, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAE+Optima-Regular, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'S',
    't0002': 'elf',
    't0003': '-',
    't0004': 'Attention',
    't0005': 'MLP',
    't0006': 'GAT',
    't0007': '…',
    't0008': 'Transformer Encoder',
    't0009': 'GAT Decoder',
    't0010': 'x N Blocks',
    't0011': 'Embeddings',
    't0012': 'Monitors',
    't0013': 'Positional ',
    't0014': 'Encoding',
    't0015': 'Edge Features',
    't0016': 'MLP',
    't0017': 'Adapted Mesh',
    't0018': 'Vertices',
    't0019': 'Edges',
    't0020': 'Original Mesh',
    't0021': 'Concat',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-273.22,279.38)', 'd': 'M273.22 190.58002H504.58V279.38H273.22Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M0 96.87865H954.2571V466.5201H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M0 .00001206994H959.76V540H0Z'})
    g5 = E(root, 'g', {'clip-path': 'url(#clip_1)'})
    g6 = E(g5, 'g', {'clip-path': 'url(#clip_2)'})
    g7 = E(g6, 'g', {'clip-path': 'url(#clip_3)'})
    E(g7, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M0 540H959.76V.00001206994H0Z', 'fill': P['c01']})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M0 540H960V.0000140816H0Z', 'fill': P['c01']})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M109.4761 440.9541C109.4761 450.0653 116.8621 457.4513 125.9733 457.4513H191.9599C201.071 457.4513 208.4571 450.0653 208.4571 440.9541V314.0476C208.4571 304.9365 201.071 297.5504 191.9599 297.5504H125.9733C116.8621 297.5504 109.4761 304.9365 109.4761 314.0476Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,27.4488,1.7678604)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-dasharray': '76200,57150', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 209514.7C0 93802.91 93802.91 0 209514.7 0H1047544C1163256 0 1257059 93802.91 1257059 209514.7V1821227C1257059 1936939 1163256 2030742 1047544 2030742H209514.7C93802.91 2030742 0 1936939 0 1821227Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M54.25803 124.7889H546.711V167.016H544.461V125.9139L545.586 127.0389H54.25803ZM551.211 165.891 545.586 177.141 539.961 165.891Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M112.0189 250.4605C112.0189 259.5717 119.4049 266.9577 128.5161 266.9577H194.5027C203.6139 266.9577 210.9999 259.5717 210.9999 250.4605V123.554C210.9999 114.4428 203.6139 107.0568 194.5027 107.0568H128.5161C119.4049 107.0568 112.0189 114.4428 112.0189 123.554Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,28.060828,47.61776)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-dasharray': '76200,57150', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 209514.7C0 93802.91 93802.91 0 209514.7 0H1047544C1163256 0 1257059 93802.91 1257059 209514.7V1821227C1257059 1936939 1163256 2030742 1047544 2030742H209514.7C93802.91 2030742 0 1936939 0 1821227Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M567.8784 244.2102C567.8784 256.9499 578.206 267.2775 590.9457 267.2775H796.1513C808.891 267.2775 819.2186 256.9499 819.2186 244.2102V151.9445C819.2186 139.2048 808.891 128.8772 796.1513 128.8772H590.9457C578.206 128.8772 567.8784 139.2048 567.8784 151.9445Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,137.78165,47.540796)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-dasharray': '76200,57150', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 292954.9C0 131160.4 131160.2 0 292954.4 0H2899066C3060860 0 3192020 131160.4 3192020 292954.9V1464729C3192020 1626524 3060860 1757684 2899066 1757684H292954.4C131160.2 1757684 0 1626524 0 1464729Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M406.7483 410.2346C406.7483 422.9742 417.0757 433.3017 429.8152 433.3017H799.1239C811.8634 433.3017 822.1908 422.9742 822.1908 410.2346V317.9684C822.1908 305.2288 811.8634 294.9013 799.1239 294.9013H429.8152C417.0757 294.9013 406.7483 305.2288 406.7483 317.9684Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,98.999248,7.580429)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-dasharray': '76200,57150', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 292951.2C0 131158.7 131158.4 0 292950.5 0H4983171C5144963 0 5276121 131158.7 5276121 292951.2V1464733C5276121 1626525 5144963 1757684 4983171 1757684H292950.5C131158.4 1757684 0 1626525 0 1464733Z'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,3.9031313,39.297883)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 20730 359347'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,.000018951969,10.101485,34.54635)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 327056 250714'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,-.000018951969,12.956088,43.33387)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 477679 212958'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,-.000018951969,4.276107,46.041536)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 461278 141114'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,13.018232,43.333848)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 63044 467186'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,10.013643,34.54635)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 492057 153290'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,10.013643,34.613046)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 158537 470569'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,4.19414,45.962205)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 521696 328502'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,.000018951969,19.16337,37.279794)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 315473 319442'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,.000018951969,21.904433,47.332719)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 414380 274793'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,-.000018951969,21.842324,47.478715)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 465604 218704'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,-.000018951969,21.842324,47.478715)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 132084 538621'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M31.70874 321.2657C31.70874 324.4105 34.25809 326.9599 37.40287 326.9599 40.54766 326.9599 43.09701 324.4105 43.09701 321.2657 43.09701 318.1209 40.54766 315.5716 37.40287 315.5716 34.25809 315.5716 31.70874 318.1209 31.70874 321.2657Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,8.730976,33.175836)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M43.09701 284.6178C43.09701 287.7626 45.64636 290.3119 48.79114 290.3119 51.93592 290.3119 54.48527 287.7626 54.48527 284.6178 54.48527 281.473 51.93592 278.9236 48.79114 278.9236 45.64636 278.9236 43.09701 281.473 43.09701 284.6178Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,11.472018,41.996644)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M69.35834 309.8775C69.35834 313.0222 71.90769 315.5716 75.05248 315.5716 78.19726 315.5716 80.74661 313.0222 80.74661 309.8775 80.74661 306.7327 78.19726 304.1833 75.05248 304.1833 71.90769 304.1833 69.35834 306.7327 69.35834 309.8775Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,17.792857,35.916887)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M7.588661 273.2295C7.588661 276.3743 10.13801 278.9236 13.2828 278.9236 16.42758 278.9236 18.97693 276.3743 18.97693 273.2295 18.97693 270.0847 16.42758 267.5354 13.2828 267.5354 10.13801 267.5354 7.588661 270.0847 7.588661 273.2295Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,2.9255138,44.737688)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M48.7911 247.9698C48.7911 251.1146 51.34045 253.664 54.48524 253.664 57.63002 253.664 60.17937 251.1146 60.17937 247.9698 60.17937 244.825 57.63002 242.2757 54.48524 242.2757 51.34045 242.2757 48.7911 244.825 48.7911 247.9698Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,12.842528,50.817426)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M80.74669 267.5354C80.74669 270.6802 83.29604 273.2295 86.44082 273.2295 89.58561 273.2295 92.13496 270.6802 92.13496 267.5354 92.13496 264.3906 89.58561 261.8413 86.44082 261.8413 83.29604 261.8413 80.74669 264.3906 80.74669 267.5354Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,20.533919,46.108209)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M6.177244 301.5245C6.177244 304.6692 8.726595 307.2186 11.87138 307.2186 15.01616 307.2186 17.56551 304.6692 17.56551 301.5245 17.56551 298.3797 15.01616 295.8303 11.87138 295.8303 8.726595 295.8303 6.177244 298.3797 6.177244 301.5245Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,2.5858,37.92737)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M303.6412 455.5848H325.6412V381.2596H303.6412Z', 'fill': P['c07']})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,74.182399,2.2171097)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H279400V943930H0Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M303.5391 364.103H325.5391V289.7778H303.5391Z', 'fill': P['c08']})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,74.15782,24.235863)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H279400V943930H0Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M457.1334 352.6637C457.1334 357.2262 460.832 360.9248 465.3945 360.9248H575.8723C580.4347 360.9248 584.1334 357.2262 584.1334 352.6637V319.6203C584.1334 315.0578 580.4347 311.3592 575.8723 311.3592H465.3945C460.832 311.3592 457.1334 315.0578 457.1334 319.6203Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,111.126438,25.000824)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 104916.2C0 46972.58 46972.54 0 104916.1 0H1507984C1565927 0 1612900 46972.58 1612900 104916.2V524566.8C1612900 582510.4 1565927 629483 1507984 629483H104916.1C46972.54 629483 0 582510.4 0 524566.8Z'})
    x8 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 113.774 162.41672)', 'font-size': '75', 'font-family': F['f01']})
    S(x8, 't0001', x='0', y='-2250', n=1)
    x9 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 115.94021 162.41672)', 'font-size': '75', 'font-family': F['f01']})
    S(x9, 't0002', x='0 37.5 58.335004', y='-2250', n=3)
    x10 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 120.51332 162.41672)', 'font-size': '75', 'font-family': F['f01']})
    S(x10, 't0003', x='0', y='-2250', n=1)
    x11 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 121.95746 162.41672)', 'font-size': '75', 'font-family': F['f01']})
    S(x11, 't0004', x='0 50.002508 70.83751 91.672519 129.17252 170.84253 191.67754 212.51255 254.18256', y='-2250', n=9)
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M393.4334 337.267 447.0084 337.2669V335.0169L393.4334 335.017ZM445.8834 341.7669 457.1334 336.1419 445.8834 330.5169Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M584.1334 335.017H607.1459V337.267H584.1334ZM606.021 330.517 617.2709 336.1421 606.0209 341.767Z'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,149.66992,27.50814)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 182442.5C0 81682.29 81682.29 0 182442.5 0 283202.7 0 364885 81682.29 364885 182442.5 364885 283202.7 283202.7 364885 182442.5 364885 81682.29 364885 0 283202.7 0 182442.5Z'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,149.66992,30.965775)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 364885 1'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,153.12758,27.50814)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 1 364885'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M678.9866 352.6638C678.9866 357.2263 682.6852 360.9249 687.2477 360.9249H738.5203C743.0828 360.9249 746.7814 357.2263 746.7814 352.6638V319.6204C746.7814 315.0579 743.0828 311.3593 738.5203 311.3593H687.2477C682.6852 311.3593 678.9866 315.0579 678.9866 319.6204Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,164.52428,25.000802)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 104916.3C0 46972.65 46972.59 0 104916.2 0H756077.8C814021.4 0 860994 46972.65 860994 104916.3V524566.6C860994 582510.3 814021.4 629483 756077.8 629483H104916.2C46972.59 629483 0 582510.3 0 524566.6Z'})
    x12 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 168.47097 162.41672)', 'font-size': '75', 'font-family': F['f01']})
    S(x12, 't0005', x='0 66.6675 104.1675', y='-2250', n=3)
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M646.0021 337.2671 668.8616 337.267V335.017L646.0021 335.0171ZM667.7366 341.767 678.9866 336.142 667.7366 330.517Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M746.7814 337.2671 769.641 337.267V335.017L746.7814 335.0171ZM768.516 341.767 779.766 336.142 768.516 330.517Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M422.0656 335.0172H423.75V383.1164L422.625 381.9914H631.6365L630.5115 383.1164V360.6326H632.7615V384.2414H421.5V336.1422L422.625 337.2672H422.0656ZM626.0115 361.7576 631.6365 350.5076 637.2615 361.7576Z'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,188.78083,27.508118)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 182442.5C0 81682.29 81682.29 0 182442.5 0 283202.7 0 364885 81682.29 364885 182442.5 364885 283202.7 283202.7 364885 182442.5 364885 81682.29 364885 0 283202.7 0 182442.5Z'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,188.78083,30.965775)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 364885 1'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,192.23848,27.508118)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 1 364885'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M662.4943 337.2672H661.9283L663.0533 336.1422V383.7077L661.9283 382.5827H794.1314L793.0064 383.7077V360.6327H795.2564V384.8327H660.8033V335.0172H662.4943ZM788.5064 361.7577 794.1314 350.5077 799.7564 361.7577Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M808.4969 337.2671H831.3563V335.0171H808.4969ZM830.2314 341.7671 841.4813 336.142 830.2313 330.5171Z'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,89.65361,27.508118)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 182442.5C0 81682.29 81682.29 0 182442.5 0 283202.7 0 364885 81682.29 364885 182442.5 364885 283202.7 283202.7 364885 182442.5 364885 81682.29 364885 0 283202.7 0 182442.5Z'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,89.65361,30.965775)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 364885 1'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,93.111248,27.508118)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 1 364885'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M330.4358 337.2671H357.7948V335.0171H330.4358ZM356.6698 341.7671 367.9198 336.142 356.6698 330.5171Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M331.413 419.4576V416.8378H382.2854L381.1604 417.9628V360.6328H383.4104V419.0878H332.538L333.663 417.9628V419.4576ZM376.6604 361.7578 382.2854 350.5078 387.9104 361.7578Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M848.6315 373.3048H870.6315V298.9796H848.6315Z', 'fill': P['c07']})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,205.3561,22.02108)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H279400V943930H0Z'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,31.44967,61.848657)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 20730 359347'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,.000018951969,37.648015,57.097127)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 327056 250714'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,-.000018951969,40.502626,65.88464)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 477679 212958'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,-.000018951969,31.822644,68.59231)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 461278 141114'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,40.56477,65.88462)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 63044 467186'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,37.56019,57.097127)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 492057 153290'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,37.56019,57.16382)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 158537 470569'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,31.740666,68.51297)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 521696 328502'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,.000018951969,46.709897,59.830568)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 315473 319442'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,.000018951969,49.450975,69.88349)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 414380 274793'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,-.000018951969,49.38885,70.029499)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 465604 218704'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,-.000018951969,49.38885,70.029499)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 132084 538621'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M146.1569 227.5735C146.1569 230.7183 148.7063 233.2676 151.8511 233.2676 154.9958 233.2676 157.5452 230.7183 157.5452 227.5735 157.5452 224.4287 154.9958 221.8794 151.8511 221.8794 148.7063 221.8794 146.1569 224.4287 146.1569 227.5735Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,36.277505,55.726636)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M157.5452 190.9256C157.5452 194.0703 160.0945 196.6197 163.2393 196.6197 166.3841 196.6197 168.9335 194.0703 168.9335 190.9256 168.9335 187.7808 166.3841 185.2314 163.2393 185.2314 160.0945 185.2314 157.5452 187.7808 157.5452 190.9256Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,39.01855,64.54742)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M183.8065 216.1852C183.8065 219.33 186.3559 221.8794 189.5007 221.8794 192.6454 221.8794 195.1948 219.33 195.1948 216.1852 195.1948 213.0404 192.6454 210.4911 189.5007 210.4911 186.3559 210.4911 183.8065 213.0404 183.8065 216.1852Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,45.339387,58.467664)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M122.0368 179.5373C122.0368 182.6821 124.5862 185.2314 127.731 185.2314 130.8758 185.2314 133.4251 182.6821 133.4251 179.5373 133.4251 176.3925 130.8758 173.8432 127.731 173.8432 124.5862 173.8432 122.0368 176.3925 122.0368 179.5373Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,30.472035,67.28847)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M163.2393 154.2776C163.2393 157.4224 165.7886 159.9717 168.9334 159.9717 172.0782 159.9717 174.6276 157.4224 174.6276 154.2776 174.6276 151.1328 172.0782 148.5835 168.9334 148.5835 165.7886 148.5835 163.2393 151.1328 163.2393 154.2776Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,40.389066,73.368228)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M195.1949 173.8432C195.1949 176.988 197.7442 179.5373 200.889 179.5373 204.0338 179.5373 206.5831 176.988 206.5831 173.8432 206.5831 170.6984 204.0338 168.1491 200.889 168.1491 197.7442 168.1491 195.1949 170.6984 195.1949 173.8432Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,48.08046,68.65898)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M120.6254 207.8323C120.6254 210.977 123.1748 213.5264 126.3196 213.5264 129.4643 213.5264 132.0137 210.977 132.0137 207.8323 132.0137 204.6875 129.4643 202.1381 126.3196 202.1381 123.1748 202.1381 120.6254 204.6875 120.6254 207.8323Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,30.132325,60.478147)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M414.6845 189.7477 431.9036 190.0626 431.8625 192.3122 414.6433 191.9973ZM430.8611 185.5428 442.0064 191.3725 430.6554 196.7909Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M603.0818 209.8834C603.0818 214.98 607.2134 219.1117 612.31 219.1117H661.6484C666.745 219.1117 670.8766 214.98 670.8766 209.8834V172.9715C670.8766 167.8749 666.745 163.7433 661.6484 163.7433H612.31C607.2134 163.7433 603.0818 167.8749 603.0818 172.9715Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,146.25475,59.13382)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 117198.5C0 52471.57 52471.5 0 117198.4 0H743795.6C808522.5 0 860994 52471.57 860994 117198.5V585979.5C860994 650706.4 808522.5 703178 743795.6 703178H117198.4C52471.5 703178 0 650706.4 0 585979.5Z'})
    x13 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 150.24117 197.24936)', 'font-size': '75', 'font-family': F['f01']})
    S(x13, 't0006', x='0 58.335008 102.79501', y='-2250', n=3)
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M583.7067 190.3816H584.892V235.4276L583.767 234.3026H714.6951L713.5701 235.4276V227.5526H715.8201V236.5526H582.642V191.5066L583.767 192.6316H583.7067ZM709.0701 228.6776 714.6951 217.4276 720.3201 228.6776Z'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,169.66132,59.539167)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 182442.5C0 81682.29 81682.29 0 182442.5 0 283202.7 0 364885 81682.29 364885 182442.5 364885 283202.7 283202.7 364885 182442.5 364885 81682.29 364885 0 283202.7 0 182442.5Z'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,169.66132,62.99682)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 364885 1'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,173.11896,59.539167)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 1 364885'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M671.5227 204.187 690.2045 204.1869V201.9369L671.5227 201.937ZM689.0795 208.6869 700.3295 203.0619 689.0795 197.4369Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M729.0606 204.1863H751.92V201.9363H729.0606ZM750.7951 208.6863 762.045 203.0613 750.795 197.4363Z'})
    x14 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 186.69666 195.63193)', 'font-size': '75', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x14, 't0007', x='0', y='-2250', n=1)
    x15 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 127.58356 144.62491)', 'font-size': '83.33333', 'font-family': F['f03']})
    S(x15, 't0008', x='0 40.183336 66.78333 108.45 154.80832 187.09999 210.01667 256.375 283.975 353.25 394.91667 422.51667 445.43333 487.09999 533.4583 575.125 621.48336 667.8417 709.50839', y='-2250', n=19)
    x16 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 154.8115 208.51366)', 'font-size': '83.33333', 'font-family': F['f03']})
    S(x16, 't0009', x='0 64.583339 114.15001 160.50833 183.425 248.00833 289.675 331.34165 377.69166 424.04167 465.7083', y='-2250', n=11)
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M794.1314 194.8459 831.3563 194.8458V192.5958L794.1314 192.5959ZM830.2313 199.3458 841.4813 193.7208 830.2313 188.0958Z'})
    x17 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 175.93004 183.84775)', 'font-size': '75', 'font-family': F['f01']})
    S(x17, 't0010', x='0 37.5 58.335004 116.67001 137.50502 183.33753 204.17253 245.84253 281.98503 319.48503', y='-2250', n=10)
    x18 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 201.39859 147.91754)', 'font-size': '66.66666', 'font-family': F['f04']})
    S(x18, 't0011', x='0 33.33333 89.05999 126.039989 159.37332 196.35332 233.33332 252.08664 289.06666 322.39997', y='-2250', n=10)
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M860.7566 298.9796V280.5557H400.2985L401.4235 281.6807V215.3631H399.1735V282.8057H859.6316L858.5066 281.6807V298.9796ZM405.9235 216.4881 400.2985 205.2381 394.6735 216.4881Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M303.5253 226.6802H325.5253V152.355H303.5253Z', 'fill': P['c12']})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,74.1545,57.312154)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H279400V943930H0Z'})
    x19 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 56.823884 142.48758)', 'font-size': '66.66666', 'font-family': F['f04']})
    S(x19, 't0012', x='0 59.37333 96.346668 133.31999 152.09333 170.86666 207.83998 230.2133', y='-2250', n=8)
    x20 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 55.03678 163.34096)', 'font-size': '66.66666', 'font-family': F['f04']})
    S(x20, 't0013', x='0 33.98 70.95999 96.99999 115.75333 134.50666 153.25998 190.23998 227.21997 260.55329 279.3066', y='-2250', n=11)
    x21 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 55.40143 167.90445)', 'font-size': '66.66666', 'font-family': F['f04']})
    S(x21, 't0014', x='0 33.33333 70.313327 103.64665 140.62665 177.60665 196.35999 233.33998', y='-2250', n=8)
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,30.566002,13.24752)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 0 20730 359347'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,.000018951969,36.764345,8.495987)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 0 327056 250714'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,-.000018951969,39.618955,17.283486)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 0 477679 212958'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,-.000018951969,30.938975,19.991173)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 0 461278 141114'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,39.6811,17.283455)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 0 63044 467186'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,36.676496,8.495987)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 0 492057 153290'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,36.676496,8.562683)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 0 158537 470569'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,30.856995,19.91182)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 0 521696 328502'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,.000018951969,45.826227,11.229431)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 0 315473 319442'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,.000018951969,48.567277,21.282357)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 0 414380 274793'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,-.000018951969,48.50518,21.428338)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 0 465604 218704'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,-.000018951969,48.50518,21.428338)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 0 132084 538621'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M142.4855 429.4978C142.4855 432.6425 145.0349 435.1919 148.1796 435.1919 151.3244 435.1919 153.8738 432.6425 153.8738 429.4978 153.8738 426.353 151.3244 423.8036 148.1796 423.8036 145.0349 423.8036 142.4855 426.353 142.4855 429.4978Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,35.393835,7.1254808)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M153.8738 392.8498C153.8738 395.9946 156.4231 398.5439 159.5679 398.5439 162.7127 398.5439 165.262 395.9946 165.262 392.8498 165.262 389.705 162.7127 387.1557 159.5679 387.1557 156.4231 387.1557 153.8738 389.705 153.8738 392.8498Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,38.13488,15.946281)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M180.1351 418.1095C180.1351 421.2543 182.6845 423.8036 185.8292 423.8036 188.974 423.8036 191.5234 421.2543 191.5234 418.1095 191.5234 414.9647 188.974 412.4154 185.8292 412.4154 182.6845 412.4154 180.1351 414.9647 180.1351 418.1095Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,44.455717,9.866531)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M118.3654 381.4615C118.3654 384.6063 120.9148 387.1557 124.0596 387.1557 127.2043 387.1557 129.7537 384.6063 129.7537 381.4615 129.7537 378.3168 127.2043 375.7674 124.0596 375.7674 120.9148 375.7674 118.3654 378.3168 118.3654 381.4615Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,29.588368,18.68731)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M159.5679 356.2019C159.5679 359.3466 162.1172 361.896 165.262 361.896 168.4068 361.896 170.9561 359.3466 170.9561 356.2019 170.9561 353.0571 168.4068 350.5077 165.262 350.5077 162.1172 350.5077 159.5679 353.0571 159.5679 356.2019Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,39.505399,24.767067)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M191.5235 375.7674C191.5235 378.9122 194.0728 381.4616 197.2176 381.4616 200.3624 381.4616 202.9117 378.9122 202.9117 375.7674 202.9117 372.6227 200.3624 370.0733 197.2176 370.0733 194.0728 370.0733 191.5235 372.6227 191.5235 375.7674Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,47.19679,20.057816)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M116.954 409.7565C116.954 412.9013 119.5034 415.4506 122.6481 415.4506 125.7929 415.4506 128.3423 412.9013 128.3423 409.7565 128.3423 406.6117 125.7929 404.0624 122.6481 404.0624 119.5034 404.0624 116.954 406.6117 116.954 409.7565Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,29.248658,11.877014)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    x22 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 65.49823 184.5987)', 'font-size': '66.66666', 'font-family': F['f04']})
    S(x22, 't0015', x='0 33.33333 70.313327 103.64665 136.97998 155.7333 186.06664 219.39997 252.73329 271.47999 308.45997 330.8533 364.18666', y='-2250', n=13)
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M671.5227 169.2408H715.8201V178.5715H713.5701V170.3658L714.6951 171.4908H671.5227ZM720.3201 177.4465 714.6951 188.6965 709.0701 177.4465Z'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,93.98916,62.473054)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 182442.5C0 81682.29 81682.29 0 182442.5 0 283202.7 0 364885 81682.29 364885 182442.5 364885 283202.7 283202.7 364885 182442.5 364885 81682.29 364885 0 283202.7 0 182442.5Z'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,93.98916,65.93071)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 364885 1'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,97.4312,62.61292)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 1 364885'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M337.3335 191.9975H375.8078V189.7475H337.3335ZM374.6828 196.4975 385.9328 190.8724 374.6828 185.2475Z'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,107.48552,59.84537)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 104916.3C0 46972.65 46972.59 0 104916.2 0H756077.8C814021.4 0 860994 46972.65 860994 104916.3V524566.6C860994 582510.3 814021.4 629483 756077.8 629483H104916.2C46972.59 629483 0 582510.3 0 524566.6Z'})
    x23 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 111.432209 197.24936)', 'font-size': '75', 'font-family': F['f01']})
    S(x23, 't0016', x='0 66.6675 104.1675', y='-2250', n=3)
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,128.95844,62.320459)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 182442.5C0 81682.29 81682.29 0 182442.5 0 283202.7 0 364885 81682.29 364885 182442.5 364885 283202.7 283202.7 364885 182442.5 364885 81682.29 364885 0 283202.7 0 182442.5Z'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,128.95844,65.778118)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 364885 1'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,132.40047,62.460325)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 1 364885'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M509.8082 190.2475 521.1026 190.3182 521.0885 192.5682 509.7941 192.4975ZM520.0058 185.8113 531.2204 191.5065 519.9354 197.061Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M559.9536 192.6315 592.9589 192.571 592.9548 190.321 559.9494 190.3815ZM591.8422 197.0731 603.0818 191.4275 591.8215 185.8231Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M209.602 373.8866 239.0795 373.8865V371.6365L209.602 371.6366ZM237.9545 378.3865 249.2045 372.7615 237.9545 367.1365Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M210.111 192.4318 239.0795 192.4317V190.1817L210.111 190.1818ZM237.9545 196.9317 249.2045 191.3067 237.9545 185.6817Z'})
    x24 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 204.70652 209.20685)', 'font-size': '66.66666', 'font-family': F['f04']})
    S(x24, 't0017', x='0 44.27333 81.25333 114.586658 151.56665 170.31998 203.6533 240.6333 259.38664 318.75996 352.09327 378.13325', y='-2250', n=12)
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,.000018951969,209.47658,60.85622)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 63044 322309'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,.000018951969,218.00879,57.454694)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 450202 179482'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,-.000018951969,218.6959,67.15491)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 486456 332350'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,208.28177,67.01955)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 568908 17511'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,.000018951969,219.06369,67.54882)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 186332 311567'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,218.53649,57.277833)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 336433 91390'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,218.13132,57.88714)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 42650 496061'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,208.15926,66.89535)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 413946 350751'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,.000018951969,224.7368,58.83813)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 292879 445881'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,.000018951969,227.47789,68.89105)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 614308 254427'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,-.000018951969,227.41579,69.03705)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 434234 74473'})
    E(g6, 'path', {'transform': 'matrix(-.000018951969,-0,0,-.000018951969,227.41579,69.03705)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 132084 538621'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M895.9309 227.0317C895.9309 230.1765 898.4803 232.7258 901.6251 232.7258 904.7699 232.7258 907.3192 230.1765 907.3192 227.0317 907.3192 223.8869 904.7699 221.3376 901.6251 221.3376 898.4803 221.3376 895.9309 223.8869 895.9309 227.0317Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,216.7406,55.85704)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M900.3927 186.262C900.3927 189.4068 902.942 191.9562 906.0868 191.9562 909.2316 191.9562 911.7809 189.4068 911.7809 186.262 911.7809 183.1172 909.2316 180.5679 906.0868 180.5679 902.942 180.5679 900.3927 183.1172 900.3927 186.262Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,217.81452,65.669879)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M923.4589 220.3086C923.4589 223.4533 926.0082 226.0027 929.153 226.0027 932.2978 226.0027 934.8471 223.4533 934.8471 220.3086 934.8471 217.1638 932.2978 214.6144 929.153 214.6144 926.0082 214.6144 923.4589 217.1638 923.4589 220.3086Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,223.36632,57.475225)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M854.5452 186.6093C854.5452 189.7541 857.0946 192.3034 860.2394 192.3034 863.3842 192.3034 865.9335 189.7541 865.9335 186.6093 865.9335 183.4645 863.3842 180.9151 860.2394 180.9151 857.0946 180.9151 854.5452 183.4645 854.5452 186.6093Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,206.77948,65.5863)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M885.3786 160.0221C885.3786 163.1669 887.9279 165.7162 891.0727 165.7162 894.2175 165.7162 896.7668 163.1669 896.7668 160.0221 896.7668 156.8773 894.2175 154.328 891.0727 154.328 887.9279 154.328 885.3786 156.8773 885.3786 160.0221Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,214.20078,71.98558)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M934.8472 177.9665C934.8472 181.1113 937.3966 183.6607 940.5413 183.6607 943.6861 183.6607 946.2355 181.1113 946.2355 177.9665 946.2355 174.8217 943.6861 172.2724 940.5413 172.2724 937.3966 172.2724 934.8472 174.8217 934.8472 177.9665Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,226.10738,67.66652)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M860.2778 211.9556C860.2778 215.1003 862.8271 217.6497 865.9719 217.6497 869.1167 217.6497 871.666 215.1003 871.666 211.9556 871.666 208.8108 869.1167 206.2614 865.9719 206.2614 862.8271 206.2614 860.2778 208.8108 860.2778 211.9556Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,208.15926,59.485708)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 72315.5C0 32376.75 32376.75 0 72315.5 0 112254.2 0 144631 32376.75 144631 72315.5 144631 112254.2 112254.2 144631 72315.5 144631 32376.75 144631 0 112254.2 0 72315.5Z'})
    x25 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 32.918649 165.94042)', 'font-size': '66.66666', 'font-family': F['f04']})
    S(x25, 't0018', x='0 40.606664 73.93999 96.33332 115.086658 133.84 167.17333 200.50666', y='-2250', n=8)
    x26 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 35.644849 211.9796)', 'font-size': '66.66666', 'font-family': F['f04']})
    S(x26, 't0019', x='0 33.33333 70.313327 103.64665 136.97998', y='-2250', n=5)
    x27 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 1.7648764 188.29569)', 'font-size': '66.66666', 'font-family': F['f04']})
    S(x27, 't0020', x='0 55.72666 78.119998 96.87333 130.20667 148.95999 185.93999 219.27332 238.02664 256.77333 316.14665 349.47999 375.51997', y='-2250', n=13)
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,13.982679,62.99682)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 9270 972437'})
    E(g6, 'path', {'transform': 'matrix(.24069,0,0,-.24069,1.098999,111.87181)', 'd': 'M88.91213 286.1257 103.0132 286.1256V283.8756L88.91212 283.8757ZM101.8882 290.6256 113.1382 285.0006 101.8882 279.3756Z'})
    x28 = E(g6, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.057765597 0 -0 .057765597 13.315817 151.09465)', 'font-size': '66.66666', 'font-family': F['f04']})
    S(x28, 't0021', x='0 44.27333 81.25333 118.23332 151.56665 184.89998', y='-2250', n=6)
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,4.7939875,16.300164)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 182442.5C0 81682.29 81682.29 0 182442.5 0 283202.7 0 364885 81682.29 364885 182442.5 364885 283202.7 283202.7 364885 182442.5 364885 81682.29 364885 0 283202.7 0 182442.5Z'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,4.7939875,19.75782)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 364885 1'})
    E(g6, 'path', {'transform': 'matrix(.000018951969,0,0,.000018951969,8.236025,16.440033)', 'stroke-width': '28575', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 1 364885'})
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
