"""Dựng lại hình neurips25-0027_fig1 dưới dạng SVG có thể chỉnh sửa.

C-LoRA: Contextual Low-Rank Adaptation for Uncertainty Estimation in Large Language Models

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
    'width': '399.84',
    'height': '133.44',
    'viewBox': '0 0 399.84 133.44',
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
    'c03': '#f2f2f2',
    'c04': '#024059',
    'c05': '#bfcaf0',
    'c06': '#042433',
    'c07': '#3a3a3a',
    'c08': '#efb4b5',
    'c09': '#156082',
    'c10': '#a02b93',
    'c11': '#d1d1d1',
    'c12': '#f6c6ad',
    'c13': '#e97132',
    'c14': '#c49500',
    'c15': '#a6a6a6',
    'c16': '#4ea72e',
    'c17': '#410c3b',
    'c18': '#0f9ed5',
    'c19': '#46b1e1',
    'c20': '#b4e5a2',
    'c21': '#f2cfee',
    'c22': '#83cbeb',
}
P = PALETTE

FONTS = {
    'f01': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAC+TimesNewRomanPSMT, 'Times New Roman', Times, serif
    'f02': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAE+CambriaMath, sans-serif
    'f03': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAG+CambriaMath, sans-serif
    'f04': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAI+TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f05': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAK+TimesNewRomanPSMT, 'Times New Roman', Times, serif
}
F = FONTS

LABELS = {
    't0001': '. . . ',
    't0002': 'MLP',
    't0003': 'Attention',
    't0004': 'MLP',
    't0005': 'Attention',
    't0006': 'MLP',
    't0007': 'Attention',
    't0008': 'LLM',
    't0009': 'W',
    't0010': '0',
    't0011': 'Q',
    't0012': 'W',
    't0013': '0',
    't0014': 'K',
    't0015': 'W',
    't0016': '0',
    't0017': 'V',
    't0018': 'W',
    't0019': '0',
    't0020': '𝐳',
    't0021': '. . ',
    't0022': '. . . ',
    't0023': 'h',
    't0024': '𝜑',
    't0025': '𝜇',
    't0026': 'E',
    't0027': 'Ω',
    't0028': 'E',
    't0029': '𝒩',
    't0030': '(',
    't0031': '𝜇',
    't0032': 'E',
    't0033': ',',
    't0034': 'Ω',
    't0035': 'E',
    't0036': '2',
    't0037': ')',
    't0038': 'Prompt',
    't0039': ': Answer (True/False)',
    't0040': 'B',
    't0041': 'A',
    't0042': 'E',
    't0043': '𝐱',
    't0044': 'T',
    't0045': 'F',
    't0046': '. . . ',
    't0047': 'W',
    't0048': '0',
    't0049': 'B',
    't0050': 'A',
    't0051': '𝜇',
    't0052': 'A',
    't0053': 'Ω',
    't0054': 'A',
    't0055': '𝒩',
    't0056': '(',
    't0057': '𝜇',
    't0058': 'A',
    't0059': ',',
    't0060': 'Ω',
    't0061': 'A',
    't0062': '2',
    't0063': ')',
    't0064': 'Input',
    't0065': ': ',
    't0066': '𝑿',
    't0067': 'Output:',
    't0068': '𝑝',
    't0069': '𝜃',
    't0070': '(',
    't0071': '𝑦',
    't0072': '∗',
    't0073': '|',
    't0074': 'x',
    't0075': '∗',
    't0076': ',',
    't0077': '𝒟',
    't0078': ')',
    't0079': 'Lightweight ',
    't0080': 'LoRA',
    't0081': 'Standard ',
    't0082': 'LoRA',
    't0083': 'Contextual',
    't0084': 'Module',
    't0085': 'C',
    't0086': '-',
    't0087': 'LoRA',
    't0088': 'BLoB',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-106.44,721.56)', 'd': 'M106.44 588.12H506.28V721.56H106.44Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M0 0H1061V357H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M0 .05454457H1060.8V357.00004H0Z'})
    g5 = E(g1, 'mask', {'id': 'mask_4'})
    g6 = E(g5, 'g', {'transform': 'matrix(.08143201,0,0,.08143202,241.5401,36.901369)'})
    E(g6, 'image', {'id': 'image_5', 'width': '169', 'height': '113', 'xlink:href': IMG('img_b9b6eca74f.png')})
    g7 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g7, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M258.5272 182.6909H376.3454V58.76363H258.5272Z'})
    g8 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g8, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M258.1091 58.74545H376.3636V182.89095H258.1091Z'})
    g9 = E(g1, 'mask', {'id': 'mask_9'})
    g10 = E(g9, 'g', {'transform': 'matrix(.081432018,0,0,.08143202,98.0501,66.61724)'})
    E(g10, 'image', {'id': 'image_10', 'width': '540', 'height': '568', 'xlink:href': IMG('img_d76aa221a8.png')})
    g11 = E(g1, 'mask', {'id': 'mask_12'})
    g12 = E(g11, 'g', {'transform': 'matrix(.08143201,0,0,.08143201,362.79234,64.58825)'})
    E(g12, 'image', {'id': 'image_13', 'width': '170', 'height': '114', 'xlink:href': IMG('img_94ae0e8732.png')})
    g13 = E(g1, 'mask', {'id': 'mask_15'})
    g14 = E(g13, 'g', {'transform': 'matrix(.081432,0,0,.08143201,168.00699,31.526822)'})
    E(g14, 'image', {'id': 'image_16', 'width': '414', 'height': '405', 'xlink:href': IMG('img_08c66a899a.png')})
    g15 = E(g1, 'mask', {'id': 'mask_18'})
    g16 = E(g15, 'g', {'transform': 'matrix(.081432,0,0,.08143201,317.43473,28.758168)'})
    E(g16, 'use', {'xlink:href': '#image_16', 'x': '0', 'y': '0', 'width': '414', 'height': '405'})
    g17 = E(root, 'g', {})
    g18 = E(g17, 'g', {'clip-path': 'url(#clip_1)'})
    g19 = E(g18, 'g', {'clip-path': 'url(#clip_2)'})
    g20 = E(g19, 'g', {'clip-path': 'url(#clip_3)'})
    E(g20, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M0 357H1060.8V.05454457H0Z', 'fill': P['c01']})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M.9636218 280.9505C.9636218 290.3667 8.596963 298 18.01317 298H233.2959C242.7121 298 250.3454 290.3667 250.3454 280.9505V67.63136C250.3454 58.21516 242.7121 50.58182 233.2959 50.58182H18.01317C8.596963 50.58182 .9636218 58.21516 .9636218 67.63136Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,1.9196501,23.580437)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 216529.2C0 96943.44 96943.43 0 216529.2 0H2950620C3070205 0 3167149 96943.44 3167149 216529.2V2925682C3167149 3045267 3070205 3142211 2950620 3142211H216529.2C96943.43 3142211 0 3045267 0 2925682Z'})
    x21 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07122203 .039479004 -.039479004 .07122203 8.712399 218.81049)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x21, 't0001', x='0 20.625498 41.250997 61.876497 82.50199 103.12749', y='-1636', n=6)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M13.83638 260.2546H131.2182V115.6H13.83638Z', 'fill': P['c03']})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,6.7241499,37.66815)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H1490749V1837113H0Z'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M22.78181 224.4728H122.2728V199.3818H22.78181Z', 'fill': P['c05']})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,10.062853,51.022996)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H1263535V318655H0Z'})
    x22 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 21.707966 191.37786)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x22, 't0002', x='0 73.3305 123.75299', y='-1636', n=3)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M22.78181 179.0909H122.2728V141.1272H22.78181Z', 'fill': P['c08']})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,10.062853,67.960887)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H1263535V482139H0Z'})
    x23 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 15.9229 210.67725)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x23, 't0003', x='0 59.585699 82.4854 105.3851 142.0628 183.3055 206.2052 229.1049 270.3476', y='-1636', n=9)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M40.23638 242.8H157.6182V98.14543H40.23638Z', 'fill': P['c03']})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,16.577424,44.18273)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H1490749V1837113H0Z'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M49.18181 207.0182H148.6728V181.9272H49.18181Z', 'fill': P['c05']})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,19.916125,57.537576)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H1263535V318655H0Z'})
    x24 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 31.55692 197.8924)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x24, 't0004', x='0 73.3305 123.75299', y='-1636', n=3)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M49.18181 161.6364H148.6728V123.6728H49.18181Z', 'fill': P['c08']})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,19.916125,74.475429)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H1263535V482138H0Z'})
    x25 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 25.771855 217.19179)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x25, 't0005', x='0 59.585699 82.4854 105.3851 142.0628 183.3055 206.2052 229.1049 270.3476', y='-1636', n=9)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M117.0364 208.5454H234.6364V63.89095H117.0364Z', 'fill': P['c03']})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,45.241495,56.967576)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H1493520V1837112H0Z'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M125.9818 172.7636H225.6909V147.6728H125.9818Z', 'fill': P['c05']})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,48.580186,70.32242)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H1266306V318654H0Z'})
    x26 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 60.245008 210.67725)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x26, 't0006', x='0 73.3305 123.75299', y='-1636', n=3)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M125.9818 127.3818H225.6909V89.41818H125.9818Z', 'fill': P['c08']})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,48.580186,87.26027)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H1266306V482138H0Z'})
    x27 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 54.45994 230.05808)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x27, 't0007', x='0 59.585699 82.4854 105.3851 142.0628 183.3055 206.2052 229.1049 270.3476', y='-1636', n=9)
    x28 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 7.9005 166.21537)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x28, 't0008', x='0 50.414197 100.82839', y='-1636', n=3)
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,-.00002938819,85.79465,87.41639)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-dasharray': '76200,57150', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 583442 335050'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,85.79465,101.26656)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-dasharray': '76200,57150', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 585216 338328'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M334.6454 33.31803 334.6455 53.22724 331.6455 53.22725 331.6454 33.31803ZM337.6455 51.72723 333.1455 60.72724 328.6455 51.72725Z', 'fill': P['c10']})
    x29 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 131.62783 199.1139)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x29, 't0009', x='0', y='-1636', n=1)
    x30 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 137.24308 201.06824)', 'font-size': '61', 'font-family': F['f03']})
    S(x30, 't0010', x='0', y='-1636', n=1)
    x31 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 138.09589 195.69374)', 'font-size': '61', 'font-family': F['f03']})
    S(x31, 't0011', x='0', y='-1636', n=1)
    x32 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 136.96427 207.66428)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x32, 't0012', x='0', y='-1636', n=1)
    x33 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 142.5795 209.21146)', 'font-size': '61', 'font-family': F['f03']})
    S(x33, 't0013', x='0', y='-1636', n=1)
    x34 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 143.43235 205.05841)', 'font-size': '61', 'font-family': F['f03']})
    S(x34, 't0014', x='0', y='-1636', n=1)
    x35 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 143.94789 215.07456)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x35, 't0015', x='0', y='-1636', n=1)
    x36 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 149.56313 216.6218)', 'font-size': '61', 'font-family': F['f03']})
    S(x36, 't0016', x='0', y='-1636', n=1)
    x37 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 150.41596 212.46875)', 'font-size': '61', 'font-family': F['f03']})
    S(x37, 't0017', x='0', y='-1636', n=1)
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,-.00002938819,137.74826,56.191225)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-dasharray': '76200,57150', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 739242 1458791'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,145.56572,108.02543)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-dasharray': '76200,57150', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 546598 267002'})
    x38 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 180.61292 161.9809)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x38, 't0018', x='0', y='-1636', n=1)
    x39 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 186.22817 163.28382)', 'font-size': '61', 'font-family': F['f03']})
    S(x39, 't0019', x='0', y='-1636', n=1)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M690.3821 87.01819C683.0516 87.01819 677.1091 92.96074 677.1091 100.2912V153.3815C677.1091 160.712 683.0516 166.6546 690.3821 166.6546H780.3451C787.6756 166.6546 793.6182 160.712 793.6182 153.3815V100.2912C793.6182 92.96074 787.6756 87.01819 780.3451 87.01819Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,254.27742,102.32518)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-dasharray': '76200,57150', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 168567.7C0 75470.32 75470.34 0 168567.7 0H842814.3C935911.7 0 1011382 75470.32 1011382 168567.7V1311098C1011382 1404196 935911.7 1479666 842814.3 1479666H168567.7C75470.34 1479666 0 1404196 0 1311098Z'})
    x40 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 274.18186 248.95026)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x40, 't0020', x='0', y='-1636', n=1)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M699.3637 92.9091C697.3152 92.9091 695.6546 94.61856 695.6546 96.72729 695.6546 98.83602 697.3152 100.5455 699.3637 100.5455 701.4122 100.5455 703.0728 98.83602 703.0728 96.72729 703.0728 94.61856 701.4122 92.9091 699.3637 92.9091Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,261.19917,100.12651)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 47105.5C0 21089.85 21710.16 0 48491 0 75271.84 0 96982 21089.85 96982 47105.5 96982 73121.15 75271.84 94211 48491 94211 21710.16 94211 0 73121.15 0 47105.5Z'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M716.6 92.90905C714.5515 92.90905 712.8909 94.61851 712.8909 96.72723 712.8909 98.83596 714.5515 100.5454 716.6 100.5454 718.6484 100.5454 720.309 98.83596 720.309 96.72723 720.309 94.61851 718.6484 92.90905 716.6 92.90905Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,267.6323,100.12653)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 47105C0 21089.63 21710.16 0 48491 0 75271.84 0 96982 21089.63 96982 47105 96982 73120.37 75271.84 94210 48491 94210 21710.16 94210 0 73120.37 0 47105Z'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M753.4728 92.47279C751.4243 92.47279 749.7637 94.23108 749.7637 96.40003 749.7637 98.56899 751.4243 100.3273 753.4728 100.3273 755.5212 100.3273 757.1818 98.56899 757.1818 96.40003 757.1818 94.23108 755.5212 92.47279 753.4728 92.47279Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,281.3943,100.28935)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 47105.5C0 21089.85 22330.24 0 49876 0 77421.75 0 99752 21089.85 99752 47105.5 99752 73121.15 77421.75 94211 49876 94211 22330.24 94211 0 73121.15 0 47105.5Z'})
    x41 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 273.01087 232.501)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x41, 't0021', x='0 20.625498 41.250997 61.876497', y='-1636', n=4)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M688.0182 144.8364C685.9697 144.8364 684.3091 146.5947 684.3091 148.7637 684.3091 150.9326 685.9697 152.6909 688.0182 152.6909 690.0666 152.6909 691.7272 150.9326 691.7272 148.7637 691.7272 146.5947 690.0666 144.8364 688.0182 144.8364Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,256.96467,80.74569)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 47105.5C0 21089.85 22330.47 0 49876.5 0 77422.53 0 99753 21089.85 99753 47105.5 99753 73121.15 77422.53 94211 49876.5 94211 22330.47 94211 0 73121.15 0 47105.5Z'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M706.1273 144.8364C704.0788 144.8364 702.4182 146.5947 702.4182 148.7637 702.4182 150.9326 704.0788 152.6909 706.1273 152.6909 708.1758 152.6909 709.8364 150.9326 709.8364 148.7637 709.8364 146.5947 708.1758 144.8364 706.1273 144.8364Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,263.72355,80.74569)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 47105.5C0 21089.85 22330.47 0 49876.5 0 77422.53 0 99753 21089.85 99753 47105.5 99753 73121.15 77422.53 94211 49876.5 94211 22330.47 94211 0 73121.15 0 47105.5Z'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M723.9091 144.8364C721.9209 144.8364 720.3091 146.5947 720.3091 148.7637 720.3091 150.9327 721.9209 152.691 723.9091 152.691 725.8973 152.691 727.5091 150.9327 727.5091 148.7637 727.5091 146.5947 725.8973 144.8364 723.9091 144.8364Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,270.40098,80.74569)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 45720C0 20469.54 22330.47 0 49876.5 0 77422.53 0 99753 20469.54 99753 45720 99753 70970.46 77422.53 91440 49876.5 91440 22330.47 91440 0 70970.46 0 45720Z'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M769.1819 145.491C767.1334 145.491 765.4728 147.2493 765.4728 149.4182 765.4728 151.5872 767.1334 153.3455 769.1819 153.3455 771.2304 153.3455 772.891 151.5872 772.891 149.4182 772.891 147.2493 771.2304 145.491 769.1819 145.491Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,287.25743,80.50137)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 47105.5C0 21089.85 22330.24 0 49876 0 77421.75 0 99752 21089.85 99752 47105.5 99752 73121.15 77421.75 94211 49876 94211 22330.24 94211 0 73121.15 0 47105.5Z'})
    x42 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 275.58235 212.79447)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x42, 't0022', x='0 20.625498 41.250997 61.876497 82.50199 103.12749', y='-1636', n=6)
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,-.00002938819,-0,262.5208,97.19326)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 561051 143340'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,262.5428,97.24216)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 562715 85240'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,262.5428,97.24216)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 562715 311686'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,262.5428,97.22182)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 570335 886491'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,-.00002938819,-0,268.96766,97.19326)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 561051 362708'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,-.00002938819,-0,269.00898,97.24216)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 562715 134128'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,268.97596,97.24216)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 562715 92318'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,268.9759,97.22182)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 570335 667123'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,282.73796,97.33375)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 574145 199946'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,-.00002938819,-0,282.6796,97.354129)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 566525 374859'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,-.00002938819,-0,282.73844,97.354129)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 566525 601305'})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,-.00002938819,-0,282.69715,97.30523)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 564861 829885'})
    x43 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 287.41413 229.65091)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x43, 't0023', x='0', y='-1636', n=1)
    x44 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 291.09974 231.03522)', 'font-size': '61', 'font-family': F['f03']})
    S(x44, 't0024', x='0', y='-1636', n=1)
    x45 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 255.8068 197.3224)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x45, 't0025', x='0', y='-1636', n=1)
    x46 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 259.49244 198.70676)', 'font-size': '61', 'font-family': F['f03']})
    S(x46, 't0026', x='0', y='-1636', n=1)
    x47 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 287.6514 198.46244)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x47, 't0027', x='0', y='-1636', n=1)
    x48 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 292.2235 199.84677)', 'font-size': '61', 'font-family': F['f03']})
    S(x48, 't0028', x='0', y='-1636', n=1)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M733.0835 165.5825 704.343 185.6499 705.2017 186.8798 733.9422 166.8123ZM703.8748 183.2326 700.6728 189.1272 707.3097 188.1521Z', 'fill': P['c10']})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M733.3961 166.086 761.0894 185.6314 760.2244 186.8569 732.5311 167.3115ZM761.5698 183.2165 764.7419 189.1272 758.11 188.1185Z', 'fill': P['c10']})
    x49 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 260.51759 182.66461)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x49, 't0029', x='0', y='-1636', n=1)
    x50 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 267.26557 182.66461)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x50, 't0030', x='0', y='-1636', n=1)
    x51 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 270.0648 182.66461)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x51, 't0031', x='0', y='-1636', n=1)
    x52 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 273.75044 183.96756)', 'font-size': '61', 'font-family': F['f03']})
    S(x52, 't0032', x='0', y='-1636', n=1)
    x53 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 277.15428 182.66461)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x53, 't0033', x='0', y='-1636', n=1)
    x54 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 279.67359 182.66461)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x54, 't0034', x='0', y='-1636', n=1)
    x55 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 284.24565 184.21184)', 'font-size': '61', 'font-family': F['f03']})
    S(x55, 't0035', x='0', y='-1636', n=1)
    x56 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 284.24565 179.97736)', 'font-size': '61', 'font-family': F['f03']})
    S(x56, 't0036', x='0', y='-1636', n=1)
    x57 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 287.6495 182.66461)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x57, 't0037', x='0', y='-1636', n=1)
    g58 = E(g19, 'g', {'mask': 'url(#mask_4)'})
    g59 = E(g58, 'g', {'transform': 'matrix(.08143201,0,0,.08143202,241.5401,36.901369)'})
    E(g59, 'image', {'id': 'image_6', 'width': '169', 'height': '113', 'xlink:href': IMG('img_1f4831c02d.png')})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M.9636218 30.2546C.9636218 32.44363 2.738161 34.21819 4.927167 34.21819H246.3819C248.5709 34.21819 250.3454 32.44363 250.3454 30.2546V14.39997C250.3454 12.21094 248.5709 10.43638 246.3819 10.43638H4.927167C2.738161 10.43638 .9636218 12.21094 .9636218 14.39997Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,1.9196501,122.03172)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 50337.59C0 22536.91 22536.65 0 50337.02 0H3116812C3144612 0 3167149 22536.91 3167149 50337.59V251691.4C3167149 279492.1 3144612 302029 3116812 302029H50337.02C22536.65 302029 0 279492.1 0 251691.4Z'})
    x60 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 8.089977 262.14228)', 'font-size': '82.99999', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x60, 't0038', x='0 50.414197 85.55639 126.84058 195.5978 241.44699', y='-1636', n=6)
    x61 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 29.989249 262.14228)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x61, 't0039', x='0 22.916302 38.9436 98.5459 139.8052 171.85152 231.45381 268.1481 295.6294 316.22169 343.70298 391.18727 418.66856 459.92784 496.62214 519.53848 565.36276 602.057 624.9733 657.0196 693.71389', y='-1636', n=21)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M126.9364 34.30649 126.9495 42.75225 123.9495 42.75691 123.9364 34.31116ZM129.9472 41.24758 125.4612 50.25457 120.9472 41.26158Z', 'fill': P['c10']})
    g62 = E(g19, 'g', {'clip-path': 'url(#clip_7)'})
    g63 = E(g62, 'g', {'clip-path': 'url(#clip_8)'})
    g64 = E(g63, 'g', {'mask': 'url(#mask_9)'})
    g65 = E(g64, 'g', {'transform': 'matrix(.081432018,0,0,.08143202,98.0501,66.61724)'})
    E(g65, 'image', {'id': 'image_11', 'width': '540', 'height': '568', 'xlink:href': IMG('img_2c776efcd9.jpg')})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M570.6364 150.0728 580.8909 191.0909H633.0364L643.291 150.0728Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,214.53864,63.482126)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 520931 130232.3 0H792480.7L922713 520931Z'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M643.2909 307.3818 633.0364 266.3636H580.8909L570.6364 307.3818Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(-.00002938819,-0,0,-.00002938819,241.65547,35.388093)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 520931 130232.3 0H792480.7L922713 520931Z'})
    x66 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 226.01642 162.30663)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x66, 't0040', x='0', y='-1636', n=1)
    x67 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 226.06311 207.01279)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x67, 't0041', x='0', y='-1636', n=1)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M586.1272 253.2728H628.2364V219.2364H586.1272Z', 'fill': P['c15']})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,220.32025,40.27397)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H534786V432262H0Z'})
    x68 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 223.87273 182.25746)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x68, 't0042', x='0', y='-1636', n=1)
    x69 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 227.89992 183.64182)', 'font-size': '61', 'font-family': F['f03']})
    S(x69, 't0043', x='0', y='-1636', n=1)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M586.1272 206.5818H628.2364V200.4728H586.1272Z', 'fill': P['c09']})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,220.32025,57.700448)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H534786V77585H0Z'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M546.2 236.3306H552.6694V242.8H555.0034V236.3306H561.4728V233.7784H555.0034V227.3091H552.6694V233.7784H546.2Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,205.41823,44.18273)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M0 82161.17H82161.24V0H111802.8V82161.17H193964V114573.8H111802.8V196735H82161.24V114573.8H0Z'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M193.7136 316.514 193.7137 345.5818H192.2137L192.2136 316.514ZM195.9637 344.5818 192.9637 350.5818 189.9637 344.5818Z'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,73.335529,16.740174)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0 636839 1'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M200.6 339.4546H213.0364V316.5454H200.6Z', 'fill': P['c09']})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,76.42994,8.108337)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0H157942V290946H0Z'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M220.2364 327.4546H232.6728V316.5454H220.2364Z', 'fill': P['c13']})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,83.758838,12.587097)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0H157942V138546H0Z'})
    x70 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 76.682918 155.3849)', 'font-size': '72.99999', 'font-family': F['f05']})
    S(x70, 't0044', x='0', y='-1636', n=1)
    x71 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 84.84475 155.54778)', 'font-size': '72.99999', 'font-family': F['f05']})
    S(x71, 't0045', x='0', y='-1636', n=1)
    x72 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.06786788 .045001314 -.045001314 .06786788 -40.201234 214.2189)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x72, 't0046', x='0 20.625498 41.250997 61.876497 82.50199 103.12749', y='-1636', n=6)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M628.2364 204.7136H661.3636V66.89792L660.6136 67.64792H734.9086L734.1586 66.89792V72.29259H735.6586V66.14792H659.8636V203.9636L660.6136 203.2136H628.2364ZM731.9086 71.29259 734.9086 77.29259 737.9086 71.29259Z', 'fill': P['c10']})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,165.35372,18.205925)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 141949.6C0 63553.01 63552.92 0 141949.4 0H2584624C2663021 0 2726574 63553.01 2726574 141949.6V2024901C2726574 2103298 2663021 2166851 2584624 2166851H141949.4C63552.92 2166851 0 2103298 0 2024901Z'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,161.60782,2.408142)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 353044.4C0 158063.4 158063.2 0 353043.9 0H4501589C4696570 0 4854633 158063.4 4854633 353044.4V3587187C4854633 3782168 4696570 3940232 4501589 3940232H353043.9C158063.2 3940232 0 3782168 0 3587187Z'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,252.32305,40.762605)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 143501.9C0 64247.98 64248.06 0 143502.1 0H1458083C1537337 0 1601585 64247.98 1601585 143501.9V2062141C1601585 2141395 1537337 2205643 1458083 2205643H143502.1C64248.06 2205643 0 2141395 0 2062141Z'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M686.4941 233.5697 683.4941 233.5802 683.5045 236.5801 686.5045 236.5697ZM680.4941 233.5906 677.4941 233.6011 677.5046 236.6011 680.5046 236.5906ZM674.4941 233.6116 671.4941 233.6221 671.5046 236.6221 674.5046 236.6116ZM668.4942 233.6325 665.4942 233.643 665.5047 236.643 668.5046 236.6325ZM662.4942 233.6535 659.4942 233.664 659.5047 236.664 662.5047 236.6535ZM656.4942 233.6744 653.4943 233.6849 653.5047 236.6849 656.5047 236.6744ZM650.4943 233.6954 647.4943 233.7059 647.5048 236.7059 650.5048 236.6954ZM644.4943 233.7164 641.4943 233.7268 641.5048 236.7268 644.5048 236.7163ZM638.4944 233.7373 635.8402 233.7466 635.8506 236.7466 638.5048 236.7373ZM637.3297 230.7414 628.3454 235.2728 637.3611 239.7413Z', 'fill': P['c10']})
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,256.72038,59.736276)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0C65804.81 0 119150.1 8890.188 119150.1 19856.79V571732.2C119150.1 582698.8 172495.5 591589 238300.3 591589 172495.5 591589 119150.1 600479.2 119150.1 611445.8V1163321C119150.1 1174288 65804.81 1183178 0 1183178'})
    x73 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 329.82499 159.04935)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x73, 't0047', x='0', y='-1636', n=1)
    x74 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 335.44023 160.43369)', 'font-size': '61', 'font-family': F['f03']})
    S(x74, 't0048', x='0', y='-1636', n=1)
    g75 = E(g19, 'g', {'mask': 'url(#mask_12)'})
    g76 = E(g75, 'g', {'transform': 'matrix(.08143201,0,0,.08143201,362.79234,64.58825)'})
    E(g76, 'image', {'id': 'image_14', 'width': '170', 'height': '114', 'xlink:href': IMG('img_7e65b92bd8.png')})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M973.6181 196.7636 983.8182 237.5636H1036.291L1046.491 196.7636Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,364.94349,46.137117)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 518160 129540.4 0H795944.5L925484 518160Z'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M1045.836 291.2364 1035.636 250.4364H983.3818L973.1818 291.2364Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(-.00002938819,-0,0,-.00002938819,391.8974,41.332597)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 518160 129540.1 0H793173L922713 518160Z'})
    x77 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 376.4423 169.96125)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x77, 't0049', x='0', y='-1636', n=1)
    x78 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 376.4886 189.42348)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x78, 't0050', x='0', y='-1636', n=1)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M946.5636 248.767H953.033V255.2364H955.367V248.767H961.8364V246.433H955.367V239.9636H953.033V246.433H946.5636Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,354.84596,39.541093)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M0 82161.27H82161.27V0H111802.7V82161.27H193964V111802.7H111802.7V193964H82161.27V111802.7H0Z'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,310.30265,2.0823823)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 264907.6C0 118603.2 118603.2 0 264907.6 0H2691653C2837957 0 2956560 118603.2 2956560 264907.6V3686409C2956560 3832713 2837957 3951316 2691653 3951316H264907.6C118603.2 3951316 0 3832713 0 3686409Z'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,314.3742,17.1473)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 109456.7C0 49005.44 49005.39 0 109456.6 0H2617118C2677570 0 2726575 49005.44 2726575 109456.7V1561401C2726575 1621853 2677570 1670858 2617118 1670858H109456.6C49005.39 1670858 0 1621853 0 1561401Z'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M867.5818 58.21818 877.8364 99.23637H929.9819L940.2364 58.21818Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,325.36756,97.764987)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 520931 130232.3 0H792480.7L922713 520931Z'})
    x79 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 335.87705 241.05138)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x79, 't0051', x='0', y='-1636', n=1)
    x80 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 339.56269 242.35428)', 'font-size': '61', 'font-family': F['f03']})
    S(x80, 't0052', x='0', y='-1636', n=1)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M952.4546 57.12733 962.7091 98.14544H1014.855L1025.109 57.12733Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,357.04466,98.17215)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 520930 130232.2 0H792479.8L922712 520930Z'})
    x81 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 368.22474 241.3771)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x81, 't0053', x='0', y='-1636', n=1)
    x82 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 372.7968 242.76145)', 'font-size': '61', 'font-family': F['f03']})
    S(x82, 't0054', x='0', y='-1636', n=1)
    x83 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 341.5085 219.96048)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x83, 't0055', x='0', y='-1636', n=1)
    x84 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 348.25654 219.96048)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x84, 't0056', x='0', y='-1636', n=1)
    x85 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 351.05577 219.96048)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x85, 't0057', x='0', y='-1636', n=1)
    x86 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 354.7414 221.2634)', 'font-size': '61', 'font-family': F['f03']})
    S(x86, 't0058', x='0', y='-1636', n=1)
    x87 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 358.42518 219.96048)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x87, 't0059', x='0', y='-1636', n=1)
    x88 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 360.9445 219.96048)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x88, 't0060', x='0', y='-1636', n=1)
    x89 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 365.51655 221.5077)', 'font-size': '61', 'font-family': F['f03']})
    S(x89, 't0061', x='0', y='-1636', n=1)
    x90 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 365.51655 217.27323)', 'font-size': '61', 'font-family': F['f03']})
    S(x90, 't0062', x='0', y='-1636', n=1)
    x91 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 369.20033 219.96048)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x91, 't0063', x='0', y='-1636', n=1)
    E(g19, 'path', {'transform': 'matrix(0,-.00002938819,.00002938819,0,338.31526,96.70638)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c18'], 'd': 'M0 0C66569.36 0 120534.5 8993.886 120534.5 20088.41V571500.6C120534.5 582595.1 174499.6 591589 241069 591589 174499.6 591589 120534.5 600582.9 120534.5 611677.4V1163090C120534.5 1174184 66569.36 1183178 0 1183178'})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M950.566 143.5272V150.2772H952.816V143.5272ZM950.566 152.5272V159.2772H952.816V152.5272ZM953.0757 161.2675H959.8257V159.0175H953.0757ZM962.0757 161.2675H968.8257V159.0175H962.0757ZM971.0757 161.2675H977.8257V159.0175H971.0757ZM980.0757 161.2675H986.8257V159.0175H980.0757ZM989.0757 161.2675H995.8257V159.0175H989.0757ZM998.0757 161.2675H1004.826V159.0175H998.0757ZM1007.076 161.2675H1010.011L1008.886 160.1425V163.9572H1011.136V160.1425C1011.136 159.5212 1010.632 159.0175 1010.011 159.0175H1007.076ZM1008.886 166.2072V172.9572H1011.136V166.2072ZM1008.886 175.2072V181.9572H1011.136V175.2072ZM1008.886 184.2072V190.9572H1011.136V184.2072ZM1006.636 190.7772 1010.011 197.5272 1013.386 190.7772Z', 'fill': P['c19']})
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M291.8 30.25446C291.8 32.44357 293.5746 34.21819 295.7637 34.21819H370.9635C373.1526 34.21819 374.9272 32.44357 374.9272 30.25446V14.40011C374.9272 12.211 373.1526 10.43638 370.9635 10.43638H295.7637C293.5746 10.43638 291.8 12.211 291.8 14.40011Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,110.46851,122.03172)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 50339.32C0 22537.68 22537.68 0 50339.32 0H1005377C1033178 0 1055716 22537.68 1055716 50339.32V251689.7C1055716 279491.3 1033178 302029 1005377 302029H50339.32C22537.68 302029 0 279491.3 0 251689.7Z'})
    x92 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 113.79709 262.14228)', 'font-size': '82.99999', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x92, 't0064', x='0 32.0795 77.937007 123.7945 169.65201', y='-1636', n=5)
    x93 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 129.84598 262.14228)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x93, 't0065', x='0 22.916302', y='-1636', n=2)
    x94 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 133.39167 262.14228)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x94, 't0066', x='0', y='-1636', n=1)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M.9636218 336.3467C.9636218 339.9911 3.917963 342.9454 7.562328 342.9454H173.0559C176.7002 342.9454 179.6546 339.9911 179.6546 336.3467V316.8169C179.6546 313.1725 176.7002 310.2182 173.0559 310.2182H7.562328C3.917963 310.2182 .9636218 313.1725 .9636218 316.8169Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,1.9196501,6.805458)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 83803.75C0 37520.22 37520.14 0 83803.57 0H2185571C2231855 0 2269375 37520.22 2269375 83803.75V331832.3C2269375 378115.8 2231855 415636 2185571 415636H83803.57C37520.14 415636 0 378115.8 0 331832.3Z'})
    x95 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 6.6579949 148.54462)', 'font-size': '82.99999', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x95, 't0067', x='0 64.1673 109.9916 137.47289 183.29718 229.12148 256.60276', y='-1636', n=7)
    x96 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 31.477789 148.54462)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x96, 't0068', x='0', y='-1636', n=1)
    x97 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 34.99735 149.92897)', 'font-size': '61', 'font-family': F['f03']})
    S(x97, 't0069', x='0', y='-1636', n=1)
    x98 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 38.544904 148.54462)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x98, 't0070', x='0', y='-1636', n=1)
    x99 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 40.78427 148.54462)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x99, 't0071', x='0', y='-1636', n=1)
    x100 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 44.891668 146.10167)', 'font-size': '61', 'font-family': F['f03']})
    S(x100, 't0072', x='0', y='-1636', n=1)
    x101 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 47.549066 148.54462)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x101, 't0073', x='0', y='-1636', n=1)
    x102 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 48.902025 148.54462)', 'font-size': '82.99999', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x102, 't0074', x='0', y='-1636', n=1)
    x103 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 52.261095 146.10167)', 'font-size': '61', 'font-family': F['f03']})
    S(x103, 't0075', x='0', y='-1636', n=1)
    x104 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 54.918489 148.54462)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x104, 't0076', x='0', y='-1636', n=1)
    x105 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 56.598024 148.54462)', 'font-size': '82.99999', 'font-family': F['f02']})
    S(x105, 't0077', x='0', y='-1636', n=1)
    x106 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 61.54332 148.54462)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x106, 't0078', x='0', y='-1636', n=1)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M467.4364 340.909C467.4364 343.3592 469.4226 345.3454 471.8728 345.3454H620.5272C622.9774 345.3454 624.9636 343.3592 624.9636 340.909V323.1637C624.9636 320.7135 622.9774 318.7272 620.5272 318.7272H471.8728C469.4226 318.7272 467.4364 320.7135 467.4364 323.1637Z', 'fill': P['c20'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,176.02129,5.9097139)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c16'], 'd': 'M0 56342.56C0 25225.43 25225.28 0 56342.24 0H1944254C1975371 0 2000596 25225.43 2000596 56342.56V281708.4C2000596 312825.6 1975371 338051 1944254 338051H56342.24C25225.28 338051 0 312825.6 0 281708.4Z'})
    x107 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 179.70291 146.50882)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x107, 't0079', x='0 50.414197 73.35539 114.63959 155.92378 178.86498 238.49217 275.1284 298.06959 339.3538 380.638 403.5792', y='-1636', n=12)
    x108 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 214.22669 146.50882)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x108, 't0080', x='0 50.414197 91.69839 146.6776', y='-1636', n=4)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M877.7272 343.8909C877.7272 346.2005 879.5995 348.0728 881.9091 348.0728H1007.291C1009.6 348.0728 1011.473 346.2005 1011.473 343.8909V327.1637C1011.473 324.8541 1009.6 322.9818 1007.291 322.9818H881.9091C879.5995 322.9818 877.7272 324.8541 877.7272 327.1637Z', 'fill': P['c19'], 'fill-opacity': '.502', 'fill-rule': 'evenodd'})
    x109 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 332.91783 145.28734)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x109, 't0081', x='0 45.832605 68.7572 105.4598 146.72739 187.99498 224.69759 252.18718 293.45478', y='-1636', n=9)
    x110 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 358.48408 145.28734)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x110, 't0082', x='0 50.414197 91.69839 146.6776', y='-1636', n=4)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M678.6364 305.3817C678.6364 310.2218 682.56 314.1454 687.4001 314.1454H782.4544C787.2945 314.1454 791.2182 310.2218 791.2182 305.3817V270.3274C791.2182 265.4873 787.2945 261.5636 782.4544 261.5636H687.4001C682.56 261.5636 678.6364 265.4873 678.6364 270.3274Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,254.84748,17.554497)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 111299.7C0 49830.59 49830.54 0 111299.6 0H1318489C1379958 0 1429789 49830.59 1429789 111299.7V556489.3C1429789 617958.4 1379958 667789 1318489 667789H111299.6C49830.54 667789 0 617958.4 0 556489.3Z'})
    x111 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 261.0988 158.96791)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x111, 't0083', x='0 55.0041 96.2302 137.45629 160.33939 197.00049 238.22658 261.10966 302.33576 338.99684', y='-1636', n=10)
    x112 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 265.39097 167.02968)', 'font-size': '82.99999', 'font-family': F['f01']})
    S(x112, 't0084', x='0 73.3305 114.62299 155.91548 197.20798 220.15747', y='-1636', n=6)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M583.2909 30.25446C583.2909 32.44357 585.0655 34.21819 587.2547 34.21819H662.4544C664.6436 34.21819 666.4182 32.44357 666.4182 30.25446V14.40011C666.4182 12.211 664.6436 10.43638 662.4544 10.43638H587.2547C585.0655 10.43638 583.2909 12.211 583.2909 14.40011Z', 'fill': P['c21'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,219.26166,122.03172)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 50339.32C0 22537.68 22537.68 0 50339.32 0H1005377C1033178 0 1055716 22537.68 1055716 50339.32V251689.7C1055716 279491.3 1033178 302029 1005377 302029H50339.32C22537.68 302029 0 279491.3 0 251689.7Z'})
    x113 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 222.44329 262.14228)', 'font-size': '82.99999', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x113, 't0085', x='0', y='-1636', n=1)
    x114 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 227.29528 262.14228)', 'font-size': '82.99999', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x114, 't0086', x='0', y='-1636', n=1)
    x115 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 229.53466 262.14228)', 'font-size': '82.99999', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x115, 't0087', x='0 55.0041 96.2302 155.7993', y='-1636', n=4)
    E(g19, 'path', {'transform': 'matrix(.37323,0,0,-.37323,1.5599976,134.80298)', 'd': 'M910.7818 31.96353C910.7818 34.17272 912.5727 35.96362 914.7819 35.96362H989.9089C992.1181 35.96362 993.909 34.17272 993.909 31.96353V15.96371C993.909 13.75452 992.1181 11.96362 989.9089 11.96362H914.7819C912.5727 11.96362 910.7818 13.75452 910.7818 15.96371Z', 'fill': P['c22'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.00002938819,0,0,.00002938819,341.4911,121.38028)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c16'], 'd': 'M0 50801.15C0 22744.45 22744.44 0 50801.14 0H1004915C1032972 0 1055716 22744.45 1055716 50801.15V253998.8C1055716 282055.5 1032972 304800 1004915 304800H50801.14C22744.44 304800 0 282055.5 0 253998.8Z'})
    x116 = E(g19, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.081432 0 -0 .081432 348.59068 261.49079)', 'font-size': '82.99999', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x116, 't0088', x='0 55.0041 110.0082 151.2343', y='-1636', n=4)
    g117 = E(g19, 'g', {'mask': 'url(#mask_15)'})
    g118 = E(g117, 'g', {'transform': 'matrix(.081432,0,0,.08143201,168.00699,31.526822)'})
    E(g118, 'image', {'id': 'image_17', 'width': '414', 'height': '405', 'xlink:href': IMG('img_f0cd9feef6.png')})
    g119 = E(g19, 'g', {'mask': 'url(#mask_18)'})
    g120 = E(g119, 'g', {'transform': 'matrix(.081432,0,0,.08143201,317.43473,28.758168)'})
    E(g120, 'use', {'xlink:href': '#image_17', 'x': '0', 'y': '0', 'width': '414', 'height': '405'})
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
