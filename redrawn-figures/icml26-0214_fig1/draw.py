"""Dựng lại hình icml26-0214_fig1 dưới dạng SVG có thể chỉnh sửa.

Learning Credal Ensembles via Distributionally Robust Optimization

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
    'width': '218.88',
    'height': '164.16004',
    'viewBox': '0 0 218.88 164.16004',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#e8eaf6',
    'c03': '#042433',
    'c04': '#e7298a',
    'c05': '#1b9e77',
    'c06': '#0077bb',
    'c07': '#d95f02',
    'c08': '#7570b3',
    'c09': '#7f7f7f',
    'c10': '#d1d1d1',
    'c11': '#0469a6',
    'c12': '#c1e5f5',
    'c13': '#000000',
    'c14': '#d9f2d0',
}
P = PALETTE

FONTS = {
    'f01': "Calibri-Bold, Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAC+Calibri-Bold, Calibri, 'Segoe UI', sans-serif
    'f02': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAE+CambriaMath, sans-serif
    'f03': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAG+CambriaMath, sans-serif
    'f04': "Calibri-Bold, Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAI+Calibri-Bold, Calibri, 'Segoe UI', sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Distributionally Robust Optimization ',
    't0002': 'Training Weights ',
    't0003': '𝛿',
    't0004': 'Softmax Probs on Pro',
    't0005': '-',
    't0006': 'bability Simplex in ',
    't0007': 'ℝ',
    't0008': '𝟑',
    't0009': 'Inference',
    't0010': '𝛿',
    't0011': '1',
    't0012': '𝛿',
    't0013': '2',
    't0014': '𝛿',
    't0015': '3',
    't0016': '𝛿',
    't0017': '4',
    't0018': '𝛿',
    't0019': '5',
    't0020': 'Input',
    't0021': 'Box Credal Set on Pro',
    't0022': '-',
    't0023': 'bability Simplex in ',
    't0024': 'ℝ',
    't0025': '𝟑',
    't0026': 'Taking ',
    't0027': 'Upper & ',
    't0028': 'Lower Class ',
    't0029': 'Bound',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-62.62,725.5)', 'd': 'M62.62 561.33999H281.5V725.5H62.62Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M0 0H233V174H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M0 .1090905H232.8V173.99999H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M3.999985 81.84446C13.20406 79.05658 13.20406 84.63234 22.40715 84.63234V99.12426H3.999985ZM5.516509 99.12426V101.0031H23.79796V86.42022C23.10305 86.42022 22.40715 86.31921 22.40715 86.31921V99.12426ZM6.941963 101.0031V102.8364H25.3818V88.29901C24.58988 88.29901 23.79796 88.22325 23.79796 88.22325V101.0031Z', 'clip-rule': 'evenodd'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M3.999985 79.05658H25.381794V102.83639H3.999985Z'})
    g7 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g7, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.3818 159.2798H151.36725V172.76364H139.3818Z'})
    g8 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g8, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.3818 159.2364H151.3818V172.76364H139.3818Z'})
    g9 = E(g1, 'clipPath', {'id': 'clip_9'})
    E(g9, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.3818 144.6621H151.36725V155.09091H139.3818Z'})
    g10 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g10, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.3818 144.6182H151.3818V155.09096H139.3818Z'})
    g11 = E(g1, 'clipPath', {'id': 'clip_11'})
    E(g11, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.3818 126.7714H151.34214V140.47281H139.3818Z'})
    g12 = E(g1, 'clipPath', {'id': 'clip_12'})
    E(g12, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.3818 126.7273H151.3818V140.47281H139.3818Z'})
    g13 = E(g1, 'clipPath', {'id': 'clip_13'})
    E(g13, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.3818 110.1937H151.36725V122.363597H139.3818Z'})
    g14 = E(g1, 'clipPath', {'id': 'clip_14'})
    E(g14, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.3818 110.1454H151.3818V122.363597H139.3818Z'})
    g15 = E(g1, 'clipPath', {'id': 'clip_15'})
    E(g15, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.3818 92.2738H151.36725V106.000019H139.3818Z'})
    g16 = E(g1, 'clipPath', {'id': 'clip_16'})
    E(g16, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.3818 92.25458H151.3818V106.00001H139.3818Z'})
    g17 = E(g1, 'clipPath', {'id': 'clip_17'})
    E(g17, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M194.2326 84.74082C194.2032 84.87125 194.1434 85.12695 193.9961 85.75514 193.9938 85.765 193.9938 85.765 193.9915 85.77486 193.9002 86.16557 193.8376 86.43706 193.7963 86.62336 193.773 86.7281 193.7578 86.80042 193.7528 86.82955 193.7522 86.83386 193.7522 86.83386 193.7544 86.81483 193.7566 86.79614 193.7566 86.79614 193.7548 86.73141 193.7519 86.67668 193.7519 86.67668 193.6909 86.5259 193.4375 86.25817 193.4375 86.25817 193.0263 86.33065 192.7548 86.63289 192.7548 86.63289 192.7945 86.58617L193.9033 82.44326C196.4433 72.95602 193.0341 63.98045 185.2354 58.58598L184.9546 58.39172 185.0333 58.05946 185.6611 55.4106 186.1943 56.02372 179.4825 56.65339 179.8486 55.87338 184.5505 62.75083 183.6547 62.90371C183.77 62.47306 183.8547 62.23995 184.03 61.82427 184.1891 61.44725 184.2592 61.25413 184.3608 60.87482L184.5444 60.18907 185.1282 60.59292C193.0069 66.04273 196.4858 76.66389 193.7548 86.86425L192.7889 86.60562C195.4141 76.80034 192.0783 66.61636 184.5593 61.41534L185.3267 61.13344C185.2114 61.56409 185.1268 61.7972 184.9514 62.21289 184.7924 62.5899 184.7223 62.78302 184.6207 63.16234L184.3392 64.21369 183.725 63.31521 179.0231 56.43776 178.544 55.73704 179.3891 55.65776 186.1009 55.02809 186.7949 54.96299 186.6342 55.64121 186.0064 58.29007 185.8043 57.76356C193.9468 63.39588 197.5197 72.80228 194.8692 82.70188L193.7548 86.86424C193.7682 86.9009 193.7682 86.9009 193.4883 87.21754 193.0765 87.29019 193.0765 87.29019 192.8226 87.02192 192.7613 86.87024 192.7613 86.87024 192.7582 86.81391 192.7563 86.74493 192.7563 86.74493 192.759 86.71927 192.7634 86.68225 192.7634 86.68225 192.7675 86.65825 192.7762 86.60868 192.7934 86.52685 192.82 86.40678 192.8624 86.21564 192.9256 85.94159 193.0178 85.54729 193.0201 85.53739 193.0201 85.53739 193.0224 85.5275 193.17 84.89775 193.2287 84.64701 193.2569 84.52153L194.2326 84.74082Z'})
    g18 = E(root, 'g', {'clip-path': 'url(#clip_1)'})
    g19 = E(g18, 'g', {'clip-path': 'url(#clip_2)'})
    g20 = E(g19, 'g', {'clip-path': 'url(#clip_3)'})
    E(g20, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M0 174H232.8V.1090905H0Z', 'fill': P['c01']})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M42.94553 8.800048C41.07777 8.800048 39.56365 10.31416 39.56365 12.18192V164.2546C39.56365 166.1223 41.07777 167.6364 42.94553 167.6364H56.47271C58.34047 167.6364 59.85459 166.1223 59.85459 164.2546V12.18192C59.85459 10.31416 58.34047 8.800048 56.47271 8.800048Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(0,-.000075128347,.000075128347,0,36.419866,158.18259)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 42949.9C0 19229.33 19229.28 0 42949.8 0H1974272C1997993 0 2017222 19229.33 2017222 42949.9V214745.1C2017222 238465.7 1997993 257695 1974272 257695H42949.8C19229.28 257695 0 238465.7 0 214745.1Z'})
    x21 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 -.2081738 .2081738 0 209.84632 140.245)', 'font-size': '37', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x21, 't0001', x='0 22.917803 32.0716 46.960405 59.555204 72.742008 81.895809 101.372608 120.8494 133.4442 142.59799 162.0748 181.5516 199.88141 209.0352 218.189 235.3718 243.3786 264.0024 283.47923 302.95603 322.43284 337.32164 349.91645 357.92323 382.54304 402.01985 414.61466 423.76847 453.56828 462.72209 477.05589 495.38569 507.9805 517.1343 536.6111 556.0879', y='-797', n=37)
    x22 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 -.2081738 .2081738 0 219.00595 112.141529)', 'font-size': '37', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x22, 't0002', x='0 18.333502 31.524004 49.857503 59.015 78.4955 87.653 107.1335 124.32 132.3305 165.575 183.9085 193.066 210.2525 229.733 242.3315 257.224', y='-797', n=17)
    x23 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 -.2081738 .2081738 0 219.00595 56.767305)', 'font-size': '37', 'font-family': F['f02']})
    S(x23, 't0003', x='0', y='-797', n=1)
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M159.1272 110.6909 190.9818 165.6728 222.8364 110.6909Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,150.49904,8.505585)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 698269 404553 0 809106 698269Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M177.8909 139.7091C177.8909 140.5526 178.5747 141.2364 179.4182 141.2364 180.2616 141.2364 180.9454 140.5526 180.9454 139.7091 180.9454 138.8656 180.2616 138.1818 179.4182 138.1818 178.5747 138.1818 177.8909 138.8656 177.8909 139.7091Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,168.40206,31.82109)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 19396.5C0 8684.109 8683.884 0 19396 0 30108.11 0 38792 8684.109 38792 19396.5 38792 30108.89 30108.11 38793 19396 38793 8683.884 38793 0 30108.89 0 19396.5Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M208.8727 126.6182C208.8727 127.4617 209.5565 128.1454 210.4 128.1454 211.2435 128.1454 211.9272 127.4617 211.9272 126.6182 211.9272 125.7747 211.2435 125.091 210.4 125.091 209.5565 125.091 208.8727 125.7747 208.8727 126.6182Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,197.9627,44.311609)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 19396C0 8683.884 8683.884 0 19396 0 30108.11 0 38792 8683.884 38792 19396 38792 30108.11 30108.11 38792 19396 38792 8683.884 38792 0 30108.11 0 19396Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M196.2182 116.4728C196.2182 117.256 196.902 117.891 197.7455 117.891 198.589 117.891 199.2727 117.256 199.2727 116.4728 199.2727 115.6895 198.589 115.0546 197.7455 115.0546 196.902 115.0546 196.2182 115.6895 196.2182 116.4728Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,185.88867,54.095643)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 18011C0 8063.799 8684.109 0 19396.5 0 30108.89 0 38793 8063.799 38793 18011 38793 27958.2 30108.89 36022 19396.5 36022 8684.109 36022 0 27958.2 0 18011Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M181.1636 127.0545C181.1636 127.898 181.8474 128.5818 182.6909 128.5818 183.5344 128.5818 184.2182 127.898 184.2182 127.0545 184.2182 126.211 183.5344 125.5273 182.6909 125.5273 181.8474 125.5273 181.1636 126.211 181.1636 127.0545Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,171.52463,43.895227)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 19396.5C0 8684.109 8684.109 0 19396.5 0 30108.89 0 38793 8684.109 38793 19396.5 38793 30108.89 30108.89 38793 19396.5 38793 8684.109 38793 0 30108.89 0 19396.5Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M170.6909 113.5273C170.6909 114.3708 171.3747 115.0546 172.2182 115.0546 173.0616 115.0546 173.7454 114.3708 173.7454 113.5273 173.7454 112.6838 173.0616 112 172.2182 112 171.3747 112 170.6909 112.6838 170.6909 113.5273Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,161.53232,56.801935)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 19396.5C0 8684.109 8683.884 0 19396 0 30108.11 0 38792 8684.109 38792 19396.5 38792 30108.89 30108.11 38793 19396 38793 8683.884 38793 0 30108.89 0 19396.5Z'})
    x24 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 145.55998 234.13138)', 'font-size': '37', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x24, 't0004', x='0 17.1865 36.667005 48.118505 60.717008 90.52051 108.85401 125.44852 133.45902 152.93952 166.13 185.61052 205.09102 219.98352 227.99402 247.47454 266.95503 274.9655 294.446 307.6365', y='-797', n=20)
    x25 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 213.66092 234.13138)', 'font-size': '37', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x25, 't0005', x='0', y='-797', n=1)
    x26 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 146.23743 243.70737)', 'font-size': '37', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x26, 't0006', x='0 19.4805 37.814 57.2945 66.451999 75.6095 84.767 97.3655 114.552 122.56251 139.74901 148.90651 178.71 198.1905 207.348 225.6815 242.313 250.3235 259.481 278.9615', y='-797', n=20)
    x27 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 205.9898 243.70737)', 'font-size': '37', 'font-family': F['f02']})
    S(x27, 't0007', x='0', y='-797', n=1)
    x28 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 211.7146 241.00112)', 'font-size': '27', 'font-family': F['f03']})
    S(x28, 't0008', x='0', y='-797', n=1)
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,216.78598,82.40735)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 1295180 1'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M111.6001 24.5091C110.4955 24.5091 109.6 25.40455 109.6 26.50914V149.9273C109.6 151.0318 110.4955 151.9273 111.6001 151.9273H119.6C120.7046 151.9273 121.6 151.0318 121.6 149.9273V26.50914C121.6 25.40455 120.7046 24.5091 119.6 24.5091Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(0,-.000075128347,.000075128347,0,103.24365,143.1941)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 25400.59C0 11372.23 11372.17 0 25400.46 0H1592811C1606839 0 1618211 11372.23 1618211 25400.59V126999.4C1618211 141027.8 1606839 152400 1592811 152400H25400.46C11372.17 152400 0 141027.8 0 126999.4Z'})
    x29 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 -.2081738 .2081738 0 277.25157 97.36119)', 'font-size': '37', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x29, 't0009', x='0 9.7384 29.2078 40.6482 58.9706 72.15 90.4724 109.941799 125.4152', y='-797', n=9)
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,74.723789,68.87607)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 38792.5C0 17367.99 17368.22 0 38793 0 60217.78 0 77586 17367.99 77586 38792.5 77586 60217 60217.78 77585 38793 77585 17368.22 77585 0 60217 0 38792.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,74.723789,79.492908)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 38793C0 17368.22 17368.22 0 38793 0 60217.78 0 77586 17368.22 77586 38793 77586 60217.78 60217.78 77586 38793 77586 17368.22 77586 0 60217.78 0 38793Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,74.723789,90.10981)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 38792.5C0 17367.99 17368.22 0 38793 0 60217.78 0 77586 17367.99 77586 38792.5 77586 60217 60217.78 77585 38793 77585 17368.22 77585 0 60217 0 38792.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,66.39685,74.28861)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 37407C0 16747.68 17368.22 0 38793 0 60217.78 0 77586 16747.68 77586 37407 77586 58066.31 60217.78 74814 38793 74814 17368.22 74814 0 58066.31 0 37407Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,66.39685,84.90544)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 37407.5C0 16747.91 17368.22 0 38793 0 60217.78 0 77586 16747.91 77586 37407.5 77586 58067.09 60217.78 74815 38793 74815 17368.22 74815 0 58067.09 0 37407.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,83.25897,74.28861)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 37407C0 16747.68 16747.68 0 37407 0 58066.31 0 74814 16747.68 74814 37407 74814 58066.31 58066.31 74814 37407 74814 16747.68 74814 0 58066.31 0 37407Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,83.25897,84.90544)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 37407.5C0 16747.91 16747.68 0 37407 0 58066.31 0 74814 16747.91 74814 37407.5 74814 58067.09 58066.31 74815 37407 74815 16747.68 74815 0 58067.09 0 37407.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,-.000075128347,72.22577,77.102397)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 34430 70704'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,-.000075128347,83.13936,77.102397)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 34430 70704'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,72.22577,76.994808)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,74.81244,82.40735)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,-.000075128347,74.81244,92.92366)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,83.13936,76.994808)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,-.000075128347,83.13936,87.71931)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,83.13936,87.61172)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,72.22577,76.994808)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 34430 212114'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,74.81244,71.79051)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 34430 212113'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,80.55269,71.79051)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 34430 212113'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,83.13936,76.994808)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0 34430 212114'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,74.723789,36.40091)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 37407.5C0 16747.91 17368.22 0 38793 0 60217.78 0 77586 16747.91 77586 37407.5 77586 58067.09 60217.78 74815 38793 74815 17368.22 74815 0 58067.09 0 37407.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,74.723789,47.017816)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 37407C0 16747.68 17368.22 0 38793 0 60217.78 0 77586 16747.68 77586 37407 77586 58066.31 60217.78 74814 38793 74814 17368.22 74814 0 58066.31 0 37407Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,74.723789,57.634698)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 37407C0 16747.68 17368.22 0 38793 0 60217.78 0 77586 16747.68 77586 37407 77586 58066.31 60217.78 74814 38793 74814 17368.22 74814 0 58066.31 0 37407Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,66.39685,41.605318)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 38792.5C0 17367.99 17368.22 0 38793 0 60217.78 0 77586 17367.99 77586 38792.5 77586 60217 60217.78 77585 38793 77585 17368.22 77585 0 60217 0 38792.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,66.39685,52.222116)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 38793C0 17368.22 17368.22 0 38793 0 60217.78 0 77586 17368.22 77586 38793 77586 60217.78 60217.78 77586 38793 77586 17368.22 77586 0 60217.78 0 38793Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,83.25897,41.605318)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 38792.5C0 17367.99 16747.68 0 37407 0 58066.31 0 74814 17367.99 74814 38792.5 74814 60217 58066.31 77585 37407 77585 16747.68 77585 0 60217 0 38792.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,83.25897,52.222116)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 38793C0 17368.22 16747.68 0 37407 0 58066.31 0 74814 17368.22 74814 38793 74814 60217.78 58066.31 77586 37407 77586 16747.68 77586 0 60217.78 0 38793Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,-.000075128347,72.22577,44.419038)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 34430 70704'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,-.000075128347,83.13936,44.419038)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 34430 70704'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,72.22577,44.5198)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,74.81244,49.724008)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,-.000075128347,74.81244,60.448526)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,83.13936,44.5198)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,-.000075128347,83.13936,55.036027)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,83.13936,55.136598)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,72.22577,44.5198)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 34430 212114'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,74.81244,39.10721)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 34430 212113'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,80.55269,39.10721)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 34430 212113'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,83.13936,44.5198)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0 34430 212114'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,74.723789,3.717575)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 38793C0 17368.22 17368.22 0 38793 0 60217.78 0 77586 17368.22 77586 38793 77586 60217.78 60217.78 77586 38793 77586 17368.22 77586 0 60217.78 0 38793Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,74.723789,14.334564)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 38792.5C0 17367.99 17368.22 0 38793 0 60217.78 0 77586 17367.99 77586 38792.5 77586 60217 60217.78 77585 38793 77585 17368.22 77585 0 60217 0 38792.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,74.723789,24.951355)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 38793C0 17368.22 17368.22 0 38793 0 60217.78 0 77586 17368.22 77586 38793 77586 60217.78 60217.78 77586 38793 77586 17368.22 77586 0 60217.78 0 38793Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,66.39685,9.130157)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 37407.5C0 16747.91 17368.22 0 38793 0 60217.78 0 77586 16747.91 77586 37407.5 77586 58067.09 60217.78 74815 38793 74815 17368.22 74815 0 58067.09 0 37407.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,66.39685,19.746949)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 37407.5C0 16747.91 17368.22 0 38793 0 60217.78 0 77586 16747.91 77586 37407.5 77586 58067.09 60217.78 74815 38793 74815 17368.22 74815 0 58067.09 0 37407.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,83.25897,9.130157)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 37407.5C0 16747.91 16747.68 0 37407 0 58066.31 0 74814 16747.91 74814 37407.5 74814 58067.09 58066.31 74815 37407 74815 16747.68 74815 0 58067.09 0 37407.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,83.25897,19.746949)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 37407.5C0 16747.91 16747.68 0 37407 0 58066.31 0 74814 16747.91 74814 37407.5 74814 58067.09 58066.31 74815 37407 74815 16747.68 74815 0 58067.09 0 37407.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,-.000075128347,72.22577,11.943985)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 34430 70704'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,-.000075128347,83.13936,11.943985)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 34430 70704'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,72.22577,12.044662)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,74.81244,17.248963)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,-.000075128347,74.81244,27.973374)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,83.13936,12.044662)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,-.000075128347,83.13936,22.560975)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,83.13936,22.661454)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,72.22577,12.044662)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 34430 212114'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,74.81244,6.632065)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 34430 212113'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,80.55269,6.632065)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 34430 212113'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,83.13936,12.044662)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0 34430 212114'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,74.723789,101.35119)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 38792.5C0 17367.99 17368.22 0 38793 0 60217.78 0 77586 17367.99 77586 38792.5 77586 60217 60217.78 77585 38793 77585 17368.22 77585 0 60217 0 38792.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,74.723789,112.176219)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 37407.5C0 16747.91 17368.22 0 38793 0 60217.78 0 77586 16747.91 77586 37407.5 77586 58067.09 60217.78 74815 38793 74815 17368.22 74815 0 58067.09 0 37407.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,74.723789,122.79306)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 37407.5C0 16747.91 17368.22 0 38793 0 60217.78 0 77586 16747.91 77586 37407.5 77586 58067.09 60217.78 74815 38793 74815 17368.22 74815 0 58067.09 0 37407.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,66.39685,106.763668)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 38793C0 17368.22 17368.22 0 38793 0 60217.78 0 77586 17368.22 77586 38793 77586 60217.78 60217.78 77586 38793 77586 17368.22 77586 0 60217.78 0 38793Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,66.39685,117.38057)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 38792.5C0 17367.99 17368.22 0 38793 0 60217.78 0 77586 17367.99 77586 38792.5 77586 60217 60217.78 77585 38793 77585 17368.22 77585 0 60217 0 38792.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,83.25897,106.763668)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 38793C0 17368.22 16747.68 0 37407 0 58066.31 0 74814 17368.22 74814 38793 74814 60217.78 58066.31 77586 37407 77586 16747.68 77586 0 60217.78 0 38793Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,83.25897,117.38057)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 38792.5C0 17367.99 16747.68 0 37407 0 58066.31 0 74814 17367.99 74814 38792.5 74814 60217 58066.31 77585 37407 77585 16747.68 77585 0 60217 0 38792.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,-.000075128347,72.22577,109.57753)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 34430 70704'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,-.000075128347,83.13936,109.57753)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 34430 70704'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,72.22577,109.678119)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,74.81244,114.88249)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,-.000075128347,74.81244,125.60699)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,83.13936,109.678119)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,-.000075128347,83.13936,120.194438)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,83.13936,120.29503)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,72.22577,109.678119)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 34430 212114'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,74.81244,104.26565)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 34430 212113'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,80.55269,104.26565)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 34430 212113'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,83.13936,109.678119)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0 34430 212114'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,74.723789,134.0345)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 38792.5C0 17367.99 17368.22 0 38793 0 60217.78 0 77586 17367.99 77586 38792.5 77586 60217 60217.78 77585 38793 77585 17368.22 77585 0 60217 0 38792.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,74.723789,144.65135)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 38792.5C0 17367.99 17368.22 0 38793 0 60217.78 0 77586 17367.99 77586 38792.5 77586 60217 60217.78 77585 38793 77585 17368.22 77585 0 60217 0 38792.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,74.723789,155.26818)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 38793C0 17368.22 17368.22 0 38793 0 60217.78 0 77586 17368.22 77586 38793 77586 60217.78 60217.78 77586 38793 77586 17368.22 77586 0 60217.78 0 38793Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,66.39685,139.2388)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 38793C0 17368.22 17368.22 0 38793 0 60217.78 0 77586 17368.22 77586 38793 77586 60217.78 60217.78 77586 38793 77586 17368.22 77586 0 60217.78 0 38793Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,66.39685,149.8557)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 38792.5C0 17367.99 17368.22 0 38793 0 60217.78 0 77586 17367.99 77586 38792.5 77586 60217 60217.78 77585 38793 77585 17368.22 77585 0 60217 0 38792.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,83.25897,139.2388)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 38793C0 17368.22 16747.68 0 37407 0 58066.31 0 74814 17368.22 74814 38793 74814 60217.78 58066.31 77586 37407 77586 16747.68 77586 0 60217.78 0 38793Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,83.25897,149.8557)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 38792.5C0 17367.99 16747.68 0 37407 0 58066.31 0 74814 17367.99 74814 38792.5 74814 60217 58066.31 77585 37407 77585 16747.68 77585 0 60217 0 38792.5Z'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,-.000075128347,72.22577,142.26076)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 34430 70704'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,-.000075128347,83.13936,142.26076)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 34430 70704'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,72.22577,142.15325)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,74.81244,147.5658)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,-.000075128347,74.81244,158.08203)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,83.13936,142.15325)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,-.000075128347,83.13936,152.87775)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,83.13936,152.77008)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 34430 70705'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,72.22577,142.15325)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 34430 212114'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,74.81244,136.94889)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 34430 212113'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,80.55269,136.94889)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 34430 212113'})
    E(g19, 'path', {'transform': 'matrix(-.000075128347,-0,0,.000075128347,83.13936,142.15325)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0 34430 212114'})
    x30 = E(g19, 'text', {'fill': P['c06'], 'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 56.94663 191.0394)', 'font-size': '37', 'font-family': F['f02']})
    S(x30, 't0010', x='0', y='-797', n=1)
    x31 = E(g19, 'text', {'fill': P['c06'], 'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 60.60095 192.70479)', 'font-size': '27', 'font-family': F['f03']})
    S(x31, 't0011', x='0', y='-797', n=1)
    x32 = E(g19, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 56.97525 223.51451)', 'font-size': '37', 'font-family': F['f02']})
    S(x32, 't0012', x='0', y='-797', n=1)
    x33 = E(g19, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 60.806085 225.1799)', 'font-size': '27', 'font-family': F['f03']})
    S(x33, 't0013', x='0', y='-797', n=1)
    x34 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 56.97525 256.1978)', 'font-size': '37', 'font-family': F['f02']})
    S(x34, 't0014', x='0', y='-797', n=1)
    x35 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 60.806085 257.65504)', 'font-size': '27', 'font-family': F['f03']})
    S(x35, 't0015', x='0', y='-797', n=1)
    x36 = E(g19, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 56.97525 288.67289)', 'font-size': '37', 'font-family': F['f02']})
    S(x36, 't0016', x='0', y='-797', n=1)
    x37 = E(g19, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 60.806085 290.33833)', 'font-size': '27', 'font-family': F['f03']})
    S(x37, 't0017', x='0', y='-797', n=1)
    x38 = E(g19, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 56.97525 321.35624)', 'font-size': '37', 'font-family': F['f02']})
    S(x38, 't0018', x='0', y='-797', n=1)
    x39 = E(g19, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 60.806085 322.8134)', 'font-size': '27', 'font-family': F['f03']})
    S(x39, 't0019', x='0', y='-797', n=1)
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M60.94542 157.0091 70.70133 157.009 70.70132 156.009 60.94541 156.0091ZM69.70133 158.509 73.70132 156.509 69.70131 154.509Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M60.94542 122.9728 70.70133 122.9727 70.70132 121.9727 60.94541 121.9728ZM69.70133 124.4727 73.70132 122.4727 69.70131 120.4727Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M60.94542 88.7182 70.70133 88.71814 70.70132 87.71814 60.94541 87.7182ZM69.70133 90.21814 73.70132 88.21812 69.70131 86.21814Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M60.94542 54.68181 70.70133 54.68175 70.70132 53.68175 60.94541 53.68181ZM69.70133 56.18176 73.70132 54.18173 69.70131 52.18176Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M60.94542 20.42725 70.70133 20.42719 70.70132 19.42719 60.94541 19.42725ZM69.70133 21.9272 73.70132 19.92718 69.70131 17.9272Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M95.63636 88.7182 105.3923 88.71814V87.71814L95.63636 87.7182ZM104.3923 90.21814 108.3923 88.21812 104.3923 86.21814Z'})
    g40 = E(g19, 'g', {'clip-path': 'url(#clip_4)'})
    g41 = E(g40, 'g', {'clip-path': 'url(#clip_5)'})
    g42 = E(g41, 'g', {'transform': 'matrix(.44367046,0,0,.477065,-13.321564,46.406194)'})
    E(g42, 'image', {'id': 'image_6', 'width': '128', 'height': '128', 'xlink:href': IMG('img_deb6bedff8.jpg')})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,2.487507,68.45969)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 47143.95H233771V231191.4C116891.8 231191.4 116891.8 302003.5 0 266597.5ZM19259.86 47143.95V23283.34H251434.3V208485.3C242608.9 208485.3 233771 209768.2 233771 209768.2M37363.13 23283.34V0H271549V184624.7C261491.6 184624.7 251434.3 185586.8 251434.3 185586.8'})
    x43 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 4.140869 262.2348)', 'font-size': '37', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x43, 't0020', x='0 9.7384 29.2078 48.677206 68.14661', y='-797', n=5)
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M26.69093 88.93639 36.44684 88.93633 36.44683 87.93633 26.69093 87.93639ZM35.44685 90.43633 39.44684 88.43631 35.44682 86.43633Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M124.4364 131.2636H134.1923V130.2636H124.4364ZM133.1923 132.7636 137.1923 130.7635 133.1923 128.7636Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M153.8909 131.2636H163.6468V130.2636H153.8909ZM162.6468 132.7636 166.6468 130.7635 162.6468 128.7636Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M2.363607 173.4182H61.27274V3.236384H2.363607Z', 'fill': P['c10'], 'fill-opacity': '.2'})
    g44 = E(g19, 'g', {'clip-path': 'url(#clip_7)'})
    E(g44, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.3818 159.2798H151.36725V172.76364H139.3818Z', 'fill': P['c01']})
    g45 = E(g19, 'g', {'clip-path': 'url(#clip_8)'})
    E(g45, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M144.08 159.2798H146.75637V161.30527H144.08Z', 'fill': P['c11']})
    E(g45, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M148.6182 159.2798H151.29456V165.52982H148.6182Z', 'fill': P['c11']})
    E(g45, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.5418 159.2798H142.27635V172.76364H139.5418Z', 'fill': P['c11']})
    g46 = E(g19, 'g', {'clip-path': 'url(#clip_9)'})
    E(g46, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.3818 144.6621H151.36725V155.09091H139.3818Z', 'fill': P['c01']})
    g47 = E(g19, 'g', {'clip-path': 'url(#clip_10)'})
    E(g47, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.5418 144.6426H142.27635V151.3803H139.5418Z', 'fill': P['c05']})
    E(g47, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M144.08 144.6426H146.75637V154.89565H144.08Z', 'fill': P['c05']})
    E(g47, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M148.6182 144.6426H151.29456V150.32572H148.6182Z', 'fill': P['c05']})
    g48 = E(g19, 'g', {'clip-path': 'url(#clip_11)'})
    E(g48, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.3818 126.7714H151.34214V140.47281H139.3818Z', 'fill': P['c01']})
    g49 = E(g19, 'g', {'clip-path': 'url(#clip_12)'})
    E(g49, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.5702 126.7518H142.30738V133.6319H139.5702Z', 'fill': P['c07']})
    E(g49, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M144.033 126.7518H146.82968V140.45319H144.033Z', 'fill': P['c07']})
    E(g49, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M148.5554 126.7518H151.2926V129.04517H148.5554Z', 'fill': P['c07']})
    g50 = E(g19, 'g', {'clip-path': 'url(#clip_13)'})
    E(g50, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.3818 110.1937H151.36725V122.3636H139.3818Z', 'fill': P['c01']})
    g51 = E(g19, 'g', {'clip-path': 'url(#clip_14)'})
    E(g51, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.5418 110.1454H142.27635V113.21685H139.5418Z', 'fill': P['c04']})
    E(g51, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M144.08 110.1454H146.75637V122.3153H144.08Z', 'fill': P['c04']})
    E(g51, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M148.6182 110.1454H151.29456V117.331439H148.6182Z', 'fill': P['c04']})
    g52 = E(g19, 'g', {'clip-path': 'url(#clip_15)'})
    E(g52, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.3818 92.2738H151.36725V106.000019H139.3818Z', 'fill': P['c01']})
    g53 = E(g19, 'g', {'clip-path': 'url(#clip_16)'})
    E(g53, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M139.5418 92.47566H142.27635V94.5519H139.5418Z', 'fill': P['c08']})
    E(g53, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M144.08 92.47566H146.75637V99.050388H144.08Z', 'fill': P['c08']})
    E(g53, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M148.6182 92.47566H151.29456V105.91351H148.6182Z', 'fill': P['c08']})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M106.8727 173.4182H228.4V88.54544H106.8727Z', 'fill': P['c12'], 'fill-opacity': '.2'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M130.7636 27.12725 162.6182 82.10906 194.4727 27.12725Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,123.43648,88.23626)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 698269 404553 0 809106 698269Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M182.0364 42.94532 174.3406 56.36363H151.2529L139.709 36.23629 143.5568 29.52725H174.3406Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,131.97156,112.80075)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c13'], 'd': 'M537557 170412.5 439821.2 0H146607.6L0 255617.3 48867.16 340822H439821.2Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M149.5272 56.14548C149.5272 56.98897 150.211 57.67276 151.0545 57.67276 151.898 57.67276 152.5818 56.98897 152.5818 56.14548 152.5818 55.30198 151.898 54.6182 151.0545 54.6182 150.211 54.6182 149.5272 55.30198 149.5272 56.14548Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,141.3394,111.55167)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 19396.5C0 8684.109 8684.109 0 19396.5 0 30108.89 0 38793 8684.109 38793 19396.5 38793 30108.89 30108.89 38793 19396.5 38793 8684.109 38793 0 30108.89 0 19396.5Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M180.7272 42.94544C180.7272 43.72869 181.3622 44.36363 182.1454 44.36363 182.9287 44.36363 183.5636 43.72869 183.5636 42.94544 183.5636 42.1622 182.9287 41.52725 182.1454 41.52725 181.3622 41.52725 180.7272 42.1622 180.7272 42.94544Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,171.10825,124.25031)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 18011C0 8063.799 8063.799 0 18011 0 27958.2 0 36022 8063.799 36022 18011 36022 27958.2 27958.2 36022 18011 36022 8063.799 36022 0 27958.2 0 18011Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M167.8546 32.90911C167.8546 33.69233 168.5383 34.32725 169.3818 34.32725 170.2253 34.32725 170.909 33.69233 170.909 32.90911 170.909 32.12588 170.2253 31.49096 169.3818 31.49096 168.5383 31.49096 167.8546 32.12588 167.8546 32.90911Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,158.82611,133.82633)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 18010.5C0 8063.575 8683.884 0 19396 0 30108.11 0 38792 8063.575 38792 18010.5 38792 27957.42 30108.11 36021 19396 36021 8683.884 36021 0 27957.42 0 18010.5Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M152.8 43.38182C152.8 44.16506 153.4838 44.80001 154.3273 44.80001 155.1708 44.80001 155.8545 44.16506 155.8545 43.38182 155.8545 42.59858 155.1708 41.96363 154.3273 41.96363 153.4838 41.96363 152.8 42.59858 152.8 43.38182Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,144.46207,123.83395)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 18011C0 8063.799 8684.109 0 19396.5 0 30108.89 0 38793 8063.799 38793 18011 38793 27958.2 30108.89 36022 19396.5 36022 8684.109 36022 0 27958.2 0 18011Z'})
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M142.3272 29.96366C142.3272 30.80716 143.011 31.49094 143.8545 31.49094 144.698 31.49094 145.3818 30.80716 145.3818 29.96366 145.3818 29.12017 144.698 28.43638 143.8545 28.43638 143.011 28.43638 142.3272 29.12017 142.3272 29.96366Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000075128347,0,0,.000075128347,134.46965,136.53253)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 19396.5C0 8684.109 8684.109 0 19396.5 0 30108.89 0 38793 8684.109 38793 19396.5 38793 30108.89 30108.89 38793 19396.5 38793 8684.109 38793 0 30108.89 0 19396.5Z'})
    x54 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 119.48628 315.31916)', 'font-size': '37', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x54, 't0021', x='0 20.623803 40.100606 56.728406 64.73521 84.21201 97.39881 115.72861 135.2054 153.5352 162.689 170.6958 187.8786 206.2084 218.8032 226.81002 246.2868 265.7636 273.77043 293.24723 306.43403', y='-797', n=21)
    x55 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 187.34879 315.31916)', 'font-size': '37', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x55, 't0022', x='0', y='-797', n=1)
    x56 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 120.04445 324.8952)', 'font-size': '37', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x56, 't0023', x='0 19.4805 37.814 57.2945 66.451999 75.6095 84.767 97.3655 114.552 122.56251 139.74901 148.90651 178.71 198.1905 207.348 225.6815 242.313 250.3235 259.481 278.9615', y='-797', n=20)
    x57 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 179.79685 324.8952)', 'font-size': '37', 'font-family': F['f02']})
    S(x57, 't0024', x='0', y='-797', n=1)
    x58 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 185.52162 322.1889)', 'font-size': '27', 'font-family': F['f03']})
    S(x58, 't0025', x='0', y='-797', n=1)
    x59 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 189.20561 267.8555)', 'font-size': '32', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x59, 't0026', x='0 16.041602 32.083204 47.5488 55.558404 72.752 88.2176', y='-797', n=7)
    x60 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 186.63899 275.97428)', 'font-size': '32', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x60, 't0027', x='0 21.196803 38.393606 55.590406 71.63521 83.104007 90.5408 112.8896', y='-797', n=8)
    x61 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 182.10688 283.8849)', 'font-size': '32', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x61, 't0028', x='0 13.750401 30.9248 54.979204 71.03361 82.48001 89.926418 107.100818 115.123218 131.17761 143.77602 156.37442', y='-797', n=12)
    x62 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2081738 0 -0 .2081738 189.38213 292.00367)', 'font-size': '32', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x62, 't0029', x='0 17.760003 34.944005 52.128007 69.31201', y='-797', n=5)
    E(g19, 'path', {'transform': 'matrix(.95413,0,0,-.95413,-1.3289986,166.57898)', 'd': 'M106.8727 88.32725H228.4V3.454571H106.8727Z', 'fill': P['c14'], 'fill-opacity': '.2'})
    g63 = E(g19, 'g', {'clip-path': 'url(#clip_17)'})
    E(g63, 'image', {'x': '169', 'y': '83', 'width': '19', 'height': '32', 'xlink:href': IMG('img_2869bf2a7d.png')})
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
