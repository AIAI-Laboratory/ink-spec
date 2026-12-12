"""Dựng lại hình iclr26-0087_fig1 dưới dạng SVG có thể chỉnh sửa.

Pareto-Conditioned Diffusion Models for Offline Multi-Objective Optimization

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
    'width': '397.44',
    'height': '197.28003',
    'viewBox': '0 0 397.44 197.28003',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#4a86e8',
    'c03': '#ff9900',
    'c04': '#1155cc',
    'c05': '#b45f06',
    'c06': '#6fa8dc',
    'c07': '#073763',
    'c08': '#fff2cc',
    'c09': '#f1c232',
    'c10': '#1c4587',
    'c11': '#bf9000',
    'c12': '#e69138',
    'c13': '#783f04',
    'c14': '#c9daf8',
    'c15': '#cfe2f3',
    'c16': '#a5b4c2',
    'c17': '#d8e7f5',
}
P = PALETTE

FONTS = {
    'f01': "Arial-BoldMT, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: MUFUZY+Arial-BoldMT, Helvetica, Arial, sans-serif
    'f02': "ArialMT, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: MUFUZY+ArialMT, Helvetica, Arial, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Offline Training',
    't0002': 'Sampling',
    't0003': 'Pareto-Conditioned',
    't0004': 'Diffusion Model',
    't0005': 'Static Multi-Objective Dataset',
    't0006': 'Reweighted',
    't0007': 'Train',
    't0008': 'Noise',
    't0009': 'Target',
    't0010': 'Objectives',
    't0011': 'Pareto-Conditioned',
    't0012': 'Diffusion Model',
    't0013': 'Sample',
    't0014': 'Condition',
    't0015': 'Designs',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-107.88,708.78)', 'd': 'M107.88 511.5H505.32V708.78H107.88Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.61113,0,0,-.61113,.12000275,196.03601)', 'd': 'M0 0H648V323H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M0 0H329252V164501H0V0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M235970 18942.12H322722.98V54659.33H235970Z', 'clip-rule': 'evenodd'})
    g6 = E(g1, 'mask', {'id': 'mask_5'})
    g7 = E(g6, 'g', {'transform': 'matrix(.181189,0,0,.18206875,283.9947,21.42862)'})
    E(g7, 'image', {'id': 'image_6', 'width': '576', 'height': '236', 'xlink:href': IMG('img_5a900659f7.png')})
    g8 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g8, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M73264 39599.49H81944V46090.76H73264Z', 'clip-rule': 'evenodd'})
    g9 = E(g1, 'mask', {'id': 'mask_9'})
    g10 = E(g9, 'g', {'transform': 'matrix(.132179,0,0,.10845946,88.25746,46.27967)'})
    E(g10, 'image', {'id': 'image_10', 'width': '79', 'height': '72', 'xlink:href': IMG('img_051971b8a9.png')})
    g11 = E(g1, 'clipPath', {'id': 'clip_12'})
    E(g11, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M54588.509 121108.128H100295.55V158613.27H54588.509Z', 'clip-rule': 'evenodd'})
    g12 = E(g1, 'mask', {'id': 'mask_13'})
    g13 = E(g12, 'g', {'transform': 'matrix(.27493055,0,0,.22559564,65.79063,144.33553)'})
    E(g13, 'image', {'id': 'image_14', 'width': '200', 'height': '200', 'xlink:href': IMG('img_e7b4a8d2dc.png')})
    g14 = E(g1, 'clipPath', {'id': 'clip_16'})
    E(g14, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M73264 82533.32H81944V89024.59H73264Z', 'clip-rule': 'evenodd'})
    g15 = E(g1, 'mask', {'id': 'mask_17'})
    g16 = E(g15, 'g', {'transform': 'matrix(.132179,0,0,.10845946,88.25746,97.92958)'})
    E(g16, 'use', {'xlink:href': '#image_10', 'x': '0', 'y': '0', 'width': '79', 'height': '72'})
    g17 = E(g1, 'clipPath', {'id': 'clip_18'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M256330.5 67232.83H302037.57V104737.97H256330.5Z', 'clip-rule': 'evenodd'})
    g18 = E(g1, 'mask', {'id': 'mask_19'})
    g19 = E(g18, 'g', {'transform': 'matrix(.27493055,0,0,.22559564,308.48863,79.5229)'})
    E(g19, 'use', {'xlink:href': '#image_14', 'x': '0', 'y': '0', 'width': '200', 'height': '200'})
    g20 = E(g1, 'clipPath', {'id': 'clip_20'})
    E(g20, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M175786 102985.72H197499V121094.23H175786Z', 'clip-rule': 'evenodd'})
    g21 = E(g1, 'clipPath', {'id': 'clip_22'})
    E(g21, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M231501.25 137326.88H253214.25V152093.58H231501.25Z', 'clip-rule': 'evenodd'})
    g22 = E(g1, 'clipPath', {'id': 'clip_24'})
    E(g22, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M302988.29 126533.52H322723.07V144641.97H302988.29Z', 'clip-rule': 'evenodd'})
    g23 = E(g1, 'clipPath', {'id': 'clip_26'})
    E(g23, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M41438.759 25656.993H63151.755V40423.69H41438.759Z', 'clip-rule': 'evenodd'})
    g24 = E(g1, 'clipPath', {'id': 'clip_27'})
    E(g24, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M43417.279 39599.166H63152.056V57707.615H43417.279Z', 'clip-rule': 'evenodd'})
    g25 = E(g1, 'clipPath', {'id': 'clip_28'})
    E(g25, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M93312 31292.038H115025V49400.54H93312Z', 'clip-rule': 'evenodd'})
    g26 = E(g1, 'clipPath', {'id': 'clip_29'})
    E(g26, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M32448.502 86792.41H52183.48V102985.68H32448.502Z', 'clip-rule': 'evenodd'})
    g27 = E(g1, 'mask', {'id': 'mask_30'})
    g28 = E(g27, 'g', {'transform': 'matrix(.03879316,0,0,.031831214,39.155935,103.053318)'})
    E(g28, 'image', {'id': 'image_31', 'width': '612', 'height': '612', 'xlink:href': IMG('img_cdcf90af32.png')})
    g29 = E(root, 'g', {})
    g30 = E(g29, 'g', {'clip-path': 'url(#clip_1)'})
    g31 = E(g30, 'g', {})
    g32 = E(g31, 'g', {'clip-path': 'url(#clip_2)'})
    g33 = E(g32, 'g', {'clip-path': 'url(#clip_3)'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M0 0H329252V164501H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M235970 18942.12H322722.98V54659.33H235970Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g34 = E(g33, 'g', {'clip-path': 'url(#clip_4)'})
    g35 = E(g34, 'g', {'mask': 'url(#mask_5)'})
    g36 = E(g35, 'g', {'transform': 'matrix(.181189,0,0,.18206875,283.9947,21.42862)'})
    E(g36, 'image', {'id': 'image_7', 'width': '576', 'height': '236', 'xlink:href': IMG('img_a442e35ca3.png')})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M1758 38498.455V38498.455C1758 24746.29 12906.333 13597.955 26658.499 13597.955H128549.5C135153.53 13597.955 141487.07 16221.394 146156.82 20891.143 150826.57 25560.893 153450 31894.432 153450 38498.455V138097.46C153450 151849.63 142301.67 162997.96 128549.5 162997.96H26658.499C12906.333 162997.96 1758 151849.63 1758 138097.46Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-dasharray': '6096,2286', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M1758 38498.455V38498.455C1758 24746.29 12906.333 13597.955 26658.499 13597.955H128549.5C135153.53 13597.955 141487.07 16221.394 146156.82 20891.143 150826.57 25560.893 153450 31894.432 153450 38498.455V138097.46C153450 151849.63 142301.67 162997.96 128549.5 162997.96H26658.499C12906.333 162997.96 1758 151849.63 1758 138097.46Z'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M156966 38498.455V38498.455C156966 24746.29 168114.33 13597.955 181866.5 13597.955H302849.5C309453.54 13597.955 315787.07 16221.394 320456.8 20891.143 325126.57 25560.893 327750 31894.432 327750 38498.455V138097.46C327750 151849.63 316601.67 162997.96 302849.5 162997.96H181866.5C168114.33 162997.96 156966 151849.63 156966 138097.46Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-dasharray': '6096,2286', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M156966 38498.455V38498.455C156966 24746.29 168114.33 13597.955 181866.5 13597.955H302849.5C309453.54 13597.955 315787.07 16221.394 320456.8 20891.143 325126.57 25560.893 327750 31894.432 327750 38498.455V138097.46C327750 151849.63 316601.67 162997.96 302849.5 162997.96H181866.5C168114.33 162997.96 156966 151849.63 156966 138097.46Z'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M30263.5 0H124943.5V13596H30263.5Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x37 = E(g33, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 36.527349 -1.3589783)', 'font-size': '29.333334', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x37, 't0001', x='16.713212 39.50521 49.273214 59.041215 67.16655 75.291889 93.18522 109.49455 117.61989 133.89989 145.31055 161.61989 169.74523 187.63855 195.76389 213.65723', y='28.402522', n=16)
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M195018 0H289698V13596H195018Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x38 = E(g33, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 234.72898 -1.3589783)', 'font-size': '29.333334', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x38, 't0002', x='58.2565 77.7925 94.10184 120.17917 138.07251 146.19785 154.32318 172.21652', y='28.402522', n=8)
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M38676 122860.79H116532V156868.8H38676Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M38676 122860.79H116532V156868.8H38676Z'})
    x39 = E(g33, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 46.64769 146.444)', 'font-size': '18.666666', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x39, 't0003', x='15.633003 28.065003 38.44367 45.705 56.083669 62.299669 73.68633 79.902339 93.37967 104.766338 116.153 127.539669 132.71033 138.92633 144.097 155.48368 166.87035 177.24901', y='40.54992', n=18)
    x40 = E(g33, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 46.64769 146.444)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x40, 't0004', x='38.051568 51.5289 55.6729 60.50757 65.67824 76.05691 85.39024 89.53424 99.91291 110.29158 115.46225 131.01158 141.39025 151.7689 162.14757', y='62.54992', n=15)
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M65926 32074.557V32074.557C65926 29790.274 71154.42 27938.499 77604 27938.499 84053.58 27938.499 89282 29790.274 89282 32074.557V48618.79C89282 50903.07 84053.58 52754.849 77604 52754.849 71154.42 52754.849 65926 50903.07 65926 48618.79Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M89282 32074.557V32074.557C89282 34358.84 84053.58 36210.615 77604 36210.615 71154.42 36210.615 65926 34358.84 65926 32074.557', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M65926 32074.557V32074.557C65926 29790.274 71154.42 27938.499 77604 27938.499 84053.58 27938.499 89282 29790.274 89282 32074.557V48618.79C89282 50903.07 84053.58 52754.849 77604 52754.849 71154.42 52754.849 65926 50903.07 65926 48618.79Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M89282 32074.557V32074.557C89282 34358.84 84053.58 36210.615 77604 36210.615 71154.42 36210.615 65926 34358.84 65926 32074.557'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M65926 32074.557V32074.557C65926 29790.274 71154.42 27938.499 77604 27938.499 84053.58 27938.499 89282 29790.274 89282 32074.557V48618.79C89282 50903.07 84053.58 52754.849 77604 52754.849 71154.42 52754.849 65926 50903.07 65926 48618.79Z'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M73264 39599.49H81944V46090.76H73264Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g41 = E(g33, 'g', {'clip-path': 'url(#clip_8)'})
    g42 = E(g41, 'g', {'mask': 'url(#mask_9)'})
    g43 = E(g42, 'g', {'transform': 'matrix(.132179,0,0,.10845946,88.25746,46.27967)'})
    E(g43, 'image', {'id': 'image_11', 'width': '79', 'height': '72', 'xlink:href': IMG('img_357d7f64f0.jpg')})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M54588.509 121108.128H100295.55V158613.27H54588.509Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g44 = E(g33, 'g', {'clip-path': 'url(#clip_12)'})
    g45 = E(g44, 'g', {'mask': 'url(#mask_13)'})
    g46 = E(g45, 'g', {'transform': 'matrix(.27493055,0,0,.22559564,65.79063,144.33553)'})
    E(g46, 'image', {'id': 'image_15', 'width': '200', 'height': '200', 'xlink:href': IMG('img_ed05b9b7cc.jpg')})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M70494 61958.544H74049V54452.544H81159V61958.544H84714L77604 69068.54Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M70494 61958.544H74049V54452.544H81159V61958.544H84714L77604 69068.54Z'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M17040.5 13597.955H137844.5V29377.956H17040.5Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x47 = E(g33, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 20.619927 14.999523)', 'font-size': '21.333334', 'font-family': F['f02']})
    S(x47, 't0005', x='18.668457 32.876459 38.78579 50.647127 56.556459 61.292459 71.95912 77.868457 95.63912 107.50046 112.23646 118.14579 122.88179 129.9858 146.5618 158.42313 163.15914 175.02046 185.68714 191.59647 196.33248 206.99915 218.86048 224.7698 240.17247 252.0338 257.94316 269.80448 280.47114 292.33247', y='28.388663', n=30)
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M70494 113996.269H74049V97286.269H81159V113996.269H84714L77604 121106.269Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M70494 113996.269H74049V97286.269H81159V113996.269H84714L77604 121106.269Z'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M65926 74908.28V74908.28C65926 72624 71154.42 70772.22 77604 70772.22 84053.58 70772.22 89282 72624 89282 74908.28V91452.519C89282 93736.8 84053.58 95588.57 77604 95588.57 71154.42 95588.57 65926 93736.8 65926 91452.519Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M89282 74908.28V74908.28C89282 77192.56 84053.58 79044.339 77604 79044.339 71154.42 79044.339 65926 77192.56 65926 74908.28', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M65926 74908.28V74908.28C65926 72624 71154.42 70772.22 77604 70772.22 84053.58 70772.22 89282 72624 89282 74908.28V91452.519C89282 93736.8 84053.58 95588.57 77604 95588.57 71154.42 95588.57 65926 93736.8 65926 91452.519Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c11'], 'd': 'M89282 74908.28V74908.28C89282 77192.56 84053.58 79044.339 77604 79044.339 71154.42 79044.339 65926 77192.56 65926 74908.28'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c11'], 'd': 'M65926 74908.28V74908.28C65926 72624 71154.42 70772.22 77604 70772.22 84053.58 70772.22 89282 72624 89282 74908.28V91452.519C89282 93736.8 84053.58 95588.57 77604 95588.57 71154.42 95588.57 65926 93736.8 65926 91452.519Z'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M73264 82533.32H81944V89024.59H73264Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g48 = E(g33, 'g', {'clip-path': 'url(#clip_16)'})
    g49 = E(g48, 'g', {'mask': 'url(#mask_17)'})
    g50 = E(g49, 'g', {'transform': 'matrix(.132179,0,0,.10845946,88.25746,97.92958)'})
    E(g50, 'use', {'xlink:href': '#image_11', 'x': '0', 'y': '0', 'width': '79', 'height': '72'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M18706 77617.15H65926V88741.15H18706Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x51 = E(g33, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 22.623543 92.01537)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x51, 't0006', x='16.408684 29.886017 40.264684 53.742017 64.12068 68.26468 78.64335 89.02202 94.19269 104.57136', y='21.318425', n=10)
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M84714 101493.167H131934V112617.167H84714Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x52 = E(g33, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 102.031948 120.7385)', 'font-size': '21.333334', 'font-family': F['f02']})
    S(x52, 't0007', x='9 21.224 28.328001 40.189336 44.925336', y='22.278426', n=5)
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M272236 60417.57H275791V52911.57H282901V60417.57H286456L279346 67527.57Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c13'], 'd': 'M272236 60417.57H275791V52911.57H282901V60417.57H286456L279346 67527.57Z'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M286456 52961.626H318208V64085.626H286456Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x53 = E(g33, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 344.72996 62.35448)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x53, 't0008', x='9 22.477334 32.856 37 46.333333', y='21.318425', n=5)
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M165756 70822.27H207528V101146.27H165756Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M165756 70822.27H207528V101146.27H165756Z'})
    x54 = E(g33, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 199.52643 83.84106)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x54, 't0009', x='28.893849 38.22718 48.605848 54.821847 65.200519 75.579189', y='35.71527', n=6)
    x55 = E(g33, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 199.52643 83.84106)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x55, 't0010', x='11.2709469 25.774947 36.153615 40.297616 50.67628 60.009614 65.18028 69.32428 78.657619 89.036289', y='57.71527', n=10)
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M240418 68985.5H318274V102993.5H240418Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M240418 68985.5H318274V102993.5H240418Z'})
    x56 = E(g33, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 289.3457 81.63139)', 'font-size': '18.666666', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x56, 't0011', x='15.633003 28.065003 38.44367 45.705 56.083669 62.299669 73.68633 79.902339 93.37967 104.766338 116.153 127.539669 132.71033 138.92633 144.097 155.48368 166.87035 177.24901', y='40.54992', n=18)
    x57 = E(g33, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 289.3457 81.63139)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x57, 't0012', x='38.051568 51.5289 55.6729 60.50757 65.67824 76.05691 85.39024 89.53424 99.91291 110.29158 115.46225 131.01158 141.39025 151.7689 162.14757', y='62.54992', n=15)
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M256330.5 67232.83H302037.57V104737.97H256330.5Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g58 = E(g33, 'g', {'clip-path': 'url(#clip_18)'})
    g59 = E(g58, 'g', {'mask': 'url(#mask_19)'})
    g60 = E(g59, 'g', {'transform': 'matrix(.27493055,0,0,.22559564,308.48863,79.5229)'})
    E(g60, 'use', {'xlink:href': '#image_15', 'x': '0', 'y': '0', 'width': '200', 'height': '200'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M272237 118124.39H275792V104738.39H282902V118124.39H286457L279347 125234.39Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c13'], 'd': 'M272237 118124.39H275792V104738.39H282902V118124.39H286457L279347 125234.39Z'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M285037 107883.519H316789V119007.519H285037Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x61 = E(g33, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 343.0229 128.42617)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x61, 't0013', x='9 21.432 31.810666 47.36 57.738668 61.882669', y='21.318425', n=6)
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M232905 91819.84V88903.84H209205V83071.84H232905V80155.84L238737 85987.84Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c13'], 'd': 'M232905 91819.84V88903.84H209205V83071.84H232905V80155.84L238737 85987.84Z'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M205270 69899.17H240418V81023.17H205270Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x62 = E(g33, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 247.06226 82.73055)', 'font-size': '16', 'font-family': F['f02']})
    S(x62, 't0014', x='12.325203 23.877205 32.773206 41.669206 50.565206 54.117208 58.549207 62.101209 70.99721', y='20.358426', n=9)
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M175786 102985.72H197499V121094.23H175786Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g63 = E(g33, 'g', {'clip-path': 'url(#clip_20)'})
    g64 = E(g63, 'g', {'transform': 'matrix(.2141065,0,0,.1756834,211.59265,122.53407)'})
    E(g64, 'image', {'id': 'image_21', 'width': '122', 'height': '124', 'xlink:href': IMG('img_5fafc7bc10.jpg')})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M256330 134114.52H294457V156857.52H256330Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M294457 134114.52 302038 126533.52V149276.52L294457 156857.52Z', 'fill': P['c16'], 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M256330 134114.52 263911 126533.52H302038L294457 134114.52Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M256330 134114.52 263911 126533.52H302038V149276.52L294457 156857.52H256330ZM256330 134114.52H294457L302038 126533.52M294457 134114.52V156857.52', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c10'], 'd': 'M256330 134114.52 263911 126533.52H302038V149276.52L294457 156857.52H256330ZM256330 134114.52H294457L302038 126533.52M294457 134114.52V156857.52'})
    x65 = E(g33, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 308.488 159.98238)', 'font-size': '18.666666', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x65, 't0015', x='13.747753 27.225087 37.603754 47.982419 53.153085 64.53975 75.926418', y='36.766458', n=7)
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M231501.25 137326.88H253214.25V152093.58H231501.25Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g66 = E(g33, 'g', {'clip-path': 'url(#clip_22)'})
    g67 = E(g66, 'g', {'transform': 'matrix(.23532428,0,0,.19309254,278.61875,163.84688)'})
    E(g67, 'image', {'id': 'image_23', 'width': '111', 'height': '92', 'xlink:href': IMG('img_cbbee039ed.jpg')})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M302988.29 126533.52H322723.07V144641.97H302988.29Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g68 = E(g33, 'g', {'clip-path': 'url(#clip_24)'})
    g69 = E(g68, 'g', {'transform': 'matrix(.25528143,0,0,.20946808,364.61848,150.86234)'})
    E(g69, 'image', {'id': 'image_25', 'width': '93', 'height': '104', 'xlink:href': IMG('img_fdd5336bff.jpg')})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M41438.759 25656.993H63151.755V40423.69H41438.759Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g70 = E(g33, 'g', {'clip-path': 'url(#clip_26)'})
    g71 = E(g70, 'g', {'transform': 'matrix(.23532428,0,0,.19309254,49.971319,29.50669)'})
    E(g71, 'use', {'xlink:href': '#image_23', 'x': '0', 'y': '0', 'width': '111', 'height': '92'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M43417.279 39599.166H63152.056V57707.615H43417.279Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g72 = E(g33, 'g', {'clip-path': 'url(#clip_27)'})
    g73 = E(g72, 'g', {'transform': 'matrix(.25528143,0,0,.20946808,52.3515,46.279287)'})
    E(g73, 'use', {'xlink:href': '#image_25', 'x': '0', 'y': '0', 'width': '93', 'height': '104'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M93312 31292.038H115025V49400.54H93312Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g74 = E(g33, 'g', {'clip-path': 'url(#clip_28)'})
    g75 = E(g74, 'g', {'transform': 'matrix(.2141065,0,0,.1756834,112.37544,36.285715)'})
    E(g75, 'use', {'xlink:href': '#image_21', 'x': '0', 'y': '0', 'width': '122', 'height': '124'})
    E(g33, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,.12000275,-1.3589783)', 'd': 'M32448.502 86792.41H52183.48V102985.68H32448.502Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g76 = E(g33, 'g', {'clip-path': 'url(#clip_29)'})
    g77 = E(g76, 'g', {'mask': 'url(#mask_30)'})
    g78 = E(g77, 'g', {'transform': 'matrix(.03879316,0,0,.031831214,39.155935,103.053318)'})
    E(g78, 'image', {'id': 'image_32', 'width': '612', 'height': '612', 'xlink:href': IMG('img_106243169a.png')})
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
