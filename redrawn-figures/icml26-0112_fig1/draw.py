"""Dựng lại hình icml26-0112_fig1 dưới dạng SVG có thể chỉnh sửa.

AlgoVeri: An Aligned Benchmark for Verified Code Generation on Classical Algorithms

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
    'width': '459.36003',
    'height': '214.07999',
    'viewBox': '0 0 459.36003 214.07999',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#ffffc9',
    'c03': '#ffc000',
    'c04': '#fbe3d6',
    'c05': '#e97132',
    'c06': '#d9f2d0',
    'c07': '#4ea72e',
    'c08': '#caeefb',
    'c09': '#0f9ed5',
    'c10': '#aeaeae',
    'c11': '#a2bfca',
    'c12': '#042433',
    'c13': '#bfbfbf',
    'c14': '#7f7f7f',
}
P = PALETTE

FONTS = {
    'f01': "Aptos, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: Aptos, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Dafny ',
    't0002': 'Specs',
    't0003': 'Verus ',
    't0004': 'Specs',
    't0005': 'Lean ',
    't0006': 'Specs',
    't0007': 'Aligned Algo ',
    't0008': 'Problems',
    't0009': '(e.g. sorting, BFS)',
    't0010': 'Compiler',
    't0011': 'Multi',
    't0012': '-',
    't0013': 'turn Refinement Phase',
    't0014': 'Generate ',
    't0015': 'Impl',
    't0016': '. & proof',
    't0017': 'Error ',
    't0018': 'Messages',
    't0019': 'Successful ',
    't0020': 'Verification',
    't0021': 'LLM Judge',
    't0022': '(Semantic Validator)',
    't0023': 'Target LLM',
    't0024': 'Verified &',
    't0025': ' ',
    't0026': 'Correct ',
    't0027': 'algorithm',
    't0028': 'Not verified/',
    't0029': 'Wrong algo/',
    't0030': 'Cheating',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-69.66,721.18)', 'd': 'M69.66 507.1H529.02V721.18H69.66Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 0H1080V482.4H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000030518H1080V482.40003H0Z', 'clip-rule': 'evenodd'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g8 = E(g1, 'clipPath', {'id': 'clip_7'})
    E(g8, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g9 = E(g1, 'clipPath', {'id': 'clip_8'})
    E(g9, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M72 349.91H103.68V381.592H72Z', 'clip-rule': 'evenodd'})
    g10 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g10, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .00012207H1080V482.40013H0Z', 'clip-rule': 'evenodd'})
    g11 = E(g1, 'clipPath', {'id': 'clip_11'})
    E(g11, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .00012207H1080V482.40013H0Z', 'clip-rule': 'evenodd'})
    g12 = E(g1, 'clipPath', {'id': 'clip_12'})
    E(g12, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g13 = E(g1, 'clipPath', {'id': 'clip_13'})
    E(g13, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g14 = E(g1, 'clipPath', {'id': 'clip_14'})
    E(g14, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g15 = E(g1, 'clipPath', {'id': 'clip_15'})
    E(g15, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g16 = E(g1, 'clipPath', {'id': 'clip_16'})
    E(g16, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g17 = E(g1, 'clipPath', {'id': 'clip_17'})
    E(g17, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g18 = E(g1, 'clipPath', {'id': 'clip_18'})
    E(g18, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M72 191.5H102.96V222.462H72Z', 'clip-rule': 'evenodd'})
    g19 = E(g1, 'mask', {'id': 'mask_19'})
    g20 = E(g19, 'g', {'transform': 'matrix(.14665263,0,0,.1466621,18.179993,113.211109)'})
    E(g20, 'image', {'id': 'image_20', 'width': '95', 'height': '95', 'xlink:href': IMG('img_66af980cc2.png')})
    g21 = E(g1, 'clipPath', {'id': 'clip_22'})
    E(g21, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M55.44 28.056H119.520008V56.137H55.44Z', 'clip-rule': 'evenodd'})
    g22 = E(g1, 'mask', {'id': 'mask_23'})
    g23 = E(g22, 'g', {'transform': 'matrix(.14563637,0,0,.14693547,10.727993,188.05736)'})
    E(g23, 'image', {'id': 'image_24', 'width': '198', 'height': '86', 'xlink:href': IMG('img_31fba5bf4b.png')})
    g24 = E(g1, 'clipPath', {'id': 'clip_26'})
    E(g24, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g25 = E(g1, 'clipPath', {'id': 'clip_27'})
    E(g25, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g26 = E(g1, 'clipPath', {'id': 'clip_28'})
    E(g26, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g27 = E(g1, 'clipPath', {'id': 'clip_29'})
    E(g27, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g28 = E(g1, 'clipPath', {'id': 'clip_30'})
    E(g28, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g29 = E(g1, 'clipPath', {'id': 'clip_31'})
    E(g29, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000030518H1080V482.40003H0Z', 'clip-rule': 'evenodd'})
    g30 = E(g1, 'clipPath', {'id': 'clip_32'})
    E(g30, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000030518H1080V482.40003H0Z', 'clip-rule': 'evenodd'})
    g31 = E(g1, 'clipPath', {'id': 'clip_33'})
    E(g31, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g32 = E(g1, 'clipPath', {'id': 'clip_34'})
    E(g32, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g33 = E(g1, 'clipPath', {'id': 'clip_35'})
    E(g33, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M-.000015259-.000091553H1080V482.3999H-.000015259Z', 'clip-rule': 'evenodd'})
    g34 = E(g1, 'clipPath', {'id': 'clip_36'})
    E(g34, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M-.000015259-.000091553H1080V482.3999H-.000015259Z', 'clip-rule': 'evenodd'})
    g35 = E(g1, 'clipPath', {'id': 'clip_37'})
    E(g35, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000091553H1080V482.4001H0Z', 'clip-rule': 'evenodd'})
    g36 = E(g1, 'clipPath', {'id': 'clip_38'})
    E(g36, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g37 = E(g1, 'clipPath', {'id': 'clip_39'})
    E(g37, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g38 = E(g1, 'clipPath', {'id': 'clip_40'})
    E(g38, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g39 = E(g1, 'clipPath', {'id': 'clip_41'})
    E(g39, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g40 = E(g1, 'clipPath', {'id': 'clip_42'})
    E(g40, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g41 = E(g1, 'clipPath', {'id': 'clip_43'})
    E(g41, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g42 = E(g1, 'clipPath', {'id': 'clip_44'})
    E(g42, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M-.000061035 .000061035H1080V482.40007H-.000061035Z', 'clip-rule': 'evenodd'})
    g43 = E(g1, 'clipPath', {'id': 'clip_45'})
    E(g43, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M-.000061035 .000061035H1080V482.40007H-.000061035Z', 'clip-rule': 'evenodd'})
    g44 = E(g1, 'clipPath', {'id': 'clip_46'})
    E(g44, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M-.000061035 .000061035H1080V482.40007H-.000061035Z', 'clip-rule': 'evenodd'})
    g45 = E(g1, 'clipPath', {'id': 'clip_47'})
    E(g45, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M-.00012207-.000091553H1079.9999V482.3999H-.00012207Z', 'clip-rule': 'evenodd'})
    g46 = E(g1, 'clipPath', {'id': 'clip_48'})
    E(g46, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M-.00012207-.000091553H1079.9999V482.3999H-.00012207Z', 'clip-rule': 'evenodd'})
    g47 = E(g1, 'clipPath', {'id': 'clip_49'})
    E(g47, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M-.00012207-.000091553H1079.9999V482.3999H-.00012207Z', 'clip-rule': 'evenodd'})
    g48 = E(g1, 'clipPath', {'id': 'clip_50'})
    E(g48, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g49 = E(g1, 'clipPath', {'id': 'clip_51'})
    E(g49, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g50 = E(g1, 'clipPath', {'id': 'clip_52'})
    E(g50, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g51 = E(g1, 'clipPath', {'id': 'clip_53'})
    E(g51, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g52 = E(g1, 'clipPath', {'id': 'clip_54'})
    E(g52, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g53 = E(g1, 'clipPath', {'id': 'clip_55'})
    E(g53, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g54 = E(g1, 'clipPath', {'id': 'clip_56'})
    E(g54, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g55 = E(g1, 'clipPath', {'id': 'clip_57'})
    E(g55, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M-.000061035 .000061035H1080V482.40007H-.000061035Z', 'clip-rule': 'evenodd'})
    g56 = E(g1, 'clipPath', {'id': 'clip_58'})
    E(g56, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M-.000061035 .000061035H1080V482.40007H-.000061035Z', 'clip-rule': 'evenodd'})
    g57 = E(g1, 'clipPath', {'id': 'clip_59'})
    E(g57, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g58 = E(g1, 'clipPath', {'id': 'clip_60'})
    E(g58, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g59 = E(g1, 'clipPath', {'id': 'clip_61'})
    E(g59, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g60 = E(g1, 'clipPath', {'id': 'clip_62'})
    E(g60, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g61 = E(g1, 'clipPath', {'id': 'clip_63'})
    E(g61, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g62 = E(g1, 'clipPath', {'id': 'clip_64'})
    E(g62, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g63 = E(g1, 'clipPath', {'id': 'clip_65'})
    E(g63, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M856.08 260.63H909.36V313.913H856.08Z', 'clip-rule': 'evenodd'})
    g64 = E(g1, 'clipPath', {'id': 'clip_66'})
    E(g64, 'path', {'transform': 'matrix(.32952018,.00000016787715,-.00000033573734,-.3295213,371.016,96.0355)', 'd': 'M0 0H72.761V72.764H0Z', 'clip-rule': 'evenodd'})
    g65 = E(g1, 'clipPath', {'id': 'clip_67'})
    E(g65, 'path', {'transform': 'matrix(.32952018,.00000016787715,-.00000033573734,-.3295213,371.016,96.0355)', 'd': 'M.39675 .36694H72.39675V72.36694H.39675Z', 'clip-rule': 'evenodd'})
    g66 = E(g1, 'clipPath', {'id': 'clip_68'})
    E(g66, 'path', {'transform': 'matrix(.32952018,.00000016787715,-.00000033573734,-.3295213,371.016,96.0355)', 'd': 'M.39675 .36694H72.39675V72.36694H.39675Z', 'clip-rule': 'evenodd'})
    g67 = E(g1, 'clipPath', {'id': 'clip_69'})
    E(g67, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g68 = E(g1, 'clipPath', {'id': 'clip_70'})
    E(g68, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0 .000061035H1080V482.40007H0Z', 'clip-rule': 'evenodd'})
    g69 = E(g1, 'clipPath', {'id': 'clip_71'})
    E(g69, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g70 = E(g1, 'clipPath', {'id': 'clip_72'})
    E(g70, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M576.72 340.55H630V393.83299H576.72Z', 'clip-rule': 'evenodd'})
    g71 = E(g1, 'clipPath', {'id': 'clip_73'})
    E(g71, 'path', {'transform': 'matrix(.32952018,.00000016787715,-.00000033573734,-.3295213,245.30399,60.071504)', 'd': 'M0 0H72.761V72.764H0Z', 'clip-rule': 'evenodd'})
    g72 = E(g1, 'clipPath', {'id': 'clip_74'})
    E(g72, 'path', {'transform': 'matrix(.32952018,.00000016787715,-.00000033573734,-.3295213,245.30399,60.071504)', 'd': 'M.39675 .36694H72.39675V72.36694H.39675Z', 'clip-rule': 'evenodd'})
    g73 = E(g1, 'clipPath', {'id': 'clip_75'})
    E(g73, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M561.6 65.498H630.72V134.62201H561.6Z', 'clip-rule': 'evenodd'})
    g74 = E(g1, 'clipPath', {'id': 'clip_76'})
    E(g74, 'path', {'transform': 'matrix(.4274856,.000000041857964,-.00000033573734,-.42748625,238.49999,183.8449)', 'd': 'M0 0H72.761V72.764H0Z', 'clip-rule': 'evenodd'})
    g75 = E(g1, 'clipPath', {'id': 'clip_77'})
    E(g75, 'path', {'transform': 'matrix(.4274856,.000000041857964,-.00000033573734,-.42748625,238.49999,183.8449)', 'd': 'M.39675 .36694H72.39675V72.36694H.39675Z', 'clip-rule': 'evenodd'})
    g76 = E(g1, 'clipPath', {'id': 'clip_78'})
    E(g76, 'path', {'transform': 'matrix(.4274856,.000000041857964,-.00000033573734,-.42748625,238.49999,183.8449)', 'd': 'M.39675 .36694H72.39675V72.36694H.39675Z', 'clip-rule': 'evenodd'})
    g77 = E(g1, 'clipPath', {'id': 'clip_79'})
    E(g77, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000061035 482.4H1080V.000091553H.00012207', 'clip-rule': 'evenodd'})
    g78 = E(g1, 'clipPath', {'id': 'clip_80'})
    E(g78, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000061035 482.4H1080V.000091553H.00012207', 'clip-rule': 'evenodd'})
    g79 = E(g1, 'clipPath', {'id': 'clip_81'})
    E(g79, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M-.00024414 482.4H1080V-.000030518L-.00018311 0', 'clip-rule': 'evenodd'})
    g80 = E(g1, 'clipPath', {'id': 'clip_82'})
    E(g80, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M-.00024414 482.4H1080V-.000030518L-.00018311 0', 'clip-rule': 'evenodd'})
    g81 = E(g1, 'clipPath', {'id': 'clip_83'})
    E(g81, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M971.28 403.92H1024.56V457.203H971.28Z', 'clip-rule': 'evenodd'})
    g82 = E(g1, 'mask', {'id': 'mask_84'})
    g83 = E(g82, 'g', {'transform': 'matrix(.1461951,0,0,.14620336,422.856,7.5776426)'})
    E(g83, 'image', {'id': 'image_85', 'width': '164', 'height': '164', 'xlink:href': IMG('img_95f15da30a.png')})
    g84 = E(g1, 'clipPath', {'id': 'clip_87'})
    E(g84, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M971.28 38.857H1024.56V92.14H971.28Z', 'clip-rule': 'evenodd'})
    g85 = E(g1, 'mask', {'id': 'mask_88'})
    g86 = E(g85, 'g', {'transform': 'matrix(.1461951,0,0,.14620336,422.856,171.85599)'})
    E(g86, 'image', {'id': 'image_89', 'width': '164', 'height': '164', 'xlink:href': IMG('img_35c3561d85.png')})
    g87 = E(g1, 'clipPath', {'id': 'clip_91'})
    E(g87, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M-.000061035 .000030518H1080V482.40003H-.000061035Z', 'clip-rule': 'evenodd'})
    g88 = E(g1, 'clipPath', {'id': 'clip_92'})
    E(g88, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M-.000061035 .000030518H1080V482.40003H-.000061035Z', 'clip-rule': 'evenodd'})
    g89 = E(g1, 'clipPath', {'id': 'clip_93'})
    E(g89, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g90 = E(g1, 'clipPath', {'id': 'clip_94'})
    E(g90, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g91 = E(g1, 'clipPath', {'id': 'clip_95'})
    E(g91, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g92 = E(g1, 'clipPath', {'id': 'clip_96'})
    E(g92, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g93 = E(g1, 'clipPath', {'id': 'clip_97'})
    E(g93, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g94 = E(g1, 'clipPath', {'id': 'clip_98'})
    E(g94, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g95 = E(g1, 'clipPath', {'id': 'clip_99'})
    E(g95, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M.000016093 0H1080V482.4H.000016093Z', 'clip-rule': 'evenodd'})
    g96 = E(root, 'g', {})
    g97 = E(g96, 'g', {'clip-path': 'url(#clip_1)'})
    g98 = E(g97, 'g', {})
    g99 = E(g98, 'g', {'clip-path': 'url(#clip_2)'})
    g100 = E(g99, 'g', {'clip-path': 'url(#clip_3)'})
    E(g100, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M0-.025024H1080V482.40498H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    g101 = E(g99, 'g', {'clip-path': 'url(#clip_4)'})
    E(g101, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M37.44 333.66C86.409 315.62 86.409 351.69 135.37 351.69V445.43H37.44ZM45.509 445.43V457.58H142.77V363.25C139.08 363.25 135.37 362.6 135.37 362.6V445.43ZM53.093 457.58V469.44H151.2V375.41C146.99 375.41 142.77 374.92 142.77 374.92V457.58Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g102 = E(g99, 'g', {'clip-path': 'url(#clip_5)'})
    E(g102, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M37.44 445.43H135.37V351.69C86.409 351.69 86.409 315.62 37.44 333.66ZM45.509 445.43V457.58H142.77V363.25C139.08 363.25 135.37 362.6 135.37 362.6M53.093 457.58V469.44H151.2V375.41C146.99 375.41 142.77 374.92 142.77 374.92'})
    g103 = E(g99, 'g', {'clip-path': 'url(#clip_6)'})
    x104 = E(g103, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '23.785', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x104, 't0001', x='54.67 71.96169 84.9483 92.916278 106.56886 118.81814', y='-421.32', n=6)
    g105 = E(g99, 'g', {'clip-path': 'url(#clip_7)'})
    x106 = E(g105, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '23.81', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x106, 't0002', x='52.883 67.288059 81.69311 94.66956 107.64602', y='-392.5', n=5)
    g107 = E(g99, 'g', {'clip-path': 'url(#clip_8)'})
    g108 = E(g107, 'g', {'transform': 'matrix(.4455,0,0,.4455281,18.179993,41.6026)'})
    E(g108, 'image', {'id': 'image_9', 'width': '32', 'height': '32', 'xlink:href': IMG('img_abcd69080b.png')})
    g109 = E(g99, 'g', {'clip-path': 'url(#clip_10)'})
    E(g109, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M37.44 171.62C86.409 153.68 86.409 189.56 135.37 189.56V282.82H37.44ZM45.509 282.82V294.91H142.77V201.07C139.08 201.07 135.37 200.42 135.37 200.42V282.82ZM53.093 294.91V306.71H151.2V213.16C146.99 213.16 142.77 212.67 142.77 212.67V294.91Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g110 = E(g99, 'g', {'clip-path': 'url(#clip_11)'})
    E(g110, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M37.44 282.82H135.37V189.56C86.409 189.56 86.409 153.68 37.44 171.62ZM45.509 282.82V294.91H142.77V201.07C139.08 201.07 135.37 200.42 135.37 200.42M53.093 294.91V306.71H151.2V213.16C146.99 213.16 142.77 212.67 142.77 212.67'})
    g111 = E(g99, 'g', {'clip-path': 'url(#clip_12)'})
    x112 = E(g111, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '23.81', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x112, 't0003', x='55.465 69.15575 82.822689 91.46571 105.15646 117.44242', y='-258.53', n=6)
    g113 = E(g99, 'g', {'clip-path': 'url(#clip_13)'})
    x114 = E(g113, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '23.81', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x114, 't0004', x='52.883 67.288059 81.69311 94.66956 107.64602', y='-229.68', n=5)
    g115 = E(g99, 'g', {'clip-path': 'url(#clip_14)'})
    E(g115, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M37.44 8.9197C86.409-9.1132 86.409 26.953 135.37 26.953V120.69H37.44ZM45.509 120.69V132.84H142.77V38.517C139.08 38.517 135.37 37.864 135.37 37.864V120.69ZM53.093 132.84V144.7H151.2V50.67C146.99 50.67 142.77 50.18 142.77 50.18V132.84Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    g116 = E(g99, 'g', {'clip-path': 'url(#clip_15)'})
    E(g116, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M37.44 120.69H135.37V26.953C86.409 26.953 86.409-9.1132 37.44 8.9197ZM45.509 120.69V132.84H142.77V38.517C139.08 38.517 135.37 37.864 135.37 37.864M53.093 132.84V144.7H151.2V50.67C146.99 50.67 142.77 50.18 142.77 50.18'})
    g117 = E(g99, 'g', {'clip-path': 'url(#clip_16)'})
    x118 = E(g117, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '23.785', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x118, 't0005', x='60.132 72.30992 86.033878 98.9967 112.67307', y='-95.71', n=5)
    g119 = E(g99, 'g', {'clip-path': 'url(#clip_17)'})
    x120 = E(g119, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '23.785', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x120, 't0006', x='52.883 67.27293 81.66285 94.64947 107.63608', y='-66.861', n=5)
    g121 = E(g99, 'g', {'clip-path': 'url(#clip_18)'})
    g122 = E(g121, 'g', {'mask': 'url(#mask_19)'})
    g123 = E(g122, 'g', {'transform': 'matrix(.14665263,0,0,.1466621,18.179993,113.211109)'})
    E(g123, 'image', {'id': 'image_21', 'width': '95', 'height': '95', 'xlink:href': IMG('img_b5c9b108e2.png')})
    g124 = E(g99, 'g', {'clip-path': 'url(#clip_22)'})
    g125 = E(g124, 'g', {'mask': 'url(#mask_23)'})
    g126 = E(g125, 'g', {'transform': 'matrix(.14563637,0,0,.14693547,10.727993,188.05736)'})
    E(g126, 'image', {'id': 'image_25', 'width': '198', 'height': '86', 'xlink:href': IMG('img_51f4fb00ed.png')})
    g127 = E(g99, 'g', {'clip-path': 'url(#clip_26)'})
    E(g127, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M223.2 277.67C223.2 287.74 231.37 295.91 241.44 295.91H376.32C386.39 295.91 394.56 287.74 394.56 277.67V204.71C394.56 194.63 386.39 186.46 376.32 186.46H241.44C231.37 186.46 223.2 194.63 223.2 204.71Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    g128 = E(g99, 'g', {'clip-path': 'url(#clip_27)'})
    E(g128, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M223.2 277.67C223.2 287.74 231.37 295.91 241.44 295.91H376.32C386.39 295.91 394.56 287.74 394.56 277.67V204.71C394.56 194.63 386.39 186.46 376.32 186.46H241.44C231.37 186.46 223.2 194.63 223.2 204.71Z'})
    g129 = E(g99, 'g', {'clip-path': 'url(#clip_28)'})
    x130 = E(g129, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '23.81', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x130, 't0007', x='241.92 257.01554 264.18235 269.94438 282.15888 296.5401 309.49278 323.87403 328.89796 343.303 350.46983 362.68434 376.32746', y='-258.13', n=13)
    g131 = E(g99, 'g', {'clip-path': 'url(#clip_29)'})
    x132 = E(g131, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '23.785', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x132, 't0008', x='256.72 271.10993 279.76768 293.39649 307.12046 314.30354 327.95613 349.5291', y='-229.28', n=8)
    g133 = E(g99, 'g', {'clip-path': 'url(#clip_30)'})
    x134 = E(g133, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.025', 'font-family': F['f01']})
    S(x134, 't0009', x='241.85 246.897 256.25199 261.29899 269.93296 274.97996 278.58497 287.21894 297.2769 303.0449 309.51588 313.12089 323.17884 331.8128 336.8598 340.4648 351.96479 361.31977 371.39573', y='-206.22', n=19)
    g135 = E(g99, 'g', {'clip-path': 'url(#clip_31)'})
    E(g135, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M163.44 248.39H197.28V255.59L211.68 241.19 197.28 226.79V233.99H163.44Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    g136 = E(g99, 'g', {'clip-path': 'url(#clip_32)'})
    E(g136, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M163.44 248.39H197.28V255.59L211.68 241.19 197.28 226.79V233.99H163.44Z'})
    g137 = E(g99, 'g', {'clip-path': 'url(#clip_33)'})
    E(g137, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M163.44 72.101H295.92V138.94H287.39L303.54 166.3 319.68 138.94H311.16V56.858H163.44Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    g138 = E(g99, 'g', {'clip-path': 'url(#clip_34)'})
    E(g138, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c07'], 'd': 'M163.44 72.101H295.92V138.94H287.39L303.54 166.3 319.68 138.94H311.16V56.858H163.44Z'})
    g139 = E(g99, 'g', {'clip-path': 'url(#clip_35)'})
    E(g139, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M163.44 410.27H297.32V341.56H290.2L304.94 316.07 319.68 341.56H312.56V425.52H163.44Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    g140 = E(g99, 'g', {'clip-path': 'url(#clip_36)'})
    E(g140, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M163.44 410.27H297.32V341.56H290.2L304.94 316.07 319.68 341.56H312.56V425.52H163.44Z'})
    g141 = E(g99, 'g', {'clip-path': 'url(#clip_37)'})
    E(g141, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-dasharray': '6.0003,4.5002', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M436.32 396.59C436.32 427.68 461.52 452.88 492.6 452.88H717.72C748.8 452.88 774 427.68 774 396.59V85.78C774 54.696 748.8 29.496 717.72 29.496H492.6C461.52 29.496 436.32 54.696 436.32 85.78Z'})
    g142 = E(g99, 'g', {'clip-path': 'url(#clip_38)'})
    E(g142, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M529.92 119.14C529.92 127.69 536.85 134.62 545.4 134.62H664.92C673.47 134.62 680.4 127.69 680.4 119.14V57.218C680.4 48.668 673.47 41.737 664.92 41.737H545.4C536.85 41.737 529.92 48.668 529.92 57.218Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    g143 = E(g99, 'g', {'clip-path': 'url(#clip_39)'})
    E(g143, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M529.92 119.14C529.92 127.69 536.85 134.62 545.4 134.62H664.92C673.47 134.62 680.4 127.69 680.4 119.14V57.218C680.4 48.668 673.47 41.737 664.92 41.737H545.4C536.85 41.737 529.92 48.668 529.92 57.218Z'})
    g144 = E(g99, 'g', {'clip-path': 'url(#clip_40)'})
    x145 = E(g144, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '23.785', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x145, 't0010', x='554.35 571.64169 585.318 606.22506 620.6149 627.06069 634.2437 647.23037', y='-50.698', n=8)
    g146 = E(g99, 'g', {'clip-path': 'url(#clip_41)'})
    x147 = E(g146, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '23.81', 'font-family': F['f01']})
    S(x147, 't0011', x='455.98 474.69468 488.3616 494.81413 502.00477', y='-409.38', n=5)
    g148 = E(g99, 'g', {'clip-path': 'url(#clip_42)'})
    x149 = E(g148, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '23.81', 'font-family': F['f01']})
    S(x149, 't0012', x='508.12', y='-409.38', n=1)
    g150 = E(g99, 'g', {'clip-path': 'url(#clip_43)'})
    x151 = E(g150, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '23.81', 'font-family': F['f01']})
    S(x151, 't0013', x='516.26 524.1649 537.11758 545.07009 558.6894 563.7133 578.14218 590.3567 597.5235 603.2855 616.95248 629.1908 650.07217 662.3105 675.9774 683.168 688.19198 702.5732 715.5258 728.45468 740.0263', y='-409.38', n=21)
    g152 = E(g99, 'g', {'clip-path': 'url(#clip_44)'})
    E(g152, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M689.04 86.919 703.98 106.42V98.95C729.25 114.63 747.36 167.89 748.72 230.52 750.2 162.34 731.49 101.08 703.98 84.009V76.539Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    g153 = E(g99, 'g', {'clip-path': 'url(#clip_45)'})
    E(g153, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M748.8 223.05C748.8 302.36 722.04 366.65 689.04 366.65V381.59C722.04 381.59 748.8 317.3 748.8 237.99Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    g154 = E(g99, 'g', {'clip-path': 'url(#clip_46)'})
    E(g154, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M748.8 223.05C748.8 302.36 722.04 366.65 689.04 366.65V381.59C722.04 381.59 748.8 317.3 748.8 237.99V223.05C748.8 157.57 730.37 100.38 703.98 84.009V76.539L689.04 86.919 703.98 106.42V98.95C729.25 114.63 747.36 167.89 748.72 230.52'})
    g155 = E(g99, 'g', {'clip-path': 'url(#clip_47)'})
    E(g155, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M521.28 369.53 506.34 350.03V357.5C481.07 341.83 462.96 288.56 461.6 225.93 460.12 294.12 478.83 355.38 506.34 372.44V379.92Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    g156 = E(g99, 'g', {'clip-path': 'url(#clip_48)'})
    E(g156, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M461.52 233.4C461.52 154.09 488.28 89.8 521.28 89.8V74.859C488.28 74.859 461.52 139.15 461.52 218.46Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    g157 = E(g99, 'g', {'clip-path': 'url(#clip_49)'})
    E(g157, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M461.52 233.4C461.52 154.09 488.28 89.8 521.28 89.8V74.859C488.28 74.859 461.52 139.15 461.52 218.46V233.4C461.52 298.88 479.95 356.07 506.34 372.44V379.92L521.28 369.53 506.34 350.03V357.5C481.07 341.83 462.96 288.56 461.6 225.93'})
    g158 = E(g99, 'g', {'clip-path': 'url(#clip_50)'})
    x159 = E(g158, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.025', 'font-family': F['f01']})
    S(x159, 't0014', x='645.54 658.48196 667.83688 677.8948 687.2497 692.2967 702.3547 708.1227 717.4776', y='-241.42', n=9)
    g160 = E(g99, 'g', {'clip-path': 'url(#clip_51)'})
    x161 = E(g160, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.025', 'font-family': F['f01']})
    S(x161, 't0015', x='645.54 649.866 665.69198 675.80398', y='-219.77', n=4)
    g162 = E(g99, 'g', {'clip-path': 'url(#clip_52)'})
    x163 = E(g162, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.025', 'font-family': F['f01']})
    S(x163, 't0016', x='680.3 685.347 688.95199 700.47 704.07498 714.18698 719.9189 729.97689 740.03488', y='-219.77', n=9)
    g164 = E(g99, 'g', {'clip-path': 'url(#clip_53)'})
    x165 = E(g164, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.025', 'font-family': F['f01']})
    S(x165, 't0017', x='475.27 485.32795 491.09596 496.86396 506.9219 512.6899', y='-240.16', n=6)
    g166 = E(g99, 'g', {'clip-path': 'url(#clip_54)'})
    x167 = E(g166, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.025', 'font-family': F['f01']})
    S(x167, 't0018', x='475.27 489.65394 499.0089 507.64289 516.27688 526.33486 534.9688 544.3237', y='-218.51', n=8)
    g168 = E(g99, 'g', {'clip-path': 'url(#clip_55)'})
    E(g168, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M401.04 246.41H432.36V251.99L443.52 240.83 432.36 229.67V235.25H401.04Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    g169 = E(g99, 'g', {'clip-path': 'url(#clip_56)'})
    E(g169, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M401.04 246.41H432.36V251.99L443.52 240.83 432.36 229.67V235.25H401.04Z'})
    g170 = E(g99, 'g', {'clip-path': 'url(#clip_57)'})
    E(g170, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M690.48 73.491H877.47V182.23H871.58L881.47 200.87 891.36 182.23H885.46V65.498H690.48Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    g171 = E(g99, 'g', {'clip-path': 'url(#clip_58)'})
    E(g171, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M690.48 73.491H877.47V182.23H871.58L881.47 200.87 891.36 182.23H885.46V65.498H690.48Z'})
    g172 = E(g99, 'g', {'clip-path': 'url(#clip_59)'})
    x173 = E(g172, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.025', 'font-family': F['f01']})
    S(x173, 't0019', x='789.64 799.716 809.792 819.165 828.51998 838.5779 847.21188 855.8458 860.8928 870.9688 875.9978', y='-136.85', n=11)
    g174 = E(g99, 'g', {'clip-path': 'url(#clip_60)'})
    x175 = E(g174, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.05', 'font-family': F['f01']})
    S(x175, 't0020', x='789.64 799.7119 809.07986 814.83779 819.15176 824.20578 828.5197 837.8877 847.9415 853.69949 858.0134 867.3814', y='-115.22', n=12)
    g176 = E(g99, 'g', {'clip-path': 'url(#clip_61)'})
    E(g176, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M782.64 297.83C782.64 307.9 790.81 316.07 800.88 316.07H964.56C974.63 316.07 982.8 307.9 982.8 297.83V224.87C982.8 214.79 974.63 206.63 964.56 206.63H800.88C790.81 206.63 782.64 214.79 782.64 224.87Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    g177 = E(g99, 'g', {'clip-path': 'url(#clip_62)'})
    E(g177, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M782.64 297.83C782.64 307.9 790.81 316.07 800.88 316.07H964.56C974.63 316.07 982.8 307.9 982.8 297.83V224.87C982.8 214.79 974.63 206.63 964.56 206.63H800.88C790.81 206.63 782.64 214.79 782.64 224.87Z'})
    g178 = E(g99, 'g', {'clip-path': 'url(#clip_63)'})
    x179 = E(g178, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '23.81', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x179, 't0021', x='827.73 839.9207 852.18289 871.6118 876.63577 885.2788 899.66006 913.35079 925.5653', y='-235.19', n=9)
    g180 = E(g99, 'g', {'clip-path': 'url(#clip_64)'})
    x181 = E(g180, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.025', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x181, 't0022', x='800.34 805.387 816.16598 826.24197 842.08596 852.1439 862.2199 868.69088 873.71987 883.77786 887.3828 897.45877 907.5167 912.5637 917.5927 927.66867 937.7266 944.1976 954.2735 960.7625', y='-212.1', n=20)
    g182 = E(g99, 'g', {'clip-path': 'url(#clip_65)'})
    g183 = E(g182, 'g', {'clip-path': 'url(#clip_66)'})
    g184 = E(g183, 'g', {'clip-path': 'url(#clip_67)'})
    E(g184, 'path', {'transform': 'matrix(.32952018,.00000016787715,-.00000033573734,-.3295213,371.016,96.0355)', 'd': 'M60.397 23.647C60.355 25.847 59.327 27.912 57.596 29.272 55.437 30.97 53.031 32.329 50.462 33.302L50.452 33.306 50.433 33.314 49.303 33.764 44.365 35.728C44.084 35.844 43.901 36.117 43.9 36.421V38.261C46.746 40.533 48.403 43.976 48.404 47.617V48.742C49.058 50.072 49.474 51.506 49.63 52.98 49.622 58.02 46.426 62.092 42.097 64.202 41.739 64.37 41.319 64.332 40.996 64.103L40.239 63.578 39.401 64.724C39.144 65.085 38.755 65.332 38.319 65.413 37.539 65.549 36.748 65.617 35.956 65.617 30.684 65.617 26.328 62.759 24.523 58.417 23.336 55.17 23.287 51.617 24.383 48.338L24.404 48.181V47.617C24.404 43.98 26.057 40.54 28.897 38.267V36.425C28.899 36.126 28.722 35.855 28.447 35.737L23.372 33.716 22.214 33.256C19.989 32.391 17.882 31.248 15.944 29.854L18.119 27.679 19.16 26.636 18.136 25.574 17.063 24.464 17.049 24.45 17.035 24.436C16.601 24.009 16.016 23.77 15.407 23.771 15.345 23.771 15.284 23.771 15.222 23.778L14.697 23.253 21.89 16.022C22.942 14.97 22.943 13.265 21.891 12.213 20.84 11.16 19.135 11.16 18.083 12.211L12.404 17.869V10.436L13.072 9.9909C16.751 7.5384 26.717 6.3159 36.612 6.3159 46.587 6.3159 56.492 7.5594 59.798 10.039L60.398 10.489ZM27.404 47.617V50.167C31.197 54.742 35.26 51.65 41.978 56.336 42.892 56.973 43.822 52.743 45.404 51.266V47.617C45.404 42.646 41.375 38.617 36.404 38.617 31.434 38.617 27.404 42.646 27.404 47.617ZM33.397 18.254 25.037 31.15 28.102 32.37 33.397 30.251ZM36.397 32.279 31.263 34.332C31.677 34.951 31.898 35.68 31.897 36.425V36.5C34.783 35.321 38.015 35.321 40.901 36.5V36.425C40.9 35.681 41.12 34.954 41.534 34.337ZM39.397 18.314V30.251L44.695 32.371 47.656 31.192Z'})
    g185 = E(g183, 'g', {'clip-path': 'url(#clip_68)'})
    E(g185, 'path', {'transform': 'matrix(.32952018,.00000016787715,-.00000033573734,-.3295213,371.016,96.0355)', 'd': 'M19.142 13.274C19.61 12.81 20.365 12.813 20.83 13.28 21.292 13.746 21.292 14.497 20.83 14.962L12.58 23.257 14.83 25.507C15.151 25.192 15.664 25.192 15.985 25.507L17.057 26.617 11.417 32.264 10.315 31.162C9.9959 30.843 9.9959 30.326 10.315 30.007L4.1573 23.894C3.8383 24.213 3.3212 24.213 3.0023 23.894L1.8968 22.769 7.5443 17.129 8.6468 18.224C8.9612 18.545 8.9612 19.059 8.6468 19.379L10.822 21.562Z'})
    g186 = E(g99, 'g', {'clip-path': 'url(#clip_69)'})
    E(g186, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M529.92 383.51C529.92 392 536.8 398.88 545.28 398.88H665.04C673.52 398.88 680.4 392 680.4 383.51V322.07C680.4 313.59 673.52 306.71 665.04 306.71H545.28C536.8 306.71 529.92 313.59 529.92 322.07Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    g187 = E(g99, 'g', {'clip-path': 'url(#clip_70)'})
    E(g187, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M529.92 383.51C529.92 392 536.8 398.88 545.28 398.88H665.04C673.52 398.88 680.4 392 680.4 383.51V322.07C680.4 313.59 673.52 306.71 665.04 306.71H545.28C536.8 306.71 529.92 313.59 529.92 322.07Z'})
    g188 = E(g99, 'g', {'clip-path': 'url(#clip_71)'})
    x189 = E(g188, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '23.785', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x189, 't0023', x='541.79 551.8748 565.5274 574.1614 585.6733 599.32589 607.93606 612.2649 624.4428 636.7159', y='-315.63', n=10)
    g190 = E(g99, 'g', {'clip-path': 'url(#clip_72)'})
    g191 = E(g190, 'g', {'clip-path': 'url(#clip_73)'})
    g192 = E(g191, 'g', {'clip-path': 'url(#clip_74)'})
    E(g192, 'path', {'transform': 'matrix(.32952018,.00000016787715,-.00000033573734,-.3295213,245.30399,60.071504)', 'd': 'M61.147 34.117 55.972 43.117V43.492C56.422 55.942 46.672 66.367 34.222 66.817 21.772 67.267 11.347 57.592 10.897 45.142 10.897 44.617 10.897 44.017 10.897 43.492 10.897 36.367 14.122 29.692 19.747 25.342V6.3669H43.447V15.367H47.122C51.997 15.367 55.972 19.342 55.972 24.217 55.972 24.292 55.972 24.292 55.972 24.367V28.867H59.272C61.222 29.092 62.947 31.342 61.147 34.117ZM14.272 50.992H18.397V53.992C17.572 54.592 17.422 55.792 18.022 56.617 18.622 57.442 19.822 57.592 20.647 56.992 21.472 56.392 21.622 55.192 21.022 54.367 20.947 54.217 20.797 54.067 20.647 53.992V50.992H23.647V45.742C24.472 45.142 24.622 43.942 24.022 43.117 23.422 42.292 22.222 42.142 21.397 42.742 20.572 43.342 20.422 44.542 21.022 45.367 21.097 45.517 21.247 45.667 21.397 45.742V48.742H13.597C13.822 49.492 13.972 50.242 14.272 50.992ZM35.122 38.317C34.072 38.317 33.247 39.142 33.247 40.192 33.247 40.267 33.247 40.417 33.247 40.492L31.297 42.442 28.147 39.292V33.742C28.972 33.142 29.122 31.942 28.522 31.117 27.922 30.292 26.722 30.142 25.897 30.742 25.072 31.342 24.922 32.542 25.522 33.367 25.597 33.517 25.747 33.667 25.897 33.742V34.492H20.872L17.347 38.617C16.297 38.542 15.397 39.292 15.322 40.342 15.247 41.392 15.997 42.292 17.047 42.367 18.097 42.442 18.997 41.692 19.072 40.642 19.072 40.492 19.072 40.267 19.072 40.117L21.922 36.742H25.897V40.192L29.722 44.017 27.397 46.417V59.992C26.572 60.592 26.422 61.792 27.022 62.617 27.622 63.442 28.822 63.592 29.647 62.992 30.472 62.392 30.622 61.192 30.022 60.367 29.947 60.217 29.797 60.067 29.647 59.992V57.742H35.647V52.492C36.472 51.892 36.622 50.692 36.022 49.867 35.422 49.042 34.222 48.892 33.397 49.492 32.572 50.092 32.422 51.292 33.022 52.117 33.097 52.267 33.247 52.417 33.397 52.492V55.492H29.647V47.317L34.897 42.067C34.972 42.067 35.047 42.067 35.122 42.067 36.172 42.067 36.997 41.242 36.997 40.192 36.997 39.142 36.172 38.317 35.122 38.317ZM44.272 53.467C43.222 53.467 42.397 54.292 42.397 55.342 42.397 55.417 42.397 55.417 42.397 55.492L39.397 58.192V63.667C40.147 63.442 40.897 63.142 41.647 62.842V59.167L43.897 57.142C44.047 57.142 44.122 57.142 44.272 57.142 45.322 57.142 46.147 56.317 46.147 55.267 46.147 54.217 45.322 53.467 44.272 53.467Z'})
    g193 = E(g99, 'g', {'clip-path': 'url(#clip_75)'})
    g194 = E(g193, 'g', {'clip-path': 'url(#clip_76)'})
    g195 = E(g194, 'g', {'clip-path': 'url(#clip_77)'})
    E(g195, 'path', {'transform': 'matrix(.4274856,.000000041857964,-.00000033573734,-.42748625,238.49999,183.8449)', 'd': 'M44.872 44.392C41.722 44.392 39.247 46.942 39.247 50.017 39.247 53.092 41.797 55.642 44.872 55.642 48.022 55.642 50.497 53.092 50.497 50.017 50.497 46.942 47.947 44.392 44.872 44.392ZM57.547 53.542C57.247 54.592 56.872 55.567 56.347 56.467L57.547 59.992 54.847 62.692 51.322 61.492C50.422 62.017 49.447 62.392 48.397 62.692L46.747 65.992H42.997L41.347 62.692C40.297 62.392 39.322 62.017 38.422 61.492L34.897 62.692 32.197 59.992 33.397 56.467C32.872 55.567 32.497 54.592 32.197 53.542L28.897 51.892V48.142L32.197 46.492C32.497 45.442 32.872 44.467 33.397 43.567L32.197 40.042 34.822 37.417 38.347 38.617C39.247 38.092 40.222 37.717 41.272 37.417L42.922 34.117H46.672L48.322 37.417C49.372 37.717 50.347 38.092 51.247 38.617L54.772 37.417 57.472 40.042 56.272 43.567C56.797 44.467 57.247 45.517 57.547 46.492L60.847 48.142V51.892L57.547 53.542Z'})
    g196 = E(g194, 'g', {'clip-path': 'url(#clip_78)'})
    E(g196, 'path', {'transform': 'matrix(.4274856,.000000041857964,-.00000033573734,-.42748625,238.49999,183.8449)', 'd': 'M27.922 17.092C24.772 17.092 22.297 19.642 22.297 22.717 22.297 25.867 24.847 28.342 27.922 28.342 31.072 28.342 33.547 25.792 33.547 22.717 33.547 19.642 31.072 17.092 27.922 17.092ZM39.397 29.167 40.597 32.692 37.897 35.392 34.372 34.192C33.472 34.717 32.422 35.092 31.447 35.392L29.797 38.692H26.047L24.397 35.392C23.347 35.092 22.372 34.717 21.472 34.192L17.947 35.392 15.322 32.767 16.447 29.242C15.922 28.342 15.547 27.292 15.247 26.317L11.947 24.667V20.917L15.247 19.267C15.547 18.217 15.922 17.242 16.447 16.342L15.322 12.817 17.947 10.192 21.472 11.317C22.372 10.792 23.347 10.417 24.397 10.117L26.047 6.8169H29.797L31.447 10.117C32.497 10.417 33.472 10.792 34.372 11.317L37.897 10.117 40.522 12.817 39.397 16.267C39.922 17.167 40.297 18.142 40.597 19.192L43.897 20.842V24.592L40.597 26.242C40.297 27.292 39.922 28.267 39.397 29.167Z'})
    g197 = E(g99, 'g', {'clip-path': 'url(#clip_79)'})
    E(g197, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M916.9 200.87V82.721H951.06V85.921L958.32 78.95 951.06 71.979V75.179H909.36V200.87Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    g198 = E(g99, 'g', {'clip-path': 'url(#clip_80)'})
    E(g198, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M916.9 200.87V82.721H951.06V85.921L958.32 78.95 951.06 71.979V75.179H909.36V200.87Z'})
    g199 = E(g99, 'g', {'clip-path': 'url(#clip_81)'})
    E(g199, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M916.9 322.55V424.86H949.81V421.66L958.32 428.63 949.81 435.6V432.4H909.36V322.55Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    g200 = E(g99, 'g', {'clip-path': 'url(#clip_82)'})
    E(g200, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M916.9 322.55V424.86H949.81V421.66L958.32 428.63 949.81 435.6V432.4H909.36V322.55Z'})
    g201 = E(g99, 'g', {'clip-path': 'url(#clip_83)'})
    g202 = E(g201, 'g', {'mask': 'url(#mask_84)'})
    g203 = E(g202, 'g', {'transform': 'matrix(.1461951,0,0,.14620336,422.856,7.5776426)'})
    E(g203, 'image', {'id': 'image_86', 'width': '164', 'height': '164', 'xlink:href': IMG('img_e2011e7710.png')})
    g204 = E(g99, 'g', {'clip-path': 'url(#clip_87)'})
    g205 = E(g204, 'g', {'mask': 'url(#mask_88)'})
    g206 = E(g205, 'g', {'transform': 'matrix(.1461951,0,0,.14620336,422.856,171.85599)'})
    E(g206, 'image', {'id': 'image_90', 'width': '164', 'height': '164', 'xlink:href': IMG('img_01431477ac.png')})
    g207 = E(g99, 'g', {'clip-path': 'url(#clip_91)'})
    E(g207, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'd': 'M690.48 58.658H950.4V62.618L958.32 54.698 950.4 46.777V50.738H690.48Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    g208 = E(g99, 'g', {'clip-path': 'url(#clip_92)'})
    E(g208, 'path', {'transform': 'matrix(.45,0,0,-.45,-14.220005,213.319)', 'stroke-width': '1.5001', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c14'], 'd': 'M690.48 58.658H950.4V62.618L958.32 54.698 950.4 46.777V50.738H690.48Z'})
    g209 = E(g99, 'g', {'clip-path': 'url(#clip_93)'})
    x210 = E(g209, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.025', 'font-family': F['f01']})
    S(x210, 't0024', x='961.13 971.206 980.5609 986.32888 990.63687 995.68386 999.9918 1010.06777 1020.17977 1023.74868', y='-381.6', n=10)
    g211 = E(g99, 'g', {'clip-path': 'url(#clip_94)'})
    x212 = E(g211, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.025', 'font-family': F['f01']})
    S(x212, 't0025', x='961.13', y='-359.95', n=1)
    g213 = E(g99, 'g', {'clip-path': 'url(#clip_95)'})
    x214 = E(g213, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.025', 'font-family': F['f01']})
    S(x214, 't0026', x='964.75 976.989 987.047 992.81497 998.5829 1008.6408 1017.9958 1023.7638', y='-359.95', n=8)
    g215 = E(g99, 'g', {'clip-path': 'url(#clip_96)'})
    x216 = E(g215, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.025', 'font-family': F['f01']})
    S(x216, 't0027', x='961.13 970.485 975.514 984.14797 993.5029 999.9739 1004.28189 1010.10397 1020.1078', y='-338.33', n=9)
    g217 = E(g99, 'g', {'clip-path': 'url(#clip_97)'})
    x218 = E(g217, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.05', 'font-family': F['f01']})
    S(x218, 't0028', x='952.51 965.4699 974.85598 981.3359 985 992.9059 1002.2919 1008.0679 1012.38186 1017.2553 1022.5079 1031.8939 1042.02', y='-156.98', n=13)
    g219 = E(g99, 'g', {'clip-path': 'url(#clip_98)'})
    x220 = E(g219, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.025', 'font-family': F['f01']})
    S(x220, 't0029', x='952.51 968.372 974.158 984.2521 994.34609 1003.0161 1006.6752 1016.03018 1021.07717 1029.7472 1039.1383', y='-135.34', n=11)
    g221 = E(g99, 'g', {'clip-path': 'url(#clip_99)'})
    x222 = E(g221, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.45 0 -0 .45 -14.220005 213.319)', 'font-size': '18.025', 'font-family': F['f01']})
    S(x222, 't0030', x='952.51 964.767 974.861 984.252 993.64309 999.46517 1003.77316 1013.8671', y='-113.71', n=8)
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
