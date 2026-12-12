"""Dựng lại hình iclr23-0089_fig1 dưới dạng SVG có thể chỉnh sửa.

Learning Fast and Slow for Online Time Series Forecasting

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
    'width': '359.52003',
    'height': '163.68',
    'viewBox': '0 0 359.52003 163.68',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#fff2cc',
    'c02': '#ffffff',
    'c03': '#000000',
    'c04': '#741b47',
    'c05': '#0000ff',
    'c06': '#d9ead3',
    'c07': '#ff9900',
    'c08': '#cfe2f3',
}
P = PALETTE

FONTS = {
    'f01': "PalatinoLTPro-Roman, PalatinoLTPro, 'Palatino LTPro', Palatino, 'Palatino Linotype', 'TeX Gyre Pagella', P052, serif",  # PDF gốc: MUFUZY+PalatinoLTPro-Roman, sans-serif
    'f02': "MS-PMincho, SimSun, 'Songti SC', 'Noto Serif CJK SC', serif",  # PDF gốc: MUFUZY+MS-PMincho, sans-serif
    'f03': "Arial-BoldMT, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: MUFUZY+Arial-BoldMT, Helvetica, Arial, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Convolution Filters',
    't0002': 'Input',
    't0003': 'Adapter',
    't0004': 'EMA(',
    't0005': '▽',
    't0006': 'L)',
    't0007': 'Memory',
    't0008': 'Output',
    't0009': 'Sparsely triggered',
    't0010': ' connections',
    't0011': 'Fast learning',
    't0012': 'Slow learning',
    't0013': 'Look-back window',
    't0014': 'Model’s forecast ',
    't0015': 'Block L',
    't0016': 'Block 2',
    't0017': 'Block 1',
    't0018': 'Regressor',
    't0019': '…',
    't0020': 'Block Input',
    't0021': 'Block Output',
    't0022': 'Dilated convolution',
    't0023': 'Dilated convolution',
    't0024': 'b) Convolution block',
    't0025': 'a)',
    't0026': 'TCN backbone',
    't0027': 'c) FSNet-augmented ﬁlters',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-126.12,710)', 'd': 'M126.12 546.32H485.64V710H126.12Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.6297,0,0,-.6297,1.6809998,161.69397)', 'd': 'M0 0H566V257H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M0 0H287889V130753H0V0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M189054.25 50973.115H195150.25V55037.568H189054.25Z', 'clip-rule': 'evenodd'})
    g6 = E(g1, 'mask', {'id': 'mask_5'})
    g7 = E(g6, 'g', {'transform': 'matrix(.13256847,0,0,.107194859,236.0264,63.04566)'})
    E(g7, 'image', {'id': 'image_6', 'width': '57', 'height': '47', 'xlink:href': IMG('img_fb555f1c95.png')})
    g8 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g8, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M176732.61 50433.736H181454.1V56663.189H176732.61Z', 'clip-rule': 'evenodd'})
    g9 = E(g1, 'mask', {'id': 'mask_9'})
    g10 = E(g9, 'g', {'transform': 'matrix(.10267705,0,0,.08303037,220.7529,62.37706)'})
    E(g10, 'image', {'id': 'image_10', 'width': '57', 'height': '93', 'xlink:href': IMG('img_99ea1551f6.png')})
    g11 = E(root, 'g', {})
    g12 = E(g11, 'g', {'clip-path': 'url(#clip_1)'})
    g13 = E(g12, 'g', {})
    g14 = E(g13, 'g', {'clip-path': 'url(#clip_2)'})
    g15 = E(g14, 'g', {'clip-path': 'url(#clip_3)'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M0 0H287889V130753H0Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M161675.96 27377H286547.95V113393H161675.96Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M161675.96 27377H286547.95V113393H161675.96Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M213736.11 104129.917H219832.11V110225.917H213736.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M213736.11 104129.917H219832.11V110225.917H213736.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M219832.11 104129.917H225928.11V110225.917H219832.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M219832.11 104129.917H225928.11V110225.917H219832.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M225928.11 104129.917H232024.11V110225.917H225928.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M225928.11 104129.917H232024.11V110225.917H225928.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M232024.11 104129.917H238120.11V110225.917H232024.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M232024.11 104129.917H238120.11V110225.917H232024.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M238120.11 104129.917H244216.11V110225.917H238120.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M238120.11 104129.917H244216.11V110225.917H238120.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M244216.11 104129.917H250312.11V110225.917H244216.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M244216.11 104129.917H250312.11V110225.917H244216.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M250312.11 104129.917H256408.11V110225.917H250312.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M250312.11 104129.917H256408.11V110225.917H250312.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M256408.11 104129.917H262504.1V110225.917H256408.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M256408.11 104129.917H262504.1V110225.917H256408.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M262504.1 104129.917H268600.1V110225.917H262504.1Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M262504.1 104129.917H268600.1V110225.917H262504.1Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M268600.1 104129.917H274696.1V110225.917H268600.1Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M268600.1 104129.917H274696.1V110225.917H268600.1Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M246057.77 102337.96V92377.96', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M246057.77 102337.96V94663.96'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M246687.08 94663.96 246057.77 92934.949 245428.46 94663.96Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M246687.08 94663.96 246057.77 92934.949 245428.46 94663.96Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M209091.44 80382.88H279195.45V89526.88H209091.44Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M209091.44 80382.88H279195.45V89526.88H209091.44Z'})
    x16 = E(g15, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 260.86387 99.50103)', 'font-size': '16', 'font-family': F['f01']})
    S(x16, 't0001', x='23.20787 34.551874 43.287874 52.599874 61.639875 70.37587 75.03187 84.67987 89.895877 94.55187 103.28787 112.59987 116.59987 125.49587 130.15187 134.80788 140.02388 147.68788 154.00789', y='17.86', n=19)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M244143.19 78234.88V68034.88', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M244143.19 78234.88V70320.88'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M244772.5 70320.88 244143.19 68591.87 243513.88 70320.88Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M244772.5 70320.88 244143.19 68591.87 243513.88 70320.88Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M250312.28 101918.32H283643.39V71596.81 62500.365H250312.28', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M250312.28 101918.32H283643.39V71596.81 62500.365H252598.28'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M252598.28 61871.056 250869.27 62500.365 252598.28 63129.67Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M252598.28 61871.056 250869.27 62500.365 252598.28 63129.67Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M244216.11 42897.189V36489.189', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M244216.11 42897.189V38775.189'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M244845.42 38775.189 244216.11 37046.17 243586.8 38775.189Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M244845.42 38775.189 244216.11 37046.17 243586.8 38775.189Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M213736.11 30101.403H219832.11V36197.404H213736.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M213736.11 30101.403H219832.11V36197.404H213736.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M219832.11 30101.403H225928.11V36197.404H219832.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M219832.11 30101.403H225928.11V36197.404H219832.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M225928.11 30101.403H232024.11V36197.404H225928.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M225928.11 30101.403H232024.11V36197.404H225928.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M232024.11 30101.403H238120.11V36197.404H232024.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M232024.11 30101.403H238120.11V36197.404H232024.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M238120.11 30101.403H244216.11V36197.404H238120.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M238120.11 30101.403H244216.11V36197.404H238120.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M244216.11 30101.403H250312.11V36197.404H244216.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M244216.11 30101.403H250312.11V36197.404H244216.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M250312.11 30101.403H256408.11V36197.404H250312.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M250312.11 30101.403H256408.11V36197.404H250312.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M256408.11 30101.403H262504.1V36197.404H256408.11Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M256408.11 30101.403H262504.1V36197.404H256408.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M262504.1 30101.403H268600.1V36197.404H262504.1Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M262504.1 30101.403H268600.1V36197.404H262504.1Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M268600.1 30101.403H274696.1V36197.404H268600.1Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M268600.1 30101.403H274696.1V36197.404H268600.1Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M233076.27 109921.72H269652.29V124693.72H233076.27Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x17 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 290.59465 136.1164)', 'font-size': '16', 'font-family': F['f01']})
    S(x17, 't0002', x='9 14.392 23.704 33.32 42.968004', y='24.36', n=5)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M171323.32 83451.56H202595.32V92595.56H171323.32Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M171323.32 83451.56H202595.32V92595.56H171323.32Z'})
    x18 = E(g15, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 214.04772 103.30487)', 'font-size': '16', 'font-family': F['f01']})
    S(x18, 't0003', x='11.519321 23.967324 33.743326 41.743326 51.359327 56.575326 64.23933', y='17.86', n=7)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M199612.6 53980.365H215332.6', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M199612.6 53980.365H215332.6'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M221669.75 58829.59 221729.75 76949.59', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M221669.75 58829.59 221722.19 74663.61'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M221092.88 74665.69 221727.9 76392.61 222351.49 74661.52Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M221092.88 74665.69 221727.9 76392.61 222351.49 74661.52Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M244165.99 55204.548V50584.548', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M244165.99 55204.548V50584.548'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M178959.8 48742.099V45834.017H238707.14', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M178959.8 48742.099V45834.017H236421.14'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M236421.14 46463.326 238150.16 45834.017 236421.14 45204.708Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M236421.14 46463.326 238150.16 45834.017 236421.14 45204.708Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M239438.83 61315.017V61315.017C239438.83 58789.974 241544.89 56743.017 244142.83 56743.017 245390.4 56743.017 246586.89 57224.708 247469.07 58082.126 248351.24 58939.544 248846.83 60102.45 248846.83 61315.017 248846.83 63840.064 246740.78 65887.019 244142.83 65887.019 241544.89 65887.019 239438.83 63840.064 239438.83 61315.017Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M244142.83 56743.017V65887.019M239438.83 61315.017H248846.83', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M239438.83 61315.017V61315.017C239438.83 58789.974 241544.89 56743.017 244142.83 56743.017 245390.4 56743.017 246586.89 57224.708 247469.07 58082.126 248351.24 58939.544 248846.83 60102.45 248846.83 61315.017 248846.83 63840.064 246740.78 65887.019 244142.83 65887.019 241544.89 65887.019 239438.83 63840.064 239438.83 61315.017Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M244142.83 56743.017V65887.019M239438.83 61315.017H248846.83'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M239438.83 61315.017V61315.017C239438.83 58789.974 241544.89 56743.017 244142.83 56743.017 245390.4 56743.017 246586.89 57224.708 247469.07 58082.126 248351.24 58939.544 248846.83 60102.45 248846.83 61315.017 248846.83 63840.064 246740.78 65887.019 244142.83 65887.019 241544.89 65887.019 239438.83 63840.064 239438.83 61315.017Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M184784.17 91907.269H227372.17V105455.269H184784.17Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x19 = E(g15, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 230.73336 113.78628)', 'font-size': '13.333333', 'font-family': F['f01']})
    S(x19, 't0004', x='9 17.146668 29.760003 40.133337', y='21.8', n=4)
    x20 = E(g15, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 230.73336 113.78628)', 'font-size': '13.333333', 'font-family': F['f02']})
    S(x20, 't0005', x='44.559297', y='21.8', n=1)
    x21 = E(g15, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 230.73336 113.78628)', 'font-size': '13.333333', 'font-family': F['f01']})
    S(x21, 't0006', x='57.559297 65.70596', y='21.8', n=2)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M171326.32 67245.019H202598.32V74421.019H171326.32Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-dasharray': '1524,1143', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M171326.32 67245.019H202598.32V74421.019H171326.32Z'})
    x22 = E(g15, 'text', {'fill': P['c05'], 'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 214.05144 83.21577)', 'font-size': '16', 'font-family': F['f01']})
    S(x22, 't0007', x='10.599316 25.735318 33.39932 47.52732 56.26332 62.58332', y='15.277323', n=6)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M239705.35 46863.396V46863.396C239705.35 44338.35 241808.72 42291.396 244403.35 42291.396 245649.35 42291.396 246844.3 42773.087 247725.35 43630.505 248606.39 44487.919 249101.35 45650.826 249101.35 46863.396 249101.35 49388.44 246997.99 51435.396 244403.35 51435.396 241808.72 51435.396 239705.35 49388.44 239705.35 46863.396Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M239705.35 46863.396V46863.396C239705.35 44338.35 241808.72 42291.396 244403.35 42291.396 245649.35 42291.396 246844.3 42773.087 247725.35 43630.505 248606.39 44487.919 249101.35 45650.826 249101.35 46863.396 249101.35 49388.44 246997.99 51435.396 244403.35 51435.396 241808.72 51435.396 239705.35 49388.44 239705.35 46863.396Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M243673.64 47065.17V47065.17C243673.64 46697.35 244030.9 46399.17 244471.64 46399.17 244912.36 46399.17 245269.64 46697.35 245269.64 47065.17 245269.64 47432.998 244912.36 47731.17 244471.64 47731.17 244030.9 47731.17 243673.64 47432.998 243673.64 47065.17Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M243673.64 47065.17V47065.17C243673.64 46697.35 244030.9 46399.17 244471.64 46399.17 244912.36 46399.17 245269.64 46697.35 245269.64 47065.17 245269.64 47432.998 244912.36 47731.17 244471.64 47731.17 244030.9 47731.17 243673.64 47432.998 243673.64 47065.17Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M217078.94 54189.708V54189.708C217078.94 51664.66 219182.3 49617.708 221776.94 49617.708 223022.92 49617.708 224217.88 50099.4 225098.92 50956.814 225979.97 51814.23 226474.94 52977.138 226474.94 54189.708 226474.94 56714.755 224371.58 58761.708 221776.94 58761.708 219182.3 58761.708 217078.94 56714.755 217078.94 54189.708Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M217078.94 54189.708V54189.708C217078.94 51664.66 219182.3 49617.708 221776.94 49617.708 223022.92 49617.708 224217.88 50099.4 225098.92 50956.814 225979.97 51814.23 226474.94 52977.138 226474.94 54189.708 226474.94 56714.755 224371.58 58761.708 221776.94 58761.708 219182.3 58761.708 217078.94 56714.755 217078.94 54189.708Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M221047.22 54391.486V54391.486C221047.22 54023.66 221404.5 53725.486 221845.22 53725.486 222285.96 53725.486 222643.22 54023.66 222643.22 54391.486 222643.22 54759.306 222285.96 55057.486 221845.22 55057.486 221404.5 55057.486 221047.22 54759.306 221047.22 54391.486Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M221047.22 54391.486V54391.486C221047.22 54023.66 221404.5 53725.486 221845.22 53725.486 222285.96 53725.486 222643.22 54023.66 222643.22 54391.486 222643.22 54759.306 222285.96 55057.486 221845.22 55057.486 221404.5 55057.486 221047.22 54759.306 221047.22 54391.486Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M186744.33 83192.47 186732.33 74876.47', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-dasharray': '1524,1143', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M186744.33 83192.47 186735.63 77162.47'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M187364.94 77161.558 186733.13 75433.45 186106.32 77163.378Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M187364.94 77161.558 186733.13 75433.45 186106.32 77163.378Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M189054.25 50973.115H195150.25V55037.568H189054.25Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g23 = E(g15, 'g', {'clip-path': 'url(#clip_4)'})
    g24 = E(g23, 'g', {'mask': 'url(#mask_5)'})
    g25 = E(g24, 'g', {'transform': 'matrix(.13256847,0,0,.107194859,236.0264,63.04566)'})
    E(g25, 'image', {'id': 'image_7', 'width': '57', 'height': '47', 'xlink:href': IMG('img_83a470834e.jpg')})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M176732.61 50433.736H181454.1V56663.189H176732.61Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g26 = E(g15, 'g', {'clip-path': 'url(#clip_8)'})
    g27 = E(g26, 'g', {'mask': 'url(#mask_9)'})
    g28 = E(g27, 'g', {'transform': 'matrix(.10267705,0,0,.08303037,220.7529,62.37706)'})
    E(g28, 'image', {'id': 'image_11', 'width': '57', 'height': '93', 'xlink:href': IMG('img_a824b2c8ad.jpg')})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M173224.96 48741.43H199816.96V57057.07H173224.96Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M173224.96 48741.43H199816.96V57057.07H173224.96Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M243074.83 92771V101915.68H186675.77V95255.59', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M243074.83 92771V101915.68H186675.77V96561.31'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M186675.77 96561.31 187104.24 96989.78 186675.77 95812.58 186247.3 96989.78Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M186675.77 96561.31 187104.24 96989.78 186675.77 95812.58 186247.3 96989.78Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M186744.33 65780.26 186732.33 57464.26', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-dasharray': '1524,1143', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M186744.33 65780.26 186735.63 59750.259'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M187364.94 59749.35 186733.13 58021.248 186106.32 59751.169Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M187364.94 59749.35 186733.13 58021.248 186106.32 59751.169Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M229135.85 15573.604H265711.85V30345.604H229135.85Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x29 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 285.7102 19.165593)', 'font-size': '16', 'font-family': F['f01']})
    S(x29, 't0008', x='9 21.576 31.224 36.440004 46.056005 55.704004', y='24.36', n=6)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M97277.98 7787.0637H112349.98', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-dasharray': '3048,2286', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M97277.98 7787.0637H112349.98'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M112349.98-3294.9366H207389.99V18869.063H112349.98Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x30 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 140.94632 -4.2232258)', 'font-size': '16', 'font-family': F['f01']})
    S(x30, 't0009', x='9 17.400002 27.016003 35.016004 41.336004 48.120004 55.784006 60.440004 69.336009 73.336009 78.55201 84.87201 89.52801 98.42401 107.320018 114.98402 121.03201 128.69602', y='24.36', n=18)
    x31 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 140.94632 -4.2232258)', 'font-size': '16', 'font-family': F['f01']})
    S(x31, 't0010', x='9 13 20.104 28.84 38.152 47.464 55.128004 62.232004 67.448009 72.104007 80.840007 90.15201', y='43.56', n=12)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M171333.8 7816.922H186405.8', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M171333.8 7816.922H186405.8'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M186405.8 430.9218H281445.79V15202.922H186405.8Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x32 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 232.74344 .3952251)', 'font-size': '16', 'font-family': F['f01']})
    S(x32, 't0011', x='9 17.896 25.896 32.68 37.896 41.896 46.552003 54.216005 62.216005 68.536 77.84801 82.504009 91.81601', y='24.36', n=13)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M230938.3 7817H246010.3', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M230938.3 7817H246010.3'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M246010.3 431H295594.3V15203H246010.3Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x33 = E(g15, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 306.62727 .39532209)', 'font-size': '16', 'font-family': F['f01']})
    S(x33, 't0012', x='9 17.400002 22.056002 30.792002 44.136 48.136 52.792 60.456 68.456 74.776 84.088 88.743999 98.056', y='24.36', n=13)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M169291.05 65757.96H204403.05V94197.96H169291.05Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M169291.05 65757.96H204403.05V94197.96H169291.05Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M171306.96 87930H164811.96V52992H173097.96', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M171306.96 87930H164811.96V52992H170811.96'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M170811.96 53621.31 172540.97 52992 170811.96 52362.69Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M170811.96 53621.31 172540.97 52992 170811.96 52362.69Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M48694.908 18466.868H6106.908V104482.87H48694.908Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M48694.908 18466.868H6106.908V104482.87H48694.908Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M-3366.7586 108742.44H59201.244V123514.44H-3366.7586Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x34 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 -2.492323 134.65459)', 'font-size': '16', 'font-family': F['f01']})
    S(x34, 't0013', x='9 18.776001 27.512001 36.248 45.144 50.472 59.32 67.32 74.424 83.32001 87.32001 100.66401 105.32001 114.632 124.408008 133.14402', y='24.36', n=16)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M-2122.81-2856.78H54277.19V11915.22H-2122.81Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x35 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 -.95036509 -3.6801015)', 'font-size': '16', 'font-family': F['f01']})
    S(x35, 't0014', x='9 24.136002 32.872 42.648004 50.312005 55.848005 60.296007 67.08 71.08 76.408008 85.144008 91.192 98.856 105.96001 113.96001 120.744 125.96001', y='24.36', n=17)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M13135.188 40014.849H42367.189V49158.849H13135.188Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M13135.188 40014.849H42367.189V49158.849H13135.188Z'})
    x36 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 17.962946 49.46215)', 'font-size': '16', 'font-family': F['f01']})
    S(x36, 't0015', x='11.890152 21.666153 26.322154 35.05815 42.16215 51.05815 55.05815', y='17.86', n=7)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M12943.188 69688.03H42175.189V78832.03H12943.188Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M12943.188 69688.03H42175.189V78832.03H12943.188Z'})
    x37 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 17.724949 86.24404)', 'font-size': '16', 'font-family': F['f01']})
    S(x37, 't0016', x='12.778152 22.554154 27.210154 35.94615 43.05015 51.94615 55.94615', y='17.86', n=7)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M13301.188 89113.839H42533.189V98257.839H13301.188Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M13301.188 89113.839H42533.189V98257.839H13301.188Z'})
    x38 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 18.168713 110.32363)', 'font-size': '16', 'font-family': F['f01']})
    S(x38, 't0017', x='12.778152 22.554154 27.210154 35.94615 43.05015 51.94615 55.94615', y='17.86', n=7)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M7064.6789 106059.61C9070.575 106972.21 14856.898 111017.269 19100.06 111535.21 23343.22 112053.15 29321.995 110153.91 32523.647 109167.26 35725.298 108180.61 35455.37 105245.33 38309.97 105615.339 41164.57 105985.339 47761.037 110425.28 49651.25 111387.27', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M7064.6789 106059.61C9070.575 106972.21 14856.898 111017.269 19100.06 111535.21 23343.22 112053.15 29321.995 110153.91 32523.647 109167.26 35725.298 108180.61 35455.37 105245.33 38309.97 105615.339 41164.57 105985.339 47761.037 110425.28 49651.25 111387.27'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M9021.561 15070.053C11026.394 14189.473 17799.393 10536.742 21050.56 9786.574 24301.727 9036.406 26198.56 9655.861 28528.56 10569.044 30858.56 11482.227 32429.56 15493.991 35030.56 15265.67 37631.56 15037.35 42617.228 10210.212 44134.56 9199.12', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M9021.561 15070.053C11026.394 14189.473 17799.393 10536.742 21050.56 9786.574 24301.727 9036.406 26198.56 9655.861 28528.56 10569.044 30858.56 11482.227 32429.56 15493.991 35030.56 15265.67 37631.56 15037.35 42617.228 10210.212 44134.56 9199.12'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M9558.559 21261.932H45942.56V30405.932H9558.559Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M9558.559 21261.932H45942.56V30405.932H9558.559Z'})
    x39 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 13.529473 26.216654)', 'font-size': '16', 'font-family': F['f01']})
    S(x39, 't0018', x='12.963966 23.651967 31.315968 40.211969 46.259969 53.92397 60.70797 67.491977 76.227977', y='17.86', n=9)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M27891.208 105718.22V98926.22', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M27891.208 105718.22V101212.22'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M28520.518 101212.22 27891.208 99483.2 27261.897 101212.22Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M28520.518 101212.22 27891.208 99483.2 27261.897 101212.22Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M27891.208 87430.22V80638.22', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M27891.208 87430.22V82924.22'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M28520.518 82924.22 27891.208 81195.2 27261.897 82924.22Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M28520.518 82924.22 27891.208 81195.2 27261.897 82924.22Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M27891.208 69142.22V62350.22', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M27891.208 69142.22V64636.22'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M28520.518 64636.22 27891.208 62907.205 27261.897 64636.22Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M28520.518 64636.22 27891.208 62907.205 27261.897 64636.22Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M27891.208 56950.22V50158.22', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M27891.208 56950.22V52444.22'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M28520.518 52444.22 27891.208 50715.205 27261.897 52444.22Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M28520.518 52444.22 27891.208 50715.205 27261.897 52444.22Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M27891.208 38980.919V32188.92', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M27891.208 38980.919V34474.919'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M28520.518 34474.919 27891.208 32745.905 27261.897 34474.919Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M28520.518 34474.919 27891.208 32745.905 27261.897 34474.919Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M27891.208 20214.868V13422.867', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M27891.208 20214.868V15708.867'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M28520.518 15708.867 27891.208 13979.852 27261.897 15708.867Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M28520.518 15708.867 27891.208 13979.852 27261.897 15708.867Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M72761.88 27773.313H144557.88V107921.31H72761.88Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M72761.88 27773.313H144557.88V107921.31H72761.88Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M20523.942 50109.216H44163.94V66117.21H20523.942Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x40 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 27.1218 61.974798)', 'font-size': '18.666666', 'font-family': F['f03'], 'font-weight': 'bold'})
    S(x40, 't0019', x='9', y='26.919999', n=1)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M77980.04 100342.63H84076.04V106438.63H77980.04Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M77980.04 100342.63H84076.04V106438.63H77980.04Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M84076.04 100342.63H90172.04V106438.63H84076.04Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M84076.04 100342.63H90172.04V106438.63H84076.04Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M90172.04 100342.63H96268.04V106438.63H90172.04Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M90172.04 100342.63H96268.04V106438.63H90172.04Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M96268.04 100342.63H102364.04V106438.63H96268.04Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M96268.04 100342.63H102364.04V106438.63H96268.04Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M102364.04 100342.63H108460.04V106438.63H102364.04Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M102364.04 100342.63H108460.04V106438.63H102364.04Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M108460.04 100342.63H114556.04V106438.63H108460.04Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M108460.04 100342.63H114556.04V106438.63H108460.04Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M114556.04 100342.63H120652.04V106438.63H114556.04Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M114556.04 100342.63H120652.04V106438.63H114556.04Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M120652.04 100342.63H126748.04V106438.63H120652.04Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M120652.04 100342.63H126748.04V106438.63H120652.04Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M126748.04 100342.63H132844.03V106438.63H126748.04Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M126748.04 100342.63H132844.03V106438.63H126748.04Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M132844.03 100342.63H138940.03V106438.63H132844.03Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M132844.03 100342.63H138940.03V106438.63H132844.03Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M86379.95 103891.019H134295.96V118663.019H86379.95Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x41 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 108.75474 128.64093)', 'font-size': '16', 'font-family': F['f01']})
    S(x41, 't0020', x='9 18.776001 23.432002 32.168 39.272 48.168 52.168 57.559999 66.871997 76.48799 86.135997', y='24.36', n=11)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M85331.23 15177.0629H133247.24V29949.063H85331.23Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x42 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 107.454769 18.674054)', 'font-size': '16', 'font-family': F['f01']})
    S(x42, 't0021', x='9 18.776001 23.432002 32.168 39.272 48.168 52.168 64.744 74.392009 79.60801 89.22401 98.87201', y='24.36', n=12)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M78472.558 62014.146H141040.57V71158.15H78472.558Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M78472.558 62014.146H141040.57V71158.15H78472.558Z'})
    x43 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 98.952999 76.73175)', 'font-size': '16', 'font-family': F['f01']})
    S(x43, 't0022', x='11.358101 23.742102 28.398102 33.0541 41.0541 46.2701 53.9341 63.710103 67.7101 74.8141 83.5501 92.86211 101.90211 110.63811 115.294109 124.94211 130.15811 134.81412 143.55011', y='17.86', n=19)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M101090.9 48808.51V48808.51C101090.9 46283.466 103196.95 44236.51 105794.9 44236.51 107042.48 44236.51 108238.96 44718.205 109121.128 45575.619 110003.3 46433.037 110498.9 47595.94 110498.9 48808.51 110498.9 51333.56 108392.84 53380.51 105794.9 53380.51 103196.95 53380.51 101090.9 51333.56 101090.9 48808.51Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M105794.9 44236.51V53380.51M101090.9 48808.51H110498.9', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M101090.9 48808.51V48808.51C101090.9 46283.466 103196.95 44236.51 105794.9 44236.51 107042.48 44236.51 108238.96 44718.205 109121.128 45575.619 110003.3 46433.037 110498.9 47595.94 110498.9 48808.51 110498.9 51333.56 108392.84 53380.51 105794.9 53380.51 103196.95 53380.51 101090.9 51333.56 101090.9 48808.51Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M105794.9 44236.51V53380.51M101090.9 48808.51H110498.9'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M101090.9 48808.51V48808.51C101090.9 46283.466 103196.95 44236.51 105794.9 44236.51 107042.48 44236.51 108238.96 44718.205 109121.128 45575.619 110003.3 46433.037 110498.9 47595.94 110498.9 48808.51 110498.9 51333.56 108392.84 53380.51 105794.9 53380.51 103196.95 53380.51 101090.9 51333.56 101090.9 48808.51Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M106960.8 98315.11V91523.11', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M106960.8 98315.11V93809.11'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M107590.11 93809.11 106960.8 92080.09 106331.488 93809.11Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M107590.11 93809.11 106960.8 92080.09 106331.488 93809.11Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M106368.269 78610.78V71818.78', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M106368.269 78610.78V74104.78'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M106997.58 74104.78 106368.269 72375.769 105738.95 74104.78Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M106997.58 74104.78 106368.269 72375.769 105738.95 74104.78Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M104735.25 96434H75503.32L75648.15 49015 101324.03 48789', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M104735.25 96434H75503.32L75648.15 49015 99038.12 48809.12'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M99043.66 49438.408 100767.07 48793.904 99032.58 48179.837Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M99043.66 49438.408 100767.07 48793.904 99032.58 48179.837Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M78584.75 80754.058H141152.75V89898.058H78584.75Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M78584.75 80754.058H141152.75V89898.058H78584.75Z'})
    x44 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 99.09206 99.96113)', 'font-size': '16', 'font-family': F['f01']})
    S(x44, 't0023', x='11.358101 23.742102 28.398102 33.0541 41.0541 46.2701 53.9341 63.710103 67.7101 74.8141 83.5501 92.86211 101.90211 110.63811 115.294109 124.94211 130.15811 134.81412 143.55011', y='17.86', n=19)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M77868.54 30353.637H83964.54V36449.638H77868.54Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M77868.54 30353.637H83964.54V36449.638H77868.54Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M83964.54 30353.637H90060.54V36449.638H83964.54Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M83964.54 30353.637H90060.54V36449.638H83964.54Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M90060.54 30353.637H96156.54V36449.638H90060.54Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M90060.54 30353.637H96156.54V36449.638H90060.54Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M96156.54 30353.637H102252.54V36449.638H96156.54Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M96156.54 30353.637H102252.54V36449.638H96156.54Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M102252.54 30353.637H108348.54V36449.638H102252.54Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M102252.54 30353.637H108348.54V36449.638H102252.54Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M108348.54 30353.637H114444.54V36449.638H108348.54Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M108348.54 30353.637H114444.54V36449.638H108348.54Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M114444.54 30353.637H120540.54V36449.638H114444.54Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M114444.54 30353.637H120540.54V36449.638H114444.54Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M120540.54 30353.637H126636.54V36449.638H120540.54Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M120540.54 30353.637H126636.54V36449.638H120540.54Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M126636.54 30353.637H132732.53V36449.638H126636.54Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M126636.54 30353.637H132732.53V36449.638H126636.54Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M132732.53 30353.637H138828.53V36449.638H132732.53Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M132732.53 30353.637H138828.53V36449.638H132732.53Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M105973.24 61255.03V54463.03', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M105973.24 61255.03V56749.03'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M106602.558 56749.03 105973.24 55020.017 105343.93 56749.03Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M106602.558 56749.03 105973.24 55020.017 105343.93 56749.03Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M105775.73 43557.99V36765.99', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M105775.73 43557.99V39051.99'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M106405.04 39051.99 105775.73 37322.974 105146.417 39051.99Z', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M106405.04 39051.99 105775.73 37322.974 105146.417 39051.99Z'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M41842.837 70724.96 73282.839 28808.963', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-dasharray': '3048,1143', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M41842.837 70724.96 73282.839 28808.963'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M42687.837 78289.96 73083.839 107617.96', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-dasharray': '3048,1143', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M42687.837 78289.96 73083.839 107617.96'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M141494.24 71206.41 162158.24 112954.41', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-dasharray': '3048,1143', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M141494.24 71206.41 162158.24 112954.41'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M141221.47 61995.466 160769.47 27831.463', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-dasharray': '3048,1143', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M141221.47 61995.466 160769.47 27831.463'})
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M76427 119207.43H143591V133979.44H76427Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x45 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 96.41738 147.62667)', 'font-size': '16', 'font-family': F['f01']})
    S(x45, 't0024', x='9 17.848 23.175999 27.175999 38.52 47.256 56.568 65.608 74.344 79 88.648 93.864009 98.520008 107.256008 116.56801 120.56801 129.41602 134.07202 142.80802 149.91202', y='24.36', n=20)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M-5493 119310H58395V134082H-5493Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x46 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 -5.1279418 147.7538)', 'font-size': '16', 'font-family': F['f01']})
    S(x46, 't0025', x='19.671967 27.671967', y='24.36', n=2)
    x47 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 -5.1279418 147.7538)', 'font-size': '16', 'font-family': F['f01']})
    S(x47, 't0026', x='42 51.808 63.152 76.448 80.448 89.296 97.296 104.4 113.296009 122.144008 130.88 140.192', y='24.36', n=12)
    E(g15, 'path', {'transform': 'matrix(.001239567,0,0,.001239567,1.6809998,-.13893128)', 'd': 'M192097 119112H283645V133884H192097Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x48 = E(g15, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.47227503 0 0 .47227503 239.7981 147.50836)', 'font-size': '16', 'font-family': F['f01']})
    S(x48, 't0027', x='9 16.104 21.432 25.432 34.328 42.728 56.024003 63.688005 68.90401 74.23201 82.23201 91.88001 100.77602 114.904018 122.568019 131.88002 137.09603 144.76003 154.53603 158.53603 168.21604 172.87204 178.08805 185.75205 192.07205', y='24.36', n=25)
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
