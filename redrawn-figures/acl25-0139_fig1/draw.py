"""Dựng lại hình acl25-0139_fig1 dưới dạng SVG có thể chỉnh sửa.

Q-Mamba: Towards more efficient Mamba models via post-training quantization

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
    'width': '442.08003',
    'height': '187.20001',
    'viewBox': '0 0 442.08003 187.20001',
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
    'c03': '#ffe699',
    'c04': '#e1efd8',
    'c05': '#bdd7ee',
    'c06': '#fae4d5',
    'c07': '#172c51',
    'c08': '#ff0000',
    'c09': '#8faadc',
}
P = PALETTE

FONTS = {
    'f01': "'Nimbus Sans', Arial, Helvetica, 'Liberation Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: Nimbus Sans, sans-serif
    'f02': "'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: Cambria Math, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Inference',
    't0002': 'Stage 1',
    't0003': 'Efficient  Selectivity  Reconstruction',
    't0004': 'Quantize State',
    't0005': 'Original Mamba Block',
    't0006': '𝝈',
    't0007': 'QSSM (DSQ)',
    't0008': 'Linear',
    't0009': '𝑵',
    't0010': '𝑿',
    't0011': 'Conv',
    't0012': 'Learnable',
    't0013': 'Frozen',
    't0014': 'Quantized',
    't0015': '𝑩',
    't0016': ',',
    't0017': '𝑪',
    't0018': '𝝈',
    't0019': 'Linear',
    't0020': 'Linear',
    't0021': 'Linear',
    't0022': 'Conv',
    't0023': '𝝈',
    't0024': 'Stage 2',
    't0025': 'Quantize Weight',
    't0026': '𝚫',
    't0027': '𝝈',
    't0028': 'SSM',
    't0029': 'Linear',
    't0030': '𝑵',
    't0031': '𝑿',
    't0032': 'Conv',
    't0033': '𝑩',
    't0034': ',',
    't0035': '𝑪',
    't0036': '𝝈',
    't0037': 'Linear',
    't0038': 'Linear',
    't0039': 'Linear',
    't0040': 'Conv',
    't0041': '𝝈',
    't0042': '𝚫',
    't0043': '𝝈',
    't0044': 'QSSM (DSQ)',
    't0045': 'Linear',
    't0046': '𝑵',
    't0047': '𝑿',
    't0048': 'Conv',
    't0049': '𝑩',
    't0050': ',',
    't0051': '𝑪',
    't0052': '𝝈',
    't0053': 'Linear',
    't0054': 'Linear',
    't0055': 'Linear',
    't0056': 'Conv',
    't0057': '𝝈',
    't0058': '𝚫',
    't0059': 'FP',
    't0060': 'Quantized',
    't0061': 'FP',
    't0062': '𝒖',
    't0063': '𝒍',
    't0064': '𝒖',
    't0065': '𝒍',
    't0066': '+',
    't0067': '𝟏',
    't0068': '𝒖',
    't0069': '𝒍',
    't0070': '+',
    't0071': '𝟏',
    't0072': '𝒖',
    't0073': '𝒍',
    't0074': '+',
    't0075': '𝟏',
    't0076': '𝒖',
    't0077': '𝒍',
    't0078': '𝒖',
    't0079': '𝒍',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-74.62,772.07)', 'd': 'M74.62 584.87H516.7V772.07H74.62Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,-74.633,772.088)', 'd': 'M0 0H595.276V841.89H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 0H1328.64V540H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g8 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g8, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g9 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g9, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g10 = E(g1, 'clipPath', {'id': 'clip_9'})
    E(g10, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g11 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g11, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g12 = E(g1, 'clipPath', {'id': 'clip_11'})
    E(g12, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g13 = E(g1, 'clipPath', {'id': 'clip_12'})
    E(g13, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g14 = E(g1, 'clipPath', {'id': 'clip_13'})
    E(g14, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g15 = E(g1, 'clipPath', {'id': 'clip_14'})
    E(g15, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g16 = E(g1, 'clipPath', {'id': 'clip_15'})
    E(g16, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g17 = E(g1, 'clipPath', {'id': 'clip_16'})
    E(g17, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g18 = E(g1, 'clipPath', {'id': 'clip_17'})
    E(g18, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g19 = E(g1, 'clipPath', {'id': 'clip_18'})
    E(g19, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g20 = E(g1, 'clipPath', {'id': 'clip_19'})
    E(g20, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M660.43 476.65H687.021V502.708H660.43Z', 'clip-rule': 'evenodd'})
    g21 = E(g1, 'clipPath', {'id': 'clip_20'})
    E(g21, 'path', {'transform': 'matrix(.77866467,.000001589671,-.0000015897225,-.76306679,221.68558,22.653122)', 'd': 'M0 0H11.658V11.657H0Z', 'clip-rule': 'evenodd'})
    g22 = E(g1, 'clipPath', {'id': 'clip_21'})
    E(g22, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M659.38 444.37H688.573V472.978H659.38Z', 'clip-rule': 'evenodd'})
    g23 = E(g1, 'clipPath', {'id': 'clip_22'})
    E(g23, 'path', {'transform': 'matrix(.85483816,.0000007948355,-.0000015897225,-.8377247,221.32712,33.672456)', 'd': 'M0 0H11.658V11.657H0Z', 'clip-rule': 'evenodd'})
    g24 = E(g1, 'clipPath', {'id': 'clip_23'})
    E(g24, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g25 = E(g1, 'clipPath', {'id': 'clip_24'})
    E(g25, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g26 = E(g1, 'clipPath', {'id': 'clip_25'})
    E(g26, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g27 = E(g1, 'clipPath', {'id': 'clip_26'})
    E(g27, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M628.04 475.57H657.233V504.178H628.04Z', 'clip-rule': 'evenodd'})
    g28 = E(g1, 'clipPath', {'id': 'clip_27'})
    E(g28, 'path', {'transform': 'matrix(.85483816,.000001589671,-.0000015897225,-.8377247,210.6287,23.021805)', 'd': 'M0 0H11.658V11.657H0Z', 'clip-rule': 'evenodd'})
    g29 = E(g1, 'clipPath', {'id': 'clip_28'})
    E(g29, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g30 = E(g1, 'clipPath', {'id': 'clip_29'})
    E(g30, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g31 = E(g1, 'clipPath', {'id': 'clip_30'})
    E(g31, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g32 = E(g1, 'clipPath', {'id': 'clip_31'})
    E(g32, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g33 = E(g1, 'clipPath', {'id': 'clip_32'})
    E(g33, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M648.34 125.89H668.65707V147.33H648.34Z', 'clip-rule': 'evenodd'})
    g34 = E(g1, 'clipPath', {'id': 'clip_33'})
    E(g34, 'path', {'transform': 'matrix(.59492489,.00000039636357,-.0000015897225,-.627835,217.55844,142.39102)', 'd': 'M0 0H11.658V11.657H0Z', 'clip-rule': 'evenodd'})
    g35 = E(g1, 'clipPath', {'id': 'clip_34'})
    E(g35, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M748.92 125.62H778.113V154.228H748.92Z', 'clip-rule': 'evenodd'})
    g36 = E(g1, 'clipPath', {'id': 'clip_35'})
    E(g36, 'path', {'transform': 'matrix(.85483816,.00000039636357,-.0000015897225,-.8377247,251.89313,142.4832)', 'd': 'M0 0H11.658V11.657H0Z', 'clip-rule': 'evenodd'})
    g37 = E(g1, 'clipPath', {'id': 'clip_36'})
    E(g37, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M589.02 129.03H618.213V157.638H589.02Z', 'clip-rule': 'evenodd'})
    g38 = E(g1, 'clipPath', {'id': 'clip_37'})
    E(g38, 'path', {'transform': 'matrix(.85483816,.00000039636357,-.0000015897225,-.8377247,197.30857,141.31914)', 'd': 'M0 0H11.658V11.657H0Z', 'clip-rule': 'evenodd'})
    g39 = E(g1, 'clipPath', {'id': 'clip_38'})
    E(g39, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g40 = E(g1, 'clipPath', {'id': 'clip_39'})
    E(g40, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g41 = E(g1, 'clipPath', {'id': 'clip_40'})
    E(g41, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g42 = E(g1, 'clipPath', {'id': 'clip_41'})
    E(g42, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g43 = E(g1, 'clipPath', {'id': 'clip_42'})
    E(g43, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g44 = E(g1, 'clipPath', {'id': 'clip_43'})
    E(g44, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g45 = E(g1, 'clipPath', {'id': 'clip_44'})
    E(g45, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M674.79 187.66H695.107V209.1H674.79Z', 'clip-rule': 'evenodd'})
    g46 = E(g1, 'clipPath', {'id': 'clip_45'})
    E(g46, 'path', {'transform': 'matrix(.59492489,.00000039636357,-.0000015897225,-.627835,226.58759,121.30479)', 'd': 'M0 0H11.658V11.657H0Z', 'clip-rule': 'evenodd'})
    g47 = E(g1, 'clipPath', {'id': 'clip_46'})
    E(g47, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M571.63 185.99H591.947V207.43001H571.63Z', 'clip-rule': 'evenodd'})
    g48 = E(g1, 'clipPath', {'id': 'clip_47'})
    E(g48, 'path', {'transform': 'matrix(.59492489,0,-.0000015897225,-.627835,191.37216,121.87486)', 'd': 'M0 0H11.658V11.657H0Z', 'clip-rule': 'evenodd'})
    g49 = E(g1, 'clipPath', {'id': 'clip_48'})
    E(g49, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g50 = E(g1, 'clipPath', {'id': 'clip_49'})
    E(g50, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g51 = E(g1, 'clipPath', {'id': 'clip_50'})
    E(g51, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g52 = E(g1, 'clipPath', {'id': 'clip_51'})
    E(g52, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g53 = E(g1, 'clipPath', {'id': 'clip_52'})
    E(g53, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g54 = E(g1, 'clipPath', {'id': 'clip_53'})
    E(g54, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g55 = E(g1, 'clipPath', {'id': 'clip_54'})
    E(g55, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g56 = E(g1, 'clipPath', {'id': 'clip_55'})
    E(g56, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g57 = E(g1, 'clipPath', {'id': 'clip_56'})
    E(g57, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g58 = E(g1, 'clipPath', {'id': 'clip_57'})
    E(g58, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g59 = E(g1, 'clipPath', {'id': 'clip_58'})
    E(g59, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g60 = E(g1, 'clipPath', {'id': 'clip_59'})
    E(g60, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g61 = E(g1, 'clipPath', {'id': 'clip_60'})
    E(g61, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g62 = E(g1, 'clipPath', {'id': 'clip_61'})
    E(g62, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g63 = E(g1, 'clipPath', {'id': 'clip_62'})
    E(g63, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g64 = E(g1, 'clipPath', {'id': 'clip_63'})
    E(g64, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g65 = E(g1, 'clipPath', {'id': 'clip_64'})
    E(g65, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g66 = E(g1, 'clipPath', {'id': 'clip_65'})
    E(g66, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g67 = E(g1, 'clipPath', {'id': 'clip_66'})
    E(g67, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g68 = E(g1, 'clipPath', {'id': 'clip_67'})
    E(g68, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g69 = E(g1, 'clipPath', {'id': 'clip_68'})
    E(g69, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g70 = E(g1, 'clipPath', {'id': 'clip_69'})
    E(g70, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g71 = E(g1, 'clipPath', {'id': 'clip_70'})
    E(g71, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g72 = E(g1, 'clipPath', {'id': 'clip_71'})
    E(g72, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g73 = E(g1, 'clipPath', {'id': 'clip_72'})
    E(g73, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g74 = E(g1, 'clipPath', {'id': 'clip_73'})
    E(g74, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g75 = E(g1, 'clipPath', {'id': 'clip_74'})
    E(g75, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g76 = E(g1, 'clipPath', {'id': 'clip_75'})
    E(g76, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g77 = E(g1, 'clipPath', {'id': 'clip_76'})
    E(g77, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g78 = E(g1, 'clipPath', {'id': 'clip_77'})
    E(g78, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g79 = E(g1, 'clipPath', {'id': 'clip_78'})
    E(g79, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g80 = E(g1, 'clipPath', {'id': 'clip_79'})
    E(g80, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g81 = E(g1, 'clipPath', {'id': 'clip_80'})
    E(g81, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g82 = E(g1, 'clipPath', {'id': 'clip_81'})
    E(g82, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g83 = E(g1, 'clipPath', {'id': 'clip_82'})
    E(g83, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g84 = E(g1, 'clipPath', {'id': 'clip_83'})
    E(g84, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g85 = E(g1, 'clipPath', {'id': 'clip_84'})
    E(g85, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g86 = E(g1, 'clipPath', {'id': 'clip_85'})
    E(g86, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g87 = E(g1, 'clipPath', {'id': 'clip_86'})
    E(g87, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g88 = E(g1, 'clipPath', {'id': 'clip_87'})
    E(g88, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g89 = E(g1, 'clipPath', {'id': 'clip_88'})
    E(g89, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g90 = E(g1, 'clipPath', {'id': 'clip_89'})
    E(g90, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g91 = E(g1, 'clipPath', {'id': 'clip_90'})
    E(g91, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g92 = E(g1, 'clipPath', {'id': 'clip_91'})
    E(g92, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g93 = E(g1, 'clipPath', {'id': 'clip_92'})
    E(g93, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g94 = E(g1, 'clipPath', {'id': 'clip_93'})
    E(g94, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g95 = E(g1, 'clipPath', {'id': 'clip_94'})
    E(g95, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g96 = E(g1, 'clipPath', {'id': 'clip_95'})
    E(g96, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g97 = E(g1, 'clipPath', {'id': 'clip_96'})
    E(g97, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g98 = E(g1, 'clipPath', {'id': 'clip_97'})
    E(g98, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g99 = E(g1, 'clipPath', {'id': 'clip_98'})
    E(g99, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g100 = E(g1, 'clipPath', {'id': 'clip_99'})
    E(g100, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g101 = E(g1, 'clipPath', {'id': 'clip_100'})
    E(g101, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g102 = E(g1, 'clipPath', {'id': 'clip_101'})
    E(g102, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g103 = E(g1, 'clipPath', {'id': 'clip_102'})
    E(g103, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g104 = E(g1, 'clipPath', {'id': 'clip_103'})
    E(g104, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g105 = E(g1, 'clipPath', {'id': 'clip_104'})
    E(g105, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g106 = E(g1, 'clipPath', {'id': 'clip_105'})
    E(g106, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g107 = E(g1, 'clipPath', {'id': 'clip_106'})
    E(g107, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g108 = E(g1, 'clipPath', {'id': 'clip_107'})
    E(g108, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g109 = E(g1, 'clipPath', {'id': 'clip_108'})
    E(g109, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g110 = E(g1, 'clipPath', {'id': 'clip_109'})
    E(g110, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g111 = E(g1, 'clipPath', {'id': 'clip_110'})
    E(g111, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g112 = E(g1, 'clipPath', {'id': 'clip_111'})
    E(g112, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g113 = E(g1, 'clipPath', {'id': 'clip_112'})
    E(g113, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g114 = E(g1, 'clipPath', {'id': 'clip_113'})
    E(g114, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g115 = E(g1, 'clipPath', {'id': 'clip_114'})
    E(g115, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g116 = E(g1, 'clipPath', {'id': 'clip_115'})
    E(g116, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g117 = E(g1, 'clipPath', {'id': 'clip_116'})
    E(g117, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g118 = E(g1, 'clipPath', {'id': 'clip_117'})
    E(g118, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g119 = E(g1, 'clipPath', {'id': 'clip_118'})
    E(g119, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g120 = E(g1, 'clipPath', {'id': 'clip_119'})
    E(g120, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g121 = E(g1, 'clipPath', {'id': 'clip_120'})
    E(g121, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g122 = E(g1, 'clipPath', {'id': 'clip_121'})
    E(g122, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g123 = E(g1, 'clipPath', {'id': 'clip_122'})
    E(g123, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g124 = E(g1, 'clipPath', {'id': 'clip_123'})
    E(g124, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g125 = E(g1, 'clipPath', {'id': 'clip_124'})
    E(g125, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .00012207H1328.64V540.0001H0Z', 'clip-rule': 'evenodd'})
    g126 = E(g1, 'clipPath', {'id': 'clip_125'})
    E(g126, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g127 = E(g1, 'clipPath', {'id': 'clip_126'})
    E(g127, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M.000019798 0H1328.64V540H.000019798Z', 'clip-rule': 'evenodd'})
    g128 = E(root, 'g', {})
    g129 = E(g128, 'g', {'clip-path': 'url(#clip_1)'})
    g130 = E(g129, 'g', {})
    g131 = E(g130, 'g', {'clip-path': 'url(#clip_2)'})
    g132 = E(g131, 'g', {})
    g133 = E(g132, 'g', {'clip-path': 'url(#clip_3)'})
    g134 = E(g133, 'g', {'clip-path': 'url(#clip_4)'})
    E(g134, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M0 .000061035H1328.62V540.00009H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M632.89 124.07 633.74 75.225'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M622.79 293.89V134.94'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M590.16 532.32V488.33H587.91V532.32ZM585.66 531.19 589.03 537.94 592.41 531.19Z'})
    g135 = E(g133, 'g', {'clip-path': 'url(#clip_5)'})
    x136 = E(g135, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '27.6', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x136, 't0001', x='1073.57 1081.2428 1098.1065 1107.2973 1122.6428 1133.3793 1148.78 1165.6437 1180.9893', y='-9', n=9)
    g137 = E(g133, 'g', {'clip-path': 'url(#clip_6)'})
    x138 = E(g137, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '23.04', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x138, 't0002', x='364.06 379.42768 387.1 399.91026 413.9877 426.79795 433.2722', y='-300.34', n=7)
    g139 = E(g133, 'g', {'clip-path': 'url(#clip_7)'})
    x140 = E(g139, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '27.6', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x140, 't0003', x='442.87 461.2792 470.47 479.6608 487.3336 502.6792 510.352 525.75277 542.61636 551.8071 559.4799 567.0423 585.4515 600.79708 608.46987 623.8154 639.161 648.3518 656.0246 671.3702 679.04299 688.3442 703.33096 711.3349 718.8973 738.82449 754.17007 769.5156 786.3792 803.1324 818.47799 827.66879 838.51559 855.37918 870.72476 879.9155 887.5883 904.4519', y='-9', n=38)
    g141 = E(g133, 'g', {'clip-path': 'url(#clip_8)'})
    x142 = E(g141, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '23.04', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x142, 't0004', x='326.04 343.96513 357.9504 370.76066 384.8381 392.51045 398.91557 410.43556 423.2458 429.8122 445.17988 452.8522 465.66246 473.33479', y='-240.67', n=14)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M337.77 288.8H453.76V296.89L469.95 280.71 453.76 264.52V272.61H337.77Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    g143 = E(g133, 'g', {'clip-path': 'url(#clip_9)'})
    x144 = E(g143, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '27.6', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x144, 't0005', x='41.64 63.1128 73.8492 81.521999 98.3856 106.058399 122.922 138.2676 145.9404 153.4752 176.466 191.8116 216.4584 233.322 248.6676 256.3404 276.2676 283.9404 300.804 316.1496', y='-8.184', n=20)
    g145 = E(g133, 'g', {'clip-path': 'url(#clip_10)'})
    E(g145, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M581.76 325.08H687.72006V358.31999H581.76Z'})
    g146 = E(g133, 'g', {'clip-path': 'url(#clip_11)'})
    x147 = E(g146, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f02']})
    S(x147, 't0006', x='628.42', y='-335.54', n=1)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M538.73 461.98 546.8 494.27H636.54L644.61 461.98Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M505.14 287.65H673.88V346.525H505.14Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M505.14 287.65H673.88V346.525H505.14Z'})
    g148 = E(g133, 'g', {'clip-path': 'url(#clip_12)'})
    x149 = E(g148, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x149, 't0007', x='528.14 543.91787 557.4446 570.9713 587.86459 593.42129 600.1745 614.81668 628.3434 644.1212', y='-309.5', n=10)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M590.51 461.22V346.52'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M577.59 385.72C577.59 392.53 583.35 398.05 590.46 398.05 597.56 398.05 603.32 392.53 603.32 385.72 603.32 378.9 597.56 373.38 590.46 373.38 583.35 373.38 577.59 378.9 577.59 385.72Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M581.36 394.44 599.55 377M599.55 394.44 581.36 377'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M577.59 385.72C577.59 392.53 583.35 398.05 590.46 398.05 597.56 398.05 603.32 392.53 603.32 385.72 603.32 378.9 597.56 373.38 590.46 373.38 583.35 373.38 577.59 378.9 577.59 385.72Z'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M603.32 385.72H729.69V136.6'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M557.41 289.55 556.27 36.636'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M729.69 138.21H730.41V74.572H556.27'})
    g150 = E(g133, 'g', {'clip-path': 'url(#clip_13)'})
    x151 = E(g150, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x151, 't0008', x='562.99 575.38107 581.01889 593.4099 604.6856 615.9613', y='-469.94', n=6)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M648.34 288.38V129.03'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '3', 'stroke-linecap': 'butt', 'stroke-dasharray': '12,9', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M491.88 63.497H792.79006V512.477H491.88Z'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M574.43 426.95C574.43 434.75 580.72 441.06 588.48 441.06 596.24 441.06 602.53 434.75 602.53 426.95 602.53 419.16 596.24 412.84 588.48 412.84 580.72 412.84 574.43 419.16 574.43 426.95Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M574.43 426.95C574.43 434.75 580.72 441.06 588.48 441.06 596.24 441.06 602.53 434.75 602.53 426.95 602.53 419.16 596.24 412.84 588.48 412.84 580.72 412.84 574.43 419.16 574.43 426.95Z'})
    g152 = E(g133, 'g', {'clip-path': 'url(#clip_14)'})
    E(g152, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M536.4 408.48H642.12V442.92H536.4Z'})
    g153 = E(g133, 'g', {'clip-path': 'url(#clip_15)'})
    x154 = E(g153, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f02']})
    S(x154, 't0009', x='581.66', y='-420.1', n=1)
    g155 = E(g133, 'g', {'clip-path': 'url(#clip_16)'})
    E(g155, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M494.28 208.68H535.56V240.35999H494.28Z'})
    g156 = E(g133, 'g', {'clip-path': 'url(#clip_17)'})
    x157 = E(g156, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x157, 't0010', x='508.03', y='-217.75', n=1)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M532.83 179.37H583.91006V198.868H532.83Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g158 = E(g133, 'g', {'clip-path': 'url(#clip_18)'})
    x159 = E(g158, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.064', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x159, 't0011', x='540.94 551.03799 559.5607 568.0835', y='-183.89', n=4)
    g160 = E(g133, 'g', {'clip-path': 'url(#clip_19)'})
    g161 = E(g160, 'g', {'clip-path': 'url(#clip_20)'})
    E(g161, 'path', {'transform': 'matrix(.77866467,.000001589671,-.0000015897225,-.76306679,221.68558,22.653122)', 'd': 'M8.953 5.6564C9.169 4.7804 8.269 3.9164 7.381 4.2764 6.637 4.5404 6.349 5.4044 6.865 6.1484 8.029 7.6964 7.177 10.132 5.245 10.972 6.121 9.3164 4.777 7.7924 4.009 7.1564 3.241 6.5204 2.725 5.8604 2.569 5.4764 1.789 3.5804 2.953 1.7684 3.745 1.3364 3.385 2.1524 3.049 3.7124 4.465 5.1764 4.465 5.1764 4.057 3.6164 4.945 2.5364 5.833 1.4564 5.821 .65238 5.821 .65238 7.201 .65238 8.509 1.4804 9.061 2.8364 9.481 3.6404 9.517 4.9124 8.953 5.6564', 'fill': P['c08']})
    g162 = E(g133, 'g', {'clip-path': 'url(#clip_21)'})
    g163 = E(g162, 'g', {'clip-path': 'url(#clip_22)'})
    E(g163, 'path', {'transform': 'matrix(.85483816,.0000007948355,-.0000015897225,-.8377247,221.32712,33.672456)', 'd': 'M9.289 4.0964 8.749 4.4084 9.169 4.5164C9.301 4.5524 9.373 4.6844 9.337 4.8044 9.301 4.9244 9.169 5.0084 9.049 4.9724L8.161 4.7324 7.813 4.9364 8.893 5.2244C9.025 5.2604 9.097 5.3924 9.061 5.5124 9.025 5.6324 8.893 5.7164 8.773 5.6804L7.225 5.2724 6.769 5.5364C6.793 5.6204 6.805 5.7044 6.805 5.7884 6.805 5.8724 6.793 5.9684 6.769 6.0404L7.225 6.3044 8.773 5.8964C8.797 5.8964 8.809 5.8844 8.833 5.8844 8.941 5.8844 9.037 5.9564 9.061 6.0644 9.097 6.1964 9.025 6.3284 8.893 6.3524L7.813 6.6404 8.161 6.8444 9.049 6.6044C9.073 6.6044 9.085 6.5924 9.109 6.5924 9.217 6.5924 9.313 6.6644 9.337 6.7724 9.373 6.9044 9.301 7.0364 9.169 7.0604L8.749 7.1684 9.289 7.4804C9.409 7.5524 9.445 7.6964 9.373 7.8044 9.301 7.9244 9.157 7.9604 9.049 7.8884L8.509 7.5764 8.617 7.9964C8.653 8.1284 8.581 8.2604 8.449 8.2844 8.317 8.3204 8.185 8.2484 8.161 8.1164L7.921 7.2284 7.573 7.0244 7.861 8.1044C7.897 8.2364 7.825 8.3684 7.693 8.3924 7.561 8.4284 7.429 8.3564 7.405 8.2244L6.997 6.6764 6.541 6.4124C6.421 6.5324 6.265 6.6284 6.097 6.6644V7.1924L7.225 8.3204C7.321 8.4164 7.321 8.5604 7.225 8.6564 7.129 8.7524 6.985 8.7524 6.889 8.6564L6.085 7.9484V8.3444L6.733 8.9924C6.829 9.0884 6.829 9.2324 6.733 9.3284 6.637 9.4244 6.493 9.4244 6.397 9.3284L6.085 9.0284V9.6524C6.085 9.7844 5.977 9.8924 5.845 9.8924 5.713 9.8924 5.605 9.7844 5.605 9.6524V9.0284L5.293 9.3404C5.197 9.4364 5.053 9.4364 4.957 9.3404 4.861 9.2444 4.861 9.1004 4.957 9.0044L5.605 8.3564V7.9604L4.813 8.7524C4.717 8.8484 4.573 8.8484 4.477 8.7524 4.381 8.6564 4.381 8.5124 4.477 8.4164L5.605 7.2884V6.7604C5.437 6.7124 5.281 6.6284 5.161 6.5084L4.705 6.7724 4.285 8.2964C4.249 8.4284 4.117 8.5004 3.997 8.4644 3.865 8.4284 3.793 8.2964 3.829 8.1764L4.117 7.0964 3.769 7.3004 3.529 8.1884C3.493 8.3204 3.361 8.3924 3.241 8.3564 3.109 8.3204 3.037 8.1884 3.073 8.0684L3.181 7.6484 2.641 7.9604C2.521 8.0324 2.377 7.9844 2.317 7.8764 2.245 7.7564 2.293 7.6124 2.401 7.5524L2.941 7.2404 2.521 7.1324C2.389 7.0964 2.317 6.9644 2.353 6.8444 2.377 6.7364 2.473 6.6644 2.581 6.6644 2.605 6.6644 2.617 6.6644 2.641 6.6764L3.529 6.9164 3.877 6.7124 2.797 6.4244C2.665 6.3884 2.593 6.2564 2.629 6.1364 2.653 6.0284 2.749 5.9564 2.857 5.9564 2.881 5.9564 2.893 5.9564 2.917 5.9684L4.465 6.3764 4.921 6.1124C4.897 5.9924 4.885 5.8964 4.885 5.8124 4.885 5.7284 4.897 5.6324 4.921 5.5604L4.465 5.2964 2.917 5.7044C2.785 5.7404 2.653 5.6684 2.629 5.5364 2.605 5.4044 2.665 5.2724 2.797 5.2484L3.877 4.9604 3.529 4.7564 2.641 4.9964C2.509 5.0324 2.377 4.9604 2.353 4.8284 2.329 4.6964 2.389 4.5644 2.521 4.5404L2.941 4.4324 2.401 4.1204C2.281 4.0484 2.245 3.9044 2.317 3.7964 2.365 3.7244 2.437 3.6764 2.521 3.6764 2.557 3.6764 2.605 3.6884 2.641 3.7124L3.181 4.0244 3.073 3.6044C3.037 3.4724 3.109 3.3404 3.241 3.3164 3.265 3.3164 3.277 3.3044 3.301 3.3044 3.409 3.3044 3.505 3.3764 3.529 3.4844L3.769 4.3724 4.117 4.5764 3.829 3.4964C3.793 3.3644 3.865 3.2324 3.997 3.2084 4.021 3.2084 4.033 3.1964 4.057 3.1964 4.165 3.1964 4.261 3.2684 4.285 3.3764L4.693 4.9244 5.149 5.1884C5.269 5.0684 5.425 4.9724 5.593 4.9364V4.4084L4.465 3.2804C4.369 3.1844 4.369 3.0404 4.465 2.9444 4.561 2.8484 4.705 2.8484 4.801 2.9444L5.593 3.7364V3.3404L4.945 2.6924C4.849 2.5964 4.849 2.4524 4.945 2.3564 5.041 2.2604 5.185 2.2604 5.281 2.3564L5.593 2.6684V1.9724C5.593 1.8404 5.701 1.7324 5.833 1.7324 5.965 1.7324 6.073 1.8404 6.073 1.9724V2.5964L6.385 2.2844C6.445 2.2364 6.505 2.2124 6.565 2.2124 6.625 2.2124 6.685 2.2364 6.733 2.2844 6.829 2.3804 6.829 2.5244 6.733 2.6204L6.085 3.2684V3.6644L6.877 2.8724C6.925 2.8364 6.985 2.8124 7.045 2.8124 7.105 2.8124 7.165 2.8364 7.213 2.8844 7.309 2.9804 7.309 3.1244 7.213 3.2204L6.085 4.3484V4.8764C6.253 4.9244 6.409 5.0084 6.529 5.1284L6.985 4.8644 7.405 3.3284C7.429 3.2204 7.525 3.1484 7.633 3.1484 7.657 3.1484 7.669 3.1484 7.693 3.1604 7.825 3.1964 7.897 3.3284 7.861 3.4484L7.573 4.5284 7.921 4.3244 8.161 3.4364C8.185 3.3284 8.281 3.2564 8.389 3.2564 8.413 3.2564 8.425 3.2564 8.449 3.2684 8.581 3.3044 8.653 3.4364 8.617 3.5564L8.509 3.9764 9.049 3.6644C9.085 3.6404 9.133 3.6284 9.169 3.6284 9.253 3.6284 9.337 3.6764 9.373 3.7484 9.445 3.8924 9.409 4.0364 9.289 4.0964Z', 'fill': P['c09']})
    g164 = E(g133, 'g', {'clip-path': 'url(#clip_23)'})
    x165 = E(g164, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '16.56', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x165, 't0012', x='704.81 714.92819 724.1355 733.34286 739.83438 749.9525 759.15988 769.278 773.7989', y='-484.99', n=9)
    g166 = E(g133, 'g', {'clip-path': 'url(#clip_24)'})
    x167 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '16.56', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x167, 't0013', x='707.45 717.5682 724.01 734.1282 742.4082 751.61557', y='-453.74', n=6)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M665.08 420.34H688.27V437.317H665.08Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    g168 = E(g133, 'g', {'clip-path': 'url(#clip_25)'})
    x169 = E(g168, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '16.56', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x169, 't0014', x='703.7 716.5837 726.619 735.82638 745.9445 751.459 756.0627 764.3427 773.55007', y='-424.7', n=9)
    g170 = E(g133, 'g', {'clip-path': 'url(#clip_26)'})
    g171 = E(g170, 'g', {'clip-path': 'url(#clip_27)'})
    E(g171, 'path', {'transform': 'matrix(.85483816,.000001589671,-.0000015897225,-.8377247,210.6287,23.021805)', 'd': 'M9.289 4.0964 8.749 4.4084 9.169 4.5164C9.301 4.5524 9.373 4.6844 9.337 4.8044 9.301 4.9244 9.169 5.0084 9.049 4.9724L8.161 4.7324 7.813 4.9364 8.893 5.2244C9.025 5.2604 9.097 5.3924 9.061 5.5124 9.025 5.6324 8.893 5.7164 8.773 5.6804L7.225 5.2724 6.769 5.5364C6.793 5.6204 6.805 5.7044 6.805 5.7884 6.805 5.8724 6.793 5.9684 6.769 6.0404L7.225 6.3044 8.773 5.8964C8.797 5.8964 8.809 5.8844 8.833 5.8844 8.941 5.8844 9.037 5.9564 9.061 6.0644 9.097 6.1964 9.025 6.3284 8.893 6.3524L7.813 6.6404 8.161 6.8444 9.049 6.6044C9.073 6.6044 9.085 6.5924 9.109 6.5924 9.217 6.5924 9.313 6.6644 9.337 6.7724 9.373 6.9044 9.301 7.0364 9.169 7.0604L8.749 7.1684 9.289 7.4804C9.409 7.5524 9.445 7.6964 9.373 7.8044 9.301 7.9244 9.157 7.9604 9.049 7.8884L8.509 7.5764 8.617 7.9964C8.653 8.1284 8.581 8.2604 8.449 8.2844 8.317 8.3204 8.185 8.2484 8.161 8.1164L7.921 7.2284 7.573 7.0244 7.861 8.1044C7.897 8.2364 7.825 8.3684 7.693 8.3924 7.561 8.4284 7.429 8.3564 7.405 8.2244L6.997 6.6764 6.541 6.4124C6.421 6.5324 6.265 6.6284 6.097 6.6644V7.1924L7.225 8.3204C7.321 8.4164 7.321 8.5604 7.225 8.6564 7.129 8.7524 6.985 8.7524 6.889 8.6564L6.085 7.9484V8.3444L6.733 8.9924C6.829 9.0884 6.829 9.2324 6.733 9.3284 6.637 9.4244 6.493 9.4244 6.397 9.3284L6.085 9.0284V9.6524C6.085 9.7844 5.977 9.8924 5.845 9.8924 5.713 9.8924 5.605 9.7844 5.605 9.6524V9.0284L5.293 9.3404C5.197 9.4364 5.053 9.4364 4.957 9.3404 4.861 9.2444 4.861 9.1004 4.957 9.0044L5.605 8.3564V7.9604L4.813 8.7524C4.717 8.8484 4.573 8.8484 4.477 8.7524 4.381 8.6564 4.381 8.5124 4.477 8.4164L5.605 7.2884V6.7604C5.437 6.7124 5.281 6.6284 5.161 6.5084L4.705 6.7724 4.285 8.2964C4.249 8.4284 4.117 8.5004 3.997 8.4644 3.865 8.4284 3.793 8.2964 3.829 8.1764L4.117 7.0964 3.769 7.3004 3.529 8.1884C3.493 8.3204 3.361 8.3924 3.241 8.3564 3.109 8.3204 3.037 8.1884 3.073 8.0684L3.181 7.6484 2.641 7.9604C2.521 8.0324 2.377 7.9844 2.317 7.8764 2.245 7.7564 2.293 7.6124 2.401 7.5524L2.941 7.2404 2.521 7.1324C2.389 7.0964 2.317 6.9644 2.353 6.8444 2.377 6.7364 2.473 6.6644 2.581 6.6644 2.605 6.6644 2.617 6.6644 2.641 6.6764L3.529 6.9164 3.877 6.7124 2.797 6.4244C2.665 6.3884 2.593 6.2564 2.629 6.1364 2.653 6.0284 2.749 5.9564 2.857 5.9564 2.881 5.9564 2.893 5.9564 2.917 5.9684L4.465 6.3764 4.921 6.1124C4.897 5.9924 4.885 5.8964 4.885 5.8124 4.885 5.7284 4.897 5.6324 4.921 5.5604L4.465 5.2964 2.917 5.7044C2.785 5.7404 2.653 5.6684 2.629 5.5364 2.605 5.4044 2.665 5.2724 2.797 5.2484L3.877 4.9604 3.529 4.7564 2.641 4.9964C2.509 5.0324 2.377 4.9604 2.353 4.8284 2.329 4.6964 2.389 4.5644 2.521 4.5404L2.941 4.4324 2.401 4.1204C2.281 4.0484 2.245 3.9044 2.317 3.7964 2.365 3.7244 2.437 3.6764 2.521 3.6764 2.557 3.6764 2.605 3.6884 2.641 3.7124L3.181 4.0244 3.073 3.6044C3.037 3.4724 3.109 3.3404 3.241 3.3164 3.265 3.3164 3.277 3.3044 3.301 3.3044 3.409 3.3044 3.505 3.3764 3.529 3.4844L3.769 4.3724 4.117 4.5764 3.829 3.4964C3.793 3.3644 3.865 3.2324 3.997 3.2084 4.021 3.2084 4.033 3.1964 4.057 3.1964 4.165 3.1964 4.261 3.2684 4.285 3.3764L4.693 4.9244 5.149 5.1884C5.269 5.0684 5.425 4.9724 5.593 4.9364V4.4084L4.465 3.2804C4.369 3.1844 4.369 3.0404 4.465 2.9444 4.561 2.8484 4.705 2.8484 4.801 2.9444L5.593 3.7364V3.3404L4.945 2.6924C4.849 2.5964 4.849 2.4524 4.945 2.3564 5.041 2.2604 5.185 2.2604 5.281 2.3564L5.593 2.6684V1.9724C5.593 1.8404 5.701 1.7324 5.833 1.7324 5.965 1.7324 6.073 1.8404 6.073 1.9724V2.5964L6.385 2.2844C6.445 2.2364 6.505 2.2124 6.565 2.2124 6.625 2.2124 6.685 2.2364 6.733 2.2844 6.829 2.3804 6.829 2.5244 6.733 2.6204L6.085 3.2684V3.6644L6.877 2.8724C6.925 2.8364 6.985 2.8124 7.045 2.8124 7.105 2.8124 7.165 2.8364 7.213 2.8844 7.309 2.9804 7.309 3.1244 7.213 3.2204L6.085 4.3484V4.8764C6.253 4.9244 6.409 5.0084 6.529 5.1284L6.985 4.8644 7.405 3.3284C7.429 3.2204 7.525 3.1484 7.633 3.1484 7.657 3.1484 7.669 3.1484 7.693 3.1604 7.825 3.1964 7.897 3.3284 7.861 3.4484L7.573 4.5284 7.921 4.3244 8.161 3.4364C8.185 3.3284 8.281 3.2564 8.389 3.2564 8.413 3.2564 8.425 3.2564 8.449 3.2684 8.581 3.3044 8.653 3.4364 8.617 3.5564L8.509 3.9764 9.049 3.6644C9.085 3.6404 9.133 3.6284 9.169 3.6284 9.253 3.6284 9.337 3.6764 9.373 3.7484 9.445 3.8924 9.409 4.0364 9.289 4.0964Z', 'fill': P['c09']})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M662.46 136.08 657.95 118.01H612.98L608.46 136.08Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M769.55 145.31 762.38 116.63H693.79L686.62 145.31Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g172 = E(g133, 'g', {'clip-path': 'url(#clip_28)'})
    E(g172, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M673.44 209.28H722.16006V240.84H673.44Z'})
    g173 = E(g133, 'g', {'clip-path': 'url(#clip_29)'})
    x174 = E(g173, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x174, 't0015', x='680.78', y='-218.33', n=1)
    g175 = E(g133, 'g', {'clip-path': 'url(#clip_30)'})
    x176 = E(g175, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x176, 't0016', x='695.3', y='-218.33', n=1)
    g177 = E(g133, 'g', {'clip-path': 'url(#clip_31)'})
    x178 = E(g177, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x178, 't0017', x='702.74', y='-218.33', n=1)
    g179 = E(g133, 'g', {'clip-path': 'url(#clip_32)'})
    g180 = E(g179, 'g', {'clip-path': 'url(#clip_33)'})
    E(g180, 'path', {'transform': 'matrix(.59492489,.00000039636357,-.0000015897225,-.627835,217.55844,142.39102)', 'd': 'M8.953 5.6564C9.169 4.7804 8.269 3.9164 7.381 4.2764 6.637 4.5404 6.349 5.4044 6.865 6.1484 8.029 7.6964 7.177 10.132 5.245 10.972 6.121 9.3164 4.777 7.7924 4.009 7.1564 3.241 6.5204 2.725 5.8604 2.569 5.4764 1.789 3.5804 2.953 1.7684 3.745 1.3364 3.385 2.1524 3.049 3.7124 4.465 5.1764 4.465 5.1764 4.057 3.6164 4.945 2.5364 5.833 1.4564 5.821 .65238 5.821 .65238 7.201 .65238 8.509 1.4804 9.061 2.8364 9.481 3.6404 9.517 4.9124 8.953 5.6564', 'fill': P['c08']})
    g181 = E(g133, 'g', {'clip-path': 'url(#clip_34)'})
    g182 = E(g181, 'g', {'clip-path': 'url(#clip_35)'})
    E(g182, 'path', {'transform': 'matrix(.85483816,.00000039636357,-.0000015897225,-.8377247,251.89313,142.4832)', 'd': 'M9.289 4.0964 8.749 4.4084 9.169 4.5164C9.301 4.5524 9.373 4.6844 9.337 4.8044 9.301 4.9244 9.169 5.0084 9.049 4.9724L8.161 4.7324 7.813 4.9364 8.893 5.2244C9.025 5.2604 9.097 5.3924 9.061 5.5124 9.025 5.6324 8.893 5.7164 8.773 5.6804L7.225 5.2724 6.769 5.5364C6.793 5.6204 6.805 5.7044 6.805 5.7884 6.805 5.8724 6.793 5.9684 6.769 6.0404L7.225 6.3044 8.773 5.8964C8.797 5.8964 8.809 5.8844 8.833 5.8844 8.941 5.8844 9.037 5.9564 9.061 6.0644 9.097 6.1964 9.025 6.3284 8.893 6.3524L7.813 6.6404 8.161 6.8444 9.049 6.6044C9.073 6.6044 9.085 6.5924 9.109 6.5924 9.217 6.5924 9.313 6.6644 9.337 6.7724 9.373 6.9044 9.301 7.0364 9.169 7.0604L8.749 7.1684 9.289 7.4804C9.409 7.5524 9.445 7.6964 9.373 7.8044 9.301 7.9244 9.157 7.9604 9.049 7.8884L8.509 7.5764 8.617 7.9964C8.653 8.1284 8.581 8.2604 8.449 8.2844 8.317 8.3204 8.185 8.2484 8.161 8.1164L7.921 7.2284 7.573 7.0244 7.861 8.1044C7.897 8.2364 7.825 8.3684 7.693 8.3924 7.561 8.4284 7.429 8.3564 7.405 8.2244L6.997 6.6764 6.541 6.4124C6.421 6.5324 6.265 6.6284 6.097 6.6644V7.1924L7.225 8.3204C7.321 8.4164 7.321 8.5604 7.225 8.6564 7.129 8.7524 6.985 8.7524 6.889 8.6564L6.085 7.9484V8.3444L6.733 8.9924C6.829 9.0884 6.829 9.2324 6.733 9.3284 6.637 9.4244 6.493 9.4244 6.397 9.3284L6.085 9.0284V9.6524C6.085 9.7844 5.977 9.8924 5.845 9.8924 5.713 9.8924 5.605 9.7844 5.605 9.6524V9.0284L5.293 9.3404C5.197 9.4364 5.053 9.4364 4.957 9.3404 4.861 9.2444 4.861 9.1004 4.957 9.0044L5.605 8.3564V7.9604L4.813 8.7524C4.717 8.8484 4.573 8.8484 4.477 8.7524 4.381 8.6564 4.381 8.5124 4.477 8.4164L5.605 7.2884V6.7604C5.437 6.7124 5.281 6.6284 5.161 6.5084L4.705 6.7724 4.285 8.2964C4.249 8.4284 4.117 8.5004 3.997 8.4644 3.865 8.4284 3.793 8.2964 3.829 8.1764L4.117 7.0964 3.769 7.3004 3.529 8.1884C3.493 8.3204 3.361 8.3924 3.241 8.3564 3.109 8.3204 3.037 8.1884 3.073 8.0684L3.181 7.6484 2.641 7.9604C2.521 8.0324 2.377 7.9844 2.317 7.8764 2.245 7.7564 2.293 7.6124 2.401 7.5524L2.941 7.2404 2.521 7.1324C2.389 7.0964 2.317 6.9644 2.353 6.8444 2.377 6.7364 2.473 6.6644 2.581 6.6644 2.605 6.6644 2.617 6.6644 2.641 6.6764L3.529 6.9164 3.877 6.7124 2.797 6.4244C2.665 6.3884 2.593 6.2564 2.629 6.1364 2.653 6.0284 2.749 5.9564 2.857 5.9564 2.881 5.9564 2.893 5.9564 2.917 5.9684L4.465 6.3764 4.921 6.1124C4.897 5.9924 4.885 5.8964 4.885 5.8124 4.885 5.7284 4.897 5.6324 4.921 5.5604L4.465 5.2964 2.917 5.7044C2.785 5.7404 2.653 5.6684 2.629 5.5364 2.605 5.4044 2.665 5.2724 2.797 5.2484L3.877 4.9604 3.529 4.7564 2.641 4.9964C2.509 5.0324 2.377 4.9604 2.353 4.8284 2.329 4.6964 2.389 4.5644 2.521 4.5404L2.941 4.4324 2.401 4.1204C2.281 4.0484 2.245 3.9044 2.317 3.7964 2.365 3.7244 2.437 3.6764 2.521 3.6764 2.557 3.6764 2.605 3.6884 2.641 3.7124L3.181 4.0244 3.073 3.6044C3.037 3.4724 3.109 3.3404 3.241 3.3164 3.265 3.3164 3.277 3.3044 3.301 3.3044 3.409 3.3044 3.505 3.3764 3.529 3.4844L3.769 4.3724 4.117 4.5764 3.829 3.4964C3.793 3.3644 3.865 3.2324 3.997 3.2084 4.021 3.2084 4.033 3.1964 4.057 3.1964 4.165 3.1964 4.261 3.2684 4.285 3.3764L4.693 4.9244 5.149 5.1884C5.269 5.0684 5.425 4.9724 5.593 4.9364V4.4084L4.465 3.2804C4.369 3.1844 4.369 3.0404 4.465 2.9444 4.561 2.8484 4.705 2.8484 4.801 2.9444L5.593 3.7364V3.3404L4.945 2.6924C4.849 2.5964 4.849 2.4524 4.945 2.3564 5.041 2.2604 5.185 2.2604 5.281 2.3564L5.593 2.6684V1.9724C5.593 1.8404 5.701 1.7324 5.833 1.7324 5.965 1.7324 6.073 1.8404 6.073 1.9724V2.5964L6.385 2.2844C6.445 2.2364 6.505 2.2124 6.565 2.2124 6.625 2.2124 6.685 2.2364 6.733 2.2844 6.829 2.3804 6.829 2.5244 6.733 2.6204L6.085 3.2684V3.6644L6.877 2.8724C6.925 2.8364 6.985 2.8124 7.045 2.8124 7.105 2.8124 7.165 2.8364 7.213 2.8844 7.309 2.9804 7.309 3.1244 7.213 3.2204L6.085 4.3484V4.8764C6.253 4.9244 6.409 5.0084 6.529 5.1284L6.985 4.8644 7.405 3.3284C7.429 3.2204 7.525 3.1484 7.633 3.1484 7.657 3.1484 7.669 3.1484 7.693 3.1604 7.825 3.1964 7.897 3.3284 7.861 3.4484L7.573 4.5284 7.921 4.3244 8.161 3.4364C8.185 3.3284 8.281 3.2564 8.389 3.2564 8.413 3.2564 8.425 3.2564 8.449 3.2684 8.581 3.3044 8.653 3.4364 8.617 3.5564L8.509 3.9764 9.049 3.6644C9.085 3.6404 9.133 3.6284 9.169 3.6284 9.253 3.6284 9.337 3.6764 9.373 3.7484 9.445 3.8924 9.409 4.0364 9.289 4.0964Z', 'fill': P['c09']})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M602.53 146.69 595.36 118.01H526.77L519.6 146.69Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g183 = E(g133, 'g', {'clip-path': 'url(#clip_36)'})
    g184 = E(g183, 'g', {'clip-path': 'url(#clip_37)'})
    E(g184, 'path', {'transform': 'matrix(.85483816,.00000039636357,-.0000015897225,-.8377247,197.30857,141.31914)', 'd': 'M9.289 4.0964 8.749 4.4084 9.169 4.5164C9.301 4.5524 9.373 4.6844 9.337 4.8044 9.301 4.9244 9.169 5.0084 9.049 4.9724L8.161 4.7324 7.813 4.9364 8.893 5.2244C9.025 5.2604 9.097 5.3924 9.061 5.5124 9.025 5.6324 8.893 5.7164 8.773 5.6804L7.225 5.2724 6.769 5.5364C6.793 5.6204 6.805 5.7044 6.805 5.7884 6.805 5.8724 6.793 5.9684 6.769 6.0404L7.225 6.3044 8.773 5.8964C8.797 5.8964 8.809 5.8844 8.833 5.8844 8.941 5.8844 9.037 5.9564 9.061 6.0644 9.097 6.1964 9.025 6.3284 8.893 6.3524L7.813 6.6404 8.161 6.8444 9.049 6.6044C9.073 6.6044 9.085 6.5924 9.109 6.5924 9.217 6.5924 9.313 6.6644 9.337 6.7724 9.373 6.9044 9.301 7.0364 9.169 7.0604L8.749 7.1684 9.289 7.4804C9.409 7.5524 9.445 7.6964 9.373 7.8044 9.301 7.9244 9.157 7.9604 9.049 7.8884L8.509 7.5764 8.617 7.9964C8.653 8.1284 8.581 8.2604 8.449 8.2844 8.317 8.3204 8.185 8.2484 8.161 8.1164L7.921 7.2284 7.573 7.0244 7.861 8.1044C7.897 8.2364 7.825 8.3684 7.693 8.3924 7.561 8.4284 7.429 8.3564 7.405 8.2244L6.997 6.6764 6.541 6.4124C6.421 6.5324 6.265 6.6284 6.097 6.6644V7.1924L7.225 8.3204C7.321 8.4164 7.321 8.5604 7.225 8.6564 7.129 8.7524 6.985 8.7524 6.889 8.6564L6.085 7.9484V8.3444L6.733 8.9924C6.829 9.0884 6.829 9.2324 6.733 9.3284 6.637 9.4244 6.493 9.4244 6.397 9.3284L6.085 9.0284V9.6524C6.085 9.7844 5.977 9.8924 5.845 9.8924 5.713 9.8924 5.605 9.7844 5.605 9.6524V9.0284L5.293 9.3404C5.197 9.4364 5.053 9.4364 4.957 9.3404 4.861 9.2444 4.861 9.1004 4.957 9.0044L5.605 8.3564V7.9604L4.813 8.7524C4.717 8.8484 4.573 8.8484 4.477 8.7524 4.381 8.6564 4.381 8.5124 4.477 8.4164L5.605 7.2884V6.7604C5.437 6.7124 5.281 6.6284 5.161 6.5084L4.705 6.7724 4.285 8.2964C4.249 8.4284 4.117 8.5004 3.997 8.4644 3.865 8.4284 3.793 8.2964 3.829 8.1764L4.117 7.0964 3.769 7.3004 3.529 8.1884C3.493 8.3204 3.361 8.3924 3.241 8.3564 3.109 8.3204 3.037 8.1884 3.073 8.0684L3.181 7.6484 2.641 7.9604C2.521 8.0324 2.377 7.9844 2.317 7.8764 2.245 7.7564 2.293 7.6124 2.401 7.5524L2.941 7.2404 2.521 7.1324C2.389 7.0964 2.317 6.9644 2.353 6.8444 2.377 6.7364 2.473 6.6644 2.581 6.6644 2.605 6.6644 2.617 6.6644 2.641 6.6764L3.529 6.9164 3.877 6.7124 2.797 6.4244C2.665 6.3884 2.593 6.2564 2.629 6.1364 2.653 6.0284 2.749 5.9564 2.857 5.9564 2.881 5.9564 2.893 5.9564 2.917 5.9684L4.465 6.3764 4.921 6.1124C4.897 5.9924 4.885 5.8964 4.885 5.8124 4.885 5.7284 4.897 5.6324 4.921 5.5604L4.465 5.2964 2.917 5.7044C2.785 5.7404 2.653 5.6684 2.629 5.5364 2.605 5.4044 2.665 5.2724 2.797 5.2484L3.877 4.9604 3.529 4.7564 2.641 4.9964C2.509 5.0324 2.377 4.9604 2.353 4.8284 2.329 4.6964 2.389 4.5644 2.521 4.5404L2.941 4.4324 2.401 4.1204C2.281 4.0484 2.245 3.9044 2.317 3.7964 2.365 3.7244 2.437 3.6764 2.521 3.6764 2.557 3.6764 2.605 3.6884 2.641 3.7124L3.181 4.0244 3.073 3.6044C3.037 3.4724 3.109 3.3404 3.241 3.3164 3.265 3.3164 3.277 3.3044 3.301 3.3044 3.409 3.3044 3.505 3.3764 3.529 3.4844L3.769 4.3724 4.117 4.5764 3.829 3.4964C3.793 3.3644 3.865 3.2324 3.997 3.2084 4.021 3.2084 4.033 3.1964 4.057 3.1964 4.165 3.1964 4.261 3.2684 4.285 3.3764L4.693 4.9244 5.149 5.1884C5.269 5.0684 5.425 4.9724 5.593 4.9364V4.4084L4.465 3.2804C4.369 3.1844 4.369 3.0404 4.465 2.9444 4.561 2.8484 4.705 2.8484 4.801 2.9444L5.593 3.7364V3.3404L4.945 2.6924C4.849 2.5964 4.849 2.4524 4.945 2.3564 5.041 2.2604 5.185 2.2604 5.281 2.3564L5.593 2.6684V1.9724C5.593 1.8404 5.701 1.7324 5.833 1.7324 5.965 1.7324 6.073 1.8404 6.073 1.9724V2.5964L6.385 2.2844C6.445 2.2364 6.505 2.2124 6.565 2.2124 6.625 2.2124 6.685 2.2364 6.733 2.2844 6.829 2.3804 6.829 2.5244 6.733 2.6204L6.085 3.2684V3.6644L6.877 2.8724C6.925 2.8364 6.985 2.8124 7.045 2.8124 7.105 2.8124 7.165 2.8364 7.213 2.8844 7.309 2.9804 7.309 3.1244 7.213 3.2204L6.085 4.3484V4.8764C6.253 4.9244 6.409 5.0084 6.529 5.1284L6.985 4.8644 7.405 3.3284C7.429 3.2204 7.525 3.1484 7.633 3.1484 7.657 3.1484 7.669 3.1484 7.693 3.1604 7.825 3.1964 7.897 3.3284 7.861 3.4484L7.573 4.5284 7.921 4.3244 8.161 3.4364C8.185 3.3284 8.281 3.2564 8.389 3.2564 8.413 3.2564 8.425 3.2564 8.449 3.2684 8.581 3.3044 8.653 3.4364 8.617 3.5564L8.509 3.9764 9.049 3.6644C9.085 3.6404 9.133 3.6284 9.169 3.6284 9.253 3.6284 9.337 3.6764 9.373 3.7484 9.445 3.8924 9.409 4.0364 9.289 4.0964Z', 'fill': P['c09']})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M634.92 244.05C634.92 251.59 641.23 257.71 649.02 257.71 656.8 257.71 663.11 251.59 663.11 244.05 663.11 236.51 656.8 230.39 649.02 230.39 641.23 230.39 634.92 236.51 634.92 244.05Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M634.92 244.05C634.92 251.59 641.23 257.71 649.02 257.71 656.8 257.71 663.11 251.59 663.11 244.05 663.11 236.51 656.8 230.39 649.02 230.39 641.23 230.39 634.92 236.51 634.92 244.05Z'})
    g185 = E(g133, 'g', {'clip-path': 'url(#clip_38)'})
    E(g185, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M596.76 226.2H702.84V259.44H596.76Z'})
    g186 = E(g133, 'g', {'clip-path': 'url(#clip_39)'})
    x187 = E(g186, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f02']})
    S(x187, 't0018', x='643.49', y='-236.64', n=1)
    g188 = E(g133, 'g', {'clip-path': 'url(#clip_40)'})
    x189 = E(g188, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.304', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x189, 't0019', x='696.96 709.3658 715.0103 727.3146 738.6036 749.8926', y='-125.04', n=6)
    g190 = E(g133, 'g', {'clip-path': 'url(#clip_41)'})
    x191 = E(g190, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x191, 't0020', x='530.83 543.22109 548.8589 561.24996 572.52566 583.80136', y='-124.8', n=6)
    g192 = E(g133, 'g', {'clip-path': 'url(#clip_42)'})
    x193 = E(g192, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '12', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x193, 't0021', x='613.75 621.082 624.41799 631.74996 638.45797 645.16598', y='-123.34', n=6)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M634.84 178.11H685.92007V197.608H634.84Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g194 = E(g133, 'g', {'clip-path': 'url(#clip_43)'})
    x195 = E(g194, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.04', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x195, 't0022', x='642.96 653.04 661.5615 670.08309', y='-182.62', n=4)
    g196 = E(g133, 'g', {'clip-path': 'url(#clip_44)'})
    g197 = E(g196, 'g', {'clip-path': 'url(#clip_45)'})
    E(g197, 'path', {'transform': 'matrix(.59492489,.00000039636357,-.0000015897225,-.627835,226.58759,121.30479)', 'd': 'M8.953 5.6564C9.169 4.7804 8.269 3.9164 7.381 4.2764 6.637 4.5404 6.349 5.4044 6.865 6.1484 8.029 7.6964 7.177 10.132 5.245 10.972 6.121 9.3164 4.777 7.7924 4.009 7.1564 3.241 6.5204 2.725 5.8604 2.569 5.4764 1.789 3.5804 2.953 1.7684 3.745 1.3364 3.385 2.1524 3.049 3.7124 4.465 5.1764 4.465 5.1764 4.057 3.6164 4.945 2.5364 5.833 1.4564 5.821 .65238 5.821 .65238 7.201 .65238 8.509 1.4804 9.061 2.8364 9.481 3.6404 9.517 4.9124 8.953 5.6564', 'fill': P['c08']})
    g198 = E(g133, 'g', {'clip-path': 'url(#clip_46)'})
    g199 = E(g198, 'g', {'clip-path': 'url(#clip_47)'})
    E(g199, 'path', {'transform': 'matrix(.59492489,0,-.0000015897225,-.627835,191.37216,121.87486)', 'd': 'M8.953 5.6564C9.169 4.7804 8.269 3.9164 7.381 4.2764 6.637 4.5404 6.349 5.4044 6.865 6.1484 8.029 7.6964 7.177 10.132 5.245 10.972 6.121 9.3164 4.777 7.7924 4.009 7.1564 3.241 6.5204 2.725 5.8604 2.569 5.4764 1.789 3.5804 2.953 1.7684 3.745 1.3364 3.385 2.1524 3.049 3.7124 4.465 5.1764 4.465 5.1764 4.057 3.6164 4.945 2.5364 5.833 1.4564 5.821 .65238 5.821 .65238 7.201 .65238 8.509 1.4804 9.061 2.8364 9.481 3.6404 9.517 4.9124 8.953 5.6564', 'fill': P['c08']})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M541.47 243.01C541.47 250.56 547.78 256.67 555.57 256.67 563.35 256.67 569.66 250.56 569.66 243.01 569.66 235.47 563.35 229.36 555.57 229.36 547.78 229.36 541.47 235.47 541.47 243.01Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M541.47 243.01C541.47 250.56 547.78 256.67 555.57 256.67 563.35 256.67 569.66 250.56 569.66 243.01 569.66 235.47 563.35 229.36 555.57 229.36 547.78 229.36 541.47 235.47 541.47 243.01Z'})
    g200 = E(g133, 'g', {'clip-path': 'url(#clip_48)'})
    E(g200, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M503.4 225.12H609.36V258.36H503.4Z'})
    g201 = E(g133, 'g', {'clip-path': 'url(#clip_49)'})
    x202 = E(g201, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f02']})
    S(x202, 't0023', x='550.03', y='-235.61', n=1)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M826.63 289.26H942.62V297.36L958.81 281.17 942.62 264.98V273.08H826.63Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    g203 = E(g133, 'g', {'clip-path': 'url(#clip_50)'})
    x204 = E(g203, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '23.04', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x204, 't0024', x='855.02 870.3877 878.06 890.87026 904.9477 917.75796 924.2322', y='-300.41', n=7)
    g205 = E(g133, 'g', {'clip-path': 'url(#clip_51)'})
    x206 = E(g205, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '23.04', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x206, 't0025', x='799.75 817.6751 831.6604 844.47067 858.5481 866.2204 872.6255 884.1455 896.95578 903.5221 924.8802 937.6904 944.0956 958.17306 972.1583', y='-240.67', n=15)
    g207 = E(g133, 'g', {'clip-path': 'url(#clip_52)'})
    E(g207, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M585.12 209.52H626.52V241.08H585.12Z'})
    g208 = E(g133, 'g', {'clip-path': 'url(#clip_53)'})
    x209 = E(g208, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x209, 't0026', x='599.33', y='-218.54', n=1)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M158.92 124.41 159.77 75.565'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M148.82 292.67V135.28'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M116.43 529.69V485.71H114.18V529.69ZM111.93 528.57 115.3 535.32 118.68 528.57Z'})
    g210 = E(g133, 'g', {'clip-path': 'url(#clip_54)'})
    E(g210, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M107.76 325.44H213.84V358.68H107.76Z'})
    g211 = E(g133, 'g', {'clip-path': 'url(#clip_55)'})
    x212 = E(g211, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f02']})
    S(x212, 't0027', x='154.42', y='-335.88', n=1)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M64.762 462.32 72.833 494.61H162.57L170.64 462.32Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M31.175 287.99H199.91501V346.865H31.175Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M31.175 287.99H199.91501V346.865H31.175Z'})
    g213 = E(g133, 'g', {'clip-path': 'url(#clip_56)'})
    x214 = E(g213, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.304', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x214, 't0028', x='93.504 107.063968 120.62393', y='-309.86', n=3)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M116.54 461.56V346.86'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M103.63 386.06C103.63 392.87 109.39 398.39 116.49 398.39 123.6 398.39 129.36 392.87 129.36 386.06 129.36 379.25 123.6 373.72 116.49 373.72 109.39 373.72 103.63 379.25 103.63 386.06Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M107.39 394.78 125.59 377.34M125.59 394.78 107.39 377.34'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M103.63 386.06C103.63 392.87 109.39 398.39 116.49 398.39 123.6 398.39 129.36 392.87 129.36 386.06 129.36 379.25 123.6 373.72 116.49 373.72 109.39 373.72 103.63 379.25 103.63 386.06Z'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M129.36 386.06H255.73V136.94'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M83.447 289.89 82.304 36.977'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M255.73 138.55H256.44V74.913H82.304'})
    g215 = E(g133, 'g', {'clip-path': 'url(#clip_57)'})
    x216 = E(g215, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x216, 't0029', x='88.992 101.38308 107.02092 119.412 130.68769 141.96337', y='-470.28', n=6)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M174.37 288.72 174.38 129.37'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '3', 'stroke-linecap': 'butt', 'stroke-dasharray': '12,9', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M17.912 63.838H318.822V512.818H17.912Z'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M100.47 427.29C100.47 435.09 106.76 441.4 114.52 441.4 122.27 441.4 128.56 435.09 128.56 427.29 128.56 419.5 122.27 413.18 114.52 413.18 106.76 413.18 100.47 419.5 100.47 427.29Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M100.47 427.29C100.47 435.09 106.76 441.4 114.52 441.4 122.27 441.4 128.56 435.09 128.56 427.29 128.56 419.5 122.27 413.18 114.52 413.18 106.76 413.18 100.47 419.5 100.47 427.29Z'})
    g217 = E(g133, 'g', {'clip-path': 'url(#clip_58)'})
    E(g217, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M62.52 408.84H168.12V443.16H62.52Z'})
    g218 = E(g133, 'g', {'clip-path': 'url(#clip_59)'})
    x219 = E(g218, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f02']})
    S(x219, 't0030', x='107.66', y='-420.43', n=1)
    g220 = E(g133, 'g', {'clip-path': 'url(#clip_60)'})
    E(g220, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M20.28 209.04H61.68V240.72H20.28Z'})
    g221 = E(g133, 'g', {'clip-path': 'url(#clip_61)'})
    x222 = E(g221, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x222, 't0031', x='34.032', y='-218.11', n=1)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M58.869 179.71H109.949008V199.20801H58.869Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g223 = E(g133, 'g', {'clip-path': 'url(#clip_62)'})
    x224 = E(g223, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.04', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x224, 't0032', x='66.936 77.015979 85.53751 94.05905', y='-184.22', n=4)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M188.5 136.42 183.98 118.35H139.02L134.5 136.42Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M295.59 145.65 288.42 116.97H219.83L212.66 145.65Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g225 = E(g133, 'g', {'clip-path': 'url(#clip_63)'})
    E(g225, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M189.48 210.24H238.07999V241.8H189.48Z'})
    g226 = E(g133, 'g', {'clip-path': 'url(#clip_64)'})
    x227 = E(g226, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x227, 't0033', x='196.7', y='-219.29', n=1)
    g228 = E(g133, 'g', {'clip-path': 'url(#clip_65)'})
    x229 = E(g228, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x229, 't0034', x='211.22', y='-219.29', n=1)
    g230 = E(g133, 'g', {'clip-path': 'url(#clip_66)'})
    x231 = E(g230, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x231, 't0035', x='218.66', y='-219.29', n=1)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M128.57 147.03 121.4 118.35H52.806L45.636 147.03Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M160.96 244.39C160.96 251.93 167.27 258.05 175.05 258.05 182.84 258.05 189.15 251.93 189.15 244.39 189.15 236.85 182.84 230.73 175.05 230.73 167.27 230.73 160.96 236.85 160.96 244.39Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M160.96 244.39C160.96 251.93 167.27 258.05 175.05 258.05 182.84 258.05 189.15 251.93 189.15 244.39 189.15 236.85 182.84 230.73 175.05 230.73 167.27 230.73 160.96 236.85 160.96 244.39Z'})
    g232 = E(g133, 'g', {'clip-path': 'url(#clip_67)'})
    E(g232, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M122.88 226.56H228.84V259.8H122.88Z'})
    g233 = E(g133, 'g', {'clip-path': 'url(#clip_68)'})
    x234 = E(g233, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f02']})
    S(x234, 't0036', x='169.46', y='-236.98', n=1)
    g235 = E(g133, 'g', {'clip-path': 'url(#clip_69)'})
    x236 = E(g235, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x236, 't0037', x='222.94 235.33109 240.96894 253.36002 264.6357 275.9114', y='-125.38', n=6)
    g237 = E(g133, 'g', {'clip-path': 'url(#clip_70)'})
    x238 = E(g237, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x238, 't0038', x='56.808 69.19908 74.83692 87.228008 98.503688 109.779369', y='-125.14', n=6)
    g239 = E(g133, 'g', {'clip-path': 'url(#clip_71)'})
    x240 = E(g239, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '12', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x240, 't0039', x='139.75 147.082 150.418 157.75 164.458 171.16599', y='-123.67', n=6)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M160.88 178.45H211.96V197.948H160.88Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g241 = E(g133, 'g', {'clip-path': 'url(#clip_72)'})
    x242 = E(g241, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.04', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x242, 't0040', x='168.96 179.04 187.56154 196.08309', y='-182.95', n=4)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M67.514 243.35C67.514 250.9 73.824 257.01 81.608 257.01 89.393 257.01 95.703 250.9 95.703 243.35 95.703 235.81 89.393 229.7 81.608 229.7 73.824 229.7 67.514 235.81 67.514 243.35Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M67.514 243.35C67.514 250.9 73.824 257.01 81.608 257.01 89.393 257.01 95.703 250.9 95.703 243.35 95.703 235.81 89.393 229.7 81.608 229.7 73.824 229.7 67.514 235.81 67.514 243.35Z'})
    g243 = E(g133, 'g', {'clip-path': 'url(#clip_73)'})
    E(g243, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M29.4 225.48H135.36V258.72H29.4Z'})
    g244 = E(g133, 'g', {'clip-path': 'url(#clip_74)'})
    x245 = E(g244, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f02']})
    S(x245, 't0041', x='76.032', y='-235.94', n=1)
    g246 = E(g133, 'g', {'clip-path': 'url(#clip_75)'})
    E(g246, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M111.24 209.88H152.51999V241.44H111.24Z'})
    g247 = E(g133, 'g', {'clip-path': 'url(#clip_76)'})
    x248 = E(g247, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x248, 't0042', x='125.33', y='-218.88', n=1)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M1137.56 122.19 1138.41 73.352'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M1127.45 292.67V133.07'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M1096.25 529.69V485.71H1094V529.69ZM1091.75 528.57 1095.12 535.32 1098.5 528.57Z'})
    g249 = E(g133, 'g', {'clip-path': 'url(#clip_77)'})
    E(g249, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M1086.36 323.16H1192.44V356.52003H1086.36Z'})
    g250 = E(g133, 'g', {'clip-path': 'url(#clip_78)'})
    x251 = E(g250, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f02']})
    S(x251, 't0043', x='1133.14', y='-333.67', n=1)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M1043.39 460.11 1051.47 492.39H1141.21L1149.28 460.11Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M1009.81 285.77H1178.55V344.645H1009.81Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M1009.81 285.77H1178.55V344.645H1009.81Z'})
    g252 = E(g133, 'g', {'clip-path': 'url(#clip_79)'})
    x253 = E(g252, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x253, 't0044', x='1032.86 1048.6378 1062.1646 1075.6913 1092.5845 1098.1411 1104.8944 1119.5366 1133.0634 1148.8412', y='-307.63', n=10)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M1095.18 459.34V344.65'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M1082.26 383.84C1082.26 390.66 1088.02 396.18 1095.12 396.18 1102.23 396.18 1107.99 390.66 1107.99 383.84 1107.99 377.03 1102.23 371.51 1095.12 371.51 1088.02 371.51 1082.26 377.03 1082.26 383.84Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M1086.03 392.56 1104.22 375.12M1104.22 392.56 1086.03 375.12'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1.5', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M1082.26 383.84C1082.26 390.66 1088.02 396.18 1095.12 396.18 1102.23 396.18 1107.99 390.66 1107.99 383.84 1107.99 377.03 1102.23 371.51 1095.12 371.51 1088.02 371.51 1082.26 377.03 1082.26 383.84Z'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M1107.99 383.84H1234.36V134.73'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M1062.08 287.68 1060.94 34.764'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M1234.36 136.33H1235.08V72.7H1060.94'})
    g254 = E(g133, 'g', {'clip-path': 'url(#clip_80)'})
    x255 = E(g254, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x255, 't0045', x='1067.71 1080.1011 1085.7389 1098.13 1109.4057 1120.6813', y='-468.07', n=6)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '2.25', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M1153.01 286.5V127.16'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '3', 'stroke-linecap': 'butt', 'stroke-dasharray': '12,9', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M996.54 61.625H1297.45V510.605H996.54Z'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M1079.1 425.08C1079.1 432.87 1085.39 439.19 1093.15 439.19 1100.91 439.19 1107.2 432.87 1107.2 425.08 1107.2 417.29 1100.91 410.97 1093.15 410.97 1085.39 410.97 1079.1 417.29 1079.1 425.08Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M1079.1 425.08C1079.1 432.87 1085.39 439.19 1093.15 439.19 1100.91 439.19 1107.2 432.87 1107.2 425.08 1107.2 417.29 1100.91 410.97 1093.15 410.97 1085.39 410.97 1079.1 417.29 1079.1 425.08Z'})
    g256 = E(g133, 'g', {'clip-path': 'url(#clip_81)'})
    E(g256, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M1041.12 406.68H1146.72V441H1041.12Z'})
    g257 = E(g133, 'g', {'clip-path': 'url(#clip_82)'})
    x258 = E(g257, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f02']})
    S(x258, 't0046', x='1086.38', y='-418.22', n=1)
    g259 = E(g133, 'g', {'clip-path': 'url(#clip_83)'})
    E(g259, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M998.88 206.88H1040.28V238.44H998.88Z'})
    g260 = E(g133, 'g', {'clip-path': 'url(#clip_84)'})
    x261 = E(g260, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x261, 't0047', x='1012.75', y='-215.88', n=1)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M1037.5 177.5H1088.58V196.998H1037.5Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g262 = E(g133, 'g', {'clip-path': 'url(#clip_85)'})
    x263 = E(g262, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.064', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x263, 't0048', x='1045.66 1055.74 1064.2589 1072.7778', y='-182.02', n=4)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M1167.13 134.21 1162.61 116.14H1117.65L1113.13 134.21Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M1274.22 143.44 1267.05 114.76H1198.46L1191.29 143.44Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    g264 = E(g133, 'g', {'clip-path': 'url(#clip_86)'})
    E(g264, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M1171.68 209.52H1220.4V241.08H1171.68Z'})
    g265 = E(g133, 'g', {'clip-path': 'url(#clip_87)'})
    x266 = E(g265, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x266, 't0049', x='1179.05', y='-218.54', n=1)
    g267 = E(g133, 'g', {'clip-path': 'url(#clip_88)'})
    x268 = E(g267, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x268, 't0050', x='1193.57', y='-218.54', n=1)
    g269 = E(g133, 'g', {'clip-path': 'url(#clip_89)'})
    x270 = E(g269, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x270, 't0051', x='1201.01', y='-218.54', n=1)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M1107.2 144.82 1100.03 116.14H1031.44L1024.27 144.82Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M1139.59 242.18C1139.59 249.72 1145.9 255.84 1153.68 255.84 1161.47 255.84 1167.78 249.72 1167.78 242.18 1167.78 234.63 1161.47 228.52 1153.68 228.52 1145.9 228.52 1139.59 234.63 1139.59 242.18Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M1139.59 242.18C1139.59 249.72 1145.9 255.84 1153.68 255.84 1161.47 255.84 1167.78 249.72 1167.78 242.18 1167.78 234.63 1161.47 228.52 1153.68 228.52 1145.9 228.52 1139.59 234.63 1139.59 242.18Z'})
    g271 = E(g133, 'g', {'clip-path': 'url(#clip_90)'})
    E(g271, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M1101.48 224.28H1207.44V257.64H1101.48Z'})
    g272 = E(g133, 'g', {'clip-path': 'url(#clip_91)'})
    x273 = E(g272, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f02']})
    S(x273, 't0052', x='1148.18', y='-234.77', n=1)
    g274 = E(g133, 'g', {'clip-path': 'url(#clip_92)'})
    x275 = E(g274, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x275, 't0053', x='1204.25 1216.6411 1222.2789 1234.67 1245.9457 1257.2213', y='-122.38', n=6)
    g276 = E(g133, 'g', {'clip-path': 'url(#clip_93)'})
    x277 = E(g276, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.304', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x277, 't0054', x='1036.61 1049.0158 1054.6603 1066.9645 1078.2536 1089.5426', y='-123.86', n=6)
    g278 = E(g133, 'g', {'clip-path': 'url(#clip_94)'})
    x279 = E(g278, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '12', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x279, 't0055', x='1123.27 1130.602 1133.9381 1141.2702 1147.9782 1154.6862', y='-120.96', n=6)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M1139.51 176.24H1190.59V195.738H1139.51Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g280 = E(g133, 'g', {'clip-path': 'url(#clip_95)'})
    x281 = E(g280, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.04', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x281, 't0056', x='1147.68 1157.76 1166.2815 1174.803', y='-180.74', n=4)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M1046.06 238.88C1046.06 246.43 1052.37 252.54 1060.15 252.54 1067.93 252.54 1074.24 246.43 1074.24 238.88 1074.24 231.34 1067.93 225.22 1060.15 225.22 1052.37 225.22 1046.06 231.34 1046.06 238.88Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '1', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M1046.06 238.88C1046.06 246.43 1052.37 252.54 1060.15 252.54 1067.93 252.54 1074.24 246.43 1074.24 238.88 1074.24 231.34 1067.93 225.22 1060.15 225.22 1052.37 225.22 1046.06 231.34 1046.06 238.88Z'})
    g282 = E(g133, 'g', {'clip-path': 'url(#clip_96)'})
    E(g282, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M1007.88 221.04H1113.96V254.28H1007.88Z'})
    g283 = E(g133, 'g', {'clip-path': 'url(#clip_97)'})
    x284 = E(g283, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.28', 'font-family': F['f02']})
    S(x284, 't0057', x='1054.66', y='-231.48', n=1)
    g285 = E(g133, 'g', {'clip-path': 'url(#clip_98)'})
    E(g285, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M1089.84 207.6H1131.24V239.28H1089.84Z'})
    g286 = E(g133, 'g', {'clip-path': 'url(#clip_99)'})
    x287 = E(g286, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x287, 't0058', x='1104.05', y='-216.67', n=1)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M225.16 476.54H248.86101V493.505H225.16Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g288 = E(g133, 'g', {'clip-path': 'url(#clip_100)'})
    x289 = E(g288, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '16.56', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x289, 't0059', x='281.66 291.73997', y='-479.74', n=2)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M1169.5 436.85H1193.202V453.815H1169.5Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    g290 = E(g133, 'g', {'clip-path': 'url(#clip_101)'})
    x291 = E(g290, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '16.584', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x291, 't0060', x='1204.87 1217.706 1227.7891 1237.0098 1247.1426 1252.665 1257.1925 1265.4845 1274.7052', y='-441.26', n=9)
    E(g133, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'd': 'M1169.17 468.55H1192.8721V485.51499H1169.17Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g292 = E(g133, 'g', {'clip-path': 'url(#clip_102)'})
    x293 = E(g292, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '16.56', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x293, 't0061', x='1225.75 1235.83', y='-471.74', n=2)
    g294 = E(g133, 'g', {'clip-path': 'url(#clip_103)'})
    E(g294, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M33.36 4.5601H74.76V60.3601H33.36Z'})
    g295 = E(g133, 'g', {'clip-path': 'url(#clip_104)'})
    x296 = E(g295, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x296, 't0062', x='44.52', y='-37.776', n=1)
    g297 = E(g133, 'g', {'clip-path': 'url(#clip_105)'})
    x298 = E(g297, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.664', 'font-family': F['f02']})
    S(x298, 't0063', x='57.48', y='-33.696', n=1)
    g299 = E(g133, 'g', {'clip-path': 'url(#clip_106)'})
    E(g299, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M48.84 512.04H98.880008V544.07998H48.84Z'})
    g300 = E(g133, 'g', {'clip-path': 'url(#clip_107)'})
    x301 = E(g300, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x301, 't0064', x='56.136', y='-521.57', n=1)
    g302 = E(g133, 'g', {'clip-path': 'url(#clip_108)'})
    x303 = E(g302, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.64', 'font-family': F['f02']})
    S(x303, 't0065', x='69.096', y='-517.49', n=1)
    g304 = E(g133, 'g', {'clip-path': 'url(#clip_109)'})
    x305 = E(g304, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.64', 'font-family': F['f02']})
    S(x305, 't0066', x='74.496', y='-517.49', n=1)
    g306 = E(g133, 'g', {'clip-path': 'url(#clip_110)'})
    x307 = E(g306, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.64', 'font-family': F['f02']})
    S(x307, 't0067', x='85.176', y='-517.49', n=1)
    g308 = E(g133, 'g', {'clip-path': 'url(#clip_111)'})
    E(g308, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M532.8 514.2H582.83999V546.24H532.8Z'})
    g309 = E(g133, 'g', {'clip-path': 'url(#clip_112)'})
    x310 = E(g309, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x310, 't0068', x='540.07', y='-523.7', n=1)
    g311 = E(g133, 'g', {'clip-path': 'url(#clip_113)'})
    x312 = E(g311, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.64', 'font-family': F['f02']})
    S(x312, 't0069', x='553.03', y='-519.62', n=1)
    g313 = E(g133, 'g', {'clip-path': 'url(#clip_114)'})
    x314 = E(g313, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.64', 'font-family': F['f02']})
    S(x314, 't0070', x='558.43', y='-519.62', n=1)
    g315 = E(g133, 'g', {'clip-path': 'url(#clip_115)'})
    x316 = E(g315, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.64', 'font-family': F['f02']})
    S(x316, 't0071', x='569.11', y='-519.62', n=1)
    g317 = E(g133, 'g', {'clip-path': 'url(#clip_116)'})
    E(g317, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M1034.04 514.8H1084.0801V546.83999H1034.04Z'})
    g318 = E(g133, 'g', {'clip-path': 'url(#clip_117)'})
    x319 = E(g318, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x319, 't0072', x='1041.34', y='-524.28', n=1)
    g320 = E(g133, 'g', {'clip-path': 'url(#clip_118)'})
    x321 = E(g320, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.64', 'font-family': F['f02']})
    S(x321, 't0073', x='1054.3', y='-520.2', n=1)
    g322 = E(g133, 'g', {'clip-path': 'url(#clip_119)'})
    x323 = E(g322, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.64', 'font-family': F['f02']})
    S(x323, 't0074', x='1059.7', y='-520.2', n=1)
    g324 = E(g133, 'g', {'clip-path': 'url(#clip_120)'})
    x325 = E(g324, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.64', 'font-family': F['f02']})
    S(x325, 't0075', x='1070.38', y='-520.2', n=1)
    g326 = E(g133, 'g', {'clip-path': 'url(#clip_121)'})
    E(g326, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M510 4.5601H551.4V60.3601H510Z'})
    g327 = E(g133, 'g', {'clip-path': 'url(#clip_122)'})
    x328 = E(g327, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.064', 'font-family': F['f02']})
    S(x328, 't0076', x='521.18', y='-37.8', n=1)
    g329 = E(g133, 'g', {'clip-path': 'url(#clip_123)'})
    x330 = E(g329, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.64', 'font-family': F['f02']})
    S(x330, 't0077', x='534.14', y='-33.696', n=1)
    g331 = E(g133, 'g', {'clip-path': 'url(#clip_124)'})
    E(g331, 'path', {'transform': 'matrix(.34136705,0,0,-.34136705,-3.763466,185.36573)', 'stroke-width': '.14', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'stroke-opacity': '0', 'd': 'M1014.72 6.84H1056V62.64H1014.72Z'})
    g332 = E(g133, 'g', {'clip-path': 'url(#clip_125)'})
    x333 = E(g332, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '20.04', 'font-family': F['f02']})
    S(x333, 't0078', x='1025.88', y='-40.08', n=1)
    g334 = E(g133, 'g', {'clip-path': 'url(#clip_126)'})
    x335 = E(g334, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.34136705 0 -0 .34136705 -3.763466 185.36573)', 'font-size': '14.64', 'font-family': F['f02']})
    S(x335, 't0079', x='1038.84', y='-36', n=1)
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
