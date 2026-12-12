"""Dựng lại hình neurips25-0207_fig1 dưới dạng SVG có thể chỉnh sửa.

Vgent: Graph-based Retrieval-Reasoning-Augmented Generation For Long Video Understanding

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
    'width': '396.96',
    'height': '104.160037',
    'viewBox': '0 0 396.96 104.160037',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#d9f2d0',
    'c03': '#8ed973',
    'c04': '#3b7d23',
    'c05': '#d9d9d9',
    'c06': '#a6a6a6',
    'c07': '#dceaf7',
    'c08': '#a6caec',
    'c09': '#f2cfee',
    'c10': '#e59edd',
    'c11': '#7f7f7f',
    'c12': '#e8e8e8',
    'c13': '#fbe3d6',
    'c14': '#f2f2f2',
    'c15': '#d1d1d1',
    'c16': '#215f9a',
    'c17': '#404040',
}
P = PALETTE

FONTS = {
    'f01': "Menlo-Regular, Menlo, 'Courier New', Courier, 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAAAB+Menlo-Regular, sans-serif
    'f02': "Aptos, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAD+Aptos, sans-serif
    'f03': "Aptos, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAF+Aptos, sans-serif
    'f04': "Aptos, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAH+Aptos, sans-serif
    'f05': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAJ+Calibri, Calibri, 'Segoe UI', sans-serif
    'f06': "Aptos, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAL+Aptos, sans-serif
    'f07': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAN+Calibri, Calibri, 'Segoe UI', sans-serif
    'f08': "Menlo-Regular, Menlo, 'Courier New', Courier, 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAAAO+Menlo-Regular, sans-serif
    'f09': "Aptos-Bold, Aptos, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAQ+Aptos-Bold, sans-serif
    'f10': "Menlo-Regular, Menlo, 'Courier New', Courier, 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: AAAAAR+Menlo-Regular, sans-serif
}
F = FONTS

LABELS = {
    't0001': '0',
    't0002': '1',
    't0003': '2',
    't0004': '3',
    't0005': 'N',
    't0006': 'Clip1',
    't0007': 'Clip2',
    't0008': 'Clip3',
    't0009': 'Clip4',
    't0010': '...',
    't0011': 'ClipN',
    't0012': 'Large Video Language Model',
    't0013': 'Query',
    't0014': 'Video Graph Construction',
    't0015': 'Reasoning',
    't0016': 'Filtered Video Clips',
    't0017': '...',
    't0018': 'Graph',
    't0019': '-',
    't0020': 'based Retrieval',
    't0021': 'Structured Refinement',
    't0022': 'Where was the plate before I putting a bread ',
    't0023': 'slice on it?',
    't0024': 'A. ',
    't0025': 'cabinet',
    't0026': 'B. refrigerator C. sink D. floor',
    't0027': 'Retrieval',
    't0028': '-',
    't0029': 'Reasoning Augmented ',
    't0030': 'Generation',
    't0031': '0',
    't0032': '2',
    't0033': '3',
    't0034': '5',
    't0035': '6',
    't0036': '2',
    't0037': '5',
    't0038': '6',
    't0039': '0',
    't0040': '2',
    't0041': '3',
    't0042': '5',
    't0043': '6',
    't0044': 'The plate was initially ',
    't0045': 'in the sink, then ',
    't0046': 'possibly moved to the ',
    't0047': 'cabinet before the ',
    't0048': 'bread was placed on it.',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-108.84,718.2)', 'd': 'M108.84 614.04H505.8V718.2H108.84Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M0 0H754V200H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M0 .145454H753.8182V199.99996H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M.3090522 187.5818H84.52724V127.3636H.3090522Z'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M.2181818 127.3455H84.65455V187.78186H.2181818Z'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M320.1636 32.89094H347V12.81819H320.1636Z'})
    g8 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g8, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M320.0727 12.58182H347.34544V33.09091H320.0727Z'})
    g9 = E(g1, 'mask', {'id': 'mask_9'})
    g10 = E(g9, 'g', {'transform': 'matrix(.11458913,0,0,.11458913,349.2297,19.62916)'})
    E(g10, 'image', {'id': 'image_10', 'width': '58', 'height': '58', 'xlink:href': IMG('img_fa533a00bf.png')})
    g11 = E(g1, 'mask', {'id': 'mask_12'})
    g12 = E(g11, 'g', {'transform': 'matrix(.11458913,0,0,.11458913,368.36607,19.62916)'})
    E(g12, 'image', {'id': 'image_13', 'width': '58', 'height': '58', 'xlink:href': IMG('img_fa533a00bf.png')})
    g13 = E(g1, 'mask', {'id': 'mask_15'})
    g14 = E(g13, 'g', {'transform': 'matrix(.1145891,0,0,.1145891,6.7228839,85.63251)'})
    E(g14, 'image', {'id': 'image_16', 'width': '98', 'height': '98', 'xlink:href': IMG('img_8a5c138a28.png')})
    g15 = E(g1, 'mask', {'id': 'mask_18'})
    g16 = E(g15, 'g', {'transform': 'matrix(.114589128,0,0,.114589069,367.56394,36.817537)'})
    E(g16, 'image', {'id': 'image_19', 'width': '75', 'height': '74', 'xlink:href': IMG('img_e806c3c22a.png')})
    g17 = E(g1, 'mask', {'id': 'mask_21'})
    g18 = E(g17, 'g', {'transform': 'matrix(.114589098,0,0,.114589098,339.48963,46.099267)'})
    E(g18, 'image', {'id': 'image_22', 'width': '66', 'height': '66', 'xlink:href': IMG('img_a56e05e498.png')})
    g19 = E(g1, 'mask', {'id': 'mask_24'})
    g20 = E(g19, 'g', {'transform': 'matrix(.114589098,0,0,.114589098,349.0005,46.213853)'})
    E(g20, 'image', {'id': 'image_25', 'width': '66', 'height': '66', 'xlink:href': IMG('img_14b48d64b7.png')})
    g21 = E(g1, 'mask', {'id': 'mask_27'})
    g22 = E(g21, 'g', {'transform': 'matrix(.11458913,0,0,.11458913,377.5332,19.62916)'})
    E(g22, 'image', {'id': 'image_28', 'width': '58', 'height': '58', 'xlink:href': IMG('img_24a5965b64.png')})
    g23 = E(g1, 'mask', {'id': 'mask_30'})
    g24 = E(g23, 'g', {'transform': 'matrix(.11458907,0,0,.11458907,377.30403,27.994217)'})
    E(g24, 'image', {'id': 'image_31', 'width': '67', 'height': '67', 'xlink:href': IMG('img_5440aa1a60.png')})
    g25 = E(g1, 'clipPath', {'id': 'clip_33'})
    E(g25, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M490.7818 175.3636H512.8182V164.2364H490.7818Z'})
    g26 = E(g1, 'clipPath', {'id': 'clip_34'})
    E(g26, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M490.4727 164H512.94546V175.56365H490.4727Z'})
    g27 = E(g1, 'clipPath', {'id': 'clip_36'})
    E(g27, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M617.3272 175.8H639.5818V164.6728H617.3272Z'})
    g28 = E(g1, 'clipPath', {'id': 'clip_37'})
    E(g28, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M617.0182 164.6545H639.7091V176.21814H617.0182Z'})
    g29 = E(g1, 'clipPath', {'id': 'clip_38'})
    E(g29, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M618.1091 134.5455H640.5818V122.9818H618.1091Z'})
    g30 = E(g1, 'clipPath', {'id': 'clip_39'})
    E(g30, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M640.4546 123.2182H618.2V134.3454H640.4546Z'})
    g31 = E(g1, 'clipPath', {'id': 'clip_40'})
    E(g31, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M555.9273 91.78182H567.4909V69.09091H555.9273Z'})
    g32 = E(g1, 'clipPath', {'id': 'clip_41'})
    E(g32, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M567.1455 91.36366V69.1091H556.0182V91.36366Z'})
    g33 = E(root, 'g', {})
    g34 = E(g33, 'g', {'clip-path': 'url(#clip_1)'})
    g35 = E(g34, 'g', {'clip-path': 'url(#clip_2)'})
    g36 = E(g35, 'g', {'clip-path': 'url(#clip_3)'})
    E(g36, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M0 200H753.8182V.145454H0Z', 'fill': P['c01']})
    g37 = E(g35, 'g', {'clip-path': 'url(#clip_4)'})
    E(g37, 'g', {'clip-path': 'url(#clip_5)'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M109.2909 141.2909C109.2909 142.5762 110.3329 143.6182 111.6183 143.6182H121.1454C122.4308 143.6182 123.4728 142.5762 123.4728 141.2909V131.9819C123.4728 130.6965 122.4308 129.6546 121.1454 129.6546H111.6183C110.3329 129.6546 109.2909 130.6965 109.2909 131.9819Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,56.559587,27.812752)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 29556.89C0 13233.07 13233.06 0 29556.86 0H150552.1C166875.9 0 180109 13233.07 180109 29556.89V147781.1C180109 164104.9 166875.9 177338 150552.1 177338H29556.86C13233.06 177338 0 164104.9 0 147781.1Z'})
    x38 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 58.78176 138.1143)', 'font-size': '37', 'font-family': F['f01']})
    S(x38, 't0001', x='0', y='-916', n=1)
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M158.6 141.2909C158.6 142.5762 159.642 143.6182 160.9273 143.6182H170.4545C171.7398 143.6182 172.7818 142.5762 172.7818 141.2909V131.9819C172.7818 130.6965 171.7398 129.6546 170.4545 129.6546H160.9273C159.642 129.6546 158.6 130.6965 158.6 131.9819Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,82.456729,27.812752)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 29556.89C0 13233.07 13233.06 0 29556.86 0H150552.1C166875.9 0 180109 13233.07 180109 29556.89V147781.1C180109 164104.9 166875.9 177338 150552.1 177338H29556.86C13233.06 177338 0 164104.9 0 147781.1Z'})
    x39 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 84.733737 138.1143)', 'font-size': '37', 'font-family': F['f01']})
    S(x39, 't0002', x='0', y='-916', n=1)
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M209.6546 141.2909C209.6546 142.5762 210.6965 143.6182 211.9819 143.6182H221.5091C222.7944 143.6182 223.8364 142.5762 223.8364 141.2909V131.9819C223.8364 130.6965 222.7944 129.6546 221.5091 129.6546H211.9819C210.6965 129.6546 209.6546 130.6965 209.6546 131.9819Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,109.2706,27.812752)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 29556.89C0 13233.07 13233.06 0 29556.86 0H150552.1C166875.9 0 180109 13233.07 180109 29556.89V147781.1C180109 164104.9 166875.9 177338 150552.1 177338H29556.86C13233.06 177338 0 164104.9 0 147781.1Z'})
    x40 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 111.48899 138.1143)', 'font-size': '37', 'font-family': F['f01']})
    S(x40, 't0003', x='0', y='-916', n=1)
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M259.8364 141.4727C259.8364 142.7781 260.8946 143.8364 262.2001 143.8364H271.6545C272.9599 143.8364 274.0182 142.7781 274.0182 141.4727V132.0182C274.0182 130.7128 272.9599 129.6546 271.6545 129.6546H262.2001C260.8946 129.6546 259.8364 130.7128 259.8364 132.0182Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,135.62609,27.69815)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    x41 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 137.83182 138.1143)', 'font-size': '37', 'font-family': F['f01']})
    S(x41, 't0004', x='0', y='-916', n=1)
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M336.8546 141.6909C336.8546 142.9963 337.9128 144.0546 339.2182 144.0546H348.6727C349.9781 144.0546 351.0364 142.9963 351.0364 141.6909V132.2364C351.0364 130.931 349.9781 129.8728 348.6727 129.8728H339.2182C337.9128 129.8728 336.8546 130.931 336.8546 132.2364Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,176.07605,27.58355)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    x42 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 178.27132 137.99971)', 'font-size': '37', 'font-family': F['f01']})
    S(x42, 't0005', x='0', y='-916', n=1)
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M94.89094 170.8909H109.0728V156.7091H94.89094Z', 'fill': P['c05']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,48.996728,13.489128)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H180109V180110H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M109.2909 170.8909H123.4728V156.7091H109.2909Z', 'fill': P['c05']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,56.559587,13.489128)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H180109V180110H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M123.4728 170.8909H137.6546V156.7091H123.4728Z', 'fill': P['c05']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,64.00792,13.489128)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H180109V180110H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M145.5091 170.8909H159.6909V156.7091H145.5091Z', 'fill': P['c05']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,75.58138,13.489128)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H180110V180110H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M159.9091 170.8909H174.0909V156.7091H159.9091Z', 'fill': P['c05']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,83.144268,13.489128)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H180110V180110H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M174.0909 170.8909H188.2728V156.7091H174.0909Z', 'fill': P['c05']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,90.592548,13.489128)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H180109V180110H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M195.2546 170.8909H209.4364V156.7091H195.2546Z', 'fill': P['c05']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,101.70772,13.489128)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H180109V180110H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M209.6546 170.8909H223.8364V156.7091H209.6546Z', 'fill': P['c05']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,109.2706,13.489128)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H180109V180110H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M223.8364 170.8909H238.0182V156.7091H223.8364Z', 'fill': P['c05']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,116.71888,13.489128)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H180109V180110H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M245 170.8909H259.1818V156.7091H245Z', 'fill': P['c05']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,127.834,13.489128)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H180109V180110H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M259.4 170.8909H273.5818V156.7091H259.4Z', 'fill': P['c05']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,135.39688,13.489128)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H180109V180110H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M273.5818 170.8909H287.7636V156.7091H273.5818Z', 'fill': P['c05']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,142.84516,13.489128)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H180109V180110H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M323.1091 170.8909H337.0728V156.7091H323.1091Z', 'fill': P['c05']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,168.8569,13.489128)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H177339V180110H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M337.291 170.8909H351.4728V156.7091H337.291Z', 'fill': P['c05']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,176.30524,13.489128)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H180109V180110H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M351.4727 170.8909H365.6546V156.7091H351.4727Z', 'fill': P['c05']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,183.75347,13.489128)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H180109V180110H0Z'})
    x43 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 54.97285 113.36306)', 'font-size': '41', 'font-family': F['f02']})
    S(x43, 't0006', x='0 28.6467 39.5404 49.286104 72.1928', y='-916', n=5)
    x44 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 81.6663 113.36306)', 'font-size': '41', 'font-family': F['f02']})
    S(x44, 't0007', x='0 28.6467 39.5404 49.286104 72.1928', y='-916', n=5)
    x45 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 106.7425 113.36306)', 'font-size': '41', 'font-family': F['f02']})
    S(x45, 't0008', x='0 28.6467 39.5404 49.286104 72.1928', y='-916', n=5)
    x46 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 133.93164 113.01929)', 'font-size': '41', 'font-family': F['f02']})
    S(x46, 't0009', x='0 28.6467 39.5404 49.286104 72.1928', y='-916', n=5)
    x47 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 154.92887 122.644779)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x47, 't0010', x='0 26.357998 52.715997', y='-916', n=3)
    x48 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 173.9674 114.165187)', 'font-size': '41', 'font-family': F['f02']})
    S(x48, 't0011', x='0 28.6467 39.5404 49.286104 72.1928', y='-916', n=5)
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M399.2546 157.1454H413.4364V142.9636H399.2546Z', 'fill': P['c07']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,208.84853,20.70826)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H180109V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M473.4364 153.4364H487.6182V139.2546H473.4364Z', 'fill': P['c07']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,247.8088,22.656228)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0H180109V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M427.8364 97.58181 437.1091 110.4546 446.3818 97.58181Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,223.85968,45.23027)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 163484 117763.5 0 235527 163484Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M447.2546 127.2546 456.4182 140.1272 465.5818 127.2546Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,234.05812,29.646225)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 163483 116378 0 232756 163483Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M406.4546 105.9091C406.4546 107.2145 407.5128 108.2728 408.8182 108.2728H418.2727C419.5781 108.2728 420.6364 107.2145 420.6364 105.9091V96.45463C420.6364 95.14921 419.5781 94.09095 418.2727 94.09095H408.8182C407.5128 94.09095 406.4546 95.14921 406.4546 96.45463Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,212.62996,46.376157)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M421.291 137.7999C421.291 139.0853 422.3329 140.1272 423.6183 140.1272H432.9273C434.2126 140.1272 435.2546 139.0853 435.2546 137.7999V128.2727C435.2546 126.9874 434.2126 125.9454 432.9273 125.9454H423.6183C422.3329 125.9454 421.291 126.9874 421.291 128.2727Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,220.42203,29.646225)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 29556.86C0 13233.06 13233.07 0 29556.89 0H147781.1C164104.9 0 177338 13233.06 177338 29556.86V150552.1C177338 166875.9 164104.9 180109 147781.1 180109H29556.89C13233.07 180109 0 166875.9 0 150552.1Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M440.2727 170.0545C440.2727 171.3599 441.331 172.4182 442.6364 172.4182H452.0909C453.3963 172.4182 454.4546 171.3599 454.4546 170.0545V160.6001C454.4546 159.2946 453.3963 158.2364 452.0909 158.2364H442.6364C441.331 158.2364 440.2727 159.2946 440.2727 160.6001Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,230.39124,12.686989)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M459.6909 106.7818C459.6909 108.0872 460.7492 109.1454 462.0546 109.1454H471.5091C472.8145 109.1454 473.8727 108.0872 473.8727 106.7818V97.32731C473.8727 96.02188 472.8145 94.96363 471.5091 94.96363H462.0546C460.7492 94.96363 459.6909 96.02188 459.6909 97.32731Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,240.58966,45.917863)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    E(g35, 'path', {'transform': 'matrix(-.00004135433,-0,0,-.00004135433,216.35186,46.392698)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0 90000 440974'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,212.62996,28.156548)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0 188337 127692'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,-.00004135433,216.2968,24.42804)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0 341897 192473'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,234.17267,20.13527)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0 114122 230165'})
    E(g35, 'path', {'transform': 'matrix(-.00004135433,-0,0,.00004135433,238.93314,36.406915)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0 187157 294992'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,237.83956,16.46843)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0 239459 239045'})
    E(g35, 'path', {'transform': 'matrix(-.00004135433,-0,0,.00004135433,251.5216,30.104516)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0 172907 384500'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M392.9272 27.17309C392.9272 31.35518 396.3175 34.74544 400.4995 34.74544H744.9186C749.1007 34.74544 752.4909 31.35518 752.4909 27.17309V11.55416C752.4909 7.372073 749.1007 3.981816 744.9186 3.981816H400.4995C396.3175 3.981816 392.9272 7.372073 392.9272 11.55416Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,205.52536,84.99272)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 96168.81C0 43056.24 43056.02 0 96168.31 0H4470291C4523403 0 4566459 43056.24 4566459 96168.81V294529.2C4566459 347641.7 4523403 390698 4470291 390698H96168.31C43056.02 390698 0 347641.7 0 294529.2Z'})
    x49 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 248.19818 200.67996)', 'font-size': '72.99999', 'font-family': F['f04']})
    S(x49, 't0012', x='0 37.5585 76.504 99.8275 134.83101 173.1925 188.121 231.08152 248.85701 290.1385 328.5 369.19749 384.12599 421.68449 460.62998 501.32746 536.842 578.1235 617.069 652.07247 690.4339 705.3624 763.21499 803.9125 845.194 883.5554', y='-916', n=26)
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M403.0727 59.5419C403.0727 62.89774 405.7932 65.61819 409.149 65.61819H483.1783C486.5341 65.61819 489.2546 62.89774 489.2546 59.5419V50.09448C489.2546 46.73864 486.5341 44.01819 483.1783 44.01819H409.149C405.7932 44.01819 403.0727 46.73864 403.0727 50.09448Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    x50 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 225.62047 181.42897)', 'font-size': '55', 'font-family': F['f05']})
    S(x50, 't0013', x='0 37.240507 65.90101 93.40651 112.60701', y='-916', n=5)
    x51 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 202.99738 110.49833)', 'font-size': '48', 'font-family': F['f06']})
    S(x51, 't0014', x='0 28.075201 39.532804 66.4608 91.6704 118.02241 127.76161 162.1344 178.176 203.9568 230.8848 257.2368 266.97599 300.2064 326.55839 352.91038 376.40159 391.87199 407.9136 434.8416 460.05125 475.52165 486.97926 513.33126', y='-916', n=24)
    g52 = E(g35, 'g', {'clip-path': 'url(#clip_6)'})
    g53 = E(g52, 'g', {'clip-path': 'url(#clip_7)'})
    g54 = E(g53, 'g', {'transform': 'matrix(.10440346,0,0,.10437835,167.30994,85.9667)'})
    E(g54, 'image', {'id': 'image_8', 'width': '135', 'height': '101', 'xlink:href': IMG('img_288a7101de.jpg')})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M515.6546 59.97826C515.6546 63.33411 518.375 66.05457 521.7309 66.05457H605.1419C608.4977 66.05457 611.2182 63.33411 611.2182 59.97826V50.53088C611.2182 47.17502 608.4977 44.45457 605.1419 44.45457H521.7309C518.375 44.45457 515.6546 47.17502 515.6546 50.53088Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    x55 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 281.95118 181.19983)', 'font-size': '55', 'font-family': F['f05']})
    S(x55, 't0015', x='0 28.831002 56.342004 82.698009 104.489009 133.705 162.371 174.977 203.643', y='-916', n=9)
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M637.6182 59.85546C637.6182 63.27913 640.3936 66.05457 643.8173 66.05457H740.2919C743.7155 66.05457 746.491 63.27913 746.491 59.85546V50.21729C746.491 46.79362 743.7155 44.01819 740.2919 44.01819H643.8173C640.3936 44.01819 637.6182 46.79362 637.6182 50.21729Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    x56 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 340.0901 181.19983)', 'font-size': '50', 'font-family': F['f07']})
    S(x56, 't0016', x='0 22.915 34.38 45.845 62.460004 87.675 105.44 130.65502 157.02 168.485 197.15001 208.615 234.98 260.195 286.56 298.02503 324.94 336.405 347.87 374.235', y='-916', n=20)
    x57 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 155.19293 137.88513)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x57, 't0017', x='0 26.357998 52.715997', y='-916', n=3)
    x58 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 270.91447 110.61292)', 'font-size': '48', 'font-family': F['f06']})
    S(x58, 't0018', x='0 34.372804 50.414407 76.195209 103.12321', y='-916', n=5)
    x59 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 285.7514 110.61292)', 'font-size': '48', 'font-family': F['f06']})
    S(x59, 't0019', x='0', y='-916', n=1)
    x60 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 287.6552 110.61292)', 'font-size': '48', 'font-family': F['f06']})
    S(x60, 't0020', x='0 26.928002 52.7088 76.200008 101.4096 128.3376 138.0768 167.29439 192.504 207.9744 224.01599 235.47359 260.6832 282.45603 308.23683', y='-916', n=15)
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M666.9636 84.09089C666.9636 85.39631 668.0219 86.45457 669.3273 86.45457H678.7817C680.0872 86.45457 681.1454 85.39631 681.1454 84.09089V74.63644C681.1454 73.33101 680.0872 72.27276 678.7817 72.27276H669.3273C668.0219 72.27276 666.9636 73.33101 666.9636 74.63644Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,349.4493,57.835088)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M684.6364 84.09089C684.6364 85.39631 685.6946 86.45457 687.0001 86.45457H696.4545C697.7599 86.45457 698.8182 85.39631 698.8182 84.09089V74.63644C698.8182 73.33101 697.7599 72.27276 696.4545 72.27276H687.0001C685.6946 72.27276 684.6364 73.33101 684.6364 74.63644Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,358.73106,57.835088)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M701.8727 84.09089C701.8727 85.39631 702.931 86.45457 704.2364 86.45457H713.6909C714.9963 86.45457 716.0546 85.39631 716.0546 84.09089V74.63644C716.0546 73.33101 714.9963 72.27276 713.6909 72.27276H704.2364C702.931 72.27276 701.8727 73.33101 701.8727 74.63644Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,367.78355,57.835088)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M647.9818 159.7636H662.1636V145.5818H647.9818Z', 'fill': P['c14']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,339.48008,19.333184)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H180109V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M666.0909 159.7636H680.0546V145.5818H666.0909Z', 'fill': P['c14'], 'fill-opacity': '.4'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,348.99095,19.333184)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.4', 'd': 'M0 0H177338V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M684.2 159.3272H698.3818V145.3636H684.2Z', 'fill': P['c14']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,358.50187,19.562386)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H180109V177338H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M702.0909 159.3272H716.2727V145.1454H702.0909Z', 'fill': P['c14'], 'fill-opacity': '.4'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,367.89814,19.562386)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.4', 'd': 'M0 0H180109V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M647.9818 142.9636H662.1636V128.7818H647.9818Z', 'fill': P['c14']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,339.48008,28.156548)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H180109V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M666.0909 142.9636H680.0546V128.7818H666.0909Z', 'fill': P['c14']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,348.99095,28.156548)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H177338V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M684.2 142.7454H698.3818V128.5636H684.2Z', 'fill': P['c14']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,358.50187,28.271142)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H180109V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M702.0909 142.5272H716.2727V128.3454H702.0909Z', 'fill': P['c14']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,367.89814,28.385735)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H180109V180109H0Z'})
    x61 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 335.76115 110.154567)', 'font-size': '48', 'font-family': F['f06']})
    S(x61, 't0021', x='0 27.499203 42.969606 59.011209 85.93921 111.1488 126.6192 153.5472 169.58879 194.7984 221.72641 231.4656 260.68324 285.89283 300.21604 311.67366 338.02565 363.23524 404.48643 429.696 456.048', y='-916', n=21)
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,9.005104,47.063745)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-dasharray': '76200,57150', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c15'], 'd': 'M0 0H4206240V692727H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M25.82558 56.80273H45.70058V69.45727H25.82558Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M45.70058 69.45728H92.07558V56.80273H45.70058Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    x62 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 12.7235989 159.31328)', 'font-size': '50', 'font-family': F['f08']})
    S(x62, 't0022', x='0 30.365002 60.730005 91.095 121.46001 151.82501 182.19002 212.55503 242.92003 273.28504 303.65003 334.015 364.38 394.745 425.11 455.47499 485.83998 516.20498 546.56997 576.93496 607.2999 637.6649 668.0299 698.3949 728.7599 759.1249 789.48989 819.85488 850.21987 880.58486 910.9498 941.3148 971.6798 1002.0448 1032.4098 1062.7748 1093.1398 1123.5048 1153.8698 1184.2348 1214.5997 1244.9647 1275.3297 1305.6947 1336.0597', y='-916', n=45)
    x63 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 12.7235989 166.3032)', 'font-size': '50', 'font-family': F['f08']})
    S(x63, 't0023', x='0 30.365002 60.730005 91.095 121.46001 151.82501 182.19002 212.55503 242.92003 273.28504 303.65003 334.015', y='-916', n=12)
    x64 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 12.7235989 176.95999)', 'font-size': '50', 'font-family': F['f08']})
    S(x64, 't0024', x='0 30.365002 60.730005', y='-916', n=3)
    x65 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 23.16195 176.95999)', 'font-size': '50', 'font-family': F['f08']})
    S(x65, 't0025', x='0 30.365002 60.730005 91.095 121.46001 151.82501 182.19002', y='-916', n=7)
    x66 = E(g35, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 50.997549 176.95999)', 'font-size': '50', 'font-family': F['f08']})
    S(x66, 't0026', x='0 30.365002 60.730005 91.095 121.46001 151.82501 182.19002 212.55503 242.92003 273.28504 303.65003 334.015 364.38 394.745 425.11 455.47499 485.83998 516.20498 546.56997 576.93496 607.2999 637.6649 668.0299 698.3949 728.7599 759.1249 789.48989 819.85488 850.21987 880.58486 910.9498 941.3148', y='-916', n=32)
    g67 = E(g35, 'g', {'mask': 'url(#mask_9)'})
    g68 = E(g67, 'g', {'transform': 'matrix(.11458913,0,0,.11458913,349.2297,19.62916)'})
    E(g68, 'image', {'id': 'image_11', 'width': '58', 'height': '58', 'xlink:href': IMG('img_6f992020f1.png')})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M647.9818 174.4181C647.9818 175.7236 649.04 176.7818 650.3455 176.7818H659.7999C661.1053 176.7818 662.1636 175.7236 662.1636 174.4181V164.9637C662.1636 163.6583 661.1053 162.6 659.7999 162.6H650.3455C649.04 162.6 647.9818 163.6583 647.9818 164.9637Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,339.48008,10.395226)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M684.2 174.4181C684.2 175.7236 685.2583 176.7818 686.5637 176.7818H696.0181C697.3236 176.7818 698.3818 175.7236 698.3818 174.4181V164.9637C698.3818 163.6583 697.3236 162.6 696.0181 162.6H686.5637C685.2583 162.6 684.2 163.6583 684.2 164.9637Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,358.50187,10.395226)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M666.0909 174.4545C666.0909 175.7398 667.1329 176.7818 668.4182 176.7818H677.7272C679.0126 176.7818 680.0546 175.7398 680.0546 174.4545V164.9273C680.0546 163.642 679.0126 162.6 677.7272 162.6H668.4182C667.1329 162.6 666.0909 163.642 666.0909 164.9273Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,348.99095,10.395226)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 29556.86C0 13233.06 13233.07 0 29556.89 0H147781.1C164104.9 0 177338 13233.06 177338 29556.86V150552.1C177338 166875.9 164104.9 180109 147781.1 180109H29556.89C13233.07 180109 0 166875.9 0 150552.1Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M702.0909 174.4181C702.0909 175.7236 703.1492 176.7818 704.4546 176.7818H713.9091C715.2145 176.7818 716.2727 175.7236 716.2727 174.4181V164.9637C716.2727 163.6583 715.2145 162.6 713.9091 162.6H704.4546C703.1492 162.6 702.0909 163.6583 702.0909 164.9637Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,367.89814,10.395226)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    g69 = E(g35, 'g', {'mask': 'url(#mask_12)'})
    g70 = E(g69, 'g', {'transform': 'matrix(.11458913,0,0,.11458913,368.36607,19.62916)'})
    E(g70, 'image', {'id': 'image_14', 'width': '58', 'height': '58', 'xlink:href': IMG('img_c4d41e9a10.png')})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M719.7636 174.4545C719.7636 175.7398 720.8056 176.7818 722.0909 176.7818H731.6181C732.9034 176.7818 733.9454 175.7398 733.9454 174.4545V165.1455C733.9454 163.8602 732.9034 162.8182 731.6181 162.8182H722.0909C720.8056 162.8182 719.7636 163.8602 719.7636 165.1455Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,377.17988,10.395226)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 29556.89C0 13233.07 13233.06 0 29556.86 0H150552.1C166875.9 0 180109 13233.07 180109 29556.89V147781.1C180109 164104.9 166875.9 177338 150552.1 177338H29556.86C13233.06 177338 0 164104.9 0 147781.1Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M719.9818 159.5454H734.1636V145.3636H719.9818Z', 'fill': P['c14'], 'fill-opacity': '.4'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,377.29447,19.447785)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.4', 'd': 'M0 0H180109V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M719.9818 142.7454H734.1636V128.5636H719.9818Z', 'fill': P['c14'], 'fill-opacity': '.4'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,377.29447,28.271142)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.4', 'd': 'M0 0H180109V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M647.9818 125.7272H662.1636V111.5454H647.9818Z', 'fill': P['c14']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,339.48008,37.2091)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H180109V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M666.0909 125.7272H680.2727V111.5454H666.0909Z', 'fill': P['c14']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,348.99095,37.2091)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H180109V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M684.2 125.0728H698.3818V110.891H684.2Z', 'fill': P['c14']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,358.50187,37.552797)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H180109V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M702.3091 125.291H716.4909V111.1091H702.3091Z', 'fill': P['c14'], 'fill-opacity': '.4'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,368.01274,37.438196)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.4', 'd': 'M0 0H180110V180110H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M720.2 125.5091H734.3818V111.3272H720.2Z', 'fill': P['c14']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,377.40907,37.323648)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H180109V180109H0Z'})
    x71 = E(g35, 'text', {'fill': P['c16'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 20.685757 199.4195)', 'font-size': '64', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x71, 't0027', x='0 40.678403 76.172809 99.12321 122.58561 139.77602 175.07842 205.90082 241.39522', y='-916', n=9)
    x72 = E(g35, 'text', {'fill': P['c16'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 50.517118 199.4195)', 'font-size': '64', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x72, 't0028', x='0', y='-916', n=1)
    x73 = E(g35, 'text', {'fill': P['c16'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 53.011808 199.4195)', 'font-size': '64', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x73, 't0029', x='0 40.678403 76.172809 111.66721 144.92162 181.56801 218.7904 235.9808 273.20323 305.88163 319.04 358.5664 395.78883 428.46723 485.78565 521.28 558.50247 581.06887 616.56326 654.36166', y='-916', n=20)
    x74 = E(g35, 'text', {'fill': P['c16'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 129.52295 199.4195)', 'font-size': '64', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x74, 't0030', x='0 45.830404 81.356807 118.611209 154.1376 175.712 210.7904 233.70882 250.93122 287.60963', y='-916', n=10)
    g75 = E(g35, 'g', {'mask': 'url(#mask_15)'})
    g76 = E(g75, 'g', {'transform': 'matrix(.1145891,0,0,.1145891,6.7228839,85.63251)'})
    E(g76, 'image', {'id': 'image_17', 'width': '98', 'height': '98', 'xlink:href': IMG('img_d192f80fef.png')})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M648.4182 108.2728H662.6V94.09095H648.4182Z', 'fill': P['c14'], 'fill-opacity': '.4'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,339.70927,46.376157)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.4', 'd': 'M0 0H180109V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M666.5272 108.2728H680.709V94.09095H666.5272Z', 'fill': P['c14'], 'fill-opacity': '.4'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,349.2201,46.376157)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'stroke-opacity': '.4', 'd': 'M0 0H180109V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M684.6364 107.6182H698.8182V93.43638H684.6364Z', 'fill': P['c14']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,358.73106,46.719949)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H180109V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M702.7454 107.8364H716.9272V93.65457H702.7454Z', 'fill': P['c14']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,368.2419,46.605348)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H180109V180109H0Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M720.4182 107.8364H734.6V93.65457H720.4182Z', 'fill': P['c14']})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,377.52366,46.605348)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M0 0H180109V180109H0Z'})
    g77 = E(g35, 'g', {'mask': 'url(#mask_18)'})
    g78 = E(g77, 'g', {'transform': 'matrix(.114589128,0,0,.114589069,367.56394,36.817537)'})
    E(g78, 'image', {'id': 'image_20', 'width': '75', 'height': '74', 'xlink:href': IMG('img_6fd043bce2.png')})
    g79 = E(g35, 'g', {'mask': 'url(#mask_21)'})
    g80 = E(g79, 'g', {'transform': 'matrix(.114589098,0,0,.114589098,339.48963,46.099267)'})
    E(g80, 'image', {'id': 'image_23', 'width': '66', 'height': '66', 'xlink:href': IMG('img_7505f87faa.png')})
    x81 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 341.89225 120.69676)', 'font-size': '37', 'font-family': F['f01']})
    S(x81, 't0031', x='0', y='-916', n=1)
    x82 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 351.3206 120.58217)', 'font-size': '37', 'font-family': F['f01']})
    S(x82, 't0032', x='0', y='-916', n=1)
    x83 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 360.94813 120.353)', 'font-size': '37', 'font-family': F['f01']})
    S(x83, 't0033', x='0', y='-916', n=1)
    x84 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 370.49354 120.46758)', 'font-size': '37', 'font-family': F['f01']})
    S(x84, 't0034', x='0', y='-916', n=1)
    x85 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 379.72715 120.46758)', 'font-size': '37', 'font-family': F['f01']})
    S(x85, 't0035', x='0', y='-916', n=1)
    g86 = E(g35, 'g', {'mask': 'url(#mask_24)'})
    g87 = E(g86, 'g', {'transform': 'matrix(.114589098,0,0,.114589098,349.0005,46.213853)'})
    E(g87, 'image', {'id': 'image_26', 'width': '66', 'height': '66', 'xlink:href': IMG('img_c563dc19d7.png')})
    x88 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 351.86628 168.13663)', 'font-size': '37', 'font-family': F['f01']})
    S(x88, 't0036', x='0', y='-916', n=1)
    x89 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 361.03953 168.02204)', 'font-size': '37', 'font-family': F['f01']})
    S(x89, 't0037', x='0', y='-916', n=1)
    x90 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 370.2464 167.90749)', 'font-size': '37', 'font-family': F['f01']})
    S(x90, 't0038', x='0', y='-916', n=1)
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M521.4364 174.6363C521.4364 175.9417 522.4946 177 523.8001 177H533.2545C534.5599 177 535.6182 175.9417 535.6182 174.6363V165.1819C535.6182 163.8764 534.5599 162.8182 533.2545 162.8182H523.8001C522.4946 162.8182 521.4364 163.8764 521.4364 165.1819Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,273.0184,10.280624)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M557.8727 174.6363C557.8727 175.9417 558.931 177 560.2364 177H569.6909C570.9963 177 572.0546 175.9417 572.0546 174.6363V165.1819C572.0546 163.8764 570.9963 162.8182 569.6909 162.8182H560.2364C558.931 162.8182 557.8727 163.8764 557.8727 165.1819Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,292.15476,10.280624)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M539.5454 174.6363C539.5454 175.9417 540.6037 177 541.9091 177H551.3635C552.669 177 553.7272 175.9417 553.7272 174.6363V165.1819C553.7272 163.8764 552.669 162.8182 551.3635 162.8182H541.9091C540.6037 162.8182 539.5454 163.8764 539.5454 165.1819Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,282.52928,10.280624)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M575.7636 174.6363C575.7636 175.9417 576.8219 177 578.1273 177H587.5817C588.8872 177 589.9454 175.9417 589.9454 174.6363V165.1819C589.9454 163.8764 588.8872 162.8182 587.5817 162.8182H578.1273C576.8219 162.8182 575.7636 163.8764 575.7636 165.1819Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,301.55107,10.280624)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    E(g35, 'path', {'transform': 'matrix(.5252,0,0,-.5252,-.83999636,103.24103)', 'd': 'M593.4364 174.6363C593.4364 175.9417 594.4946 177 595.8001 177H605.2545C606.5599 177 607.6182 175.9417 607.6182 174.6363V165.1819C607.6182 163.8764 606.5599 162.8182 605.2545 162.8182H595.8001C594.4946 162.8182 593.4364 163.8764 593.4364 165.1819Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g35, 'path', {'transform': 'matrix(.00004135433,0,0,.00004135433,310.8328,10.280624)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 30018.76C0 13439.86 13439.86 0 30018.76 0H150090.2C166669.1 0 180109 13439.86 180109 30018.76V150090.2C180109 166669.1 166669.1 180109 150090.2 180109H30018.76C13439.86 180109 0 166669.1 0 150090.2Z'})
    x91 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 275.5043 120.58217)', 'font-size': '37', 'font-family': F['f01']})
    S(x91, 't0039', x='0', y='-916', n=1)
    x92 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 284.93263 120.46758)', 'font-size': '37', 'font-family': F['f01']})
    S(x92, 't0040', x='0', y='-916', n=1)
    x93 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 294.56019 120.2384)', 'font-size': '37', 'font-family': F['f01']})
    S(x93, 't0041', x='0', y='-916', n=1)
    x94 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 304.10557 120.46758)', 'font-size': '37', 'font-family': F['f01']})
    S(x94, 't0042', x='0', y='-916', n=1)
    x95 = E(g35, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 313.33918 120.353)', 'font-size': '37', 'font-family': F['f01']})
    S(x95, 't0043', x='0', y='-916', n=1)
    g96 = E(g35, 'g', {'mask': 'url(#mask_27)'})
    g97 = E(g96, 'g', {'transform': 'matrix(.11458913,0,0,.11458913,377.5332,19.62916)'})
    E(g97, 'image', {'id': 'image_29', 'width': '58', 'height': '58', 'xlink:href': IMG('img_f575c191ea.png')})
    g98 = E(g35, 'g', {'mask': 'url(#mask_30)'})
    g99 = E(g98, 'g', {'transform': 'matrix(.11458907,0,0,.11458907,377.30403,27.994217)'})
    E(g99, 'image', {'id': 'image_32', 'width': '67', 'height': '67', 'xlink:href': IMG('img_213eb9b473.png')})
    x100 = E(g35, 'text', {'fill': P['c17'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 262.09629 133.53075)', 'font-size': '41', 'font-family': F['f10']})
    S(x100, 't0044', x='0 24.636902 49.273805 73.910709 98.54761 123.18451 147.82141 172.45832 197.09522 221.73212 246.36902 271.00593 295.64283 320.27973 344.91664 369.55354 394.19044 418.82734 443.46424 468.10115 492.73805 517.37496 542.01187 566.64877', y='-916', n=24)
    x101 = E(g35, 'text', {'fill': P['c17'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 262.09629 139.2602)', 'font-size': '41', 'font-family': F['f10']})
    S(x101, 't0045', x='0 24.636902 49.273805 73.910709 98.54761 123.18451 147.82141 172.45832 197.09522 221.73212 246.36902 271.00593 295.64283 320.27973 344.91664 369.55354 394.19044 418.82734', y='-916', n=18)
    x102 = E(g35, 'text', {'fill': P['c17'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 262.09629 144.87506)', 'font-size': '41', 'font-family': F['f10']})
    S(x102, 't0046', x='0 24.636902 49.273805 73.910709 98.54761 123.18451 147.82141 172.45832 197.09522 221.73212 246.36902 271.00593 295.64283 320.27973 344.91664 369.55354 394.19044 418.82734 443.46424 468.10115 492.73805 517.37496', y='-916', n=22)
    x103 = E(g35, 'text', {'fill': P['c17'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 262.09629 150.60453)', 'font-size': '41', 'font-family': F['f10']})
    S(x103, 't0047', x='0 24.636902 49.273805 73.910709 98.54761 123.18451 147.82141 172.45832 197.09522 221.73212 246.36902 271.00593 295.64283 320.27973 344.91664 369.55354 394.19044 418.82734 443.46424', y='-916', n=19)
    x104 = E(g35, 'text', {'fill': P['c17'], 'xml:space': 'preserve', 'transform': 'matrix(.11458909 0 -0 .11458909 262.09629 156.21938)', 'font-size': '41', 'font-family': F['f10']})
    S(x104, 't0048', x='0 24.636902 49.273805 73.910709 98.54761 123.18451 147.82141 172.45832 197.09522 221.73212 246.36902 271.00593 295.64283 320.27973 344.91664 369.55354 394.19044 418.82734 443.46424 468.10115 492.73805 517.37496 542.01187', y='-916', n=23)
    g105 = E(g35, 'g', {'clip-path': 'url(#clip_33)'})
    g106 = E(g105, 'g', {'clip-path': 'url(#clip_34)'})
    g107 = E(g106, 'g', {'transform': 'matrix(.087018858,0,0,.087224278,256.9186,11.140043)'})
    E(g107, 'image', {'id': 'image_35', 'width': '133', 'height': '67', 'xlink:href': IMG('img_7de45f419b.jpg')})
    g108 = E(g35, 'g', {'clip-path': 'url(#clip_36)'})
    g109 = E(g108, 'g', {'clip-path': 'url(#clip_37)'})
    g110 = E(g109, 'g', {'transform': 'matrix(.08788046,0,0,.087224278,323.38026,10.910841)'})
    E(g110, 'use', {'xlink:href': '#image_35', 'x': '0', 'y': '0', 'width': '133', 'height': '67'})
    g111 = E(g35, 'g', {'clip-path': 'url(#clip_38)'})
    g112 = E(g111, 'g', {'clip-path': 'url(#clip_39)'})
    g113 = E(g112, 'g', {'transform': 'matrix(-.08788046,-0,-0,-.087224278,335.52677,38.526849)'})
    E(g113, 'use', {'xlink:href': '#image_35', 'x': '0', 'y': '0', 'width': '133', 'height': '67'})
    g114 = E(g35, 'g', {'clip-path': 'url(#clip_40)'})
    g115 = E(g114, 'g', {'clip-path': 'url(#clip_41)'})
    g116 = E(g115, 'g', {'transform': 'matrix(0,.08788046,-.087224278,0,297.02479,55.256834)'})
    E(g116, 'use', {'xlink:href': '#image_35', 'x': '0', 'y': '0', 'width': '133', 'height': '67'})
    # Vùng ảnh raster có trong bản in nhưng bị mất khi trích SVG: cắt từ ảnh bản in, đặt đúng vị trí.
    crops = E(root, 'g', {'id': 'print-crops', 'data-source': 'print-crop'})
    E(crops, 'image', {'x': '1.920', 'y': '6.720', 'width': '39.840', 'height': '27.360', 'preserveAspectRatio': 'none', 'data-source': 'print-crop', 'xlink:href': IMG('print_crop_1.png')})  # Biểu tượng video (ảnh raster) không có trong SVG tham chiếu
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
