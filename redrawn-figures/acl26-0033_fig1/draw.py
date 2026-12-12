"""Dựng lại hình acl26-0033_fig1 dưới dạng SVG có thể chỉnh sửa.

A Unified Feature Mixture Framework for Joint Speech and Singing Deepfake Detection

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
    'width': '453.12004',
    'height': '159.83997',
    'viewBox': '0 0 453.12004 159.83997',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#c5dbef',
    'c03': '#5b9bd5',
    'c04': '#333333',
    'c05': '#555555',
    'c06': '#a8cae8',
    'c07': '#888888',
    'c08': '#c4d79b',
    'c09': '#9bbb59',
    'c10': '#ceb3dc',
    'c11': '#9966cc',
    'c12': '#f9e79f',
    'c13': '#f4b183',
    'c14': '#e7e6e6',
    'c15': '#999999',
    'c16': '#f4a460',
    'c17': '#d2691e',
}
P = PALETTE

FONTS = {
    'f01': "Calibri-Bold, Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAC+Calibri-Bold, Calibri, 'Segoe UI', sans-serif
    'f02': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAE+Calibri, Calibri, 'Segoe UI', sans-serif
    'f03': "Arial-BoldMT, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAG+Arial-BoldMT, Helvetica, Arial, sans-serif
    'f04': "Arial-BoldMT, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAI+Arial-BoldMT, Helvetica, Arial, sans-serif
    'f05': "Calibri-Bold, Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAK+Calibri-Bold, Calibri, 'Segoe UI', sans-serif
    'f06': "Calibri-Bold, Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAM+Calibri-Bold, Calibri, 'Segoe UI', sans-serif
    'f07': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAO+Calibri, Calibri, 'Segoe UI', sans-serif
    'f08': "Calibri-Bold, Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAQ+Calibri-Bold, Calibri, 'Segoe UI', sans-serif
    'f09': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAS+Calibri, Calibri, 'Segoe UI', sans-serif
    'f10': "Arial-BoldMT, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAU+Arial-BoldMT, Helvetica, Arial, sans-serif
    'f11': "Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAW+Calibri, Calibri, 'Segoe UI', sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Input Audio',
    't0002': '16 kHz',
    't0003': 'Expert Feature Extractors',
    't0004': 'Expert 1',
    't0005': 'Log',
    't0006': '-',
    't0007': 'Mel as input ',
    't0008': 'to',
    't0009': 'ResNet',
    't0010': '-',
    't0011': '18',
    't0012': 'Z_mel',
    't0013': 'Expert ',
    't0014': '2',
    't0015': 'MFCC as input to',
    't0016': 'ResNet',
    't0017': '-',
    't0018': '18',
    't0019': 'Expert 3',
    't0020': 'Wav2Vec2',
    't0021': '(frozen)',
    't0022': 'pooling ',
    't0023': 'head',
    't0024': 'Z_wav',
    't0025': 'Z̃',
    't0026': '',
    't0027': '_mfcc',
    't0028': 'Z̃',
    't0029': '',
    't0030': '_mel',
    't0031': 'MLP as Soft Gating ',
    't0032': 'Network for ',
    't0033': 'Weight ',
    't0034': 'Generation',
    't0035': 'α',
    't0036': 'Fusion Head',
    't0037': 'Z̃',
    't0038': '',
    't0039': '_mfcc',
    't0040': 'Z̃',
    't0041': '',
    't0042': '_wav',
    't0043': 'Z_fuse',
    't0044': 'Z̃',
    't0045': '',
    't0046': '_mel',
    't0047': 'Audio ',
    't0048': 'Deepfake ',
    't0049': 'Classifier',
    't0050': 'Linear Layer',
    't0051': 'Spoof Logit',
    't0052': 'p = ',
    't0053': 'σ(',
    't0054': 'logit)',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-71.34,773.13)', 'd': 'M71.34 613.29006H524.46V773.13H71.34Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,-71.353,773.148)', 'd': 'M0 0H595.276V841.89H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M0 0H902V310H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M0 .1818174H901.9636V310.00004H0Z'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M16.79812 193.0546C11.12568 193.0546 6.527258 188.4561 6.527258 182.7837V114.3072C6.527258 108.6348 11.12568 104.0364 16.79812 104.0364H92.25639C97.92883 104.0364 102.5273 108.6348 102.5273 114.3072V182.7837C102.5273 188.4561 97.92883 193.0546 92.25639 193.0546ZM.00001344031 310H901.9636V.1818174H.00001344031Z', 'clip-rule': 'evenodd'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M.00001344031 .1818128H901.9636V310.00004H.00001344031Z'})
    g8 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g8, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M180.991 265.4909C176.8187 265.4909 173.4364 262.1086 173.4364 257.9363V212.6092C173.4364 208.4369 176.8187 205.0546 180.991 205.0546L272.1363 205.0545C276.3086 205.0545 279.691 208.4368 279.691 212.6091L279.6911 257.9363C279.6911 262.1086 276.3088 265.4909 272.1365 265.4909ZM.00001344031 310H901.9636V.1818174H.00001344031Z', 'clip-rule': 'evenodd'})
    g9 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g9, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M.00001344031 .1818128H901.9636V310.00004H.00001344031Z'})
    g10 = E(g1, 'mask', {'id': 'mask_9'})
    g11 = E(g10, 'g', {'transform': 'matrix(.10971164,0,0,.10971167,84.32363,22.053845)'})
    E(g11, 'image', {'id': 'image_10', 'width': '543', 'height': '333', 'xlink:href': IMG('img_0df4ecbc7b.png')})
    g12 = E(g1, 'mask', {'id': 'mask_12'})
    g13 = E(g12, 'g', {'transform': 'matrix(.10971163,0,0,.109711658,87.50528,23.918934)'})
    E(g13, 'image', {'id': 'image_13', 'width': '499', 'height': '321', 'xlink:href': IMG('img_450d068cea.png')})
    g14 = E(g1, 'clipPath', {'id': 'clip_15'})
    E(g14, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M180.3174 185.2C176.1556 185.2 172.7818 181.8262 172.7818 177.6645V129.0265C172.7818 124.8647 176.1556 121.4909 180.3174 121.4909H271.5008C275.6626 121.4909 279.0364 124.8647 279.0364 129.0265V177.6645C279.0364 181.8262 275.6626 185.2 271.5008 185.2ZM.00001344031 310H901.9636V.1818174H.00001344031Z', 'clip-rule': 'evenodd'})
    g15 = E(g1, 'clipPath', {'id': 'clip_16'})
    E(g15, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M.00001344031 .1818128H901.9636V310.00004H.00001344031Z'})
    g16 = E(g1, 'mask', {'id': 'mask_17'})
    g17 = E(g16, 'g', {'transform': 'matrix(.10971164,0,0,.109711658,83.99452,62.427766)'})
    E(g17, 'image', {'id': 'image_18', 'width': '543', 'height': '348', 'xlink:href': IMG('img_25deaf8ac9.png')})
    g18 = E(g1, 'mask', {'id': 'mask_20'})
    g19 = E(g18, 'g', {'transform': 'matrix(.109711658,0,0,.109711658,86.40818,64.183139)'})
    E(g19, 'image', {'id': 'image_21', 'width': '500', 'height': '264', 'xlink:href': IMG('img_6c58571a2b.png')})
    g20 = E(g1, 'clipPath', {'id': 'clip_23'})
    E(g20, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M179.6261 104.0364C175.8461 104.0364 172.7818 100.9721 172.7818 97.19212V43.68065C172.7818 39.90066 175.8461 36.83639 179.6261 36.83639H272.1922C275.9721 36.83639 279.0364 39.90066 279.0364 43.68065V97.19212C279.0364 100.9721 275.9721 104.0364 272.1922 104.0364ZM.00001344031 310H901.9636V.1818174H.00001344031Z', 'clip-rule': 'evenodd'})
    g21 = E(g1, 'clipPath', {'id': 'clip_24'})
    E(g21, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M.00001344031 .1818128H901.9636V310.00004H.00001344031Z'})
    g22 = E(g1, 'mask', {'id': 'mask_25'})
    g23 = E(g22, 'g', {'transform': 'matrix(.10971164,0,0,.10971166,83.99452,103.24049)'})
    E(g23, 'image', {'id': 'image_26', 'width': '543', 'height': '364', 'xlink:href': IMG('img_42ab698575.png')})
    g24 = E(g1, 'mask', {'id': 'mask_28'})
    g25 = E(g24, 'g', {'transform': 'matrix(.109711658,0,0,.10971167,91.674327,104.99587)'})
    E(g25, 'image', {'id': 'image_29', 'width': '403', 'height': '322', 'xlink:href': IMG('img_6a5804c0cd.png')})
    g26 = E(g1, 'clipPath', {'id': 'clip_31'})
    E(g26, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M407.6476 191.3091C404.6992 191.3091 402.3091 188.9189 402.3091 185.9705V116.5749C402.3091 113.6265 404.6992 111.2364 407.6476 111.2364H521.1161C524.0644 111.2364 526.4546 113.6265 526.4546 116.5749V185.9705C526.4546 188.9189 524.0644 191.3091 521.1161 191.3091ZM.00001344031 310H901.9636V.1818174H.00001344031Z', 'clip-rule': 'evenodd'})
    g27 = E(g1, 'clipPath', {'id': 'clip_32'})
    E(g27, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M.00001344031 .1818128H901.9636V310.00004H.00001344031Z'})
    g28 = E(g1, 'mask', {'id': 'mask_33'})
    g29 = E(g28, 'g', {'transform': 'matrix(.109711628,0,0,.10971166,199.19176,59.13642)'})
    E(g29, 'image', {'id': 'image_34', 'width': '636', 'height': '434', 'xlink:href': IMG('img_4a68e8e118.png')})
    g30 = E(g1, 'mask', {'id': 'mask_36'})
    g31 = E(g30, 'g', {'transform': 'matrix(.1097117,0,0,.10971166,199.95975,60.1238)'})
    E(g31, 'image', {'id': 'image_37', 'width': '635', 'height': '422', 'xlink:href': IMG('img_664b6628f2.png')})
    g32 = E(g1, 'clipPath', {'id': 'clip_39'})
    E(g32, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M589.1636 296.9091C584.2935 296.9091 580.3454 292.961 580.3454 288.0909V18.81815C580.3454 13.94799 584.2935 10 589.1636 10H755.2364C760.1066 10 764.0546 13.94799 764.0546 18.81815V288.0909C764.0546 292.961 760.1066 296.9091 755.2364 296.9091ZM.00001344031 310H901.9636V.1818174H.00001344031Z', 'clip-rule': 'evenodd'})
    g33 = E(g1, 'clipPath', {'id': 'clip_40'})
    E(g33, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M.00001344031 .1818128H901.9636V310.00004H.00001344031Z'})
    g34 = E(g1, 'mask', {'id': 'mask_41'})
    g35 = E(g34, 'g', {'transform': 'matrix(.10971168,0,0,.10971167,288.7165,6.0359346)'})
    E(g35, 'image', {'id': 'image_42', 'width': '909', 'height': '1382', 'xlink:href': IMG('img_abc411eb62.png')})
    g36 = E(g1, 'clipPath', {'id': 'clip_44'})
    E(g36, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M696.6364 173.6364V125.8546H750.5272V173.6364ZM.00001344031 310H901.9636V.1818174H.00001344031Z', 'clip-rule': 'evenodd'})
    g37 = E(g1, 'clipPath', {'id': 'clip_45'})
    E(g37, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M.00001344031 .1818128H901.9636V310.00004H.00001344031Z'})
    g38 = E(g1, 'mask', {'id': 'mask_46'})
    g39 = E(g38, 'g', {'transform': 'matrix(.10971167,0,0,.10971167,347.30253,68.13275)'})
    E(g39, 'image', {'id': 'image_47', 'width': '306', 'height': '278', 'xlink:href': IMG('img_1176440b7b.png')})
    g40 = E(g1, 'mask', {'id': 'mask_49'})
    g41 = E(g40, 'g', {'transform': 'matrix(.109711658,0,0,.10971168,347.9608,75.92229)'})
    E(g41, 'image', {'id': 'image_50', 'width': '260', 'height': '163', 'xlink:href': IMG('img_f6356f734e.png')})
    g42 = E(g1, 'clipPath', {'id': 'clip_52'})
    E(g42, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M815.3271 229.2728C810.2662 229.2728 806.1636 225.1701 806.1636 220.1093V75.45439C806.1636 70.39356 810.2662 66.29094 815.3271 66.29094H882.5275C887.5884 66.29094 891.6909 70.39356 891.6909 75.45439V220.1093C891.6909 225.1701 887.5884 229.2728 882.5275 229.2728ZM.00001344031 310H901.9636V.1818174H.00001344031Z', 'clip-rule': 'evenodd'})
    g43 = E(g1, 'clipPath', {'id': 'clip_53'})
    E(g43, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M.00001344031 .1818128H901.9636V310.00004H.00001344031Z'})
    g44 = E(g1, 'mask', {'id': 'mask_54'})
    g45 = E(g44, 'g', {'transform': 'matrix(.10971171,0,0,.10971167,402.26808,40.04657)'})
    E(g45, 'image', {'id': 'image_55', 'width': '459', 'height': '814', 'xlink:href': IMG('img_a16179a21d.png')})
    g46 = E(root, 'g', {})
    g47 = E(g46, 'g', {'clip-path': 'url(#clip_1)'})
    g48 = E(g47, 'g', {})
    g49 = E(g48, 'g', {'clip-path': 'url(#clip_2)'})
    g50 = E(g49, 'g', {'clip-path': 'url(#clip_3)'})
    g51 = E(g50, 'g', {'clip-path': 'url(#clip_4)'})
    E(g51, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M0 310H901.9636V.1818174H0Z', 'fill': P['c01']})
    g52 = E(g50, 'g', {'clip-path': 'url(#clip_5)'})
    E(g52, 'g', {'clip-path': 'url(#clip_6)'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M6.527244 182.7837C6.527244 188.4561 11.12567 193.0546 16.79811 193.0546H92.25638C97.92882 193.0546 102.5272 188.4561 102.5272 182.7837V114.3073C102.5272 108.6348 97.92882 104.0364 92.25638 104.0364H16.79811C11.12567 104.0364 6.527244 108.6348 6.527244 114.3073Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,2.7987333,60.89176)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 130440C0 58400 58399.98 0 130440 0H1088760C1160800 0 1219200 58400 1219200 130440V1000091C1219200 1072131 1160800 1130531 1088760 1130531H130440C58399.98 1130531 0 1072131 0 1000091Z'})
    x53 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 9.25758 227.76322)', 'font-size': '64.99999', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x53, 't0001', x='0 17.185999 52.116998 87.048 121.979 144.885 159.79599 199.34198 234.27298 269.20399 285.21998', y='-1420', n=11)
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M15.25457 148.3272H17V140.6909H15.25457Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,7.1872265,83.38272)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22167V96981H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M18.09095 152.2546H19.83638V136.5454H18.09095Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,8.613486,81.407848)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22167V199506H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M20.92724 150.2909H22.67276V138.7272H20.92724Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,10.0397009,82.39528)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22168V146859H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M23.76362 154.6546H25.29095V134.1454H23.76362Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,11.4659609,80.20101)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H19397V260466H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M26.6 158.1454H28.12724V130.6546H26.6Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,12.8922209,78.44568)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H19396V349134H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M29.21819 156.8364H30.96362V132.1818H29.21819Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,14.208764,79.10391)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22167V313113H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M32.05457 151.3818H33.8V137.6364H32.05457Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,15.635023,81.846729)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22167V174567H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M34.89094 149.2H36.63638V139.6H34.89094Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,17.06128,82.94383)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22167V121920H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M37.72724 153.3454H39.25457V135.4546H37.72724Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,18.4875,80.85934)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H19397V227214H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M40.56362 157.4909H42.09094V131.5272H40.56362Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,19.91376,78.77479)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H19397V329739H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M43.18181 156.1818H44.92725V132.8364H43.18181Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,21.2303,79.433078)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22167V296487H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M46.01819 152.2546H47.76362V136.5454H46.01819Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,22.65656,81.407848)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22167V199506H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M48.85457 149.8546H50.6V138.9454H48.85457Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,24.08282,82.61467)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22167V138546H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M51.69094 155.7454H53.21819V133.0546H51.69094Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,25.509078,79.652507)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H19396V288174H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M54.52724 160.3272H56.05457V128.6909H54.52724Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,26.935297,77.34858)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H19397V401781H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M57.14543 156.8364H58.89094V132.1818H57.14543Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,28.25184,79.10391)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22168V313113H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M59.98181 151.3818H61.72724V137.6364H59.98181Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,29.6781,81.846729)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22167V174567H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M62.81819 154H64.56362V134.8H62.81819Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,31.10436,80.530178)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22167V243840H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M65.65457 158.1454H67.18181V130.6546H65.65457Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,32.53062,78.44568)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H19396V349134H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M68.27276 155.7454H70.01819V133.0546H68.27276Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,33.847166,79.652507)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22167V288174H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M71.10906 150.7272H72.85457V138.2909H71.10906Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,35.273386,82.17589)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22168V157941H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M73.94543 152.2546H75.69094V136.5454H73.94543Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,36.69964,81.407848)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22168V199506H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M76.78181 156.8364H78.52724V132.1818H76.78181Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,38.125898,79.10391)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22167V313113H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M79.61819 153.3454H81.14543V135.4546H79.61819Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,39.552156,80.85934)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H19396V227214H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M82.23637 149.8546H83.98181V138.9454H82.23637Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,40.868696,82.61467)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22167V138546H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M85.07276 151.3818H86.81819V137.6364H85.07276Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,42.294965,81.846729)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22167V174567H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M87.90906 155.5272H89.65457V133.4909H87.90906Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,43.72118,79.76223)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22168V279861H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M90.74543 152.6909H92.49094V136.3272H90.74543Z', 'fill': P['c03']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,45.147436,81.188449)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H22168V207819H0Z'})
    x54 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 18.403086 258.70195)', 'font-size': '57', 'font-family': F['f02']})
    S(x54, 't0002', x='0 28.648201 57.296403 69.870609 95.66881 131.21402', y='-1420', n=6)
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M148.3454 308.6909H780.8546V2.363626H148.3454Z', 'fill-opacity': '0'})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,74.1113,2.7446137)', 'stroke-width': '31750', 'stroke-linecap': 'butt', 'stroke-dasharray': '127000,95250', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 0H8032866V3890357H0Z'})
    x55 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 95.678028 171.59085)', 'font-size': '55', 'font-family': F['f03'], 'font-weight': 'bold'})
    S(x55, 't0003', x='0 36.668504 67.01201 100.82051 131.16402 152.37752 170.73102 186.22452 220.03302 250.37653 280.72004 299.07353 332.88203 354.09553 384.43904 399.93254 436.601 466.94453 485.298 506.5115 536.85507 567.19857 585.55209 619.36056 640.57406', y='-1420', n=25)
    g56 = E(g50, 'g', {'clip-path': 'url(#clip_7)'})
    g57 = E(g56, 'g', {'clip-path': 'url(#clip_8)'})
    g58 = E(g57, 'g', {'mask': 'url(#mask_9)'})
    g59 = E(g58, 'g', {'transform': 'matrix(.10971164,0,0,.10971167,84.32363,22.053845)'})
    E(g59, 'image', {'id': 'image_11', 'width': '543', 'height': '333', 'xlink:href': IMG('img_8e7272ac0f.png')})
    g60 = E(g57, 'g', {'mask': 'url(#mask_12)'})
    g61 = E(g60, 'g', {'transform': 'matrix(.10971163,0,0,.109711658,87.50528,23.918934)'})
    E(g61, 'image', {'id': 'image_14', 'width': '499', 'height': '321', 'xlink:href': IMG('img_5751c81b44.png')})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M173.4364 257.9363C173.4364 262.1086 176.8187 265.4909 180.991 265.4909H272.1365C276.3088 265.4909 279.6911 262.1086 279.6911 257.9363L279.6909 212.6091C279.6909 208.4368 276.3086 205.0545 272.1363 205.0545L180.991 205.0546C176.8187 205.0546 173.4364 208.4369 173.4364 212.6092Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,86.72819,24.467514)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 95943.49C0 42955.37 42955.34 0 95943.44 0H1253491C1306479 0 1349434 42955.37 1349434 95943.49L1349433 671600C1349433 724588.1 1306478 767543.5 1253490 767543.5L95943.44 767542C42955.34 767542 0 724586.7 0 671598.5Z'})
    x62 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 102.95601 188.26702)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x62, 't0004', x='0 32.083204 59.030408 88.233608 115.18081 134.11202 150.16321 163.3344', y='-1420', n=8)
    x63 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 92.4918 194.6303)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x63, 't0005', x='0 29.217598 58.435197', y='-1420', n=3)
    x64 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 102.10871 194.6303)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x64, 't0006', x='0', y='-1420', n=1)
    x65 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 103.86867 194.6303)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x65, 't0007', x='0 40.104005 67.056 80.232 93.408 120.36 147.312 160.488 173.66402 202.87201 232.08 261.28804 277.34403', y='-1420', n=13)
    x66 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 110.9085 200.88387)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x66, 't0008', x='0 16.0416', y='-1420', n=2)
    x67 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 100.41161 207.24713)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x67, 't0009', x='0 34.948804 61.881605 88.81441 123.763217 150.69602', y='-1420', n=6)
    x68 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 118.7026 207.24713)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x68, 't0010', x='0', y='-1420', n=1)
    x69 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 120.46256 207.24713)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x69, 't0011', x='0 26.928002', y='-1420', n=2)
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M304.891 273.0182H354.2V209.9636H304.891Z', 'fill': P['c06']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,152.82949,20.682465)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H626225V800793H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M302.0546 270.1818H351.3636V207.1272H302.0546Z', 'fill': P['c06']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,151.40322,22.108735)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H626225V800793H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M299.4364 267.5636H348.7454V204.5091H299.4364Z', 'fill': P['c06']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,150.08667,23.425278)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H626225V800793H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M296.6 264.7272H345.909V201.6728H296.6Z', 'fill': P['c06']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,148.6604,24.851548)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H626225V800792H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M293.7636 262.1091H343.291V199.0546H293.7636Z', 'fill': P['c06']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,147.23413,26.168045)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H628997V800792H0Z'})
    x70 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 153.00009 225.89812)', 'font-size': '48', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x70, 't0012', x='0 22.9152 46.9824 85.9296 109.99681', y='-1420', n=5)
    g71 = E(g50, 'g', {'clip-path': 'url(#clip_15)'})
    g72 = E(g71, 'g', {'clip-path': 'url(#clip_16)'})
    g73 = E(g72, 'g', {'mask': 'url(#mask_17)'})
    g74 = E(g73, 'g', {'transform': 'matrix(.10971164,0,0,.109711658,83.99452,62.427766)'})
    E(g74, 'image', {'id': 'image_19', 'width': '543', 'height': '348', 'xlink:href': IMG('img_dadb645ac6.png')})
    g75 = E(g72, 'g', {'mask': 'url(#mask_20)'})
    g76 = E(g75, 'g', {'transform': 'matrix(.109711658,0,0,.109711658,86.40818,64.183139)'})
    E(g76, 'image', {'id': 'image_22', 'width': '500', 'height': '264', 'xlink:href': IMG('img_beab9bd424.png')})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M172.7818 177.6645C172.7818 181.8262 176.1556 185.2 180.3174 185.2H271.5008C275.6626 185.2 279.0364 181.8262 279.0364 177.6645V129.0265C279.0364 124.8647 275.6626 121.4909 271.5008 121.4909H180.3174C176.1556 121.4909 172.7818 124.8647 172.7818 129.0265Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,86.399028,64.84141)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 95701.44C0 42846.99 42846.99 0 95701.42 0H1253732C1306586 0 1349433 42846.99 1349433 95701.44V713403.6C1349433 766258.1 1306586 809105 1253732 809105H95701.42C42846.99 809105 0 766258.1 0 713403.6Z'})
    x77 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 102.66857 228.64089)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x77, 't0013', x='0 32.083204 59.030408 88.233608 115.18081 134.11202 150.16321', y='-1420', n=7)
    x78 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 120.58243 228.64089)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x78, 't0014', x='0', y='-1420', n=1)
    x79 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 91.4501 235.00418)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x79, 't0015', x='0 40.104005 69.312007 104.28001 139.248 152.42401 179.376 206.328 219.50402 232.68003 261.88804 291.09605 320.30406 336.36006 349.53605 365.59205', y='-1420', n=16)
    x80 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 100.124179 241.25772)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x80, 't0016', x='0 34.948804 61.881605 88.81441 123.763217 150.69602', y='-1420', n=6)
    x81 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 118.41517 241.25772)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x81, 't0017', x='0', y='-1420', n=1)
    x82 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 120.175128 241.25772)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x82, 't0018', x='0 26.928002', y='-1420', n=2)
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M304.891 187.0546H354.2V124H304.891Z', 'fill': P['c08']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,152.82949,63.908838)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H626225V800793H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M302.0546 184.4364H351.3636V121.1636H302.0546Z', 'fill': P['c08']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,151.40322,65.22538)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H626225V803564H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M299.4364 181.6H348.7454V118.5454H299.4364Z', 'fill': P['c08']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,150.08667,66.65165)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H626225V800793H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M296.6 178.7636H345.909V115.7091H296.6Z', 'fill': P['c08']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,148.6604,68.07793)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H626225V800793H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M293.7636 176.1454H343.291V113.091H293.7636Z', 'fill': P['c08']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,147.23413,69.39447)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H628997V800792H0Z'})
    g83 = E(g50, 'g', {'clip-path': 'url(#clip_23)'})
    g84 = E(g83, 'g', {'clip-path': 'url(#clip_24)'})
    g85 = E(g84, 'g', {'mask': 'url(#mask_25)'})
    g86 = E(g85, 'g', {'transform': 'matrix(.10971164,0,0,.10971166,83.99452,103.24049)'})
    E(g86, 'image', {'id': 'image_27', 'width': '543', 'height': '364', 'xlink:href': IMG('img_2ffb7e9071.png')})
    g87 = E(g84, 'g', {'mask': 'url(#mask_28)'})
    g88 = E(g87, 'g', {'transform': 'matrix(.109711658,0,0,.10971167,91.674327,104.99587)'})
    E(g88, 'image', {'id': 'image_30', 'width': '403', 'height': '322', 'xlink:href': IMG('img_2a7b6a7819.png')})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M172.7818 97.19211C172.7818 100.9721 175.8461 104.0364 179.6261 104.0364H272.1921C275.9721 104.0364 279.0364 100.9721 279.0364 97.19211V43.68064C279.0364 39.90066 275.9721 36.83637 272.1921 36.83637H179.6261C175.8461 36.83637 172.7818 39.90066 172.7818 43.68064Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,86.399028,105.65413)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 86922.18C0 38916.38 38916.37 0 86922.14 0H1262511C1310517 0 1349433 38916.38 1349433 86922.18V766517.8C1349433 814523.6 1310517 853440 1262511 853440H86922.14C38916.37 853440 0 814523.6 0 766517.8Z'})
    x89 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 102.66983 269.45368)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x89, 't0019', x='0 32.083204 59.030408 88.233608 115.18081 134.11202 150.16321 163.3344', y='-1420', n=8)
    x90 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 99.999729 275.8169)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x90, 't0020', x='0 45.2592 72.1824 99.105609 126.02881 158.136 185.0592 211.9824', y='-1420', n=8)
    x91 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 103.4241 282.0705)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x91, 't0021', x='0 16.0416 32.0832 51.0048 80.198398 104.256 131.1936 160.3872', y='-1420', n=8)
    x92 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 96.761409 288.43376)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x92, 't0022', x='0 29.217598 58.435197 87.652797 100.8384 114.02401 143.24161 172.4592', y='-1420', n=8)
    x93 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 117.12663 288.43376)', 'font-size': '48', 'font-family': F['f04'], 'font-weight': 'bold'})
    S(x93, 't0023', x='0 29.217598 56.1312 83.0448', y='-1420', n=4)
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M304.891 104.8H354.2V41.74543H304.891Z', 'fill': P['c10']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,152.82949,105.27016)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H626225V800793H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M302.0546 101.9636H351.3636V38.90906H302.0546Z', 'fill': P['c10']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,151.40322,106.69643)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H626225V800793H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M299.4364 99.34544H348.7454V36.29095H299.4364Z', 'fill': P['c10']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,150.08667,108.012958)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H626225V800792H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M296.6 96.50906H345.909V33.45458H296.6Z', 'fill': P['c10']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,148.6604,109.43921)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H626225V800792H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M293.7636 93.89095H343.291V30.83638H293.7636Z', 'fill': P['c10']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,147.23413,110.755718)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H628997V800793H0Z'})
    x94 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 152.62296 287.0075)', 'font-size': '48', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x94, 't0024', x='0 22.9152 46.9824 82.52161 106.0128', y='-1420', n=5)
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M103.4813 148.3923 169.2612 226.0949 167.3531 227.7102 101.5732 150.0077ZM170.3616 223.5255 172.3454 231.6728 164.6374 228.3715Z', 'fill': P['c04']})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M102.5272 149.5772H165.6591V147.0772H102.5272ZM164.4091 152.0772 171.9091 148.3272 164.4091 144.5772Z', 'fill': P['c04']})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M103.9237 149.1277 168.8667 71.23722 166.9466 69.63627 102.0036 147.5268ZM169.9864 73.79823 171.9091 65.63638 164.226 68.99536Z', 'fill': P['c04']})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M278.1636 235.1046 287.6228 235.1045V232.6045L278.1636 232.6046ZM286.3728 237.6045 293.8728 233.8545 286.3727 230.1045Z', 'fill': P['c04']})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M278.1636 155.0318H287.6228V152.5318H278.1636ZM286.3728 157.5318 293.8728 153.7817 286.3727 150.0318Z', 'fill': P['c04']})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M278.1636 66.88639 287.6228 66.88634V64.38634L278.1636 64.38639ZM286.3728 69.38635 293.8728 65.63631 286.3727 61.88635Z', 'fill': P['c04']})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M351.8921 234.7126 398.2203 156.9545 396.0726 155.6749 349.7443 233.433ZM399.7282 159.3079 400.3454 150.9454 393.2851 155.4691Z', 'fill': P['c04']})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M348.2 148.6046H394.75V151.1046H348.2ZM393.5 146.1046 401 149.8547 393.5 153.6046Z', 'fill': P['c04']})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M349.2549 65.62039 398.0476 142.3821 395.9378 143.7232 347.1451 66.96148ZM399.4869 139.986 400.3454 148.3272 393.1574 144.0093Z', 'fill': P['c04']})
    x95 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 152.01111 241.14806)', 'font-size': '48', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x95, 't0025', x='0', y='-1420', n=-1)
    S(x95, 't0026', x='22.20625', y='-1420.7105', n=-1)
    x96 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 154.52533 241.14806)', 'font-size': '48', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x96, 't0027', x='0 24.0624 63.004804 78.475208 98.5056', y='-1420', n=5)
    x97 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 152.39926 197.70221)', 'font-size': '46', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x97, 't0028', x='0', y='-1420', n=-1)
    S(x97, 't0029', x='21.106249', y='-1420.6646', n=-1)
    x98 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 154.78777 197.70221)', 'font-size': '46', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x98, 't0030', x='0 22.917202 60.140405 83.0576', y='-1420', n=4)
    g99 = E(g50, 'g', {'clip-path': 'url(#clip_31)'})
    g100 = E(g99, 'g', {'clip-path': 'url(#clip_32)'})
    g101 = E(g100, 'g', {'mask': 'url(#mask_33)'})
    g102 = E(g101, 'g', {'transform': 'matrix(.109711628,0,0,.10971166,199.19176,59.13642)'})
    E(g102, 'image', {'id': 'image_35', 'width': '636', 'height': '434', 'xlink:href': IMG('img_669aa4115c.png')})
    g103 = E(g100, 'g', {'mask': 'url(#mask_36)'})
    g104 = E(g103, 'g', {'transform': 'matrix(.1097117,0,0,.10971166,199.95975,60.1238)'})
    E(g104, 'image', {'id': 'image_38', 'width': '635', 'height': '422', 'xlink:href': IMG('img_341dd3e50a.png')})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M402.3091 185.9706C402.3091 188.9189 404.6992 191.3091 407.6476 191.3091H521.1161C524.0644 191.3091 526.4546 188.9189 526.4546 185.9706V116.5749C526.4546 113.6265 524.0644 111.2364 521.1161 111.2364H407.6476C404.6992 111.2364 402.3091 113.6265 402.3091 116.5749Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,201.8157,61.769479)', 'stroke-width': '31750', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c13'], 'd': 'M0 67799C0 30354.65 30354.63 0 67798.97 0H1508849C1546293 0 1576648 30354.65 1576648 67799V949124C1576648 986568.3 1546293 1016923 1508849 1016923H67798.97C30354.63 1016923 0 986568.3 0 949124Z'})
    x105 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 206.24124 226.6661)', 'font-size': '64', 'font-family': F['f07']})
    S(x105, 't0031', x='0 55.001604 81.90721 115.14881 129.44641 160.38402 185.56162 199.85923 229.06882 262.88645 302.40007 316.69767 357.36329 387.72489 423.27049 457.08808 487.44969', y='-1420', n=-1)
    x106 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 215.7953 235.11392)', 'font-size': '64', 'font-family': F['f07']})
    S(x106, 't0032', x='0 41.248 72.768009 93.98401 139.264 173.08802 195.45603 224.67203 238.97603 257.312 291.136 313.50398', y='-1420', n=12)
    x107 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 222.70943 243.5617)', 'font-size': '64', 'font-family': F['f07']})
    S(x107, 't0033', x='0 55.001604 87.09121 101.96481 132.32642 165.56803 187.35363', y='-1420', n=7)
    x108 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 216.89653 252.00952)', 'font-size': '64', 'font-family': F['f07']})
    S(x108, 't0034', x='0 40.678403 72.7808 106.6112 138.71361 159.936 190.31041 225.80481 259.63523', y='-1420', n=-1)
    x109 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 245.66486 242.90345)', 'font-size': '52', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x109, 't0035', x='0', y='-1420', n=1)
    g110 = E(g50, 'g', {'clip-path': 'url(#clip_39)'})
    g111 = E(g110, 'g', {'clip-path': 'url(#clip_40)'})
    g112 = E(g111, 'g', {'mask': 'url(#mask_41)'})
    g113 = E(g112, 'g', {'transform': 'matrix(.10971168,0,0,.10971167,288.7165,6.0359346)'})
    E(g113, 'image', {'id': 'image_43', 'width': '909', 'height': '1382', 'xlink:href': IMG('img_8ef08cd116.png')})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M580.3454 288.0909C580.3454 292.961 584.2934 296.9091 589.1635 296.9091H755.2364C760.1066 296.9091 764.0546 292.961 764.0546 288.0909V18.81812C764.0546 13.948 760.1066 10 755.2364 10H589.1635C584.2934 10 580.3454 13.948 580.3454 18.81812Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,291.3404,8.669037)', 'stroke-width': '31750', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c15'], 'd': 'M0 111990.2C0 50139.71 50139.74 0 111990.2 0H2221116C2282966 0 2333106 50139.71 2333106 111990.2V3531755C2333106 3593605 2282966 3643745 2221116 3643745H111990.2C50139.74 3643745 0 3593605 0 3531755Z'})
    x114 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 319.70906 171.26172)', 'font-size': '55', 'font-family': F['f03'], 'font-weight': 'bold'})
    S(x114, 't0036', x='0 33.803 67.606 97.944 113.432 147.235 181.038 196.526 236.04901 266.38703 296.72505', y='-1420', n=11)
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M606.2 271.0546H652.891V210.6182H606.2Z', 'fill': P['c06']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,304.34126,21.669846)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H592975V767542H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M603.5818 268.2182H650.0546V208H603.5818Z', 'fill': P['c06']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,303.0247,23.096116)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H590204V764771H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M600.7454 265.6H647.4364V205.1636H600.7454Z', 'fill': P['c06']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,301.59846,24.412659)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H592975V767542H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M598.1272 262.7636H644.6V202.5454H598.1272Z', 'fill': P['c06']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,300.2819,25.838929)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H590204V764771H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M595.2909 260.1454H641.9818V199.7091H595.2909Z', 'fill': P['c06']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,298.85566,27.155488)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H592974V767542H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M605.5454 187.2728H652.2364V126.8364H605.5454Z', 'fill': P['c08']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,304.0121,63.79911)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H592975V767542H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M602.9272 184.4364H649.4V124.2182H602.9272Z', 'fill': P['c08']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,302.69554,65.22538)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H590204V764771H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M600.0909 181.8182H646.7818V121.3818H600.0909Z', 'fill': P['c08']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,301.26933,66.54192)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H592974V767542H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M597.4727 178.9818H643.9454V118.5454H597.4727Z', 'fill': P['c08']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,299.95277,67.9682)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H590203V767542H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M595.2909 177.4546H641.9818V117.2364H595.2909Z', 'fill': P['c08']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,298.85566,68.736148)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H592974V764771H0Z'})
    x115 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 302.15425 240.48978)', 'font-size': '48', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x115, 't0037', x='0', y='-1420', n=-1)
    S(x115, 't0038', x='22.20625', y='-1420.7105', n=-1)
    x116 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 304.6684 240.48978)', 'font-size': '48', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x116, 't0039', x='0 24.0624 63.004804 78.475208 98.5056', y='-1420', n=5)
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M607.0727 104.3636H653.5454V43.92724H607.0727Z', 'fill': P['c10']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,304.78007,105.48959)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H590203V767542H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M604.2364 101.5272H650.9272V41.30906H604.2364Z', 'fill': P['c10']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,303.35386,106.91586)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H592974V764771H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M601.6182 98.90906H648.091V38.47276H601.6182Z', 'fill': P['c10']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,302.03733,108.23239)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H590204V767541H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M598.7818 96.07275H645.4728V35.63638H598.7818Z', 'fill': P['c10']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,300.61106,109.658618)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H592975V767542H0Z'})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M595.9454 93.23638H642.6364V33.01819H595.9454Z', 'fill': P['c10']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,299.18476,111.08487)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 0H592975V764771H0Z'})
    x117 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 304.2006 283.4967)', 'font-size': '48', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x117, 't0040', x='0', y='-1420', n=-1)
    S(x117, 't0041', x='22.20625', y='-1420.7105', n=-1)
    x118 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 306.7148 283.4967)', 'font-size': '48', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x118, 't0042', x='0 24.0624 59.596807 83.083209', y='-1420', n=4)
    g119 = E(g50, 'g', {'clip-path': 'url(#clip_44)'})
    g120 = E(g119, 'g', {'clip-path': 'url(#clip_45)'})
    g121 = E(g120, 'g', {'mask': 'url(#mask_46)'})
    g122 = E(g121, 'g', {'transform': 'matrix(.10971167,0,0,.10971167,347.30253,68.13275)'})
    E(g122, 'image', {'id': 'image_48', 'width': '306', 'height': '278', 'xlink:href': IMG('img_3a0bd6d8fc.png')})
    g123 = E(g120, 'g', {'mask': 'url(#mask_49)'})
    g124 = E(g123, 'g', {'transform': 'matrix(.109711658,0,0,.10971168,347.9608,75.92229)'})
    E(g124, 'image', {'id': 'image_51', 'width': '260', 'height': '163', 'xlink:href': IMG('img_166a9391c9.jpg')})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M696.6364 173.6364H750.5272V125.8546H696.6364Z', 'fill': P['c16']})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,349.81675,70.65611)', 'stroke-width': '31750', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c17'], 'd': 'M0 0H684414V606829H0Z'})
    x125 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 353.3967 241.03833)', 'font-size': '55', 'font-family': F['f09']})
    S(x125, 't0043', x='0 25.778502 53.262 69.8555 98.493999 120.2575', y='-1420', n=6)
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M655.4253 229.8353 693.8488 153.5983 691.6163 152.4731 653.1928 228.7102ZM695.5186 155.8398 695.5454 147.4546 688.8212 152.4643Z', 'fill': P['c04']})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M648.8546 146.2046H690.8228V148.7046H648.8546ZM689.5728 143.7046 697.0728 147.4547 689.5727 151.2046Z', 'fill': P['c04']})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M656.0615 75.51144 691.9098 141.3676 689.714 142.5628 653.8657 76.70669ZM693.5079 139.0744 693.8 147.4546 686.9206 142.6602Z', 'fill': P['c04']})
    x126 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 302.80763 198.36049)', 'font-size': '46', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x126, 't0044', x='0', y='-1420', n=-1)
    S(x126, 't0045', x='21.106249', y='-1420.6646', n=-1)
    x127 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 305.19615 198.36049)', 'font-size': '46', 'font-family': F['f06'], 'font-weight': 'bold'})
    S(x127, 't0046', x='0 22.917202 60.140405 83.0576', y='-1420', n=4)
    g128 = E(g50, 'g', {'clip-path': 'url(#clip_52)'})
    g129 = E(g128, 'g', {'clip-path': 'url(#clip_53)'})
    g130 = E(g129, 'g', {'mask': 'url(#mask_54)'})
    g131 = E(g130, 'g', {'transform': 'matrix(.10971171,0,0,.10971167,402.26808,40.04657)'})
    E(g131, 'image', {'id': 'image_56', 'width': '459', 'height': '814', 'xlink:href': IMG('img_4dd0a5628a.png')})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M806.1636 220.1093C806.1636 225.1701 810.2662 229.2728 815.3271 229.2728H882.5275C887.5883 229.2728 891.6909 225.1701 891.6909 220.1093V75.45439C891.6909 70.39356 887.5883 66.29094 882.5275 66.29094H815.3271C810.2662 66.29094 806.1636 70.39356 806.1636 75.45439Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g50, 'path', {'transform': 'matrix(.000039594104,0,0,.000039594104,404.89195,42.67962)', 'stroke-width': '31750', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c07'], 'd': 'M0 116375.8C0 52103.22 52103.23 0 116375.8 0H969821.1C1034094 0 1086197 52103.22 1086197 116375.8V1953493C1086197 2017766 1034094 2069869 969821.1 2069869H116375.8C52103.23 2069869 0 2017766 0 1953493Z'})
    x132 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 415.75895 210.97736)', 'font-size': '64', 'font-family': F['f10'], 'font-weight': 'bold'})
    S(x132, 't0047', x='0 46.406404 85.3888 124.3712 142.1056 181.088', y='-1420', n=6)
    x133 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 410.10194 219.42514)', 'font-size': '64', 'font-family': F['f10'], 'font-weight': 'bold'})
    S(x133, 't0048', x='0 46.406404 81.93281 117.45921 156.4416 177.632 213.1584 248.6848 284.21119', y='-1420', n=9)
    x134 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 409.88069 227.87296)', 'font-size': '64', 'font-family': F['f10'], 'font-weight': 'bold'})
    S(x134, 't0049', x='0 46.406404 64.14081 99.66721 135.19362 170.72002 188.45442 209.64482 227.37923 262.9056', y='-1420', n=10)
    x135 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 412.23704 244.76854)', 'font-size': '52', 'font-family': F['f11']})
    S(x135, 't0050', x='0 21.7724 33.8208 61.3132 87.0896 112.294 130.6344 142.6828 164.4552 189.65959 213.148 238.9244', y='-1420', n=12)
    x136 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 413.27409 252.33863)', 'font-size': '52', 'font-family': F['f11']})
    S(x136, 't0051', x='0 24.0604 51.552804 79.045207 106.537609 122.590007 134.63842 156.41082 183.90322 208.53562 220.58402', y='-1420', n=11)
    x137 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 413.61988 259.90876)', 'font-size': '52', 'font-family': F['f11']})
    S(x137, 't0052', x='0 27.4976 39.5512 65.9048', y='-1420', n=4)
    x138 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 422.1682 259.90876)', 'font-size': '52', 'font-family': F['f11']})
    S(x138, 't0053', x='0 28.0748', y='-1420', n=2)
    x139 = E(g50, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.109711658 0 -0 .109711658 427.00813 259.90876)', 'font-size': '52', 'font-family': F['f11']})
    S(x139, 't0054', x='0 12.032801 39.5096 64.1264 76.1592 93.912', y='-1420', n=6)
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M752.2727 148.6046H799.9136V151.1046H752.2727ZM798.6636 146.1046 806.1636 149.8547 798.6636 153.6046Z', 'fill': P['c04']})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M528.8714 149.8491 591.8987 213.6923 590.1196 215.4486 527.0923 151.6054ZM592.7996 211.0463 595.4 219.0182 587.4623 216.3154Z', 'fill': P['c04']})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M527.3272 149.7954H590.241V147.2954H527.3272ZM588.9909 152.2954 596.4909 148.5454 588.9909 144.7954Z', 'fill': P['c04']})
    E(g50, 'path', {'transform': 'matrix(.5028451,0,0,-.5028451,-.48345948,157.96833)', 'd': 'M530.9476 148.6381 591.1392 67.90325 589.1349 66.40897 528.9433 147.1438ZM592.3963 70.39969 593.8727 62.14544 586.3835 65.91684Z', 'fill': P['c04']})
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
