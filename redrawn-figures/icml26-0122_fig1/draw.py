"""Dựng lại hình icml26-0122_fig1 dưới dạng SVG có thể chỉnh sửa.

Beyond Language Modeling: An Exploration of Multimodal Pretraining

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
    'width': '465.12',
    'height': '114.23999',
    'viewBox': '0 0 465.12 114.23999',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#f3f3f3',
    'c03': '#595959',
    'c04': '#fef4dc',
    'c05': '#dfd1af',
    'c06': '#d6e8d5',
    'c07': '#b1d1a9',
    'c08': '#e2d6e7',
    'c09': '#c0aeca',
    'c10': '#dbe8fc',
    'c11': '#adc1df',
    'c12': '#ebecee',
    'c13': '#f4f5f6',
    'c14': '#e8d5d5',
    'c15': '#d0aaa9',
}
P = PALETTE

FONTS = {
    'f01': "Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: Arial, Helvetica, Arial, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Visual ',
    't0002': 'Representation',
    't0003': 'Data',
    't0004': 'Architecture ',
    't0005': 'World Model',
    't0006': 'Autoregressive Model',
    't0007': 'Vision Encoder',
    't0008': 'Text Tokenizer',
    't0009': 'Next Text Token Prediction',
    't0010': 'Next ',
    't0011': 'Visual State',
    't0012': 'Prediction',
    't0013': 'Scaling ',
    't0014': 'Behavior',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-74.14,727.36)', 'd': 'M74.14 613.12H539.26V727.36H74.14Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M0 0H623.64V155.88H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M0 .000045776H623.64V155.88005H0Z', 'clip-rule': 'evenodd'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M-.000000477 .000045776H623.64V155.88005H-.000000477Z', 'clip-rule': 'evenodd'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M0 .000061035H623.64V155.88007H0Z', 'clip-rule': 'evenodd'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M-.000001907 .000061035H623.64V155.88007H-.000001907Z', 'clip-rule': 'evenodd'})
    g8 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g8, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M-.000001907 .000061035H623.64V155.88007H-.000001907Z', 'clip-rule': 'evenodd'})
    g9 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g9, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000009293 0H623.64V155.88H.000009293Z', 'clip-rule': 'evenodd'})
    g10 = E(g1, 'clipPath', {'id': 'clip_9'})
    E(g10, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000009293 0H623.64V155.88H.000009293Z', 'clip-rule': 'evenodd'})
    g11 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g11, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M0 .000061035H623.64V155.88007H0Z', 'clip-rule': 'evenodd'})
    g12 = E(g1, 'clipPath', {'id': 'clip_11'})
    E(g12, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M0 .000061035H623.64V155.88007H0Z', 'clip-rule': 'evenodd'})
    g13 = E(g1, 'clipPath', {'id': 'clip_12'})
    E(g13, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000009293 0H623.64V155.88H.000009293Z', 'clip-rule': 'evenodd'})
    g14 = E(g1, 'clipPath', {'id': 'clip_13'})
    E(g14, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M-.000030518 .000061035H623.63998V155.88007H-.000030518Z', 'clip-rule': 'evenodd'})
    g15 = E(g1, 'clipPath', {'id': 'clip_14'})
    E(g15, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M-.000030518 .000061035H623.63998V155.88007H-.000030518Z', 'clip-rule': 'evenodd'})
    g16 = E(g1, 'clipPath', {'id': 'clip_15'})
    E(g16, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000009293 0H623.64V155.88H.000009293Z', 'clip-rule': 'evenodd'})
    g17 = E(g1, 'clipPath', {'id': 'clip_16'})
    E(g17, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000015259 .000061035H623.64V155.88007H.000015259Z', 'clip-rule': 'evenodd'})
    g18 = E(g1, 'clipPath', {'id': 'clip_17'})
    E(g18, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000015259 .000061035H623.64V155.88007H.000015259Z', 'clip-rule': 'evenodd'})
    g19 = E(g1, 'clipPath', {'id': 'clip_18'})
    E(g19, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000009293 0H623.64V155.88H.000009293Z', 'clip-rule': 'evenodd'})
    g20 = E(g1, 'clipPath', {'id': 'clip_19'})
    E(g20, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M-.000001907 .000061035H623.64V155.88007H-.000001907Z', 'clip-rule': 'evenodd'})
    g21 = E(g1, 'clipPath', {'id': 'clip_20'})
    E(g21, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000009293 0H623.64V155.88H.000009293Z', 'clip-rule': 'evenodd'})
    g22 = E(g1, 'clipPath', {'id': 'clip_21'})
    E(g22, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M-.000030518 .000061035H623.63998V155.88007H-.000030518Z', 'clip-rule': 'evenodd'})
    g23 = E(g1, 'clipPath', {'id': 'clip_22'})
    E(g23, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000009293 0H623.64V155.88H.000009293Z', 'clip-rule': 'evenodd'})
    g24 = E(g1, 'clipPath', {'id': 'clip_23'})
    E(g24, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M-.000001907 .000045776H623.64V155.88005H-.000001907Z', 'clip-rule': 'evenodd'})
    g25 = E(g1, 'clipPath', {'id': 'clip_24'})
    E(g25, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000009293 0H623.64V155.88H.000009293Z', 'clip-rule': 'evenodd'})
    g26 = E(g1, 'clipPath', {'id': 'clip_25'})
    E(g26, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000009293 0H623.64V155.88H.000009293Z', 'clip-rule': 'evenodd'})
    g27 = E(g1, 'clipPath', {'id': 'clip_26'})
    E(g27, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000009293 0H623.64V155.88H.000009293Z', 'clip-rule': 'evenodd'})
    g28 = E(g1, 'clipPath', {'id': 'clip_27'})
    E(g28, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000009293 0H623.64V155.88H.000009293Z', 'clip-rule': 'evenodd'})
    g29 = E(g1, 'clipPath', {'id': 'clip_28'})
    E(g29, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000009293 0H623.64V155.88H.000009293Z', 'clip-rule': 'evenodd'})
    g30 = E(g1, 'clipPath', {'id': 'clip_29'})
    E(g30, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M0 .000061035H623.64V155.88007H0Z', 'clip-rule': 'evenodd'})
    g31 = E(g1, 'clipPath', {'id': 'clip_30'})
    E(g31, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M0 .000061035H623.64V155.88007H0Z', 'clip-rule': 'evenodd'})
    g32 = E(g1, 'clipPath', {'id': 'clip_31'})
    E(g32, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000009293 0H623.64V155.88H.000009293Z', 'clip-rule': 'evenodd'})
    g33 = E(g1, 'clipPath', {'id': 'clip_32'})
    E(g33, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M.000009293 0H623.64V155.88H.000009293Z', 'clip-rule': 'evenodd'})
    g34 = E(root, 'g', {})
    g35 = E(g34, 'g', {'clip-path': 'url(#clip_1)'})
    g36 = E(g35, 'g', {})
    g37 = E(g36, 'g', {'clip-path': 'url(#clip_2)'})
    g38 = E(g37, 'g', {'clip-path': 'url(#clip_3)'})
    E(g38, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M0 .0049744H623.63V155.88498H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    g39 = E(g37, 'g', {'clip-path': 'url(#clip_4)'})
    E(g39, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M7.1377 30.119H603.15V37.997L618.9 22.241 603.15 6.485V14.363H7.1377Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g40 = E(g37, 'g', {'clip-path': 'url(#clip_5)'})
    E(g40, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'stroke-width': '.75', 'stroke-linecap': 'butt', 'stroke-dasharray': '3,2.25', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M7.1378 134.07C7.1378 143.94 15.143 151.95 25.018 151.95H595.14C605.01 151.95 613.02 143.94 613.02 134.07V62.55C613.02 52.675 605.01 44.67 595.14 44.67H25.018C15.143 44.67 7.1378 52.675 7.1378 62.55Z'})
    g41 = E(g37, 'g', {'clip-path': 'url(#clip_6)'})
    E(g41, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M23.86 33.469C23.86 36.37 26.212 38.721 29.112 38.721H126.09C128.99 38.721 131.34 36.37 131.34 33.469V12.462C131.34 9.561 128.99 7.2095 126.09 7.2095H29.112C26.212 7.2095 23.86 9.561 23.86 12.462Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g42 = E(g37, 'g', {'clip-path': 'url(#clip_7)'})
    E(g42, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M23.86 33.469C23.86 36.37 26.212 38.721 29.112 38.721H126.09C128.99 38.721 131.34 36.37 131.34 33.469V12.462C131.34 9.561 128.99 7.2095 126.09 7.2095H29.112C26.212 7.2095 23.86 9.561 23.86 12.462Z'})
    g43 = E(g37, 'g', {'clip-path': 'url(#clip_8)'})
    x44 = E(g43, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.75407 0 -0 .75407 -3.274002 116.68396)', 'font-size': '12.024', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x44, 't0001', x='59.856 67.87601 71.24273 77.92807 85.274738 91.996158 95.33883', y='-25.632', n=7)
    g45 = E(g37, 'g', {'clip-path': 'url(#clip_9)'})
    x46 = E(g45, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.75407 0 -0 .75407 -3.274002 116.68396)', 'font-size': '12', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x46, 't0002', x='33.816 42.480005 49.152006 56.484006 61.152006 67.884 74.592 81.30001 88.63201 92.58002 99.28802 103.28402 106.62002 113.95202', y='-11.208', n=14)
    g47 = E(g37, 'g', {'clip-path': 'url(#clip_10)'})
    E(g47, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M138.8 33.469C138.8 36.37 141.15 38.721 144.06 38.721H241.03C243.93 38.721 246.28 36.37 246.28 33.469V12.462C246.28 9.561 243.93 7.2095 241.03 7.2095H144.06C141.15 7.2095 138.8 9.561 138.8 12.462Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    g48 = E(g37, 'g', {'clip-path': 'url(#clip_11)'})
    E(g48, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M138.8 33.469C138.8 36.37 141.15 38.721 144.06 38.721H241.03C243.93 38.721 246.28 36.37 246.28 33.469V12.462C246.28 9.561 243.93 7.2095 241.03 7.2095H144.06C141.15 7.2095 138.8 9.561 138.8 12.462Z'})
    g49 = E(g37, 'g', {'clip-path': 'url(#clip_12)'})
    x50 = E(g49, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.75407 0 -0 .75407 -3.274002 116.68396)', 'font-size': '12', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x50, 't0003', x='179.5 188.164 194.836 198.832', y='-18.408', n=4)
    g51 = E(g37, 'g', {'clip-path': 'url(#clip_13)'})
    E(g51, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M368.69 33.469C368.69 36.37 371.04 38.721 373.94 38.721H470.92C473.82 38.721 476.17 36.37 476.17 33.469V12.462C476.17 9.561 473.82 7.2095 470.92 7.2095H373.94C371.04 7.2095 368.69 9.561 368.69 12.462Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    g52 = E(g37, 'g', {'clip-path': 'url(#clip_14)'})
    E(g52, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M368.69 33.469C368.69 36.37 371.04 38.721 373.94 38.721H470.92C473.82 38.721 476.17 36.37 476.17 33.469V12.462C476.17 9.561 473.82 7.2095 470.92 7.2095H373.94C371.04 7.2095 368.69 9.561 368.69 12.462Z'})
    g53 = E(g37, 'g', {'clip-path': 'url(#clip_15)'})
    x54 = E(g53, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.75407 0 -0 .75407 -3.274002 116.68396)', 'font-size': '12', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x54, 't0004', x='387.22 395.5 400.168 406.888 414.22 417.556 421.552 428.224 434.956 438.952 446.236 450.904 457.624', y='-18.408', n=13)
    g55 = E(g37, 'g', {'clip-path': 'url(#clip_16)'})
    E(g55, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M253.75 33.469C253.75 36.37 256.1 38.721 259 38.721H355.97C358.88 38.721 361.23 36.37 361.23 33.469V12.462C361.23 9.561 358.88 7.2095 355.97 7.2095H259C256.1 7.2095 253.75 9.561 253.75 12.462Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    g56 = E(g37, 'g', {'clip-path': 'url(#clip_17)'})
    E(g56, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c11'], 'd': 'M253.75 33.469C253.75 36.37 256.1 38.721 259 38.721H355.97C358.88 38.721 361.23 36.37 361.23 33.469V12.462C361.23 9.561 358.88 7.2095 355.97 7.2095H259C256.1 7.2095 253.75 9.561 253.75 12.462Z'})
    g57 = E(g37, 'g', {'clip-path': 'url(#clip_18)'})
    x58 = E(g57, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.75407 0 -0 .75407 -3.274002 116.68396)', 'font-size': '12', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x58, 't0005', x='271.42 282.808 290.14 294.808 298.144 305.476 308.836 318.796 326.128 333.46 340.132', y='-18.408', n=11)
    g59 = E(g37, 'g', {'clip-path': 'url(#clip_19)'})
    E(g59, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M23.856 119.94C23.856 124.09 27.22 127.46 31.37 127.46H582.59C586.74 127.46 590.1 124.09 590.1 119.94V89.888C590.1 85.738 586.74 82.374 582.59 82.374H31.37C27.22 82.374 23.856 85.738 23.856 89.888Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    g60 = E(g37, 'g', {'clip-path': 'url(#clip_20)'})
    x61 = E(g60, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.75407 0 -0 .75407 -3.274002 116.68396)', 'font-size': '11.28', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x61, 't0006', x='248.26 256.05448 262.89018 266.61256 273.44825 277.88127 284.15293 290.96607 295.39909 301.67076 307.87474 314.1464 317.23713 323.5088 329.71278 333.187 342.65095 349.48664 356.32234 362.594', y='-100.73', n=20)
    g62 = E(g37, 'g', {'clip-path': 'url(#clip_21)'})
    E(g62, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M312.49 73.934C312.49 76.375 314.47 78.355 316.91 78.355H585.67C588.11 78.355 590.09 76.375 590.09 73.934V56.25C590.09 53.808 588.11 51.828 585.67 51.828H316.91C314.47 51.828 312.49 53.808 312.49 56.25Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    g63 = E(g37, 'g', {'clip-path': 'url(#clip_22)'})
    x64 = E(g63, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.75407 0 -0 .75407 -3.274002 116.68396)', 'font-size': '11.28', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x64, 't0007', x='410.4 417.94633 421.08216 427.30873 430.44456 437.26896 444.10466 447.24049 454.76426 461.65635 467.86033 474.696 481.5317 487.80339', y='-60.864', n=14, attrs={'y': '-60.864', 'x': '410.4 417.94633 421.08216 427.30873 430.44456 437.26896 444.10466 447.24049 454.76426 461.65635 467.86033 474.696 481.5317 487.80339', 'font-weight': 'bold'})
    g65 = E(g37, 'g', {'clip-path': 'url(#clip_23)'})
    E(g65, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M23.862 73.933C23.862 76.375 25.842 78.354 28.283 78.354H297.05C299.49 78.354 301.47 76.375 301.47 73.933V56.249C301.47 53.807 299.49 51.828 297.05 51.828H28.283C25.842 51.828 23.862 53.807 23.862 56.249Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    g66 = E(g37, 'g', {'clip-path': 'url(#clip_24)'})
    x67 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.75407 0 -0 .75407 -3.274002 116.68396)', 'font-size': '11.28', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x67, 't0008', x='123.29 130.12569 136.39737 142.60138 146.32378 149.54985 156.38553 163.2212 169.49289 175.6969 182.53258 185.66841 191.30841 197.53498', y='-60.864', n=14, attrs={'y': '-60.864', 'x': '123.29 130.12569 136.39737 142.60138 146.32378 149.54985 156.38553 163.2212 169.49289 175.6969 182.53258 185.66841 191.30841 197.53498', 'font-weight': 'bold'})
    g68 = E(g37, 'g', {'clip-path': 'url(#clip_25)'})
    x69 = E(g68, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.75407 0 -0 .75407 -3.274002 116.68396)', 'font-size': '11.28', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x69, 't0009', x='86.52 94.664157 100.93584 107.1624 110.8848 114.020648 120.84505 127.11673 133.32074 137.04314 140.26921 147.10489 153.94057 160.21225 166.41626 173.25194 176.47801 184.02433 188.45737 194.72905 201.54216 204.678 210.90456 214.62696 217.76279 224.58719', y='-134.47', n=26)
    g70 = E(g37, 'g', {'clip-path': 'url(#clip_26)'})
    x71 = E(g70, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.75407 0 -0 .75407 -3.274002 116.68396)', 'font-size': '11.304', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x71, 't0010', x='376.7 384.8615 391.10133 397.34114 401.06013', y='-135.07', n=5)
    g72 = E(g37, 'g', {'clip-path': 'url(#clip_27)'})
    x73 = E(g72, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.75407 0 -0 .75407 -3.274002 116.68396)', 'font-size': '11.304', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x73, 't0011', x='404.18 411.71977 414.86228 421.10209 427.941 434.18083 437.32334 440.42063 447.9604 451.7246 457.94184 461.66084', y='-135.07', n=12)
    g74 = E(g37, 'g', {'clip-path': 'url(#clip_28)'})
    x75 = E(g74, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.75407 0 -0 .75407 -3.274002 116.68396)', 'font-size': '11.304', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x75, 't0012', x='471.05 478.58976 483.04353 489.28334 496.12226 499.26478 505.482 509.201 512.3435 519.1598', y='-135.07', n=10)
    g76 = E(g37, 'g', {'clip-path': 'url(#clip_29)'})
    E(g76, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'd': 'M483.63 33.469C483.63 36.37 485.98 38.721 488.88 38.721H585.86C588.76 38.721 591.11 36.37 591.11 33.469V12.462C591.11 9.561 588.76 7.2095 585.86 7.2095H488.88C485.98 7.2095 483.63 9.561 483.63 12.462Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    g77 = E(g37, 'g', {'clip-path': 'url(#clip_30)'})
    E(g77, 'path', {'transform': 'matrix(.75407,0,0,-.75407,-3.274002,116.68396)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c15'], 'd': 'M483.63 33.469C483.63 36.37 485.98 38.721 488.88 38.721H585.86C588.76 38.721 591.11 36.37 591.11 33.469V12.462C591.11 9.561 588.76 7.2095 585.86 7.2095H488.88C485.98 7.2095 483.63 9.561 483.63 12.462Z'})
    g78 = E(g37, 'g', {'clip-path': 'url(#clip_31)'})
    x79 = E(g78, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.75407 0 -0 .75407 -3.274002 116.68396)', 'font-size': '12.024', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x79, 't0013', x='515.98 524 530.73348 537.4188 540.79757 544.1402 551.4869 558.83358', y='-25.632', n=8)
    g80 = E(g37, 'g', {'clip-path': 'url(#clip_32)'})
    x81 = E(g80, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.75407 0 -0 .75407 -3.274002 116.68396)', 'font-size': '12', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x81, 't0014', x='511.78 520.444 527.11599 534.44796 541.1679 547.6479 550.9839 558.31588', y='-11.208', n=8)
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
