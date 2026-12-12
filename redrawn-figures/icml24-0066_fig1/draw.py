"""Dựng lại hình icml24-0066_fig1 dưới dạng SVG có thể chỉnh sửa.

Robust Optimization in Protein Fitness Landscapes Using Reinforcement Learning in Latent Space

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
    'width': '211.68003',
    'height': '112.79999',
    'viewBox': '0 0 211.68003 112.79999',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#5e5e5e',
    'c03': '#000000',
    'c04': '#fad5d5',
    'c05': '#87f1b9',
    'c06': '#57d6ed',
    'c07': '#7bd3ea',
    'c08': '#ebebeb',
    'c09': '#d5d5d5',
    'c10': '#f6f7be',
}
P = PALETTE

FONTS = {
    'f01': "HelveticaNeue-Medium, HelveticaNeue, 'Helvetica Neue', Helvetica, Arial, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAB+HelveticaNeue-Medium, Helvetica, Arial, sans-serif
    'f02': "STIXGeneral, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: STIXGeneral, sans-serif
    'f03': "HelveticaNeue, 'Helvetica Neue', Helvetica, Arial, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAE+HelveticaNeue, Helvetica, Arial, sans-serif
    'f04': "HelveticaNeue, 'Helvetica Neue', Helvetica, Arial, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAG+HelveticaNeue, Helvetica, Arial, sans-serif
    'f05': "Helvetica, Arial, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAL+Helvetica, Helvetica, Arial, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Policy',
    't0002': ' ',
    't0003': 'π',
    't0004': 'Sequence',
    't0005': 'State ',
    't0006': ' ',
    't0007': ' ',
    't0008': '(Latent vector)',
    't0009': 's',
    't0010': 't',
    't0011': 'Action ',
    't0012': ' ',
    't0013': '(Perturbation)',
    't0014': 'a',
    't0015': 't',
    't0016': 'Encoder',
    't0017': 'Decoder',
    't0018': 'Constrained ',
    't0019': 'Decoding',
    't0020': 'Collect trajectories  ',
    't0021': '𝒯',
    't0022': 's',
    't0023': 't',
    't0024': '+',
    't0025': '1',
    't0026': '=',
    't0027': 's',
    't0028': 't',
    't0029': '+',
    't0030': 'a',
    't0031': 't',
    't0032': 'x',
    't0033': 't',
    't0034': '+',
    't0035': '1',
    't0036': 'Frontier Buffer',
    't0037': 'Initial sequence ',
    't0038': ' ',
    't0039': 'x',
    't0040': '0',
    't0041': '𝒯',
    't0042': 'Oracle evaluation',
    't0043': 'Oracle',
    't0044': 'Reward',
    't0045': ' ',
    't0046': ' modeling',
    't0047': '𝒯',
    't0048': '′',
    't0049': ' ',
    't0050': 'Policy training',
    't0051': 'Bu',
    't0052': 'ﬀ',
    't0053': 'er update',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-317.4,726)', 'd': 'M317.4 613.2H529.08V726H317.4Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M260.0928 364.4392H1241.441V882.7345H260.0928Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M0 0H1920V1080H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M430.3559 632.1994H559.6756V732.1994H430.3559Z'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M487.1351 656.5699H504.6213V671.65469H487.1351Z'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M0 0H1920V1080H0Z'})
    g8 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g8, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M375.564 718.7803H392.77555V740.7589H375.564Z'})
    g9 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g9, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M0 0H1920V1080H0Z'})
    g10 = E(g1, 'clipPath', {'id': 'clip_9'})
    E(g10, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M667.0459 718.7803H687.7436V740.7275H667.0459Z'})
    g11 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g11, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M0 0H1920V1080H0Z'})
    g12 = E(g1, 'clipPath', {'id': 'clip_11'})
    E(g12, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M303.5604 438.7429H372.8063V588.2429H303.5604Z'})
    g13 = E(g1, 'clipPath', {'id': 'clip_12'})
    E(g13, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M0 0H1920V1080H0Z'})
    g14 = E(g1, 'clipPath', {'id': 'clip_13'})
    E(g14, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M610.5197 438.7429H679.5197V588.2429H610.5197Z'})
    g15 = E(g1, 'clipPath', {'id': 'clip_14'})
    E(g15, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M0 0H1920V1080H0Z'})
    g16 = E(g1, 'clipPath', {'id': 'clip_15'})
    E(g16, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M503.9834 421.8311H597.2254V605.1714H503.9834Z'})
    g17 = E(g1, 'clipPath', {'id': 'clip_16'})
    E(g17, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M0 0H1920V1080H0Z'})
    g18 = E(g1, 'clipPath', {'id': 'clip_17'})
    E(g18, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M611.6063 378.3142H640.8289V402.05757H611.6063Z'})
    g19 = E(g1, 'clipPath', {'id': 'clip_18'})
    E(g19, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M687.2046 471.882H845.2294V498.12837H687.2046Z'})
    g20 = E(g1, 'clipPath', {'id': 'clip_19'})
    E(g20, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M414.2912 471.882H458.7495V494.76063H414.2912Z'})
    g21 = E(g1, 'clipPath', {'id': 'clip_20'})
    E(g21, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M0 0H1920V1080H0Z'})
    g22 = E(g1, 'clipPath', {'id': 'clip_21'})
    E(g22, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M591.806 798.9376H832.7858V876.3117H591.806Z'})
    g23 = E(g1, 'clipPath', {'id': 'clip_22'})
    E(g23, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M0 0H1920V1080H0Z'})
    g24 = E(g1, 'clipPath', {'id': 'clip_23'})
    E(g24, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M547.1076 838.9952H571.83279V861.0093H547.1076Z'})
    g25 = E(g1, 'clipPath', {'id': 'clip_24'})
    E(g25, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M0 0H1920V1080H0Z'})
    g26 = E(g1, 'clipPath', {'id': 'clip_25'})
    E(g26, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M959.8281 477.2479H1024.828V633.1238H959.8281Z'})
    g27 = E(g1, 'clipPath', {'id': 'clip_26'})
    E(g27, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M0 0H1920V1080H0Z'})
    g28 = E(g1, 'clipPath', {'id': 'clip_27'})
    E(g28, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M1034.266 477.8444H1110.64V632.625H1034.266Z'})
    g29 = E(g1, 'clipPath', {'id': 'clip_28'})
    E(g29, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M0 0H1920V1080H0Z'})
    g30 = E(root, 'g', {'clip-path': 'url(#clip_1)'})
    g31 = E(g30, 'g', {'clip-path': 'url(#clip_2)'})
    g32 = E(g31, 'g', {'clip-path': 'url(#clip_3)'})
    E(g32, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M0 0H1920V1080H0Z', 'fill': P['c01']})
    E(g32, 'path', {'transform': 'matrix(.2146,0,0,.2146,50.90705,24.716309)', 'stroke-width': '4', 'stroke-linecap': 'butt', 'stroke-dasharray': '4,4', 'stroke-miterlimit': '4', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 25.5V23.5 0H696.8V157.8'})
    E(g32, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M486.6 749 495 732.2 503.4 749Z', 'fill': P['c02']})
    E(g32, 'path', {'transform': 'matrix(.2146,0,0,.2146,145.34822,71.34145)', 'stroke-width': '2', 'stroke-linecap': 'butt', 'stroke-miterlimit': '4', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 204.633 .00001825201 205.633 .0000183412'})
    E(g32, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M1139.713 550.4347 1149.313 555.2347 1139.713 560.0347Z'})
    E(g32, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M435.0157 632.1994H555.0157V732.1994H435.0157Z'})
    g33 = E(g31, 'g', {'clip-path': 'url(#clip_4)'})
    x34 = E(g33, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 42.44703 43.045839)', 'font-size': '28', 'font-family': F['f01'], 'font-weight': '700'})
    S(x34, 't0001', x='0 18.676003 35.280008 42.028009 48.77601 64.34401', y='0', n=6)
    x35 = E(g33, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 42.44703 43.045839)', 'font-size': '28', 'font-family': F['f01'], 'font-weight': '700'})
    S(x35, 't0002', x='78.876', y='0', n=1)
    g36 = E(g31, 'g', {'clip-path': 'url(#clip_5)'})
    x37 = E(g36, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 49.081346 56.541154)', 'font-size': '33.82243', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x37, 't0003', x='0', y='-32.97708', n=1)
    g38 = E(g31, 'g', {'clip-path': 'url(#clip_6)'})
    x39 = E(g38, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 26.14904 77.05569)', 'font-size': '26', 'font-family': F['f03']})
    S(x39, 't0004', x='0 16.848 30.81 46.228 60.684003 74.646 89.102008 103.064', y='0', n=8)
    x40 = E(g38, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 10.4938969 34.506975)', 'font-size': '26', 'font-family': F['f03']})
    S(x40, 't0005', x='0 16.848 25.038 39 47.190004 61.152', y='0', n=6)
    x41 = E(g38, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 10.4938969 34.506975)', 'font-size': '26', 'font-family': F['f03']})
    S(x41, 't0006', x='85.69269', y='0', n=1)
    x42 = E(g38, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 10.4938969 34.506975)', 'font-size': '26', 'font-family': F['f04']})
    S(x42, 't0007', x='92.92069', y='0', n=1)
    x43 = E(g38, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 1.8117027 40.18573)', 'font-size': '26', 'font-family': F['f03']})
    S(x43, 't0008', x='0 6.734 21.190003 35.152 43.342004 57.304 71.76 79.950008 87.17801 100.17801 114.14001 128.102 136.292 151.216 159.87401', y='0', n=15)
    g44 = E(g31, 'g', {'clip-path': 'url(#clip_7)'})
    x45 = E(g44, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 25.168251 40.92328)', 'font-size': '31.40654', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x45, 't0009', x='0', y='-29.8989', n=1)
    x46 = E(g44, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 25.168251 44.293199)', 'font-size': '22.29864', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x46, 't0010', x='11.11367', y='-37.75053', n=1)
    g47 = E(g31, 'g', {'clip-path': 'url(#clip_8)'})
    x48 = E(g47, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 70.24938 34.506975)', 'font-size': '26', 'font-family': F['f03']})
    S(x48, 't0011', x='0 16.848 30.81 39 44.772 59.696 74.152', y='0', n=7)
    x49 = E(g47, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 70.24938 34.506975)', 'font-size': '26', 'font-family': F['f04']})
    S(x49, 't0012', x='102.2102', y='0', n=1)
    x50 = E(g47, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 64.37451 40.18573)', 'font-size': '26', 'font-family': F['f03']})
    S(x50, 't0013', x='0 6.734 23.582 37.544 46.202 54.392 68.848 77.506 92.923999 106.885997 115.076 120.848 135.772 150.228', y='0', n=14)
    g51 = E(g31, 'g', {'clip-path': 'url(#clip_9)'})
    x52 = E(g51, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 87.71353 40.92328)', 'font-size': '31.40654', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x52, 't0014', x='0', y='-29.8989', n=1)
    x53 = E(g51, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 87.71353 44.293199)', 'font-size': '22.29864', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x53, 't0015', x='14.6312', y='-37.75053', n=1)
    g54 = E(g31, 'g', {'clip-path': 'url(#clip_10)'})
    E(g54, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M303.5604 459.3108 372.8063 438.7429V588.2429L303.5604 567.6633V459.3108ZM303.5604 459.3108', 'fill': P['c04'], 'fill-opacity': '.8665'})
    E(g54, 'path', {'transform': 'matrix(0,-.2146,.2146,0,9.824112,96.34059)', 'stroke-width': '3', 'stroke-linecap': 'butt', 'stroke-miterlimit': '4', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M20.56793 0 0 69.24582H149.5L128.9204 0H20.56793ZM20.56793 0'})
    g55 = E(g31, 'g', {'clip-path': 'url(#clip_11)'})
    x56 = E(g55, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 -.2146 .2146 0 19.93435 91.932277)', 'font-size': '28', 'font-family': F['f01'], 'font-weight': '700'})
    S(x56, 't0016', x='0 17.640002 33.712 49.280004 65.884 82.992008 98.560009', y='0', n=7)
    g57 = E(g31, 'g', {'clip-path': 'url(#clip_12)'})
    E(g57, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M679.5197 567.6749 610.5197 588.2429V438.7429L679.5197 459.3225V567.6749ZM679.5197 567.6749', 'fill': P['c04'], 'fill-opacity': '.8665'})
    E(g57, 'path', {'transform': 'matrix(0,.2146,-.2146,-0,90.50499,64.25788)', 'stroke-width': '3', 'stroke-linecap': 'butt', 'stroke-miterlimit': '4', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M20.56793 0 0 69H149.5L128.9204 0H20.56793ZM20.56793 0'})
    g58 = E(g31, 'g', {'clip-path': 'url(#clip_13)'})
    x59 = E(g58, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .2146 -.2146 -0 79.750949 68.44388)', 'font-size': '28', 'font-family': F['f01'], 'font-weight': '700'})
    S(x59, 't0017', x='0 20.216002 35.784006 51.352006 67.95601 85.06401 100.63201', y='0', n=7)
    g60 = E(g31, 'g', {'clip-path': 'url(#clip_14)'})
    E(g60, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M526.9134 602.8393H574.2955C581.0242 602.8393 585.0615 602.8393 587.753 601.7157 591.6331 600.3034 594.6895 597.247 596.1018 593.3669 597.2254 590.6754 597.2254 586.6381 597.2254 579.9093V447.0764C597.2254 440.3476 597.2254 436.3103 596.1018 433.6188 594.6895 429.7388 591.6331 426.6823 587.753 425.2701 585.0615 424.1464 581.0242 424.1464 574.2955 424.1464H526.9134C520.1846 424.1464 516.1474 424.1464 513.4558 425.2701 509.5758 426.6823 506.5193 429.7388 505.1071 433.6188 503.9834 436.3103 503.9834 440.3476 503.9834 447.0764V579.9093C503.9834 586.6381 503.9834 590.6754 505.1071 593.3669 506.5193 597.247 509.5758 600.3034 513.4558 601.7157 516.1474 602.8393 520.1846 602.8393 526.9134 602.8393ZM526.9134 602.8393', 'fill': P['c05']})
    E(g60, 'path', {'transform': 'matrix(.2146,0,0,.2146,52.834894,61.125505)', 'stroke-width': '3', 'stroke-linecap': 'butt', 'stroke-miterlimit': '4', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M22.92998 0H70.31202C77.04081 0 81.07808 0 83.76959 1.123671 87.64964 2.535893 90.7061 5.592357 92.11833 9.472407 93.242 12.16392 93.242 16.20119 93.242 22.92998V155.7629C93.242 162.4917 93.242 166.529 92.11833 169.2205 90.7061 173.1005 87.64964 176.157 83.76959 177.5692 81.07808 178.6929 77.04081 178.6929 70.31202 178.6929H22.92998C16.20119 178.6929 12.16392 178.6929 9.472407 177.5692 5.592357 176.157 2.535893 173.1005 1.123671 169.2205 0 166.529 0 162.4917 0 155.7629V22.92998C0 16.20119 0 12.16392 1.123671 9.472407 2.535893 5.592357 5.592357 2.535893 9.472407 1.123671 12.16392 0 16.20119 0 22.92998 0ZM22.92998 0'})
    g61 = E(g31, 'g', {'clip-path': 'url(#clip_15)'})
    x62 = E(g61, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .2146 -.2146 -0 66.57601 63.380716)', 'font-size': '28', 'font-family': F['f01'], 'font-weight': '700'})
    S(x62, 't0018', x='0 20.216002 36.820005 52.892007 67.42401 76.74801 86.60401 102.17201 108.92001 124.99201 140.56002 157.66802', y='10.61215', n=12)
    x63 = E(g61, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .2146 -.2146 -0 59.27961 66.93987)', 'font-size': '28', 'font-family': F['f01'], 'font-weight': '700'})
    S(x63, 't0019', x='0 20.216002 35.784006 51.352006 67.95601 85.06401 91.81201 107.88401', y='10.61215', n=8)
    g64 = E(g31, 'g', {'clip-path': 'url(#clip_16)'})
    E(g64, 'path', {'transform': 'matrix(.2146,0,0,.2146,25.007065,80.29923)', 'stroke-width': '3', 'stroke-linecap': 'butt', 'stroke-miterlimit': '4', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M128.173 0H13.2 11.7'})
    E(g64, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M387.5104 520.0929 374.3104 513.4929 387.5104 506.8929Z'})
    E(g64, 'path', {'transform': 'matrix(.2146,0,0,.2146,3.8667298,44.094697)', 'stroke-width': '3', 'stroke-linecap': 'butt', 'stroke-miterlimit': '4', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M26.2 168.7H0V0H146 147.5'})
    E(g64, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M421.8 675.6 435 682.2 421.8 688.8Z'})
    E(g64, 'path', {'transform': 'matrix(.2146,0,0,.2146,63.78305,44.094697)', 'stroke-width': '3', 'stroke-linecap': 'butt', 'stroke-miterlimit': '4', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H167.9V168.7H139.2 137.7'})
    E(g64, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M694.2 520.1 681 513.5 694.2 506.9Z'})
    x65 = E(g64, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 19.953148 109.1997)', 'font-size': '28', 'font-family': F['f01'], 'font-weight': '700'})
    S(x65, 't0020', x='0 20.216002 36.820005 43.568006 50.316007 65.88401 81.45201 90.77601 98.56001 107.88401 117.74001 133.30802 140.05602 155.62403 171.19203 180.51604 197.12004 206.97605 213.72405 229.29206 243.82405 251.60805', y='0', n=22)
    g66 = E(g31, 'g', {'clip-path': 'url(#clip_17)'})
    x67 = E(g66, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 75.61867 116.27658)', 'font-size': '33.82243', 'font-family': F['f02']})
    S(x67, 't0021', x='0', y='-32.97708', n=1)
    g68 = E(g31, 'g', {'clip-path': 'url(#clip_18)'})
    x69 = E(g68, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 92.04506 93.919)', 'font-size': '31.77103', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x69, 't0022', x='0', y='-30.72243', n=1)
    x70 = E(g68, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 92.04506 97.328029)', 'font-size': '22.55743', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x70, 't0023', x='11.24265', y='-38.66519', n=1)
    x71 = E(g68, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 92.04506 97.328029)', 'font-size': '22.55743', 'font-family': F['f02']})
    S(x71, 't0024', x='17.51361', y='-38.66519', n=1)
    x72 = E(g68, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 92.04506 97.328029)', 'font-size': '22.55743', 'font-family': F['f02']})
    S(x72, 't0025', x='32.96545', y='-38.66519', n=1)
    x73 = E(g68, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 92.04506 93.919)', 'font-size': '31.77103', 'font-family': F['f02']})
    S(x73, 't0026', x='53.06945', y='-30.72243', n=1)
    x74 = E(g68, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 92.04506 93.919)', 'font-size': '31.77103', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x74, 't0027', x='83.65789', y='-30.72243', n=1)
    x75 = E(g68, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 92.04506 97.328029)', 'font-size': '22.55743', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x75, 't0028', x='94.90054', y='-38.66519', n=1)
    x76 = E(g68, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 92.04506 93.919)', 'font-size': '31.77103', 'font-family': F['f02']})
    S(x76, 't0029', x='108.2317', y='-30.72243', n=1)
    x77 = E(g68, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 92.04506 93.919)', 'font-size': '31.77103', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x77, 't0030', x='137.0551', y='-30.72243', n=1)
    x78 = E(g68, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 92.04506 97.328029)', 'font-size': '22.55743', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x78, 't0031', x='151.8561', y='-38.66519', n=1)
    g79 = E(g31, 'g', {'clip-path': 'url(#clip_19)'})
    x80 = E(g79, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 33.771028 93.919)', 'font-size': '31.77103', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x80, 't0032', x='0', y='-30.72243', n=1)
    x81 = E(g79, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 33.771028 97.328029)', 'font-size': '22.55743', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x81, 't0033', x='12.99005', y='-38.66519', n=1)
    x82 = E(g79, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 33.771028 97.328029)', 'font-size': '22.55743', 'font-family': F['f02']})
    S(x82, 't0034', x='19.26102', y='-38.66519', n=1)
    x83 = E(g79, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 33.771028 97.328029)', 'font-size': '22.55743', 'font-family': F['f02']})
    S(x83, 't0035', x='34.71286', y='-38.66519', n=1)
    g84 = E(g31, 'g', {'clip-path': 'url(#clip_20)'})
    E(g84, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M616.9468 876.3117H807.6306C814.3593 876.3117 818.3966 876.3117 821.0881 875.1881 824.9682 873.7758 828.0246 870.7194 829.4369 866.8393 830.5605 864.1478 830.5605 860.1105 830.5605 853.3818V821.8676C830.5605 815.1388 830.5605 811.1016 829.4369 808.41 828.0246 804.53 824.9682 801.4735 821.0881 800.0613 818.3966 798.9376 814.3593 798.9376 807.6306 798.9376H616.9468C610.218 798.9376 606.1807 798.9376 603.4892 800.0613 599.6091 801.4735 596.5527 804.53 595.1405 808.41 594.0168 811.1016 594.0168 815.1388 594.0168 821.8676V853.3818C594.0168 860.1105 594.0168 864.1478 595.1405 866.8393 596.5527 870.7194 599.6091 873.7758 603.4892 875.1881 606.1807 876.3117 610.218 876.3117 616.9468 876.3117ZM616.9468 876.3117', 'fill': P['c06'], 'fill-opacity': '.6'})
    E(g84, 'path', {'transform': 'matrix(.2146,0,0,.2146,72.15605,2.438324)', 'stroke-width': '4', 'stroke-linecap': 'butt', 'stroke-dasharray': '8,8', 'stroke-miterlimit': '4', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M22.92998 0H213.6138C220.3426 0 224.3798 0 227.0713 1.123671 230.9514 2.535893 234.0079 5.592357 235.4201 9.472407 236.5437 12.16392 236.5437 16.20119 236.5437 22.92998V54.44413C236.5437 61.17292 236.5437 65.21019 235.4201 67.9017 234.0079 71.78175 230.9514 74.83821 227.0713 76.25044 224.3798 77.37411 220.3426 77.37411 213.6138 77.37411H22.92998C16.20119 77.37411 12.16392 77.37411 9.472407 76.25044 5.592357 74.83821 2.535893 71.78175 1.123671 67.9017 0 65.21019 0 61.17292 0 54.44413V22.92998C0 16.20119 0 12.16392 1.123671 9.472407 2.535893 5.592357 5.592357 2.535893 9.472407 1.123671 12.16392 0 16.20119 0 22.92998 0ZM22.92998 0'})
    g85 = E(g31, 'g', {'clip-path': 'url(#clip_21)'})
    x86 = E(g85, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 77.55348 12.831863)', 'font-size': '28', 'font-family': F['f01'], 'font-weight': '700'})
    S(x86, 't0036', x='0 16.604002 25.956004 42.560007 58.632005 67.956 74.704 90.272 100.128009 107.91201 127.62401 143.69602 152.01203 160.83203 176.40004', y='0', n=15)
    g87 = E(g31, 'g', {'clip-path': 'url(#clip_22)'})
    x88 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 21.863862 8.694489)', 'font-size': '26', 'font-family': F['f03']})
    S(x88, 't0037', x='0 6.734 21.190003 26.962002 35.152 40.924 54.886 60.658 67.886 80.886 94.848 110.266 124.722 138.684 153.14002 167.10202 181.06403', y='0', n=17)
    x89 = E(g87, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 21.863862 8.694489)', 'font-size': '26', 'font-family': F['f03']})
    S(x89, 't0038', x='212.7044', y='0', n=1)
    g90 = E(g31, 'g', {'clip-path': 'url(#clip_23)'})
    x91 = E(g90, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 62.27133 15.110809)', 'font-size': '31.40654', 'font-family': F['f02'], 'font-style': 'italic'})
    S(x91, 't0039', x='0', y='-29.8989', n=1)
    x92 = E(g90, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 62.27133 18.480713)', 'font-size': '22.29864', 'font-family': F['f02']})
    S(x92, 't0040', x='13.26306', y='-37.75053', n=1)
    g93 = E(g31, 'g', {'clip-path': 'url(#clip_24)'})
    E(g93, 'path', {'transform': 'matrix(.2146,0,0,.2146,39.618516,11.521774)', 'stroke-width': '3', 'stroke-linecap': 'butt', 'stroke-miterlimit': '4', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M1.288548 60.14799 1.444975 58.65617C10.28419 27.25088 59.67514 7.69897 149.6179 0'})
    E(g93, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M437.2782 776.0165 442.4657 762.2002 450.4063 774.64Z'})
    E(g93, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M782.3854 551.8744V532.6465L826.0373 569.2859 782.3854 605.9252V586.6973H746.6632V551.8744Z', 'fill': P['c02']})
    E(g93, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M882.6943 612.1492H902.1712C911.0907 612.1492 916.4424 612.1492 920.0103 610.6597 925.1536 608.7877 929.2052 604.7361 931.0772 599.5928 932.5667 596.025 932.5667 590.6732 932.5667 581.7537V528.7157C932.5667 519.7962 932.5667 514.4444 931.0772 510.8766 929.2052 505.7333 925.1536 501.6817 920.0103 499.8097 916.4424 498.3202 911.0907 498.3202 902.1712 498.3202H882.6943C873.7747 498.3202 868.423 498.3202 864.8552 499.8097 859.7118 501.6817 855.6602 505.7333 853.7882 510.8766 852.2987 514.4444 852.2987 519.7962 852.2987 528.7157V581.7537C852.2987 590.6732 852.2987 596.025 853.7882 599.5928 855.6602 604.7361 859.7118 608.7877 864.8552 610.6597 868.423 612.1492 873.7747 612.1492 882.6943 612.1492ZM882.6943 612.1492', 'fill': P['c08']})
    E(g93, 'path', {'transform': 'matrix(.2146,0,0,.2146,127.58336,59.12761)', 'stroke-width': '5', 'stroke-linecap': 'butt', 'stroke-dasharray': '5,5', 'stroke-miterlimit': '4', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M30.39555 0H49.87246C58.79201 0 64.14374 0 67.71156 1.489517 72.85488 3.361533 76.90647 7.413125 78.77849 12.55645 80.26801 16.12427 80.26801 21.476 80.26801 30.39555V83.43351C80.26801 92.35306 80.26801 97.70479 78.77849 101.2726 76.90647 106.4159 72.85488 110.4675 67.71156 112.3395 64.14374 113.8291 58.79201 113.8291 49.87246 113.8291H30.39555C21.476 113.8291 16.12427 113.8291 12.55645 112.3395 7.413125 110.4675 3.361533 106.4159 1.489517 101.2726 0 97.70479 0 92.35306 0 83.43351V30.39555C0 21.476 0 16.12427 1.489517 12.55645 3.361533 7.413125 7.413125 3.361533 12.55645 1.489517 16.12427 0 21.476 0 30.39555 0ZM30.39555 0'})
    x94 = E(g93, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 125.629367 71.585239)', 'font-size': '41', 'font-family': F['f02']})
    S(x94, 't0041', x='0', y='-39.97525', n=1)
    x95 = E(g93, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 143.42513 108.70595)', 'font-size': '28', 'font-family': F['f01'], 'font-weight': '700'})
    S(x95, 't0042', x='0 21.28 31.136002 46.704004 62.272005 69.020008 84.588008 92.37201 107.94001 122.472019 138.04003 144.78803 160.86003 176.42804 185.75205 192.50005 209.10405', y='0', n=17)
    E(g93, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M1024.828 613.7427V496.7266C1024.828 491.8871 1024.828 488.9833 1024.02 487.0475 1023.004 484.2569 1020.806 482.0586 1018.015 481.0429 1016.079 480.2347 1013.176 480.2347 1008.336 480.2347H976.3201C971.4805 480.2347 968.5768 480.2347 966.641 481.0429 963.8503 482.0586 961.652 484.2569 960.6363 487.0475 959.8281 488.9833 959.8281 491.8871 959.8281 496.7266V613.7427C959.8281 618.5823 959.8281 621.486 960.6363 623.4218 961.652 626.2125 963.8503 628.4108 966.641 629.4265 968.5768 630.2347 971.4805 630.2347 976.3201 630.2347H1008.336C1013.176 630.2347 1016.079 630.2347 1018.015 629.4265 1020.806 628.4108 1023.004 626.2125 1024.02 623.4218 1024.828 621.486 1024.828 618.5823 1024.828 613.7427ZM1024.828 613.7427'})
    E(g93, 'path', {'transform': 'matrix(-.00000021459999,.2146,-.2146,-.00000021459999,164.60814,55.246446)', 'stroke-width': '2', 'stroke-linecap': 'butt', 'stroke-miterlimit': '4', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M16.49194 0H133.5081C138.3476 0 141.2513 0 143.1872 .8081786 145.9778 1.823893 148.1761 4.022196 149.1918 6.812847 150 8.748666 150 11.6524 150 16.49194V48.50806C150 53.3476 150 56.25133 149.1918 58.18715 148.1761 60.9778 145.9778 63.17611 143.1872 64.19182 141.2513 65 138.3476 65 133.5081 65H16.49194C11.6524 65 8.748666 65 6.812847 64.19182 4.022196 63.17611 1.823893 60.9778 .8081786 58.18715 0 56.25133 0 53.3476 0 48.50806V16.49194C0 11.6524 0 8.748666 .8081786 6.812847 1.823893 4.022196 4.022196 1.823893 6.812847 .8081786 8.748666 0 11.6524 0 16.49194 0ZM16.49194 0'})
    g96 = E(g31, 'g', {'clip-path': 'url(#clip_25)'})
    x97 = E(g96, 'text', {'fill': P['c01'], 'xml:space': 'preserve', 'transform': 'matrix(0 .2146 -.2146 -0 155.57094 62.27565)', 'font-size': '28', 'font-family': F['f01'], 'font-weight': '700'})
    S(x97, 't0043', x='0 21.28 31.136002 46.704004 62.272005 69.020008', y='0', n=6)
    g98 = E(g31, 'g', {'clip-path': 'url(#clip_26)'})
    E(g98, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M1110.64 614.2454V496.2239C1110.64 491.5319 1110.64 488.7167 1109.857 486.8399 1108.872 484.1343 1106.741 482.003 1104.035 481.0182 1102.158 480.2347 1099.343 480.2347 1094.651 480.2347H1050.255C1045.563 480.2347 1042.748 480.2347 1040.871 481.0182 1038.166 482.003 1036.034 484.1343 1035.05 486.8399 1034.266 488.7167 1034.266 491.5319 1034.266 496.2239V614.2454C1034.266 618.9375 1034.266 621.7527 1035.05 623.6295 1036.034 626.3351 1038.166 628.4664 1040.871 629.4511 1042.748 630.2347 1045.563 630.2347 1050.255 630.2347H1094.651C1099.343 630.2347 1102.158 630.2347 1104.035 629.4511 1106.741 628.4664 1108.872 626.3351 1109.857 623.6295 1110.64 621.7527 1110.64 618.9375 1110.64 614.2454ZM1110.64 614.2454', 'fill': P['c10']})
    E(g98, 'path', {'transform': 'matrix(-.00000021459999,.2146,-.2146,-.00000021459999,183.02339,55.246446)', 'stroke-width': '3', 'stroke-linecap': 'butt', 'stroke-miterlimit': '4', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M15.98925 0H134.0108C138.7028 0 141.518 0 143.3948 .7835443 146.1004 1.768298 148.2317 3.899594 149.2165 6.605182 150 8.481996 150 11.29722 150 15.98925V60.38486C150 65.07689 150 67.89211 149.2165 69.76892 148.2317 72.47451 146.1004 74.60581 143.3948 75.59056 141.518 76.37411 138.7028 76.37411 134.0108 76.37411H15.98925C11.29722 76.37411 8.481996 76.37411 6.605182 75.59056 3.899594 74.60581 1.768298 72.47451 .7835443 69.76892 0 67.89211 0 65.07689 0 60.38486V15.98925C0 11.29722 0 8.481996 .7835443 6.605182 1.768298 3.899594 3.899594 1.768298 6.605182 .7835443 8.481996 0 11.29722 0 15.98925 0ZM15.98925 0'})
    g99 = E(g31, 'g', {'clip-path': 'url(#clip_27)'})
    x100 = E(g99, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .2146 -.2146 -0 175.27849 60.708879)', 'font-size': '28', 'font-family': F['f01'], 'font-weight': '700'})
    S(x100, 't0044', x='0 19.712002 35.280004 57.064004 72.632 81.98401', y='0', n=6)
    x101 = E(g99, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .2146 -.2146 -0 175.27849 60.708879)', 'font-size': '28', 'font-family': F['f01'], 'font-weight': '700'})
    S(x101, 't0045', x='99.092', y='0', n=1)
    x102 = E(g99, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .2146 -.2146 -0 170.11864 57.65059)', 'font-size': '28', 'font-family': F['f01'], 'font-weight': '700'})
    S(x102, 't0046', x='0 7.784001 32.144006 48.74801 65.85601 81.42401 88.17201 94.92001 110.99201', y='0', n=9)
    g103 = E(g31, 'g', {'clip-path': 'url(#clip_28)'})
    E(g103, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M1182.209 612.1492H1201.417C1210.337 612.1492 1215.689 612.1492 1219.257 610.6597 1224.4 608.7877 1228.451 604.7361 1230.323 599.5928 1231.813 596.0249 1231.813 590.6732 1231.813 581.7537V528.7157C1231.813 519.7962 1231.813 514.4444 1230.323 510.8766 1228.451 505.7333 1224.4 501.6817 1219.257 499.8097 1215.689 498.3202 1210.337 498.3202 1201.417 498.3202H1182.209C1173.289 498.3202 1167.937 498.3202 1164.369 499.8097 1159.226 501.6817 1155.175 505.7333 1153.303 510.8766 1151.813 514.4444 1151.813 519.7962 1151.813 528.7157V581.7537C1151.813 590.6732 1151.813 596.0249 1153.303 599.5928 1155.175 604.7361 1159.226 608.7877 1164.369 610.6597 1167.937 612.1492 1173.289 612.1492 1182.209 612.1492ZM1182.209 612.1492', 'fill': P['c08']})
    E(g103, 'path', {'transform': 'matrix(.2146,0,0,.2146,191.85912,59.12761)', 'stroke-width': '5', 'stroke-linecap': 'butt', 'stroke-dasharray': '5,5', 'stroke-miterlimit': '4', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M30.39555 0H49.60445C58.524 0 63.87573 0 67.44355 1.489517 72.58687 3.361533 76.63847 7.413125 78.51048 12.55645 80 16.12427 80 21.476 80 30.39555V83.4335C80 92.35305 80 97.70478 78.51048 101.2726 76.63847 106.4159 72.58687 110.4675 67.44355 112.3395 63.87573 113.829 58.524 113.829 49.60445 113.829H30.39555C21.476 113.829 16.12427 113.829 12.55645 112.3395 7.413125 110.4675 3.361533 106.4159 1.489517 101.2726 0 97.70478 0 92.35305 0 83.4335V30.39555C0 21.476 0 16.12427 1.489517 12.55645 3.361533 7.413125 7.413125 3.361533 12.55645 1.489517 16.12427 0 21.476 0 30.39555 0ZM30.39555 0'})
    x104 = E(g103, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 189.4425 71.53884)', 'font-size': '41', 'font-family': F['f02']})
    S(x104, 't0047', x='0', y='-39.97525', n=1)
    x105 = E(g103, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 189.4425 71.53884)', 'font-size': '41', 'font-family': F['f02']})
    S(x105, 't0048', x='37.392', y='-39.97525', n=1)
    x106 = E(g103, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 189.4425 71.53884)', 'font-size': '12', 'font-family': F['f05']})
    S(x106, 't0049', x='49.241', y='-39.97525', n=1)
    E(g103, 'path', {'transform': 'matrix(.2146,0,0,.2146,123.33455,10.724396)', 'stroke-width': '4', 'stroke-linecap': 'butt', 'stroke-dasharray': '4,4', 'stroke-miterlimit': '4', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M14.8 0H16.8 359.3V223'})
    E(g103, 'path', {'transform': 'matrix(.2146,0,0,-.2146,-55.319948,190.49481)', 'd': 'M849.3 846.1 832.5 837.7 849.3 829.3Z', 'fill': P['c02']})
    x107 = E(g103, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 161.65181 31.548645)', 'font-size': '26', 'font-family': F['f03']})
    S(x107, 't0050', x='0 16.848 31.772 37.544 43.315999 57.278 70.278 77.506 85.696 94.354 108.315998 114.088 128.544 134.31601 148.772', y='0', n=15)
    x108 = E(g103, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 162.20697 18.368897)', 'font-size': '26', 'font-family': F['f03']})
    S(x108, 't0051', x='0 17.810002', y='0', n=2)
    x109 = E(g103, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 162.20697 18.368897)', 'font-size': '26', 'font-family': F['f04']})
    S(x109, 't0052', x='32.266', y='0', n=1)
    x110 = E(g103, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.2146 0 -0 .2146 162.20697 18.368897)', 'font-size': '26', 'font-family': F['f03']})
    S(x110, 't0053', x='47.268 61.230005 69.888 77.116 91.572 106.99 122.408 136.37 144.56', y='0', n=9)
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
