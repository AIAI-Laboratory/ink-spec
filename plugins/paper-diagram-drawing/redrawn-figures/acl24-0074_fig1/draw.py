"""Dựng lại hình acl24-0074_fig1 dưới dạng SVG có thể chỉnh sửa.

emotion2vec: Self-Supervised Pre-Training for Speech Emotion Representation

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
    'width': '445.92',
    'height': '202.08002',
    'viewBox': '0 0 445.92 202.08002',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#e2f0d9',
    'c03': '#c5e0b4',
    'c04': '#a9d18e',
    'c05': '#262626',
    'c06': '#0d0d0d',
    'c07': '#548235',
    'c08': '#385723',
    'c09': '#5b9bd5',
    'c10': '#000000',
    'c11': '#a6a6a6',
    'c12': '#7f7f7f',
}
P = PALETTE

FONTS = {
    'f01': "STYuanti-SC-Bold, STYuanti, 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: AAAAAC+STYuanti-SC-Bold, sans-serif
    'f02': "AppleColorEmoji, 'Apple Color Emoji', Palatino, 'Palatino Linotype', 'TeX Gyre Pagella', P052, serif",  # PDF gốc: AAAAAE+AppleColorEmoji, sans-serif
    'f03': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAG+Calibri, Calibri, 'Segoe UI', sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Student',
    't0002': 'Teacher',
    't0003': 'Feature',
    't0004': 'Extractor',
    't0005': 'Backbone',
    't0006': ' ',
    't0007': 'Network',
    't0008': 'Feature',
    't0009': 'Extractor',
    't0010': 'Backbone',
    't0011': ' ',
    't0012': 'Network',
    't0013': 'Frame',
    't0014': '-',
    't0015': 'level',
    't0016': ' ',
    't0017': 'Loss',
    't0018': 'Utterance',
    't0019': '-',
    't0020': 'level',
    't0021': ' ',
    't0022': 'Loss',
    't0023': 'EMA',
    't0024': 'Copy',
    't0025': '😶',
    't0026': ' ',
    't0027': ' ',
    't0028': '😄',
    't0029': '  ',
    't0030': '😭',
    't0031': '  ',
    't0032': '😡',
    't0033': '  ',
    't0034': '😮',
    't0035': '  ',
    't0036': '😱',
    't0037': '  ',
    't0038': '😆',
    't0039': 'Utterance',
    't0040': ' ',
    't0041': 'Embedding',
    't0042': 'Unmasked',
    't0043': ' ',
    't0044': 'Embedding',
    't0045': 'Masked',
    't0046': ' ',
    't0047': 'Embedding',
    't0048': '🔥',
    't0049': 'Trainable',
    't0050': '❄',
    't0051': 'Frozen',
    't0052': '//',
    't0053': '//',
    't0054': 'Stop',
    't0055': ' ',
    't0056': 'Gradient',
    't0057': '…',
    't0058': '…',
    't0059': 'Student',
    't0060': 'Feature',
    't0061': 'Extractor',
    't0062': 'Backbone',
    't0063': ' ',
    't0064': 'Network',
    't0065': '…',
    't0066': '…',
    't0067': '🔥',
    't0068': '❄',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-75.1,769.29006)', 'd': 'M75.1 567.21H521.02V769.29006H75.1Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,-75.113,769.30807)', 'd': 'M0 0H595.276V841.89H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M0 0H854V381H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M0 .05454451H853.9636V381.00004H0Z'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M321.9272 31.85457H433.2V1.745432H321.9272Z'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M321.8182 1.581817H433.5273V32.127267H321.8182Z'})
    g8 = E(g1, 'mask', {'id': 'mask_7'})
    g9 = E(g8, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,350.211,16.924015)'})
    E(g9, 'image', {'id': 'image_8', 'width': '160', 'height': '160', 'xlink:href': IMG('img_c297f65d87.png')})
    g10 = E(g1, 'mask', {'id': 'mask_10'})
    g11 = E(g10, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,364.15257,16.924015)'})
    E(g11, 'image', {'id': 'image_11', 'width': '160', 'height': '160', 'xlink:href': IMG('img_9120557420.png')})
    g12 = E(g1, 'mask', {'id': 'mask_13'})
    g13 = E(g12, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,378.09413,16.924015)'})
    E(g13, 'image', {'id': 'image_14', 'width': '160', 'height': '160', 'xlink:href': IMG('img_65f6786edc.png')})
    g14 = E(g1, 'mask', {'id': 'mask_16'})
    g15 = E(g14, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,392.03565,16.924015)'})
    E(g15, 'image', {'id': 'image_17', 'width': '160', 'height': '160', 'xlink:href': IMG('img_88c409d077.png')})
    g16 = E(g1, 'mask', {'id': 'mask_19'})
    g17 = E(g16, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,405.9772,16.924015)'})
    E(g17, 'image', {'id': 'image_20', 'width': '160', 'height': '160', 'xlink:href': IMG('img_c297f65d87.png')})
    g18 = E(g1, 'mask', {'id': 'mask_22'})
    g19 = E(g18, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,419.91874,16.924015)'})
    E(g19, 'image', {'id': 'image_23', 'width': '160', 'height': '160', 'xlink:href': IMG('img_bd1ded4424.png')})
    g20 = E(g1, 'mask', {'id': 'mask_25'})
    g21 = E(g20, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,433.8603,16.924015)'})
    E(g21, 'image', {'id': 'image_26', 'width': '160', 'height': '160', 'xlink:href': IMG('img_8cef9f551a.png')})
    g22 = E(g1, 'clipPath', {'id': 'clip_28'})
    E(g22, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M699.6 31.4182H810.8728V1.527252H699.6Z'})
    g23 = E(g1, 'clipPath', {'id': 'clip_29'})
    E(g23, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M699.4909 1.145454H810.9818V31.472725H699.4909Z'})
    g24 = E(g1, 'mask', {'id': 'mask_30'})
    g25 = E(g24, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,1.9229298,125.385639)'})
    E(g25, 'image', {'id': 'image_31', 'width': '160', 'height': '160', 'xlink:href': IMG('img_3fd53ea9f7.png')})
    g26 = E(g1, 'mask', {'id': 'mask_33'})
    g27 = E(g26, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,1.9229298,141.49263)'})
    E(g27, 'image', {'id': 'image_34', 'width': '160', 'height': '160', 'xlink:href': IMG('img_98b19ea6be.png')})
    g28 = E(g1, 'mask', {'id': 'mask_36'})
    g29 = E(g28, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,427.28096,44.966436)'})
    E(g29, 'use', {'xlink:href': '#image_31', 'x': '0', 'y': '0', 'width': '160', 'height': '160'})
    g30 = E(g1, 'mask', {'id': 'mask_37'})
    g31 = E(g30, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,427.28096,73.70415)'})
    E(g31, 'use', {'xlink:href': '#image_34', 'x': '0', 'y': '0', 'width': '160', 'height': '160'})
    g32 = E(g1, 'clipPath', {'id': 'clip_38'})
    E(g32, 'path', {'transform': 'matrix(.63371166,0,0,-.63371166,241.95883,432.3022)', 'd': 'M0 0H310V243H0Z'})
    g33 = E(g1, 'clipPath', {'id': 'clip_39'})
    E(g33, 'path', {'transform': 'matrix(.63371166,0,0,-.63371166,241.95883,432.3022)', 'd': 'M0 .1636358H309.8182V243.00003H0Z'})
    g34 = E(root, 'g', {})
    g35 = E(g34, 'g', {'clip-path': 'url(#clip_1)'})
    g36 = E(g35, 'g', {'clip-path': 'url(#clip_2)'})
    g37 = E(g36, 'g', {'clip-path': 'url(#clip_3)'})
    g38 = E(g37, 'g', {'clip-path': 'url(#clip_4)'})
    E(g38, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M0 381H853.9636V.05454451H0Z', 'fill': P['c01']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M667.4182 218.9084C667.4182 235.0757 680.5243 248.1818 696.6916 248.1818H813.7812C829.9484 248.1818 843.0546 235.0757 843.0546 218.9084V82.61883C843.0546 66.45158 829.9484 53.34543 813.7812 53.34543H696.6916C680.5243 53.34543 667.4182 66.45158 667.4182 82.61883Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,350.2267,68.78668)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 371772.2C0 166448.1 166448.1 0 371772.2 0H1858810C2064134 0 2230582 166448.1 2230582 371772.2V2102650C2230582 2307974 2064134 2474422 1858810 2474422H371772.2C166448.1 2474422 0 2307974 0 2102650Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M393.6 219.7454C393.6 235.9324 406.7222 249.0546 422.9092 249.0546H540.143C556.3301 249.0546 569.4522 235.9324 569.4522 219.7454V83.52738C569.4522 67.34036 556.3301 54.21819 540.143 54.21819H422.9092C406.7222 54.21819 393.6 67.34036 393.6 83.52738Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,204.80008,68.323139)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 372226.8C0 166651.6 166651.6 0 372226.9 0H1861096C2066672 0 2233323 166651.6 2233323 372226.8V2102195C2233323 2307770 2066672 2474422 1861096 2474422H372226.9C166651.6 2474422 0 2307770 0 2102195Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M183.7091 218.6902C183.7091 234.8575 196.8152 247.9636 212.9825 247.9636H330.072C346.2393 247.9636 359.3454 234.8575 359.3454 218.6902V82.40064C359.3454 66.23339 346.2393 53.12724 330.072 53.12724H212.9825C196.8152 53.12724 183.7091 66.23339 183.7091 82.40064Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,93.325649,68.90257)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 371772.2C0 166448.1 166448.1 0 371772.2 0H1858810C2064134 0 2230582 166448.1 2230582 371772.2V2102650C2230582 2307974 2064134 2474422 1858810 2474422H371772.2C166448.1 2474422 0 2307974 0 2102650Z'})
    g39 = E(g37, 'g', {'clip-path': 'url(#clip_5)'})
    E(g39, 'g', {'clip-path': 'url(#clip_6)'})
    x40 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 214.90076 279.13383)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x40, 't0001', x='0 26.928 49.841005 80.23401 110.62701 138.105 168.498', y='-1746', n=7)
    x41 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 103.391597 278.7862)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x41, 't0002', x='0 30.3655 57.871004 87.6865 114.587 144.9525 172.45801', y='-1746', n=7)
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M441.8182 108.218C441.8182 113.5803 446.1652 117.9272 451.5275 117.9272H512.3998C517.7621 117.9272 522.109 113.5803 522.109 108.218V69.38204C522.109 64.01976 517.7621 59.67276 512.3998 59.67276H451.5275C446.1652 59.67276 441.8182 64.01976 441.8182 69.38204Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,230.40909,137.96576)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 123307.9C0 55206.84 55206.79 0 123307.8 0H896386.2C964487.2 0 1019694 55206.84 1019694 123307.9V616524.1C1019694 684625.1 964487.2 739832 896386.2 739832H123307.8C55206.79 739832 0 684625.1 0 616524.1Z'})
    x42 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 240.83405 353.875)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x42, 't0003', x='0 27.5 55.000005 84.810009 107.74501 138.10501 159.28', y='-1746', n=7)
    x43 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 238.21305 361.52296)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x43, 't0004', x='0 29.793503 56.122 79.040508 100.254009 130.0475 156.98099 179.89949 210.84799', y='-1746', n=9)
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M437.4546 151.1635C437.4546 153.2924 439.1804 155.0182 441.3092 155.0182H522.6181C524.747 155.0182 526.4728 153.2924 526.4728 151.1635V135.7456C526.4728 133.6167 524.747 131.8909 522.6181 131.8909H441.3092C439.1804 131.8909 437.4546 133.6167 437.4546 135.7456Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,228.09152,118.26648)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 48953.9C0 21917.41 21917.37 0 48953.82 0H1081577C1108614 0 1130531 21917.41 1130531 48953.9V244762.1C1130531 271798.6 1108614 293716 1081577 293716H48953.82C21917.37 293716 0 271798.6 0 244762.1Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M454.909 148.6909H466.2546V137.3454H454.909Z', 'fill': P['c05']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,237.36167,121.626949)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H144088V144088H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M469.5272 148.6909H480.8727V137.3454H469.5272Z', 'fill': P['c05']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,245.12549,121.626949)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H144088V144088H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M484.3636 148.6909H495.7091V137.3454H484.3636Z', 'fill': P['c05']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,253.00519,121.626949)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H144087V144088H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M499.6364 148.6909H510.9818V137.3454H499.6364Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,261.1167,121.626949)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144088H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M515.1272 148.6909H526.4727V137.3454H515.1272Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,269.34397,121.626949)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144088V144088H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M439.6364 148.9091H450.9818V137.5636H439.6364Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,229.2503,121.51106)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M441.8182 214.9453C441.8182 220.2875 446.1489 224.6182 451.4911 224.6182H512.4361C517.7783 224.6182 522.109 220.2875 522.109 214.9453V176.2547C522.109 170.9125 517.7783 166.5818 512.4361 166.5818H451.4911C446.1489 166.5818 441.8182 170.9125 441.8182 176.2547Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,230.40909,81.30147)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 122846.3C0 55000.15 55000.09 0 122846.1 0H896847.9C964693.9 0 1019694 55000.15 1019694 122846.3V614215.8C1019694 682061.9 964693.9 737062 896847.9 737062H122846.1C55000.09 737062 0 682061.9 0 614215.8Z'})
    x44 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 238.14655 297.09489)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x44, 't0005', x='0 29.7935 59.587007 86.52051 114.00401 144.34752 175.296 205.63951', y='-1746', n=8)
    x45 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 265.1666 297.09489)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x45, 't0006', x='0', y='-1746', n=1)
    x46 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 239.63898 304.7428)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x46, 't0007', x='0 36.6685 64.152 87.0705 127.754009 158.7025 179.91599', y='-1746', n=7)
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M231.9272 108.0361C231.9272 113.3783 236.258 117.7091 241.6002 117.7091H302.5453C307.8875 117.7091 312.2182 113.3783 312.2182 108.0361V69.34561C312.2182 64.0034 307.8875 59.67268 302.5453 59.67268H241.6002C236.258 59.67268 231.9272 64.0034 231.9272 69.34561Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,118.934589,138.08159)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 122846.3C0 55000.15 55000.14 0 122846.3 0H896848.7C964694.9 0 1019695 55000.15 1019695 122846.3V614215.8C1019695 682062 964694.9 737062.1 896848.7 737062.1H122846.3C55000.14 737062.1 0 682062 0 614215.8Z'})
    x47 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 129.38645 353.875)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x47, 't0008', x='0 27.5 55.000005 84.810009 107.74501 138.10501 159.28', y='-1746', n=7)
    x48 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 126.765438 361.52296)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x48, 't0009', x='0 29.793503 56.122 79.040508 100.254009 130.0475 156.98099 179.89949 210.84799', y='-1746', n=9)
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M227.3454 151.1272C227.3454 153.2761 229.0875 155.0182 231.2364 155.0182H312.4727C314.6216 155.0182 316.3636 153.2761 316.3636 151.1272V135.5637C316.3636 133.4148 314.6216 131.6727 312.4727 131.6727H231.2364C229.0875 131.6727 227.3454 133.4148 227.3454 135.5637Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,116.50117,118.26648)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 49415.12C0 22123.9 22123.84 0 49414.99 0H1081116C1108407 0 1130531 22123.9 1130531 49415.12V247071.9C1130531 274363.1 1108407 296487 1081116 296487H49414.99C22123.84 296487 0 274363.1 0 247071.9Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M244.8 147.6H256.1454V136.2546H244.8Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,125.771419,122.20633)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M259.6364 147.6H270.9818V136.2546H259.6364Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,133.65113,122.20633)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M274.2546 147.6H285.6V136.2546H274.2546Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,141.41495,122.20633)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M289.5272 147.6H300.8728V136.2546H289.5272Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,149.5263,122.20633)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144088V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M305.0182 147.6H316.3636V136.2546H305.0182Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,157.7537,122.20633)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M229.5272 147.8182H240.8728V136.4727H229.5272Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,117.659938,122.09044)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144088V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M231.7091 214.5089C231.7091 219.8511 236.0398 224.1818 241.382 224.1818H302.3271C307.6693 224.1818 312 219.8511 312 214.5089V175.8184C312 170.4762 307.6693 166.1454 302.3271 166.1454H241.382C236.0398 166.1454 231.7091 170.4762 231.7091 175.8184Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,118.818759,81.53324)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 122846.3C0 55000.15 55000.14 0 122846.3 0H896848.7C964694.9 0 1019695 55000.15 1019695 122846.3V614215.8C1019695 682061.9 964694.9 737062 896848.7 737062H122846.3C55000.14 737062 0 682061.9 0 614215.8Z'})
    x49 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 126.5693 297.32667)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x49, 't0010', x='0 29.7935 59.587007 86.52051 114.00401 144.34752 175.296 205.63951', y='-1746', n=8)
    x50 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 153.5893 297.32667)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x50, 't0011', x='0', y='-1746', n=1)
    x51 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 128.0617 304.97459)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x51, 't0012', x='0 36.6685 64.152 87.0705 127.754009 158.7025 179.91599', y='-1746', n=7)
    E(g37, 'path', {'transform': 'matrix(0,.000041819415,-.000041819415,-0,165.05399,33.096315)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M218902 1127760C158453.9 1127760 109451 1119593 109451 1109519V582121C109451 572046.8 60448.12 563880 0 563880 60448.12 563880 109451 555713.2 109451 545639V18241C109451 8166.774 158453.9 0 218902 0'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M278.4909 308.8352V327.9454H299.9597V325.9454H279.4909L280.4909 326.9454V308.8352ZM298.9597 329.9454 304.9597 326.9454 298.9597 323.9454Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M474.8214 308.3439V327.9454H394.4546V325.9454H473.8214L472.8214 326.9454V308.3439ZM395.4545 329.9454 389.4545 326.9454 395.4545 323.9454Z', 'fill': P['c09']})
    x52 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 163.21576 227.22057)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x52, 't0013', x='0 27.5 48.675004 78.48501 127.16001', y='-1746', n=5)
    x53 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 181.1406 227.22057)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x53, 't0014', x='0', y='-1746', n=1)
    x54 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 184.59275 227.22057)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x54, 't0015', x='0 12.606 40.117 67.023 94.534008', y='-1746', n=5)
    x55 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 197.00742 227.22057)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x55, 't0016', x='0', y='-1746', n=1)
    x56 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 174.03699 234.8685)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x56, 't0017', x='0 24.634503 55.594 80.2285', y='-1746', n=4)
    x57 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 157.98706 208.91188)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x57, 't0018', x='0 35.519006 58.44301 81.36701 108.85601 130.07501 159.87401 190.223 217.162', y='-1746', n=9)
    x58 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 186.33487 208.91188)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x58, 't0019', x='0', y='-1746', n=1)
    x59 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 189.78708 208.91188)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x59, 't0020', x='0 12.606 40.117 67.023 94.534008', y='-1746', n=5)
    x60 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 202.20169 208.91188)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x60, 't0021', x='0', y='-1746', n=1)
    x61 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 174.02118 216.55982)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x61, 't0022', x='0 24.634503 55.594 80.2285', y='-1746', n=4)
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M273.2546 315.4287V367.6546H285.1312V365.6546H274.2546L275.2546 366.6546V315.4287ZM284.1312 369.6546 290.1312 366.6546 284.1312 363.6546Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,326.70347,2.5045777)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0 1 4721142'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M441.7682 196.6 435.7683 196.5799 435.775 194.5799 441.7749 194.6ZM433.7683 196.5732 427.7683 196.5531 427.775 194.5531 433.775 194.5732ZM425.7683 196.5464 419.7684 196.5263 419.775 194.5264 425.775 194.5464ZM417.7684 196.5197 411.7684 196.4996 411.7751 194.4996 417.7751 194.5197ZM409.7684 196.4929 403.7684 196.4728 403.7751 194.4728 409.7751 194.4929ZM401.7685 196.4661 395.7685 196.446 395.7752 194.446 401.7751 194.4661ZM393.7685 196.4393 387.7685 196.4192 387.7752 194.4192 393.7752 194.4393ZM385.7685 196.4125 379.7686 196.3925 379.7753 194.3925 385.7752 194.4125ZM377.7686 196.3858 371.7686 196.3657 371.7753 194.3657 377.7753 194.3858ZM369.7686 196.359 363.7687 196.3389 363.7754 194.3389 369.7753 194.359ZM361.7687 196.3322 355.7687 196.3121 355.7754 194.3121 361.7754 194.3322ZM353.7687 196.3054 347.7687 196.2853 347.7754 194.2853 353.7754 194.3054ZM345.7688 196.2786 339.7688 196.2586 339.7755 194.2586 345.7755 194.2786ZM337.7688 196.2519 331.7688 196.2318 331.7755 194.2318 337.7755 194.2519ZM329.7688 196.2251 323.7689 196.205 323.7756 194.205 329.7755 194.2251ZM321.7689 196.1983 316.9968 196.1823 317.0034 194.1823 321.7756 194.1983ZM317.9899 198.1857 312 195.1656 318.01 192.1857Z', 'fill': P['c09']})
    x62 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 189.97699 295.00907)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x62, 't0023', x='0 29.793503 73.88701', y='-1746', n=3)
    x63 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 190.15381 350.97804)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x63, 't0024', x='0 34.947004 65.879009 96.261', y='-1746', n=4)
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M441.7448 89.69093 435.7448 89.68613 435.7464 87.68614 441.7464 87.69094ZM433.7448 89.68453 427.7448 89.67973 427.7464 87.67974 433.7464 87.68454ZM425.7448 89.67813 419.7448 89.67333 419.7464 87.67334 425.7464 87.67814ZM417.7448 89.67173 411.7448 89.66693 411.7464 87.66694 417.7464 87.67174ZM409.7448 89.66533 403.7448 89.66053 403.7464 87.66054 409.7464 87.66534ZM401.7448 89.65893 395.7448 89.65413 395.7464 87.65414 401.7464 87.65894ZM393.7448 89.65253 387.7448 89.64773 387.7464 87.64774 393.7464 87.65254ZM385.7448 89.64613 379.7448 89.64133 379.7464 87.64134 385.7464 87.64614ZM377.7448 89.63973 371.7448 89.63493 371.7464 87.63494 377.7464 87.63974ZM369.7448 89.63333 363.7448 89.62853 363.7464 87.62854 369.7464 87.63334ZM361.7448 89.62693 355.7448 89.62213 355.7464 87.62214 361.7464 87.62694ZM353.7448 89.62053 347.7448 89.61573 347.7464 87.61574 353.7464 87.62054ZM345.7448 89.61413 339.7448 89.60933 339.7464 87.60934 345.7464 87.61414ZM337.7448 89.60773 331.7448 89.60293 331.7464 87.60294 337.7464 87.60774ZM329.7448 89.60133 323.7448 89.59653 323.7464 87.59654 329.7464 87.60134ZM321.7448 89.59493 317.2173 89.59131 317.2189 87.59131 321.7464 87.59494ZM318.2158 91.59211 312.2182 88.58731 318.2206 85.59211Z', 'fill': P['c09']})
    g64 = E(g37, 'g', {'mask': 'url(#mask_7)'})
    g65 = E(g64, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,350.211,16.924015)'})
    E(g65, 'image', {'id': 'image_9', 'width': '160', 'height': '160', 'xlink:href': IMG('img_14ea86b468.jpg')})
    x66 = E(g37, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.11517975 0 -0 .11517975 350.211 227.62404)', 'font-size': '82.49999', 'font-family': F['f02']})
    S(x66, 't0025', x='0', y='-1746', n=1)
    x67 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 359.77095 228.84287)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x67, 't0026', x='0', y='-1746', n=1)
    x68 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 361.96174 228.84287)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x68, 't0027', x='0', y='-1746', n=1)
    g69 = E(g37, 'g', {'mask': 'url(#mask_10)'})
    g70 = E(g69, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,364.15257,16.924015)'})
    E(g70, 'image', {'id': 'image_12', 'width': '160', 'height': '160', 'xlink:href': IMG('img_dc87396d0a.jpg')})
    x71 = E(g37, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.11517975 0 -0 .11517975 364.15257 227.62404)', 'font-size': '82.49999', 'font-family': F['f02']})
    S(x71, 't0028', x='0', y='-1746', n=1)
    x72 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 373.71247 228.84287)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x72, 't0029', x='0 18.9074', y='-1746', n=2)
    g73 = E(g37, 'g', {'mask': 'url(#mask_13)'})
    g74 = E(g73, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,378.09413,16.924015)'})
    E(g74, 'image', {'id': 'image_15', 'width': '160', 'height': '160', 'xlink:href': IMG('img_11f834b181.jpg')})
    x75 = E(g37, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.11517975 0 -0 .11517975 378.09413 227.62404)', 'font-size': '82.49999', 'font-family': F['f02']})
    S(x75, 't0030', x='0', y='-1746', n=1)
    x76 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 387.65403 228.84287)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x76, 't0031', x='0 18.9074', y='-1746', n=2)
    g77 = E(g37, 'g', {'mask': 'url(#mask_16)'})
    g78 = E(g77, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,392.03565,16.924015)'})
    E(g78, 'image', {'id': 'image_18', 'width': '160', 'height': '160', 'xlink:href': IMG('img_b48deaf905.jpg')})
    x79 = E(g37, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.11517975 0 -0 .11517975 392.03565 227.62404)', 'font-size': '82.49999', 'font-family': F['f02']})
    S(x79, 't0032', x='0', y='-1746', n=1)
    x80 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 401.59559 228.84287)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x80, 't0033', x='0 18.9074', y='-1746', n=2)
    g81 = E(g37, 'g', {'mask': 'url(#mask_19)'})
    g82 = E(g81, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,405.9772,16.924015)'})
    E(g82, 'image', {'id': 'image_21', 'width': '160', 'height': '160', 'xlink:href': IMG('img_08a1e51da2.jpg')})
    x83 = E(g37, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.11517975 0 -0 .11517975 405.9772 227.62404)', 'font-size': '82.49999', 'font-family': F['f02']})
    S(x83, 't0034', x='0', y='-1746', n=1)
    x84 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 415.5371 228.84287)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x84, 't0035', x='0 18.9074', y='-1746', n=2)
    g85 = E(g37, 'g', {'mask': 'url(#mask_22)'})
    g86 = E(g85, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,419.91874,16.924015)'})
    E(g86, 'image', {'id': 'image_24', 'width': '160', 'height': '160', 'xlink:href': IMG('img_b85d78812c.jpg')})
    x87 = E(g37, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.11517975 0 -0 .11517975 419.91874 227.62404)', 'font-size': '82.49999', 'font-family': F['f02']})
    S(x87, 't0036', x='0', y='-1746', n=1)
    x88 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 429.47868 228.84287)', 'font-size': '82.99999', 'font-family': F['f03']})
    S(x88, 't0037', x='0 18.9074', y='-1746', n=2)
    g89 = E(g37, 'g', {'mask': 'url(#mask_25)'})
    g90 = E(g89, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,433.8603,16.924015)'})
    E(g90, 'image', {'id': 'image_27', 'width': '160', 'height': '160', 'xlink:href': IMG('img_720fe88744.jpg')})
    x91 = E(g37, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.11517975 0 -0 .11517975 433.8603 227.62404)', 'font-size': '82.49999', 'font-family': F['f02']})
    S(x91, 't0038', x='0', y='-1746', n=1)
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M574.0391 151.8121 580.0391 151.8285 580.0336 153.8284 574.0336 153.812ZM582.0391 151.8339 588.039 151.8503 588.0336 153.8503 582.0336 153.8339ZM590.039 151.8558 596.039 151.8722 596.0335 153.8722 590.0336 153.8558ZM598.039 151.8777 604.039 151.8941 604.0335 153.894 598.0335 153.8776ZM606.039 151.8995 612.039 151.9159 612.0335 153.9159 606.0335 153.8995ZM614.0389 151.9214 620.0389 151.9378 620.0335 153.9378 614.0335 153.9214ZM622.0389 151.9433 628.0389 151.9597 628.0334 153.9596 622.0335 153.9432ZM630.0389 151.9651 636.0389 151.9815 636.0334 153.9815 630.0334 153.9651ZM638.0389 151.987 644.0388 152.0034 644.0334 154.0034 638.0334 153.987ZM646.0388 152.0088 652.0388 152.0252 652.0333 154.0252 646.0334 154.0088ZM654.0388 152.0307 657.7658 152.0409 657.7604 154.0409 654.0333 154.0307ZM656.7713 150.0382 662.7631 153.0546 656.7549 156.0382Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M183.4909 293.6363C183.4909 295.7652 185.2167 297.4909 187.3456 297.4909H355.2726C357.4015 297.4909 359.1272 295.7652 359.1272 293.6363V278.2183C359.1272 276.0894 357.4015 274.3636 355.2726 274.3636H187.3456C185.2167 274.3636 183.4909 276.0894 183.4909 278.2183Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,93.209758,42.598299)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 48954.06C0 21917.48 21917.34 0 48953.74 0H2181627C2208664 0 2230581 21917.48 2230581 48954.06V244763C2230581 271799.5 2208664 293717 2181627 293717H48953.74C21917.34 293717 0 271799.5 0 244763Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M244.8 290.2909H256.1454V278.9454H244.8Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,125.771419,46.42227)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144088H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M259.6364 290.2909H270.9818V278.9454H259.6364Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,133.65113,46.42227)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144088H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M274.2546 290.2909H285.6V278.9454H274.2546Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,141.41495,46.42227)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144088H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M289.5272 290.2909H300.8728V278.9454H289.5272Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,149.5263,46.42227)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144088V144088H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M305.0182 290.2909H316.3636V278.9454H305.0182Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,157.7537,46.42227)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144088H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M229.5272 290.5091H240.8728V279.1636H229.5272Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,117.659938,46.30638)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144088V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(0,.000041819415,-.000041819415,-0,155.20438,36.57263)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M224444 529244C162465.5 529244 112222 520870.4 112222 510541V283325C112222 272995.6 61978.5 264622 0 264622 61978.5 264622 112222 256248.4 112222 245919V18702.96C112222 8373.602 162465.5 0 224444 0'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M393.8182 291.0181C393.8182 293.147 395.544 294.8728 397.6728 294.8728H565.5999C567.7288 294.8728 569.4546 293.147 569.4546 291.0181V275.6001C569.4546 273.4712 567.7288 271.7454 565.5999 271.7454H397.6728C395.544 271.7454 393.8182 273.4712 393.8182 275.6001Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,204.91596,43.988786)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 48954.06C0 21917.48 21917.35 0 48953.76 0H2181628C2208665 0 2230582 21917.48 2230582 48954.06V244763C2230582 271799.5 2208665 293717 2181628 293717H48953.76C21917.35 293717 0 271799.5 0 244763Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M453.8182 289.2H465.1636V277.8546H453.8182Z', 'fill': P['c05']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,236.78235,47.001649)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M468.6545 289.2H480V277.8546H468.6545Z', 'fill': P['c05']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,244.66202,47.001649)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M483.491 289.2H494.8364V277.8546H483.491Z', 'fill': P['c05']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,252.54175,47.001649)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M498.7636 289.2H510.1091V277.8546H498.7636Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,260.65315,47.001649)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M514.0364 289.2H525.3818V277.8546H514.0364Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,268.76463,47.001649)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M438.5454 289.4182H449.8909V278.0728H438.5454Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,228.67087,46.885759)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144088V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(0,.000041819415,-.000041819415,-0,258.56733,36.804399)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M227215 529244C164471.3 529244 113607.5 520767 113607.5 510310.1V283555.9C113607.5 273099 62743.69 264622 0 264622 62743.69 264622 113607.5 256145 113607.5 245688.1V18933.9C113607.5 8476.996 164471.3 0 227215 0'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M271.099 117.636 270.9418 126.6561 272.9415 126.6909 273.0987 117.6708ZM268.9596 125.6214 271.8546 131.6728 274.9586 125.7259Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M270.8547 154.8515 270.8546 161.1454 272.8546 161.1455 272.8547 154.8515ZM268.8546 160.1454 271.8546 166.1454 274.8546 160.1455Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M322.1077 15.70731H271.0728V54.67275H273.0728V16.70731L272.0728 17.70731H322.1077ZM269.0728 53.67275 272.0728 59.67275 275.0728 53.67275Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M433.3091 15.60371H482.9023V54.67277H480.9023V16.60371L481.9023 17.60371H433.3091ZM484.9023 53.67277 481.9023 59.67277 478.9023 53.67277Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M480.9637 117.9266 480.9636 126.8909H482.9636L482.9637 117.9266ZM478.9636 125.8909 481.9636 131.8909 484.9636 125.891Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M480.9637 154.9021 480.9636 161.5818H482.9636L482.9637 154.9021ZM478.9637 160.5818 481.9636 166.5818 484.9637 160.5818Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M270.7753 224.2479 270.2575 269.3525 272.2573 269.3755 272.7751 224.2709ZM268.2691 268.3296 271.2 274.3636 274.2687 268.3985Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M480.9546 224.6861 480.7677 266.741 482.7677 266.7499 482.9546 224.695ZM478.7721 265.7322 481.7454 271.7454 484.7721 265.7588Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M417.5034 307.1058V362.6364H404.0546V360.6364H416.5034L415.5034 361.6364V307.1058ZM405.0546 364.6364 399.0546 361.6364 405.0546 358.6364Z', 'fill': P['c09']})
    g92 = E(g37, 'g', {'clip-path': 'url(#clip_28)'})
    E(g92, 'g', {'clip-path': 'url(#clip_29)'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M756.3453 31.26667 756.7181 53.78413 754.7184 53.81724 754.3456 31.29978ZM758.7013 52.75116 755.801 58.8 752.7021 52.85049Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M755.3558 297.4587 755.2507 313.6482 757.2507 313.6612 757.3558 297.4717ZM753.2572 312.6352 756.2182 318.6546 759.2571 312.6742Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M14.61819 231.6H25.96362V220.2546H14.61819Z', 'fill': P['c11']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,3.5203543,77.59338)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0H144087V144087H0Z'})
    x93 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 14.345219 285.3912)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x93, 't0039', x='0 35.519006 58.44301 81.36701 108.85601 130.07501 159.87401 190.223 217.162', y='-1746', n=9)
    x94 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 42.69303 285.3912)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x94, 't0040', x='0', y='-1746', n=1)
    x95 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 44.28635 285.3912)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x95, 't0041', x='0 29.793503 78.50701 108.85051 136.33402 166.67752 197.02103 210.20453 240.54804', y='-1746', n=9)
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M14.61819 200.6182H25.96362V189.2728H14.61819Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,3.5203543,94.04802)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M14.61819 170.2909H25.96362V158.9454H14.61819Z', 'fill': P['c05']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,3.5203543,110.15505)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H144087V144088H0Z'})
    x96 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 14.228668 301.61415)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x96, 't0042', x='0 35.519006 65.868007 114.58701 144.38602 169.01503 196.50403 223.99303', y='-1746', n=8)
    x97 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 43.70508 301.61415)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x97, 't0043', x='0', y='-1746', n=1)
    x98 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 45.298398 301.61415)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x98, 't0044', x='0 29.793503 78.50701 108.85051 136.33402 166.67752 197.02103 210.20453 240.54804', y='-1746', n=9)
    x99 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 14.306911 317.72114)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x99, 't0045', x='0 44.115507 73.93101 98.57651 126.08201 153.58751', y='-1746', n=6)
    x100 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 35.61756 317.72114)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x100, 't0046', x='0', y='-1746', n=1)
    x101 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 37.21088 317.72114)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x101, 't0047', x='0 29.793503 78.50701 108.85051 136.33402 166.67752 197.02103 210.20453 240.54804', y='-1746', n=9)
    g102 = E(g37, 'g', {'mask': 'url(#mask_30)'})
    g103 = E(g102, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,1.9229298,125.385639)'})
    E(g103, 'image', {'id': 'image_32', 'width': '160', 'height': '160', 'xlink:href': IMG('img_2fccd1d36d.jpg')})
    x104 = E(g37, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.11517975 0 -0 .11517975 1.9229298 336.08564)', 'font-size': '82.49999', 'font-family': F['f02']})
    S(x104, 't0048', x='0', y='-1746', n=1)
    x105 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 15.137949 334.4075)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x105, 't0049', x='0 30.3655 51.545999 81.361499 94.51199 124.877498 154.693 185.05849 197.65898', y='-1746', n=9)
    g106 = E(g37, 'g', {'mask': 'url(#mask_33)'})
    g107 = E(g106, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,1.9229298,141.49263)'})
    E(g107, 'image', {'id': 'image_35', 'width': '160', 'height': '160', 'xlink:href': IMG('img_01314bc5f8.jpg')})
    x108 = E(g37, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.11517975 0 -0 .11517975 1.9229298 352.1927)', 'font-size': '82.49999', 'font-family': F['f02']})
    S(x108, 't0050', x='0', y='-1746', n=1)
    x109 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 15.137949 349.70338)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x109, 't0051', x='0 27.5 48.675004 79.64001 104.83001 132.33', y='-1746', n=6)
    x110 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.08193795 .08193795 -.08193795 .08193795 -6.0588519 211.06818)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x110, 't0052', x='0 25.206501', y='-1746', n=2)
    x111 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.08193795 .08193795 -.08193795 .08193795 -139.31537 302.49577)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x111, 't0053', x='0 25.206501', y='-1746', n=2)
    x112 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 15.137949 363.1452)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x112, 't0054', x='0 26.928 49.841005 80.784008', y='-1746', n=4)
    x113 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 28.017285 363.1452)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x113, 't0055', x='0', y='-1746', n=1)
    x114 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 29.610604 363.1452)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x114, 't0056', x='0 38.384504 59.609006 89.413509 119.768009 132.9625 160.45699 190.81148', y='-1746', n=8)
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M422.8364 148.0364H434.1818V136.691H422.8364Z', 'fill': P['c11']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,220.3277,121.974559)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M397.0909 148.0364H408.4364V136.691H397.0909Z', 'fill': P['c11']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,206.65412,121.974559)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0H144087V144087H0Z'})
    x115 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 213.4093 329.42478)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x115, 't0057', x='0', y='-1746', n=1)
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M423.4909 289.4182H434.8364V278.0728H423.4909Z', 'fill': P['c11']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,220.67533,46.885759)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M397.9636 289.4182H409.309V278.0728H397.9636Z', 'fill': P['c11']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,207.11762,46.885759)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0H144087V144087H0Z'})
    x116 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 213.84873 254.33597)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x116, 't0058', x='0', y='-1746', n=1)
    x117 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 360.31449 279.59733)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x117, 't0059', x='0 26.928 49.841005 80.23401 110.62701 138.105 168.498', y='-1746', n=7)
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M715.6364 107.3453C715.6364 112.7076 719.9834 117.0546 725.3456 117.0546H786.218C791.5802 117.0546 795.9272 112.7076 795.9272 107.3453V68.50938C795.9272 63.14709 791.5802 58.80009 786.218 58.80009H725.3456C719.9834 58.80009 715.6364 63.14709 715.6364 68.50938Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,375.8357,138.4292)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 123307.9C0 55206.84 55206.79 0 123307.8 0H896386.2C964487.2 0 1019694 55206.84 1019694 123307.9V616524C1019694 684625.1 964487.2 739831.9 896386.2 739831.9H123307.8C55206.79 739831.9 0 684625.1 0 616524Z'})
    x118 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 386.24778 354.3385)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x118, 't0060', x='0 27.5 55.000005 84.810009 107.74501 138.10501 159.28', y='-1746', n=7)
    x119 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 383.62678 361.98646)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x119, 't0061', x='0 29.793503 56.122 79.040508 100.254009 130.0475 156.98099 179.89949 210.84799', y='-1746', n=9)
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M711.2727 150.2908C711.2727 152.4197 712.9985 154.1454 715.1273 154.1454H796.2181C798.347 154.1454 800.0727 152.4197 800.0727 150.2908V134.8728C800.0727 132.7439 798.347 131.0182 796.2181 131.0182H715.1273C712.9985 131.0182 711.2727 132.7439 711.2727 134.8728Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,373.5181,118.73003)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 48953.49C0 21917.22 21917.21 0 48953.47 0H1078807C1105843 0 1127760 21917.22 1127760 48953.49V244762.5C1127760 271798.8 1105843 293716 1078807 293716H48953.47C21917.21 293716 0 271798.8 0 244762.5Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M728.7272 147.8182H740.0727V136.6909H728.7272Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,382.7883,122.09044)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144088V141316H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M743.3455 147.8182H754.691V136.6909H743.3455Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,390.5522,122.09044)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144088V141316H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M758.1818 147.8182H769.5273V136.6909H758.1818Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,398.43186,122.09044)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V141316H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M773.4545 147.8182H784.8V136.6909H773.4545Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,406.54328,122.09044)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V141316H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M788.7272 147.8182H800.0727V136.6909H788.7272Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,414.6547,122.09044)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144088V141316H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M713.4545 148.0364H724.8V136.691H713.4545Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,374.67689,121.974559)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M715.6364 214.2543C715.6364 219.6166 719.9834 223.9636 725.3456 223.9636H786.218C791.5802 223.9636 795.9272 219.6166 795.9272 214.2543V175.4184C795.9272 170.0561 791.5802 165.7091 786.218 165.7091H725.3456C719.9834 165.7091 715.6364 170.0561 715.6364 175.4184Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,375.8357,81.64913)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 123307.9C0 55206.84 55206.79 0 123307.8 0H896386.2C964487.2 0 1019694 55206.84 1019694 123307.9V616524C1019694 684625.1 964487.2 739831.9 896386.2 739831.9H123307.8C55206.79 739831.9 0 684625.1 0 616524Z'})
    x120 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 383.56028 297.55839)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x120, 't0062', x='0 29.7935 59.587007 86.52051 114.00401 144.34752 175.296 205.63951', y='-1746', n=8)
    x121 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 410.58036 297.55839)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x121, 't0063', x='0', y='-1746', n=1)
    x122 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 385.0527 305.2063)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x122, 't0064', x='0 36.6685 64.152 87.0705 127.754009 158.7025 179.91599', y='-1746', n=7)
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M667.6364 290.3636C667.6364 292.4924 669.3621 294.2182 671.491 294.2182H839.1999C841.3288 294.2182 843.0546 292.4924 843.0546 290.3636V274.9456C843.0546 272.8167 841.3288 271.0909 839.1999 271.0909H671.491C669.3621 271.0909 667.6364 272.8167 667.6364 274.9456Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,350.3426,44.33644)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 48953.88C0 21917.4 21917.39 0 48953.86 0H2178857C2205894 0 2227811 21917.4 2227811 48953.88V244762.1C2227811 271798.6 2205894 293716 2178857 293716H48953.86C21917.39 293716 0 271798.6 0 244762.1Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M727.4182 288.5454H738.7636V277.2H727.4182Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,382.0931,47.349306)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M742.2545 288.5454H753.6V277.2H742.2545Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,389.97276,47.349306)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M757.091 288.5454H768.4364V277.2H757.091Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,397.8525,47.349306)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M772.3636 288.5454H783.7091V277.2H772.3636Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,405.96388,47.349306)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M787.6364 288.5454H798.9818V277.2H787.6364Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,414.07539,47.349306)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M712.3636 288.7636H723.491V277.4182H712.3636Z', 'fill': P['c07']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,374.09748,47.233415)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H141317V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M754.7819 117.0538 754.7818 126.0182H756.7818L756.7819 117.0539ZM752.7818 125.0182 755.7818 131.0182 758.7818 125.0182Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M754.7819 154.0293 754.7818 160.7091H756.7818L756.7819 154.0293ZM752.7818 159.709 755.7818 165.7091 758.7818 159.7091Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M754.7281 223.8815 754.386 266.083 756.3859 266.0992 756.728 223.8977ZM752.3942 265.0668 755.3454 271.0909 758.394 265.1155Z', 'fill': P['c09']})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M696.6545 147.1636H708V135.8182H696.6545Z', 'fill': P['c11']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,365.75428,122.4381)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M670.909 147.1636H682.2546V135.8182H670.909Z', 'fill': P['c11']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,352.0807,122.4381)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0H144088V144087H0Z'})
    x123 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 358.82304 329.88825)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x123, 't0065', x='0', y='-1746', n=1)
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M696.4364 288.5454H707.7818V277.2H696.4364Z', 'fill': P['c11']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,365.63847,47.349306)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0H144087V144087H0Z'})
    E(g37, 'path', {'transform': 'matrix(.53110656,0,0,-.53110656,-4.2434618,200.59766)', 'd': 'M670.691 288.5454H682.0364V277.2H670.691Z', 'fill': P['c11']})
    E(g37, 'path', {'transform': 'matrix(.000041819415,0,0,.000041819415,351.9649,47.349306)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0H144087V144087H0Z'})
    x124 = E(g37, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.115877788 0 -0 .115877788 358.77943 254.91536)', 'font-size': '55', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x124, 't0066', x='0', y='-1746', n=1)
    E(g37, 'path', {'transform': 'matrix(0,.000041819415,-.000041819415,-0,226.23743,37.499666)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M207819 440574C150431.4 440574 103909.5 432820.7 103909.5 423256.5V237604.5C103909.5 228040.3 57387.63 220287 0 220287 57387.63 220287 103909.5 212533.7 103909.5 202969.5V17317.49C103909.5 7753.303 150431.4 0 207819 0'})
    g125 = E(g37, 'g', {'mask': 'url(#mask_36)'})
    g126 = E(g125, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,427.28096,44.966436)'})
    E(g126, 'use', {'xlink:href': '#image_32', 'x': '0', 'y': '0', 'width': '160', 'height': '160'})
    x127 = E(g37, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.11517975 0 -0 .11517975 427.28096 255.66645)', 'font-size': '82.49999', 'font-family': F['f02']})
    S(x127, 't0067', x='0', y='-1746', n=1)
    g128 = E(g37, 'g', {'mask': 'url(#mask_37)'})
    g129 = E(g128, 'g', {'transform': 'matrix(.059749485,0,0,.059749485,427.28096,73.70415)'})
    E(g129, 'use', {'xlink:href': '#image_35', 'x': '0', 'y': '0', 'width': '160', 'height': '160'})
    x130 = E(g37, 'text', {'fill-opacity': '0', 'xml:space': 'preserve', 'transform': 'matrix(.11517975 0 -0 .11517975 427.28096 284.40415)', 'font-size': '82.49999', 'font-family': F['f02']})
    S(x130, 't0068', x='0', y='-1746', n=1)
    g131 = E(g36, 'g', {'clip-path': 'url(#clip_38)'})
    E(g131, 'g', {'clip-path': 'url(#clip_39)'})
    # Vùng ảnh raster có trong bản in nhưng bị mất khi trích SVG: cắt từ ảnh bản in, đặt đúng vị trí.
    crops = E(root, 'g', {'id': 'print-crops', 'data-source': 'print-crop'})
    E(crops, 'image', {'x': '164.640', 'y': '181.440', 'width': '62.400', 'height': '20.160', 'preserveAspectRatio': 'none', 'data-source': 'print-crop', 'xlink:href': IMG('print_crop_1.png')})  # Dạng sóng âm thanh (ảnh raster) không có trong SVG tham chiếu
    E(crops, 'image', {'x': '365.760', 'y': '183.360', 'width': '61.920', 'height': '15.360', 'preserveAspectRatio': 'none', 'data-source': 'print-crop', 'xlink:href': IMG('print_crop_2.png')})  # Dạng sóng âm thanh (ảnh raster) không có trong SVG tham chiếu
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
