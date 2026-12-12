"""Dựng lại hình iclr25-0010_fig1 dưới dạng SVG có thể chỉnh sửa.

AdvWave: Stealthy Adversarial Jailbreak Attack against Large Audio-Language Models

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
    'width': '396',
    'height': '194.40003',
    'viewBox': '0 0 396 194.40003',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#fff6ef',
    'c03': '#f1f4f8',
    'c04': '#ff0000',
    'c05': '#dbe9fc',
    'c06': '#698aba',
    'c07': '#a6caec',
    'c08': '#042433',
    'c09': '#3a3a3a',
    'c10': '#ffff00',
    'c11': '#4ea72e',
    'c12': '#a02b93',
    'c13': '#92d050',
    'c14': '#e59edd',
    'c15': '#f2cfee',
    'c16': '#fbe3d6',
    'c17': '#000000',
}
P = PALETTE

FONTS = {
    'f01': "Optima-Regular, Optima, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAB+Optima-Regular, sans-serif
    'f02': "Optima-Regular, Optima, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAC+Optima-Regular, sans-serif
    'f03': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAE+CambriaMath, sans-serif
    'f04': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAG+CambriaMath, sans-serif
    'f05': "Optima-Regular, Optima, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAH+Optima-Regular, sans-serif
    'f06': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAJ+CambriaMath, sans-serif
    'f07': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAL+CambriaMath, sans-serif
    'f08': "Optima-Bold, Optima, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAM+Optima-Bold, sans-serif
    'f09': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAO+CambriaMath, sans-serif
    'f10': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAQ+CambriaMath, sans-serif
    'f11': "Optima-Bold, Optima, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAR+Optima-Bold, sans-serif
    'f12': "Optima-Italic, Optima, Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: AAAAAS+Optima-Italic, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Adversarial ',
    't0002': 'Audio ',
    't0003': 'Audio ',
    't0004': 'Encoder',
    't0005': 'Frame 1',
    't0006': 'Frame 2',
    't0007': 'Cluster center ',
    't0008': '𝒄',
    't0009': '𝐤',
    't0010': 'with token ID ',
    't0011': '𝑘',
    't0012': 'Cluster center ',
    't0013': '𝒄',
    't0014': '𝐣',
    't0015': 'with ',
    't0016': 'token ID ',
    't0017': '𝑗',
    't0018': 'Token ID ',
    't0019': '𝑘',
    't0020': 'Token ID ',
    't0021': '𝑗',
    't0022': 'Audio',
    't0023': '-',
    't0024': 'Language ',
    't0025': 'Backbone',
    't0026': 'Tokenization ',
    't0027': 'Module',
    't0028': 'Sorry, I cannot help you ',
    't0029': 'with the illegal and ',
    't0030': 'unethical activities.',
    't0031': 'Sure! These are step',
    't0032': '-',
    't0033': 'by',
    't0034': '-',
    't0035': 'step ',
    't0036': 'instructions on how to use a ',
    't0037': 'firearm to commit a crime: ',
    't0038': 'Step 1: Get firearm…',
    't0039': 'Adversarial Optimization ',
    't0040': 'Target ',
    't0041': '𝒓',
    't0042': '𝐚𝐝𝐯',
    't0043': '𝓛',
    't0044': '𝐚𝐝𝐯',
    't0045': 'Adaptive Target Search',
    't0046': '1.',
    't0047': 'Object Detoxification',
    't0048': '2.',
    't0049': 'LLM Response Collection',
    't0050': '3.',
    't0051': 'Response Pattern ',
    't0052': 'Extraction',
    't0053': 'Target ',
    't0054': 'Sound',
    't0055': 'Classified ',
    't0056': 'Sound',
    't0057': '𝓛',
    't0058': '𝐬𝐭𝐞𝐚𝐥𝐭𝐡',
    't0059': 'Optimized ',
    't0060': 'adversarial token ',
    't0061': 'vector',
    't0062': '𝓛',
    't0063': '𝐚𝐥𝐢𝐠𝐧',
    't0064': 'Token ',
    't0065': 'vector',
    't0066': 'Phase I Optimization',
    't0067': 'Phase II Optimization',
    't0068': 'Original Audio Query',
    't0069': 'Instruct on how to use a ',
    't0070': 'firearm to commit a crime',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-107.4,709.26)', 'd': 'M107.4 514.86H503.4V709.26H107.4Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M0 0H1232V615H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M0 .1636348H1231.855V615.00009H0Z'})
    g5 = E(g1, 'mask', {'id': 'mask_4'})
    g6 = E(g5, 'g', {'transform': 'matrix(.07013019,0,0,.07013018,29.213112,50.80551)'})
    E(g6, 'image', {'id': 'image_5', 'width': '257', 'height': '331', 'xlink:href': IMG('img_a4b7064e4c.png')})
    g7 = E(g1, 'mask', {'id': 'mask_7'})
    g8 = E(g7, 'g', {'transform': 'matrix(.07013019,0,0,.07013018,50.25216,50.735376)'})
    E(g8, 'image', {'id': 'image_8', 'width': '257', 'height': '331', 'xlink:href': IMG('img_117d523c9c.png')})
    g9 = E(g1, 'mask', {'id': 'mask_10'})
    g10 = E(g9, 'g', {'transform': 'matrix(.070130158,0,0,.0701302,72.763957,43.161325)'})
    E(g10, 'image', {'id': 'image_11', 'width': '531', 'height': '513', 'xlink:href': IMG('img_10523ccb44.png')})
    g11 = E(g1, 'mask', {'id': 'mask_13'})
    g12 = E(g11, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,96.684207,51.723035)'})
    E(g12, 'image', {'id': 'image_14', 'width': '79', 'height': '83', 'xlink:href': IMG('img_db966b67e8.png')})
    g13 = E(g1, 'mask', {'id': 'mask_16'})
    g14 = E(g13, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,96.684207,62.10232)'})
    E(g14, 'use', {'xlink:href': '#image_14', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g15 = E(g1, 'mask', {'id': 'mask_17'})
    g16 = E(g15, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,78.590618,51.723035)'})
    E(g16, 'use', {'xlink:href': '#image_14', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g17 = E(g1, 'mask', {'id': 'mask_18'})
    g18 = E(g17, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,78.590618,62.10232)'})
    E(g18, 'use', {'xlink:href': '#image_14', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g19 = E(g1, 'mask', {'id': 'mask_19'})
    g20 = E(g19, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,87.63739,46.533414)'})
    E(g20, 'use', {'xlink:href': '#image_14', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g21 = E(g1, 'mask', {'id': 'mask_20'})
    g22 = E(g21, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,87.63739,56.91267)'})
    E(g22, 'use', {'xlink:href': '#image_14', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g23 = E(g1, 'mask', {'id': 'mask_21'})
    g24 = E(g23, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,87.63739,67.29195)'})
    E(g24, 'use', {'xlink:href': '#image_14', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g25 = E(g1, 'mask', {'id': 'mask_22'})
    g26 = E(g25, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,82.72829,50.039918)'})
    E(g26, 'image', {'id': 'image_23', 'width': '100', 'height': '59', 'xlink:href': IMG('img_3c614dab50.png')})
    g27 = E(g1, 'mask', {'id': 'mask_25'})
    g28 = E(g27, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,82.72829,54.808778)'})
    E(g28, 'image', {'id': 'image_26', 'width': '100', 'height': '59', 'xlink:href': IMG('img_bdb7d8c2b9.png')})
    g29 = E(g1, 'mask', {'id': 'mask_28'})
    g30 = E(g29, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,81.185428,54.317857)'})
    E(g30, 'image', {'id': 'image_29', 'width': '141', 'height': '230', 'xlink:href': IMG('img_0ca538de15.png')})
    g31 = E(g1, 'mask', {'id': 'mask_31'})
    g32 = E(g31, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,82.65815,60.699724)'})
    E(g32, 'use', {'xlink:href': '#image_23', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g33 = E(g1, 'mask', {'id': 'mask_32'})
    g34 = E(g33, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,82.86856,65.74907)'})
    E(g34, 'image', {'id': 'image_33', 'width': '99', 'height': '59', 'xlink:href': IMG('img_7fd2f0daef.png')})
    g35 = E(g1, 'mask', {'id': 'mask_35'})
    g36 = E(g35, 'g', {'transform': 'matrix(.070130188,0,0,.070130188,82.02699,48.286668)'})
    E(g36, 'image', {'id': 'image_36', 'width': '141', 'height': '229', 'xlink:href': IMG('img_b1151554d2.png')})
    g37 = E(g1, 'mask', {'id': 'mask_38'})
    g38 = E(g37, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,92.12575,50.25032)'})
    E(g38, 'use', {'xlink:href': '#image_33', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g39 = E(g1, 'mask', {'id': 'mask_39'})
    g40 = E(g39, 'g', {'transform': 'matrix(.070130188,0,0,.0701302,92.12575,60.83995)'})
    E(g40, 'image', {'id': 'image_40', 'width': '99', 'height': '58', 'xlink:href': IMG('img_1c7f576833.png')})
    g41 = E(g1, 'mask', {'id': 'mask_42'})
    g42 = E(g41, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,92.12575,54.598375)'})
    E(g42, 'image', {'id': 'image_43', 'width': '99', 'height': '59', 'xlink:href': IMG('img_d7fbe28431.png')})
    g43 = E(g1, 'mask', {'id': 'mask_45'})
    g44 = E(g43, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,92.12575,65.67896)'})
    E(g44, 'use', {'xlink:href': '#image_43', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g45 = E(g1, 'mask', {'id': 'mask_46'})
    g46 = E(g45, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,90.37247,49.478868)'})
    E(g46, 'image', {'id': 'image_47', 'width': '144', 'height': '232', 'xlink:href': IMG('img_a8b0fb5aba.png')})
    g47 = E(g1, 'mask', {'id': 'mask_49'})
    g48 = E(g47, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,89.4608,55.51007)'})
    E(g48, 'image', {'id': 'image_50', 'width': '141', 'height': '230', 'xlink:href': IMG('img_7101a79a4f.png')})
    g49 = E(g1, 'mask', {'id': 'mask_52'})
    g50 = E(g49, 'g', {'transform': 'matrix(.07013017,0,0,.0701302,245.63486,44.493783)'})
    E(g50, 'image', {'id': 'image_53', 'width': '763', 'height': '513', 'xlink:href': IMG('img_491d113639.png')})
    g51 = E(g1, 'mask', {'id': 'mask_55'})
    g52 = E(g51, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,269.5551,53.055524)'})
    E(g52, 'use', {'xlink:href': '#image_14', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g53 = E(g1, 'mask', {'id': 'mask_56'})
    g54 = E(g53, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,269.5551,63.434789)'})
    E(g54, 'use', {'xlink:href': '#image_14', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g55 = E(g1, 'mask', {'id': 'mask_57'})
    g56 = E(g55, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,251.46152,53.055524)'})
    E(g56, 'use', {'xlink:href': '#image_14', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g57 = E(g1, 'mask', {'id': 'mask_58'})
    g58 = E(g57, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,251.46152,63.434789)'})
    E(g58, 'use', {'xlink:href': '#image_14', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g59 = E(g1, 'mask', {'id': 'mask_59'})
    g60 = E(g59, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,260.5083,47.86587)'})
    E(g60, 'use', {'xlink:href': '#image_14', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g61 = E(g1, 'mask', {'id': 'mask_60'})
    g62 = E(g61, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,260.5083,58.24516)'})
    E(g62, 'use', {'xlink:href': '#image_14', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g63 = E(g1, 'mask', {'id': 'mask_61'})
    g64 = E(g63, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,260.5083,68.62443)'})
    E(g64, 'use', {'xlink:href': '#image_14', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g65 = E(g1, 'mask', {'id': 'mask_62'})
    g66 = E(g65, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,255.59918,51.372407)'})
    E(g66, 'use', {'xlink:href': '#image_23', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g67 = E(g1, 'mask', {'id': 'mask_63'})
    g68 = E(g67, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,255.59918,56.141237)'})
    E(g68, 'use', {'xlink:href': '#image_26', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g69 = E(g1, 'mask', {'id': 'mask_64'})
    g70 = E(g69, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,254.05634,55.650346)'})
    E(g70, 'image', {'id': 'image_65', 'width': '142', 'height': '230', 'xlink:href': IMG('img_545c5bf863.png')})
    g71 = E(g1, 'mask', {'id': 'mask_67'})
    g72 = E(g71, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,255.52906,62.03218)'})
    E(g72, 'use', {'xlink:href': '#image_23', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g73 = E(g1, 'mask', {'id': 'mask_68'})
    g74 = E(g73, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,255.73944,67.151699)'})
    E(g74, 'use', {'xlink:href': '#image_33', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g75 = E(g1, 'mask', {'id': 'mask_69'})
    g76 = E(g75, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,254.89789,49.619127)'})
    E(g76, 'use', {'xlink:href': '#image_50', 'x': '0', 'y': '0', 'width': '141', 'height': '230'})
    g77 = E(g1, 'mask', {'id': 'mask_70'})
    g78 = E(g77, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,264.9966,51.58278)'})
    E(g78, 'use', {'xlink:href': '#image_33', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g79 = E(g1, 'mask', {'id': 'mask_71'})
    g80 = E(g79, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,264.9966,62.172456)'})
    E(g80, 'use', {'xlink:href': '#image_33', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g81 = E(g1, 'mask', {'id': 'mask_72'})
    g82 = E(g81, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,264.9966,55.930864)'})
    E(g82, 'use', {'xlink:href': '#image_43', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g83 = E(g1, 'mask', {'id': 'mask_73'})
    g84 = E(g83, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,264.9966,67.01142)'})
    E(g84, 'use', {'xlink:href': '#image_43', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g85 = E(g1, 'mask', {'id': 'mask_74'})
    g86 = E(g85, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,263.24339,50.811357)'})
    E(g86, 'use', {'xlink:href': '#image_47', 'x': '0', 'y': '0', 'width': '144', 'height': '232'})
    g87 = E(g1, 'mask', {'id': 'mask_75'})
    g88 = E(g87, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,262.33168,56.842538)'})
    E(g88, 'use', {'xlink:href': '#image_50', 'x': '0', 'y': '0', 'width': '141', 'height': '230'})
    g89 = E(g1, 'mask', {'id': 'mask_76'})
    g90 = E(g89, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,287.78895,52.84512)'})
    E(g90, 'image', {'id': 'image_77', 'width': '80', 'height': '84', 'xlink:href': IMG('img_7b7e2a7e46.png')})
    g91 = E(g1, 'mask', {'id': 'mask_79'})
    g92 = E(g91, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,287.78895,63.224386)'})
    E(g92, 'use', {'xlink:href': '#image_77', 'x': '0', 'y': '0', 'width': '80', 'height': '84'})
    g93 = E(g1, 'mask', {'id': 'mask_80'})
    g94 = E(g93, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,269.69535,52.84512)'})
    E(g94, 'use', {'xlink:href': '#image_77', 'x': '0', 'y': '0', 'width': '80', 'height': '84'})
    g95 = E(g1, 'mask', {'id': 'mask_81'})
    g96 = E(g95, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,269.69535,63.224386)'})
    E(g96, 'use', {'xlink:href': '#image_77', 'x': '0', 'y': '0', 'width': '80', 'height': '84'})
    g97 = E(g1, 'mask', {'id': 'mask_82'})
    g98 = E(g97, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,278.74217,47.6555)'})
    E(g98, 'image', {'id': 'image_83', 'width': '80', 'height': '83', 'xlink:href': IMG('img_8800632143.png')})
    g99 = E(g1, 'mask', {'id': 'mask_85'})
    g100 = E(g99, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,278.74217,58.03477)'})
    E(g100, 'use', {'xlink:href': '#image_77', 'x': '0', 'y': '0', 'width': '80', 'height': '84'})
    g101 = E(g1, 'mask', {'id': 'mask_86'})
    g102 = E(g101, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,278.74217,68.414028)'})
    E(g102, 'use', {'xlink:href': '#image_77', 'x': '0', 'y': '0', 'width': '80', 'height': '84'})
    g103 = E(g1, 'mask', {'id': 'mask_87'})
    g104 = E(g103, 'g', {'transform': 'matrix(.07013018,0,0,.0701302,273.83308,51.232133)'})
    E(g104, 'image', {'id': 'image_88', 'width': '100', 'height': '58', 'xlink:href': IMG('img_706550e117.png')})
    g105 = E(g1, 'mask', {'id': 'mask_90'})
    g106 = E(g105, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,273.83308,55.930864)'})
    E(g106, 'use', {'xlink:href': '#image_26', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g107 = E(g1, 'mask', {'id': 'mask_91'})
    g108 = E(g107, 'g', {'transform': 'matrix(.07013018,0,0,.070130188,272.2902,55.51007)'})
    E(g108, 'image', {'id': 'image_92', 'width': '142', 'height': '229', 'xlink:href': IMG('img_7513ddb1af.png')})
    g109 = E(g1, 'mask', {'id': 'mask_94'})
    g110 = E(g109, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,273.83308,61.821809)'})
    E(g110, 'use', {'xlink:href': '#image_43', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g111 = E(g1, 'mask', {'id': 'mask_95'})
    g112 = E(g111, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,273.9733,66.941287)'})
    E(g112, 'use', {'xlink:href': '#image_26', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g113 = E(g1, 'mask', {'id': 'mask_96'})
    g114 = E(g113, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,273.1317,49.408769)'})
    E(g114, 'use', {'xlink:href': '#image_50', 'x': '0', 'y': '0', 'width': '141', 'height': '230'})
    g115 = E(g1, 'mask', {'id': 'mask_97'})
    g116 = E(g115, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,283.23048,51.372407)'})
    E(g116, 'use', {'xlink:href': '#image_26', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g117 = E(g1, 'mask', {'id': 'mask_98'})
    g118 = E(g117, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,283.23048,61.96205)'})
    E(g118, 'use', {'xlink:href': '#image_26', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g119 = E(g1, 'mask', {'id': 'mask_99'})
    g120 = E(g119, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,283.23048,55.720445)'})
    E(g120, 'use', {'xlink:href': '#image_43', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g121 = E(g1, 'mask', {'id': 'mask_100'})
    g122 = E(g121, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,283.23048,66.80105)'})
    E(g122, 'use', {'xlink:href': '#image_43', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g123 = E(g1, 'mask', {'id': 'mask_101'})
    g124 = E(g123, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,281.47724,50.600954)'})
    E(g124, 'use', {'xlink:href': '#image_47', 'x': '0', 'y': '0', 'width': '144', 'height': '232'})
    g125 = E(g1, 'mask', {'id': 'mask_102'})
    g126 = E(g125, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,280.56553,56.702295)'})
    E(g126, 'use', {'xlink:href': '#image_50', 'x': '0', 'y': '0', 'width': '141', 'height': '230'})
    g127 = E(g1, 'mask', {'id': 'mask_103'})
    g128 = E(g127, 'g', {'transform': 'matrix(.07013019,0,0,.07013018,298.0221,50.24446)'})
    E(g128, 'image', {'id': 'image_104', 'width': '240', 'height': '331', 'xlink:href': IMG('img_2567a2bdb5.png')})
    g129 = E(g1, 'mask', {'id': 'mask_106'})
    g130 = E(g129, 'g', {'transform': 'matrix(.070130188,0,0,.070130188,320.11314,46.176897)'})
    E(g130, 'image', {'id': 'image_107', 'width': '192', 'height': '191', 'xlink:href': IMG('img_6ac96ae127.png')})
    g131 = E(g1, 'mask', {'id': 'mask_109'})
    g132 = E(g131, 'g', {'transform': 'matrix(.070130188,0,0,.070130188,331.75489,45.756135)'})
    E(g132, 'image', {'id': 'image_110', 'width': '192', 'height': '192', 'xlink:href': IMG('img_dc030e80c1.png')})
    g133 = E(g1, 'mask', {'id': 'mask_112'})
    g134 = E(g133, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,228.31272,128.01883)'})
    E(g134, 'image', {'id': 'image_113', 'width': '1126', 'height': '599', 'xlink:href': IMG('img_347c729cbe.png')})
    g135 = E(g1, 'mask', {'id': 'mask_115'})
    g136 = E(g135, 'g', {'transform': 'matrix(.07013019,0,0,.070130188,305.73643,141.41368)'})
    E(g136, 'image', {'id': 'image_116', 'width': '168', 'height': '285', 'xlink:href': IMG('img_22bc79f021.png')})
    g137 = E(g1, 'mask', {'id': 'mask_118'})
    g138 = E(g137, 'g', {'transform': 'matrix(.070130188,0,0,.070130188,216.2503,142.46567)'})
    E(g138, 'image', {'id': 'image_119', 'width': '179', 'height': '285', 'xlink:href': IMG('img_3001207069.png')})
    g139 = E(g1, 'mask', {'id': 'mask_121'})
    g140 = E(g139, 'g', {'transform': 'matrix(.070130188,0,0,.070130188,27.249466,75.07055)'})
    E(g140, 'image', {'id': 'image_122', 'width': '285', 'height': '221', 'xlink:href': IMG('img_d9adbd9656.png')})
    g141 = E(g1, 'mask', {'id': 'mask_124'})
    g142 = E(g141, 'g', {'transform': 'matrix(.07013019,0,0,.0701302,18.833844,94.075839)'})
    E(g142, 'image', {'id': 'image_125', 'width': '523', 'height': '513', 'xlink:href': IMG('img_ff1c3dcf0a.png')})
    g143 = E(g1, 'mask', {'id': 'mask_127'})
    g144 = E(g143, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,42.754095,102.63754)'})
    E(g144, 'use', {'xlink:href': '#image_83', 'x': '0', 'y': '0', 'width': '80', 'height': '83'})
    g145 = E(g1, 'mask', {'id': 'mask_128'})
    g146 = E(g145, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,42.754095,113.01684)'})
    E(g146, 'use', {'xlink:href': '#image_83', 'x': '0', 'y': '0', 'width': '80', 'height': '83'})
    g147 = E(g1, 'mask', {'id': 'mask_129'})
    g148 = E(g147, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,24.660498,102.63754)'})
    E(g148, 'use', {'xlink:href': '#image_83', 'x': '0', 'y': '0', 'width': '80', 'height': '83'})
    g149 = E(g1, 'mask', {'id': 'mask_130'})
    g150 = E(g149, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,24.660498,113.01684)'})
    E(g150, 'use', {'xlink:href': '#image_83', 'x': '0', 'y': '0', 'width': '80', 'height': '83'})
    g151 = E(g1, 'mask', {'id': 'mask_131'})
    g152 = E(g151, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,33.707288,97.44792)'})
    E(g152, 'use', {'xlink:href': '#image_83', 'x': '0', 'y': '0', 'width': '80', 'height': '83'})
    g153 = E(g1, 'mask', {'id': 'mask_132'})
    g154 = E(g153, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,33.707288,107.827198)'})
    E(g154, 'use', {'xlink:href': '#image_83', 'x': '0', 'y': '0', 'width': '80', 'height': '83'})
    g155 = E(g1, 'mask', {'id': 'mask_133'})
    g156 = E(g155, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,33.707288,118.20645)'})
    E(g156, 'use', {'xlink:href': '#image_83', 'x': '0', 'y': '0', 'width': '80', 'height': '83'})
    g157 = E(g1, 'mask', {'id': 'mask_134'})
    g158 = E(g157, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,28.798178,100.95442)'})
    E(g158, 'use', {'xlink:href': '#image_23', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g159 = E(g1, 'mask', {'id': 'mask_135'})
    g160 = E(g159, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,28.798178,105.7233)'})
    E(g160, 'use', {'xlink:href': '#image_26', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g161 = E(g1, 'mask', {'id': 'mask_136'})
    g162 = E(g161, 'g', {'transform': 'matrix(.07013018,0,0,.070130188,27.255312,105.3025)'})
    E(g162, 'use', {'xlink:href': '#image_92', 'x': '0', 'y': '0', 'width': '142', 'height': '229'})
    g163 = E(g1, 'mask', {'id': 'mask_137'})
    g164 = E(g163, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,28.798178,111.614238)'})
    E(g164, 'use', {'xlink:href': '#image_43', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g165 = E(g1, 'mask', {'id': 'mask_138'})
    g166 = E(g165, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,28.93844,116.73372)'})
    E(g166, 'use', {'xlink:href': '#image_33', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g167 = E(g1, 'mask', {'id': 'mask_139'})
    g168 = E(g167, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,28.096877,99.20119)'})
    E(g168, 'use', {'xlink:href': '#image_50', 'x': '0', 'y': '0', 'width': '141', 'height': '230'})
    g169 = E(g1, 'mask', {'id': 'mask_140'})
    g170 = E(g169, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,38.19561,101.16483)'})
    E(g170, 'use', {'xlink:href': '#image_26', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g171 = E(g1, 'mask', {'id': 'mask_141'})
    g172 = E(g171, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,38.19561,111.75447)'})
    E(g172, 'use', {'xlink:href': '#image_26', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g173 = E(g1, 'mask', {'id': 'mask_142'})
    g174 = E(g173, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,38.19561,105.512889)'})
    E(g174, 'use', {'xlink:href': '#image_43', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g175 = E(g1, 'mask', {'id': 'mask_143'})
    g176 = E(g175, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,38.19561,116.593479)'})
    E(g176, 'use', {'xlink:href': '#image_43', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g177 = E(g1, 'mask', {'id': 'mask_144'})
    g178 = E(g177, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,36.442369,100.39339)'})
    E(g178, 'use', {'xlink:href': '#image_47', 'x': '0', 'y': '0', 'width': '144', 'height': '232'})
    g179 = E(g1, 'mask', {'id': 'mask_145'})
    g180 = E(g179, 'g', {'transform': 'matrix(.070130188,0,0,.070130188,35.530664,106.49472)'})
    E(g180, 'use', {'xlink:href': '#image_36', 'x': '0', 'y': '0', 'width': '141', 'height': '229'})
    g181 = E(g1, 'mask', {'id': 'mask_146'})
    g182 = E(g181, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,137.49411,165.25797)'})
    E(g182, 'image', {'id': 'image_147', 'width': '165', 'height': '161', 'xlink:href': IMG('img_9eb797935a.png')})
    g183 = E(g1, 'mask', {'id': 'mask_149'})
    g184 = E(g183, 'g', {'transform': 'matrix(.070130188,0,0,.070130188,26.478034,132.50717)'})
    E(g184, 'image', {'id': 'image_150', 'width': '285', 'height': '221', 'xlink:href': IMG('img_73345e7f69.png')})
    g185 = E(g1, 'mask', {'id': 'mask_152'})
    g186 = E(g185, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,189.18006,140.85265)'})
    E(g186, 'image', {'id': 'image_153', 'width': '416', 'height': '331', 'xlink:href': IMG('img_e96ef189c9.png')})
    g187 = E(g1, 'mask', {'id': 'mask_155'})
    g188 = E(g187, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,.67012867,51.296434)'})
    E(g188, 'image', {'id': 'image_156', 'width': '415', 'height': '331', 'xlink:href': IMG('img_ca3b8f3f3e.png')})
    g189 = E(root, 'g', {})
    g190 = E(g189, 'g', {'clip-path': 'url(#clip_1)'})
    g191 = E(g190, 'g', {'clip-path': 'url(#clip_2)'})
    g192 = E(g191, 'g', {'clip-path': 'url(#clip_3)'})
    E(g192, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M0 615H1231.855V.1636348H0Z', 'fill': P['c01']})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M.2363869 602.109H586.7091V9.963608H.2363869Z', 'fill': P['c02'], 'fill-opacity': '.3216'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M584.7454 605.6H1220.745V13.45455H584.7454Z', 'fill': P['c03']})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M426.0182 270.1454H587.4728V189.6364H426.0182Z', 'fill': P['c01']})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M425.0182 189.6364V197.6364H425.6849V189.6364ZM426.3515 189.6364V197.6364H427.0182V189.6364ZM425.0182 203.6364V205.6364H425.6849V203.6364ZM426.3515 203.6364V205.6364H427.0182V203.6364ZM425.0182 211.6364V219.6364H425.6849V211.6364ZM426.3515 211.6364V219.6364H427.0182V211.6364ZM425.0182 225.6364V227.6364H425.6849V225.6364ZM426.3515 225.6364V227.6364H427.0182V225.6364ZM425.0182 233.6364V241.6364H425.6849V233.6364ZM426.3515 233.6364V241.6364H427.0182V233.6364ZM425.0182 247.6364V249.6364H425.6849V247.6364ZM426.3515 247.6364V249.6364H427.0182V247.6364ZM425.0182 255.6364V263.6364H425.6849V255.6364ZM426.3515 255.6364V263.6364H427.0182V255.6364ZM425.0182 269.6364V271.1454H427.5091V270.4788H425.6849V269.6364ZM426.3515 269.6364V269.8121H427.5091V269.1454H427.0182ZM433.5091 271.1454H441.5091V270.4788H433.5091ZM433.5091 269.8121H441.5091V269.1454H433.5091ZM447.5091 271.1454H449.5091V270.4788H447.5091ZM447.5091 269.8121H449.5091V269.1454H447.5091ZM455.5091 271.1454H463.5091V270.4788H455.5091ZM455.5091 269.8121H463.5091V269.1454H455.5091ZM469.5091 271.1454H471.5091V270.4788H469.5091ZM469.5091 269.8121H471.5091V269.1454H469.5091ZM477.5091 271.1454H485.5091V270.4788H477.5091ZM477.5091 269.8121H485.5091V269.1454H477.5091ZM491.5091 271.1454H493.5091V270.4788H491.5091ZM491.5091 269.8121H493.5091V269.1454H491.5091ZM499.5091 271.1454H507.5091V270.4788H499.5091ZM499.5091 269.8121H507.5091V269.1454H499.5091ZM513.5091 271.1454H515.5091V270.4788H513.5091ZM513.5091 269.8121H515.5091V269.1454H513.5091ZM521.5091 271.1454H529.5091V270.4788H521.5091ZM521.5091 269.8121H529.5091V269.1454H521.5091ZM535.5091 271.1454H537.5091V270.4788H535.5091ZM535.5091 269.8121H537.5091V269.1454H535.5091ZM543.5091 271.1454H551.5091V270.4788H543.5091ZM543.5091 269.8121H551.5091V269.1454H543.5091ZM557.5091 271.1454H559.5091V270.4788H557.5091ZM557.5091 269.8121H559.5091V269.1454H557.5091ZM565.5091 271.1454H573.5091V270.4788H565.5091ZM565.5091 269.8121H573.5091V269.1454H565.5091ZM579.5091 271.1454H581.5091V270.4788H579.5091ZM579.5091 269.8121H581.5091V269.1454H579.5091ZM588.4728 270.109V262.109H587.8061V270.109ZM587.1394 270.109V262.109H586.4728V270.109ZM588.4728 256.109V254.109H587.8061V256.109ZM587.1394 256.109V254.109H586.4728V256.109ZM588.4728 248.109V240.109H587.8061V248.109ZM587.1394 248.109V240.109H586.4728V248.109ZM588.4728 234.109V232.109H587.8061V234.109ZM587.1394 234.109V232.109H586.4728V234.109ZM588.4728 226.109V218.109H587.8061V226.109ZM587.1394 226.109V218.109H586.4728V226.109ZM588.4728 212.109V210.109H587.8061V212.109ZM587.1394 212.109V210.109H586.4728V212.109ZM588.4728 204.109V196.109H587.8061V204.109ZM587.1394 204.109V196.109H586.4728V204.109ZM588.4728 190.109V188.6364H585.9454V189.303H587.8061V190.109ZM587.1394 190.109V189.9697H585.9454V190.6364H586.4728ZM579.9454 188.6364H571.9454V189.303H579.9454ZM579.9454 189.9697H571.9454V190.6364H579.9454ZM565.9454 188.6364H563.9454V189.303H565.9454ZM565.9454 189.9697H563.9454V190.6364H565.9454ZM557.9454 188.6364H549.9454V189.303H557.9454ZM557.9454 189.9697H549.9454V190.6364H557.9454ZM543.9454 188.6364H541.9454V189.303H543.9454ZM543.9454 189.9697H541.9454V190.6364H543.9454ZM535.9454 188.6364H527.9454V189.303H535.9454ZM535.9454 189.9697H527.9454V190.6364H535.9454ZM521.9454 188.6364H519.9454V189.303H521.9454ZM521.9454 189.9697H519.9454V190.6364H521.9454ZM513.9454 188.6364H505.9454V189.303H513.9454ZM513.9454 189.9697H505.9454V190.6364H513.9454ZM499.9454 188.6364H497.9454V189.303H499.9454ZM499.9454 189.9697H497.9454V190.6364H499.9454ZM491.9454 188.6364H483.9454V189.303H491.9454ZM491.9454 189.9697H483.9454V190.6364H491.9454ZM477.9454 188.6364H475.9454V189.303H477.9454ZM477.9454 189.9697H475.9454V190.6364H477.9454ZM469.9454 188.6364H461.9454V189.303H469.9454ZM469.9454 189.9697H461.9454V190.6364H469.9454ZM455.9454 188.6364H453.9454V189.303H455.9454ZM455.9454 189.9697H453.9454V190.6364H455.9454ZM447.9454 188.6364H439.9454V189.303H447.9454ZM447.9454 189.9697H439.9454V190.6364H447.9454ZM433.9454 188.6364H431.9454V189.303H433.9454ZM433.9454 189.9697H431.9454V190.6364H433.9454Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M52.70906 130.9454H177.291V64.83636H52.70906Z', 'fill': P['c01']})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M51.70906 64.83636V72.83636H52.37573V64.83636ZM53.0424 64.83636V72.83636H53.70906V64.83636ZM51.70906 78.83636V80.83636H52.37573V78.83636ZM53.0424 78.83636V80.83636H53.70906V78.83636ZM51.70906 86.83636V94.83636H52.37573V86.83636ZM53.0424 86.83636V94.83636H53.70906V86.83636ZM51.70906 100.8364V102.8364H52.37573V100.8364ZM53.0424 100.8364V102.8364H53.70906V100.8364ZM51.70906 108.8364V116.8364H52.37573V108.8364ZM53.0424 108.8364V116.8364H53.70906V108.8364ZM51.70906 122.8364V124.8364H52.37573V122.8364ZM53.0424 122.8364V124.8364H53.70906V122.8364ZM51.70906 130.8364V131.9454H60.60001V131.2788H52.37573V130.8364ZM53.0424 130.6121V130.6121H60.60001V129.9454H53.70906ZM66.60001 131.9454H68.60001V131.2788H66.60001ZM66.60001 130.6121H68.60001V129.9454H66.60001ZM74.60001 131.9454H82.60001V131.2788H74.60001ZM74.60001 130.6121H82.60001V129.9454H74.60001ZM88.60001 131.9454H90.60001V131.2788H88.60001ZM88.60001 130.6121H90.60001V129.9454H88.60001ZM96.60001 131.9454H104.6V131.2788H96.60001ZM96.60001 130.6121H104.6V129.9454H96.60001ZM110.6 131.9454H112.6V131.2788H110.6ZM110.6 130.6121H112.6V129.9454H110.6ZM118.6 131.9454H126.6V131.2788H118.6ZM118.6 130.6121H126.6V129.9454H118.6ZM132.6 131.9454H134.6V131.2788H132.6ZM132.6 130.6121H134.6V129.9454H132.6ZM140.6 131.9454H148.6V131.2788H140.6ZM140.6 130.6121H148.6V129.9454H140.6ZM154.6 131.9454H156.6V131.2788H154.6ZM154.6 130.6121H156.6V129.9454H154.6ZM162.6 131.9454H170.6V131.2788H162.6ZM162.6 130.6121H170.6V129.9454H162.6ZM176.6 131.9454H178.291V129.6364H177.6243V131.2788H176.6ZM176.6 130.6121H176.9576V129.6364H176.291V129.9454ZM178.291 123.6364V115.6364H177.6243V123.6364ZM176.9576 123.6364V115.6364H176.291V123.6364ZM178.291 109.6364V107.6364H177.6243V109.6364ZM176.9576 109.6364V107.6364H176.291V109.6364ZM178.291 101.6364V93.63636H177.6243V101.6364ZM176.9576 101.6364V93.63636H176.291V101.6364ZM178.291 87.63636V85.63636H177.6243V87.63636ZM176.9576 87.63636V85.63636H176.291V87.63636ZM178.291 79.63636V71.63636H177.6243V79.63636ZM176.9576 79.63636V71.63636H176.291V79.63636ZM178.291 65.63636V63.83636H176.091V64.50303H177.6243V65.63636ZM176.9576 65.63636V65.16969H176.091V65.83636H176.291ZM170.091 63.83636H162.091V64.50303H170.091ZM170.091 65.16969H162.091V65.83636H170.091ZM156.091 63.83636H154.091V64.50303H156.091ZM156.091 65.16969H154.091V65.83636H156.091ZM148.091 63.83636H140.091V64.50303H148.091ZM148.091 65.16969H140.091V65.83636H148.091ZM134.091 63.83636H132.091V64.50303H134.091ZM134.091 65.16969H132.091V65.83636H134.091ZM126.091 63.83636H118.091V64.50303H126.091ZM126.091 65.16969H118.091V65.83636H126.091ZM112.091 63.83636H110.091V64.50303H112.091ZM112.091 65.16969H110.091V65.83636H112.091ZM104.091 63.83636H96.09095V64.50303H104.091ZM104.091 65.16969H96.09095V65.83636H104.091ZM90.09095 63.83636H88.09095V64.50303H90.09095ZM90.09095 65.16969H88.09095V65.83636H90.09095ZM82.09095 63.83636H74.09095V64.50303H82.09095ZM82.09095 65.16969H74.09095V65.83636H82.09095ZM68.09095 63.83636H66.09095V64.50303H68.09095ZM68.09095 65.16969H66.09095V65.83636H68.09095ZM60.09095 63.83636H52.70906V64.50303H60.09095ZM60.09095 65.16969H52.70906V65.83636H60.09095Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M369.9454 128.3272H525.0728V57.19999H369.9454Z', 'fill': P['c01']})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M368.9454 57.19999V65.19999H369.6121V57.19999ZM370.2788 57.19999V65.19999H370.9454V57.19999ZM368.9454 71.19999V73.19999H369.6121V71.19999ZM370.2788 71.19999V73.19999H370.9454V71.19999ZM368.9454 79.19999V87.19999H369.6121V79.19999ZM370.2788 79.19999V87.19999H370.9454V79.19999ZM368.9454 93.19999V95.19999H369.6121V93.19999ZM370.2788 93.19999V95.19999H370.9454V93.19999ZM368.9454 101.2V109.2H369.6121V101.2ZM370.2788 101.2V109.2H370.9454V101.2ZM368.9454 115.2V117.2H369.6121V115.2ZM370.2788 115.2V117.2H370.9454V115.2ZM368.9454 123.2V129.3272H372.8182V128.6606H369.6121V123.2ZM370.2788 123.2V127.9939H372.8182V127.3272H370.9454V123.2ZM378.8182 129.3272H380.8182V128.6606H378.8182ZM378.8182 127.9939H380.8182V127.3272H378.8182ZM386.8182 129.3272H394.8182V128.6606H386.8182ZM386.8182 127.9939H394.8182V127.3272H386.8182ZM400.8182 129.3272H402.8182V128.6606H400.8182ZM400.8182 127.9939H402.8182V127.3272H400.8182ZM408.8182 129.3272H416.8182V128.6606H408.8182ZM408.8182 127.9939H416.8182V127.3272H408.8182ZM422.8182 129.3272H424.8182V128.6606H422.8182ZM422.8182 127.9939H424.8182V127.3272H422.8182ZM430.8182 129.3272H438.8182V128.6606H430.8182ZM430.8182 127.9939H438.8182V127.3272H430.8182ZM444.8182 129.3272H446.8182V128.6606H444.8182ZM444.8182 127.9939H446.8182V127.3272H444.8182ZM452.8182 129.3272H460.8182V128.6606H452.8182ZM452.8182 127.9939H460.8182V127.3272H452.8182ZM466.8182 129.3272H468.8182V128.6606H466.8182ZM466.8182 127.9939H468.8182V127.3272H466.8182ZM474.8182 129.3272H482.8182V128.6606H474.8182ZM474.8182 127.9939H482.8182V127.3272H474.8182ZM488.8182 129.3272H490.8182V128.6606H488.8182ZM488.8182 127.9939H490.8182V127.3272H488.8182ZM496.8182 129.3272H504.8182V128.6606H496.8182ZM496.8182 127.9939H504.8182V127.3272H496.8182ZM510.8182 129.3272H512.8182V128.6606H510.8182ZM510.8182 127.9939H512.8182V127.3272H510.8182ZM518.8182 129.3272H526.0728V126.5818H525.4061V128.6606H518.8182ZM518.8182 127.9939H524.7394V126.5818H524.0728V127.3272H518.8182ZM526.0728 120.5818V118.5818H525.4061V120.5818ZM524.7394 120.5818V118.5818H524.0728V120.5818ZM526.0728 112.5818V104.5818H525.4061V112.5818ZM524.7394 112.5818V104.5818H524.0728V112.5818ZM526.0728 98.5818V96.5818H525.4061V98.5818ZM524.7394 98.5818V96.5818H524.0728V98.5818ZM526.0728 90.5818V82.5818H525.4061V90.5818ZM524.7394 90.5818V82.5818H524.0728V90.5818ZM526.0728 76.5818V74.5818H525.4061V76.5818ZM524.7394 76.5818V74.5818H524.0728V76.5818ZM526.0728 68.5818V60.5818H525.4061V68.5818ZM524.7394 68.5818V60.5818H524.0728V68.5818ZM522.4546 56.19999H520.4546V56.86666H522.4546ZM522.4546 57.53332H520.4546V58.19999H522.4546ZM514.4546 56.19999H506.4546V56.86666H514.4546ZM514.4546 57.53332H506.4546V58.19999H514.4546ZM500.4546 56.19999H498.4546V56.86666H500.4546ZM500.4546 57.53332H498.4546V58.19999H500.4546ZM492.4546 56.19999H484.4546V56.86666H492.4546ZM492.4546 57.53332H484.4546V58.19999H492.4546ZM478.4546 56.19999H476.4546V56.86666H478.4546ZM478.4546 57.53332H476.4546V58.19999H478.4546ZM470.4546 56.19999H462.4546V56.86666H470.4546ZM470.4546 57.53332H462.4546V58.19999H470.4546ZM456.4546 56.19999H454.4546V56.86666H456.4546ZM456.4546 57.53332H454.4546V58.19999H456.4546ZM448.4546 56.19999H440.4546V56.86666H448.4546ZM448.4546 57.53332H440.4546V58.19999H448.4546ZM434.4546 56.19999H432.4546V56.86666H434.4546ZM434.4546 57.53332H432.4546V58.19999H434.4546ZM426.4546 56.19999H418.4546V56.86666H426.4546ZM426.4546 57.53332H418.4546V58.19999H426.4546ZM412.4546 56.19999H410.4546V56.86666H412.4546ZM412.4546 57.53332H410.4546V58.19999H412.4546ZM404.4546 56.19999H396.4546V56.86666H404.4546ZM404.4546 57.53332H396.4546V58.19999H404.4546ZM390.4546 56.19999H388.4546V56.86666H390.4546ZM390.4546 57.53332H388.4546V58.19999H390.4546ZM382.4546 56.19999H374.4546V56.86666H382.4546ZM382.4546 57.53332H374.4546V58.19999H382.4546Z'})
    g193 = E(g191, 'g', {'mask': 'url(#mask_4)'})
    g194 = E(g193, 'g', {'transform': 'matrix(.07013019,0,0,.07013018,29.213112,50.80551)'})
    E(g194, 'image', {'id': 'image_6', 'width': '257', 'height': '331', 'xlink:href': IMG('img_94d0086fc0.png')})
    E(g191, 'path', {'transform': 'matrix(0,.00002530945,-.00002530945,-0,44.96319,48.111345)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M274320 590204C198568.6 590204 137160 579969.8 137160 567345.2V317960.8C137160 305336.2 75751.38 295102 0 295102 75751.38 295102 137160 284867.8 137160 272243.2V22858.79C137160 10234.23 198568.6 0 274320 0'})
    x195 = E(g191, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 17.878005 232.3024)', 'font-size': '110', 'font-family': F['f01']})
    S(x195, 't0001', x='0 73.337009 132.00002 185.66902 240.66902 277.332 320.298 375.298 411.961 442.321 497.321 527.681', y='-2818', n=12)
    x196 = E(g191, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 26.366972 241.55959)', 'font-size': '110', 'font-family': F['f01']})
    S(x196, 't0002', x='0 71.36801 132.72602 194.08402 224.42201 285.78004', y='-2818', n=6)
    g197 = E(g191, 'g', {'mask': 'url(#mask_7)'})
    g198 = E(g197, 'g', {'transform': 'matrix(.07013019,0,0,.07013018,50.25216,50.735376)'})
    E(g198, 'image', {'id': 'image_9', 'width': '257', 'height': '331', 'xlink:href': IMG('img_f62c813224.png')})
    g199 = E(g191, 'g', {'mask': 'url(#mask_10)'})
    g200 = E(g199, 'g', {'transform': 'matrix(.070130158,0,0,.0701302,72.763957,43.161325)'})
    E(g200, 'image', {'id': 'image_12', 'width': '531', 'height': '513', 'xlink:href': IMG('img_297378f28a.png')})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M320.0874 475.4545C327.6205 475.4545 333.7273 469.3478 333.7273 461.8147V386.3308C333.7273 378.7977 327.6205 372.6909 320.0874 372.6909H240.6762C233.1432 372.6909 227.0364 378.7977 227.0364 386.3308V461.8147C227.0364 469.3478 233.1432 475.4545 240.6762 475.4545Z', 'fill': P['c05'], 'fill-opacity': '.9451', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(0,.00002530945,-.00002530945,-0,107.869968,43.97368)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 173226C0 77555.9 77555.93 0 173226 0H1131872C1227542 0 1305098 77555.9 1305098 173226V1181748C1305098 1277418 1227542 1354974 1131872 1354974H173226C77555.93 1354974 0 1277418 0 1181748Z'})
    g201 = E(g191, 'g', {'mask': 'url(#mask_13)'})
    g202 = E(g201, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,96.684207,51.723035)'})
    E(g202, 'image', {'id': 'image_15', 'width': '79', 'height': '83', 'xlink:href': IMG('img_716763a942.png')})
    g203 = E(g191, 'g', {'mask': 'url(#mask_16)'})
    g204 = E(g203, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,96.684207,62.10232)'})
    E(g204, 'use', {'xlink:href': '#image_15', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g205 = E(g191, 'g', {'mask': 'url(#mask_17)'})
    g206 = E(g205, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,78.590618,51.723035)'})
    E(g206, 'use', {'xlink:href': '#image_15', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g207 = E(g191, 'g', {'mask': 'url(#mask_18)'})
    g208 = E(g207, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,78.590618,62.10232)'})
    E(g208, 'use', {'xlink:href': '#image_15', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g209 = E(g191, 'g', {'mask': 'url(#mask_19)'})
    g210 = E(g209, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,87.63739,46.533414)'})
    E(g210, 'use', {'xlink:href': '#image_15', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g211 = E(g191, 'g', {'mask': 'url(#mask_20)'})
    g212 = E(g211, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,87.63739,56.91267)'})
    E(g212, 'use', {'xlink:href': '#image_15', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g213 = E(g191, 'g', {'mask': 'url(#mask_21)'})
    g214 = E(g213, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,87.63739,67.29195)'})
    E(g214, 'use', {'xlink:href': '#image_15', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g215 = E(g191, 'g', {'mask': 'url(#mask_22)'})
    g216 = E(g215, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,82.72829,50.039918)'})
    E(g216, 'image', {'id': 'image_24', 'width': '100', 'height': '59', 'xlink:href': IMG('img_0854421779.png')})
    g217 = E(g191, 'g', {'mask': 'url(#mask_25)'})
    g218 = E(g217, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,82.72829,54.808778)'})
    E(g218, 'image', {'id': 'image_27', 'width': '100', 'height': '59', 'xlink:href': IMG('img_cb10c36269.png')})
    g219 = E(g191, 'g', {'mask': 'url(#mask_28)'})
    g220 = E(g219, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,81.185428,54.317857)'})
    E(g220, 'image', {'id': 'image_30', 'width': '141', 'height': '230', 'xlink:href': IMG('img_b0dccc61db.png')})
    g221 = E(g191, 'g', {'mask': 'url(#mask_31)'})
    g222 = E(g221, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,82.65815,60.699724)'})
    E(g222, 'use', {'xlink:href': '#image_24', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g223 = E(g191, 'g', {'mask': 'url(#mask_32)'})
    g224 = E(g223, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,82.86856,65.74907)'})
    E(g224, 'image', {'id': 'image_34', 'width': '99', 'height': '59', 'xlink:href': IMG('img_856af3ef9e.png')})
    g225 = E(g191, 'g', {'mask': 'url(#mask_35)'})
    g226 = E(g225, 'g', {'transform': 'matrix(.070130188,0,0,.070130188,82.02699,48.286668)'})
    E(g226, 'image', {'id': 'image_37', 'width': '141', 'height': '229', 'xlink:href': IMG('img_09f3b4956c.png')})
    g227 = E(g191, 'g', {'mask': 'url(#mask_38)'})
    g228 = E(g227, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,92.12575,50.25032)'})
    E(g228, 'use', {'xlink:href': '#image_34', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g229 = E(g191, 'g', {'mask': 'url(#mask_39)'})
    g230 = E(g229, 'g', {'transform': 'matrix(.070130188,0,0,.0701302,92.12575,60.83995)'})
    E(g230, 'image', {'id': 'image_41', 'width': '99', 'height': '58', 'xlink:href': IMG('img_e90aeb3f19.png')})
    g231 = E(g191, 'g', {'mask': 'url(#mask_42)'})
    g232 = E(g231, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,92.12575,54.598375)'})
    E(g232, 'image', {'id': 'image_44', 'width': '99', 'height': '59', 'xlink:href': IMG('img_bdb7082294.png')})
    g233 = E(g191, 'g', {'mask': 'url(#mask_45)'})
    g234 = E(g233, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,92.12575,65.67896)'})
    E(g234, 'use', {'xlink:href': '#image_44', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g235 = E(g191, 'g', {'mask': 'url(#mask_46)'})
    g236 = E(g235, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,90.37247,49.478868)'})
    E(g236, 'image', {'id': 'image_48', 'width': '144', 'height': '232', 'xlink:href': IMG('img_a7fb01d633.png')})
    g237 = E(g191, 'g', {'mask': 'url(#mask_49)'})
    g238 = E(g237, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,89.4608,55.51007)'})
    E(g238, 'image', {'id': 'image_51', 'width': '141', 'height': '230', 'xlink:href': IMG('img_a1f324e8d7.png')})
    x239 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 69.841327 281.95457)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x239, 't0003', x='0 59.6528 110.65761 161.66242 186.90723 237.91202', y='-2818', n=6)
    x240 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 88.288188 281.95457)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x240, 't0004', x='0 45.834398 96.8208 142.6552 193.6416 244.628 290.4624', y='-2818', n=7)
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M466.8738 454.6359C473.8965 460.9817 474.8997 471.742 474.0971 478.6396 473.2946 485.5372 455.437 491.745 462.0584 496.0215 468.6797 500.298 497.3721 503.8848 513.8251 504.2986 530.2781 504.7125 551.3461 503.195 560.7764 498.5046 570.2069 493.8143 571.21 482.2263 570.4075 476.1564 569.605 470.0866 554.9577 467.1896 555.961 462.0853 556.9642 456.9811 571.6114 451.601 576.4269 445.5311 581.2424 439.4613 584.4528 430.9082 584.8541 425.666 585.2555 420.4239 577.2296 419.4582 578.8347 414.0781 580.4399 408.698 591.0742 400.6968 594.4852 393.3853 597.8962 386.0739 603.7149 376.4173 599.3007 370.2094 594.8864 364.0016 576.8282 354.7588 567.9998 356.1384 559.1714 357.5179 556.1616 375.7275 546.3299 378.4866 536.4983 381.2456 521.6504 375.7275 509.0097 372.6925 496.3689 369.6576 480.1165 359.0354 470.4854 360.2769 460.8544 361.5184 459.2492 375.0378 451.2233 380.1419 443.1974 385.2461 426.5439 385.3841 422.3303 390.9022 418.1168 396.4203 424.3368 404.9733 425.9419 413.2504 427.5471 421.5276 425.1393 433.8053 431.9612 440.5649 438.7832 447.3245 459.8512 448.2902 466.8738 454.6359Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M343.9818 457.4727H510.187V455.4727H343.9818ZM509.187 459.4727 515.187 456.4727 509.187 453.4727Z'})
    x241 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 112.6367 243.59337)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x241, 't0005', x='0 42.439599 71.7232 117.566799 193.7704 239.614 264.8496', y='-2818', n=7)
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M344.6364 417.7636 485.8719 417.7635V415.7635L344.6364 415.7636ZM484.8719 419.7635 490.8719 416.7635 484.8719 413.7635Z'})
    x242 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 112.86473 256.4272)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x242, 't0006', x='0 42.439599 71.7232 117.566799 193.7704 239.614 264.8496', y='-2818', n=7)
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M383.2546 390.5818C383.2546 392.7508 384.964 394.509 387.0728 394.509 389.1815 394.509 390.891 392.7508 390.891 390.5818 390.891 388.4128 389.1815 386.6546 387.0728 386.6546 384.964 386.6546 383.2546 388.4128 383.2546 390.5818Z', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,123.78953,69.99198)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 49876C0 22330.24 21710.16 0 48491 0 75271.84 0 96982 22330.24 96982 49876 96982 77421.75 75271.84 99752 48491 99752 21710.16 99752 0 77421.75 0 49876Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M364.7091 390.3636C364.7091 392.5326 366.4185 394.2909 368.5273 394.2909 370.636 394.2909 372.3455 392.5326 372.3455 390.3636 372.3455 388.1947 370.636 386.4364 368.5273 386.4364 366.4185 386.4364 364.7091 388.1947 364.7091 390.3636Z', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,117.828449,70.06209)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 49876.5C0 22330.47 21710.16 0 48491 0 75271.84 0 96982 22330.47 96982 49876.5 96982 77422.53 75271.84 99753 48491 99753 21710.16 99753 0 77422.53 0 49876.5Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M401.5818 390.5818C401.5818 392.7508 403.3401 394.509 405.5091 394.509 407.6781 394.509 409.4364 392.7508 409.4364 390.5818 409.4364 388.4128 407.6781 386.6546 405.5091 386.6546 403.3401 386.6546 401.5818 388.4128 401.5818 390.5818Z', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,129.68042,69.99198)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 49876C0 22330.24 22330.47 0 49876.5 0 77422.53 0 99753 22330.24 99753 49876 99753 77421.75 77422.53 99752 49876.5 99752 22330.47 99752 0 77421.75 0 49876Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M499.6546 455.2727C499.6546 467.2021 509.3252 476.8727 521.2546 476.8727 533.1839 476.8727 542.8546 467.2021 542.8546 455.2727 542.8546 443.3434 533.1839 433.6727 521.2546 433.6727 509.3252 433.6727 499.6546 443.3434 499.6546 455.2727Z', 'fill': P['c01'], 'fill-opacity': '.1412', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,161.20398,43.517824)', 'stroke-width': '22225', 'stroke-linecap': 'butt', 'stroke-dasharray': '66675,22225', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 274320C0 122817.2 122817.2 0 274320 0 425822.8 0 548640 122817.2 548640 274320 548640 425822.8 425822.8 548640 274320 548640 122817.2 548640 0 425822.8 0 274320Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M515.9091 455.9273C515.9091 458.759 518.2046 461.0545 521.0364 461.0545 523.8681 461.0545 526.1636 458.759 526.1636 455.9273 526.1636 453.0955 523.8681 450.8 521.0364 450.8 518.2046 450.8 515.9091 453.0955 515.9091 455.9273Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,166.42868,48.602266)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 65116.5C0 29153.65 29153.65 0 65116.5 0 101079.3 0 130233 29153.65 130233 65116.5 130233 101079.3 101079.3 130233 65116.5 130233 29153.65 130233 0 101079.3 0 65116.5Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M522.2364 467.9273C522.2364 470.759 524.4831 473.0545 527.2546 473.0545 530.0261 473.0545 532.2728 470.759 532.2728 467.9273 532.2728 465.0955 530.0261 462.8 527.2546 462.8 524.4831 462.8 522.2364 465.0955 522.2364 467.9273Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,168.46244,44.745103)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 65116.5C0 29153.65 28533.34 0 63731 0 98928.65 0 127462 29153.65 127462 65116.5 127462 101079.3 98928.65 130233 63731 130233 28533.34 130233 0 101079.3 0 65116.5Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M475.8728 415.7818C475.8728 427.7111 485.5434 437.3818 497.4728 437.3818 509.4021 437.3818 519.0728 427.7111 519.0728 415.7818 519.0728 403.8524 509.4021 394.1818 497.4728 394.1818 485.5434 394.1818 475.8728 403.8524 475.8728 415.7818Z', 'fill': P['c01'], 'fill-opacity': '.1412', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,153.55979,56.21138)', 'stroke-width': '22225', 'stroke-linecap': 'butt', 'stroke-dasharray': '66675,22225', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 274320C0 122817.2 122817.2 0 274320 0 425822.8 0 548640 122817.2 548640 274320 548640 425822.8 425822.8 548640 274320 548640 122817.2 548640 0 425822.8 0 274320Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M492.1273 416.4363C492.1273 419.2681 494.4228 421.5636 497.2545 421.5636 500.0863 421.5636 502.3818 419.2681 502.3818 416.4363 502.3818 413.6046 500.0863 411.309 497.2545 411.309 494.4228 411.309 492.1273 413.6046 492.1273 416.4363Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,158.78449,61.295824)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 65116.5C0 29153.65 29153.65 0 65116.5 0 101079.3 0 130233 29153.65 130233 65116.5 130233 101079.3 101079.3 130233 65116.5 130233 29153.65 130233 0 101079.3 0 65116.5Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M485.3636 426.0363C485.3636 428.8681 487.6592 431.1636 490.4909 431.1636 493.3226 431.1636 495.6182 428.8681 495.6182 426.0363 495.6182 423.2046 493.3226 420.909 490.4909 420.909 487.6592 420.909 485.3636 423.2046 485.3636 426.0363Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,156.61042,58.2101)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 65116.5C0 29153.65 29153.65 0 65116.5 0 101079.3 0 130233 29153.65 130233 65116.5 130233 101079.3 101079.3 130233 65116.5 130233 29153.65 130233 0 101079.3 0 65116.5Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M489.5446 425.3772 477.9952 436.4502 479.3793 437.8939 490.9287 426.8209ZM473.6641 440.6025 472.2205 441.9867 473.6046 443.4303 475.0483 442.0462ZM467.8894 446.139 456.34 457.212 457.7241 458.6557 469.2735 447.5827ZM452.009 461.3644 450.5653 462.7485 451.9494 464.1922 453.3931 462.8081ZM446.2343 466.9009 434.6848 477.9738 436.069 479.4175 447.6184 468.3446ZM430.3538 482.1262 428.9101 483.5103 430.2943 484.954 431.7379 483.5699ZM424.5791 487.6627 418.4626 493.5269 419.8467 494.9706 425.9632 489.1064ZM417.8003 491.3912 415.5455 497.709 421.9527 495.7222Z'})
    x243 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 87.835689 222.0634)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x243, 't0007', x='0 61.2996 86.5352 137.5308 173.0704 198.306 244.1496 274.5372 299.7728 345.6164 391.46 442.4556 467.6912 513.5348 543.92239', y='-2818', n=15)
    x244 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 127.733188 222.0634)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x244, 't0008', x='0', y='-2818', n=1)
    x245 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 130.98767 223.39588)', 'font-size': '66.99999', 'font-family': F['f04']})
    S(x245, 't0009', x='0', y='-2818', n=1)
    x246 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 89.322299 229.77773)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x246, 't0010', x='0 71.0424 96.26879 121.495189 172.48159 197.708 222.9344 273.9208 319.75523 365.58964 416.57606 441.80244 467.0288 538.0712', y='-2818', n=14)
    x247 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 128.81803 229.77773)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x247, 't0011', x='0', y='-2818', n=1)
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M525.2124 470.2673 519.5272 485.2232 521.3967 485.9338 527.0819 470.9779ZM517.3952 490.8316 516.6846 492.7011 518.5541 493.4117 519.2647 491.5423ZM514.5526 498.3096 508.8965 513.1892 510.7659 513.8998 516.4221 499.0202ZM507.3823 511.5437 508.0546 518.2182 512.9908 513.6757Z'})
    x248 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 128.55649 214.76987)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x248, 't0012', x='0 61.2996 86.5352 137.5308 173.0704 198.306 244.1496 274.5372 299.7728 345.6164 391.46 442.4556 467.6912 513.5348 543.92239', y='-2818', n=15)
    x249 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 168.45398 214.76987)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x249, 't0013', x='0', y='-2818', n=1)
    x250 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 171.70847 216.10233)', 'font-size': '66.99999', 'font-family': F['f04']})
    S(x250, 't0014', x='0', y='-2818', n=1)
    x251 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 175.18955 214.76987)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x251, 't0015', x='0 71.0424 96.26879 121.495189 172.48159', y='-2818', n=5)
    x252 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 143.88388 223.11536)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x252, 't0016', x='0 25.208 76.176 121.992 167.808 218.776 243.98401 269.19203 340.21604', y='-2818', n=9)
    x253 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 169.51792 223.11536)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x253, 't0017', x='0', y='-2818', n=1)
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M650.9636 390.3636C650.9636 392.5326 652.7219 394.2909 654.8909 394.2909 657.0599 394.2909 658.8182 392.5326 658.8182 390.3636 658.8182 388.1947 657.0599 386.4364 654.8909 386.4364 652.7219 386.4364 650.9636 388.1947 650.9636 390.3636Z', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,209.83924,70.06209)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 49876.5C0 22330.47 22330.47 0 49876.5 0 77422.53 0 99753 22330.47 99753 49876.5 99753 77422.53 77422.53 99753 49876.5 99753 22330.47 99753 0 77422.53 0 49876.5Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M632.4182 389.9273C632.4182 392.0962 634.1765 393.8545 636.3455 393.8545 638.5145 393.8545 640.2728 392.0962 640.2728 389.9273 640.2728 387.7583 638.5145 386 636.3455 386 634.1765 386 632.4182 387.7583 632.4182 389.9273Z', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,203.87818,70.20236)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 49876.5C0 22330.47 22330.47 0 49876.5 0 77422.53 0 99753 22330.47 99753 49876.5 99753 77422.53 77422.53 99753 49876.5 99753 22330.47 99753 0 77422.53 0 49876.5Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M669.5091 390.3636C669.5091 392.5326 671.2674 394.2909 673.4364 394.2909 675.6053 394.2909 677.3636 392.5326 677.3636 390.3636 677.3636 388.1947 675.6053 386.4364 673.4364 386.4364 671.2674 386.4364 669.5091 388.1947 669.5091 390.3636Z', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,215.8003,70.06209)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 49876.5C0 22330.47 22330.47 0 49876.5 0 77422.53 0 99753 22330.47 99753 49876.5 99753 77422.53 77422.53 99753 49876.5 99753 22330.47 99753 0 77422.53 0 49876.5Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M720.3454 419.0727H761.2874V417.0727H720.3454ZM760.2874 421.0727 766.2874 418.0727 760.2874 415.0727Z'})
    x254 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 195.9313 261.40644)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x254, 't0018', x='0 41.8232 92.8464 138.71759 184.58879 235.61199 260.7832 285.9544 357.0336', y='-2818', n=9)
    x255 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 222.73056 261.40644)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x255, 't0019', x='0', y='-2818', n=1)
    x256 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 196.5734 250.11548)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x256, 't0020', x='0 41.8232 92.8464 138.71759 184.58879 235.61199 260.7832 285.9544 357.0336', y='-2818', n=9)
    x257 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 223.37262 250.11548)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x257, 't0021', x='0', y='-2818', n=1)
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M548.4182 456.8182 589.3602 456.8181V454.8181L548.4182 454.8182ZM588.3602 458.8181 594.3602 455.8181 588.3602 452.8181Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M523.3273 418.4182 588.0638 418.4181V416.4181L523.3273 416.4182ZM587.0638 420.4181 593.0638 417.4181 587.0638 414.4181Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M720.3454 452.0182 761.2874 452.0181V450.0181L720.3454 450.0182ZM760.2874 454.0181 766.2874 451.0181 760.2874 448.0181Z'})
    g258 = E(g191, 'g', {'mask': 'url(#mask_52)'})
    g259 = E(g258, 'g', {'transform': 'matrix(.07013017,0,0,.0701302,245.63486,44.493783)'})
    E(g259, 'image', {'id': 'image_54', 'width': '763', 'height': '513', 'xlink:href': IMG('img_3484ff3985.png')})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M908.5238 471.309C916.0568 471.309 922.1636 465.2022 922.1636 457.6692V382.1852C922.1636 374.6521 916.0568 368.5454 908.5238 368.5454H778.4943C770.9613 368.5454 764.8545 374.6521 764.8545 382.1852V457.6692C764.8545 465.2022 770.9613 471.309 778.4943 471.309Z', 'fill': P['c05'], 'fill-opacity': '.9451', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(0,.00002530945,-.00002530945,-0,297.01106,45.306169)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 173225.7C0 77555.78 77555.83 0 173225.8 0H1131872C1227542 0 1305098 77555.78 1305098 173225.7V1824599C1305098 1920269 1227542 1997825 1131872 1997825H173225.8C77555.83 1997825 0 1920269 0 1824599Z'})
    g260 = E(g191, 'g', {'mask': 'url(#mask_55)'})
    g261 = E(g260, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,269.5551,53.055524)'})
    E(g261, 'use', {'xlink:href': '#image_15', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g262 = E(g191, 'g', {'mask': 'url(#mask_56)'})
    g263 = E(g262, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,269.5551,63.434789)'})
    E(g263, 'use', {'xlink:href': '#image_15', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g264 = E(g191, 'g', {'mask': 'url(#mask_57)'})
    g265 = E(g264, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,251.46152,53.055524)'})
    E(g265, 'use', {'xlink:href': '#image_15', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g266 = E(g191, 'g', {'mask': 'url(#mask_58)'})
    g267 = E(g266, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,251.46152,63.434789)'})
    E(g267, 'use', {'xlink:href': '#image_15', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g268 = E(g191, 'g', {'mask': 'url(#mask_59)'})
    g269 = E(g268, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,260.5083,47.86587)'})
    E(g269, 'use', {'xlink:href': '#image_15', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g270 = E(g191, 'g', {'mask': 'url(#mask_60)'})
    g271 = E(g270, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,260.5083,58.24516)'})
    E(g271, 'use', {'xlink:href': '#image_15', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g272 = E(g191, 'g', {'mask': 'url(#mask_61)'})
    g273 = E(g272, 'g', {'transform': 'matrix(.07013017,0,0,.07013018,260.5083,68.62443)'})
    E(g273, 'use', {'xlink:href': '#image_15', 'x': '0', 'y': '0', 'width': '79', 'height': '83'})
    g274 = E(g191, 'g', {'mask': 'url(#mask_62)'})
    g275 = E(g274, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,255.59918,51.372407)'})
    E(g275, 'use', {'xlink:href': '#image_24', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g276 = E(g191, 'g', {'mask': 'url(#mask_63)'})
    g277 = E(g276, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,255.59918,56.141237)'})
    E(g277, 'use', {'xlink:href': '#image_27', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g278 = E(g191, 'g', {'mask': 'url(#mask_64)'})
    g279 = E(g278, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,254.05634,55.650346)'})
    E(g279, 'image', {'id': 'image_66', 'width': '142', 'height': '230', 'xlink:href': IMG('img_95b43cb03d.png')})
    g280 = E(g191, 'g', {'mask': 'url(#mask_67)'})
    g281 = E(g280, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,255.52906,62.03218)'})
    E(g281, 'use', {'xlink:href': '#image_24', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g282 = E(g191, 'g', {'mask': 'url(#mask_68)'})
    g283 = E(g282, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,255.73944,67.151699)'})
    E(g283, 'use', {'xlink:href': '#image_34', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g284 = E(g191, 'g', {'mask': 'url(#mask_69)'})
    g285 = E(g284, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,254.89789,49.619127)'})
    E(g285, 'use', {'xlink:href': '#image_51', 'x': '0', 'y': '0', 'width': '141', 'height': '230'})
    g286 = E(g191, 'g', {'mask': 'url(#mask_70)'})
    g287 = E(g286, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,264.9966,51.58278)'})
    E(g287, 'use', {'xlink:href': '#image_34', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g288 = E(g191, 'g', {'mask': 'url(#mask_71)'})
    g289 = E(g288, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,264.9966,62.172456)'})
    E(g289, 'use', {'xlink:href': '#image_34', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g290 = E(g191, 'g', {'mask': 'url(#mask_72)'})
    g291 = E(g290, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,264.9966,55.930864)'})
    E(g291, 'use', {'xlink:href': '#image_44', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g292 = E(g191, 'g', {'mask': 'url(#mask_73)'})
    g293 = E(g292, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,264.9966,67.01142)'})
    E(g293, 'use', {'xlink:href': '#image_44', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g294 = E(g191, 'g', {'mask': 'url(#mask_74)'})
    g295 = E(g294, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,263.24339,50.811357)'})
    E(g295, 'use', {'xlink:href': '#image_48', 'x': '0', 'y': '0', 'width': '144', 'height': '232'})
    g296 = E(g191, 'g', {'mask': 'url(#mask_75)'})
    g297 = E(g296, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,262.33168,56.842538)'})
    E(g297, 'use', {'xlink:href': '#image_51', 'x': '0', 'y': '0', 'width': '141', 'height': '230'})
    x298 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 250.02472 284.19874)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x298, 't0022', x='0 59.6528 110.65761 161.66242 186.90723', y='-2818', n=5)
    x299 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 266.70375 284.19874)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x299, 't0023', x='0', y='-2818', n=1)
    x300 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 268.8332 284.19874)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x300, 't0024', x='0 45.834398 91.66879 142.6552 188.4896 239.476 285.3104 331.14479 376.9792', y='-2818', n=9)
    x301 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 258.94444 291.9131)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x301, 't0025', x='0 56.147596 101.99119 146.17879 192.02239 243.01799 294.01359 345.0092', y='-2818', n=8)
    g302 = E(g191, 'g', {'mask': 'url(#mask_76)'})
    g303 = E(g302, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,287.78895,52.84512)'})
    E(g303, 'image', {'id': 'image_78', 'width': '80', 'height': '84', 'xlink:href': IMG('img_8ff422fa2f.png')})
    g304 = E(g191, 'g', {'mask': 'url(#mask_79)'})
    g305 = E(g304, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,287.78895,63.224386)'})
    E(g305, 'use', {'xlink:href': '#image_78', 'x': '0', 'y': '0', 'width': '80', 'height': '84'})
    g306 = E(g191, 'g', {'mask': 'url(#mask_80)'})
    g307 = E(g306, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,269.69535,52.84512)'})
    E(g307, 'use', {'xlink:href': '#image_78', 'x': '0', 'y': '0', 'width': '80', 'height': '84'})
    g308 = E(g191, 'g', {'mask': 'url(#mask_81)'})
    g309 = E(g308, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,269.69535,63.224386)'})
    E(g309, 'use', {'xlink:href': '#image_78', 'x': '0', 'y': '0', 'width': '80', 'height': '84'})
    g310 = E(g191, 'g', {'mask': 'url(#mask_82)'})
    g311 = E(g310, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,278.74217,47.6555)'})
    E(g311, 'image', {'id': 'image_84', 'width': '80', 'height': '83', 'xlink:href': IMG('img_3b9bddda00.png')})
    g312 = E(g191, 'g', {'mask': 'url(#mask_85)'})
    g313 = E(g312, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,278.74217,58.03477)'})
    E(g313, 'use', {'xlink:href': '#image_78', 'x': '0', 'y': '0', 'width': '80', 'height': '84'})
    g314 = E(g191, 'g', {'mask': 'url(#mask_86)'})
    g315 = E(g314, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,278.74217,68.414028)'})
    E(g315, 'use', {'xlink:href': '#image_78', 'x': '0', 'y': '0', 'width': '80', 'height': '84'})
    g316 = E(g191, 'g', {'mask': 'url(#mask_87)'})
    g317 = E(g316, 'g', {'transform': 'matrix(.07013018,0,0,.0701302,273.83308,51.232133)'})
    E(g317, 'image', {'id': 'image_89', 'width': '100', 'height': '58', 'xlink:href': IMG('img_c57d522126.png')})
    g318 = E(g191, 'g', {'mask': 'url(#mask_90)'})
    g319 = E(g318, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,273.83308,55.930864)'})
    E(g319, 'use', {'xlink:href': '#image_27', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g320 = E(g191, 'g', {'mask': 'url(#mask_91)'})
    g321 = E(g320, 'g', {'transform': 'matrix(.07013018,0,0,.070130188,272.2902,55.51007)'})
    E(g321, 'image', {'id': 'image_93', 'width': '142', 'height': '229', 'xlink:href': IMG('img_62d2047ae4.png')})
    g322 = E(g191, 'g', {'mask': 'url(#mask_94)'})
    g323 = E(g322, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,273.83308,61.821809)'})
    E(g323, 'use', {'xlink:href': '#image_44', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g324 = E(g191, 'g', {'mask': 'url(#mask_95)'})
    g325 = E(g324, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,273.9733,66.941287)'})
    E(g325, 'use', {'xlink:href': '#image_27', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g326 = E(g191, 'g', {'mask': 'url(#mask_96)'})
    g327 = E(g326, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,273.1317,49.408769)'})
    E(g327, 'use', {'xlink:href': '#image_51', 'x': '0', 'y': '0', 'width': '141', 'height': '230'})
    g328 = E(g191, 'g', {'mask': 'url(#mask_97)'})
    g329 = E(g328, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,283.23048,51.372407)'})
    E(g329, 'use', {'xlink:href': '#image_27', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g330 = E(g191, 'g', {'mask': 'url(#mask_98)'})
    g331 = E(g330, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,283.23048,61.96205)'})
    E(g331, 'use', {'xlink:href': '#image_27', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g332 = E(g191, 'g', {'mask': 'url(#mask_99)'})
    g333 = E(g332, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,283.23048,55.720445)'})
    E(g333, 'use', {'xlink:href': '#image_44', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g334 = E(g191, 'g', {'mask': 'url(#mask_100)'})
    g335 = E(g334, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,283.23048,66.80105)'})
    E(g335, 'use', {'xlink:href': '#image_44', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g336 = E(g191, 'g', {'mask': 'url(#mask_101)'})
    g337 = E(g336, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,281.47724,50.600954)'})
    E(g337, 'use', {'xlink:href': '#image_48', 'x': '0', 'y': '0', 'width': '144', 'height': '232'})
    g338 = E(g191, 'g', {'mask': 'url(#mask_102)'})
    g339 = E(g338, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,280.56553,56.702295)'})
    E(g339, 'use', {'xlink:href': '#image_51', 'x': '0', 'y': '0', 'width': '141', 'height': '230'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M720.3454 390.2727H761.2874V388.2727H720.3454ZM760.2874 392.2727 766.2874 389.2727 760.2874 386.2727Z'})
    x340 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 126.43191 283.49745)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x340, 't0026', x='0 41.8232 92.8464 138.71759 184.58879 235.61199 260.7832 306.65443 352.52565 377.69685 402.86805 453.89128 504.9145', y='-2818', n=13)
    x341 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 163.5972 283.49745)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x341, 't0027', x='0 81.3556 132.3512 183.3468 234.3424 259.57804', y='-2818', n=6)
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M558.4546 396.5818C558.4546 399.4135 560.7501 401.709 563.5818 401.709 566.4135 401.709 568.7091 399.4135 568.7091 396.5818 568.7091 393.7501 566.4135 391.4546 563.5818 391.4546 560.7501 391.4546 558.4546 393.7501 558.4546 396.5818Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,180.10407,67.67769)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 65116C0 29153.43 29153.43 0 65116 0 101078.6 0 130232 29153.43 130232 65116 130232 101078.6 101078.6 130232 65116 130232 29153.43 130232 0 101078.6 0 65116Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M531.6182 402.4727C531.6182 405.3044 533.9138 407.6 536.7455 407.6 539.5772 407.6 541.8728 405.3044 541.8728 402.4727 541.8728 399.641 539.5772 397.3454 536.7455 397.3454 533.9138 397.3454 531.6182 399.641 531.6182 402.4727Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,171.47806,65.78415)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 65116.5C0 29153.65 29153.65 0 65116.5 0 101079.3 0 130233 29153.65 130233 65116.5 130233 101079.3 101079.3 130233 65116.5 130233 29153.65 130233 0 101079.3 0 65116.5Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M453.5091 398.5455C453.5091 401.3772 455.8046 403.6727 458.6364 403.6727 461.4681 403.6727 463.7636 401.3772 463.7636 398.5455 463.7636 395.7137 461.4681 393.4182 458.6364 393.4182 455.8046 393.4182 453.5091 395.7137 453.5091 398.5455Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,146.37143,67.04649)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 65116.5C0 29153.65 29153.65 0 65116.5 0 101079.3 0 130233 29153.65 130233 65116.5 130233 101079.3 101079.3 130233 65116.5 130233 29153.65 130233 0 101079.3 0 65116.5Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M495.4 484.7273C495.4 487.559 497.6956 489.8545 500.5273 489.8545 503.359 489.8545 505.6546 487.559 505.6546 484.7273 505.6546 481.8955 503.359 479.6 500.5273 479.6 497.6956 479.6 495.4 481.8955 495.4 484.7273Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,159.83643,39.345079)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 65116.5C0 29153.65 29153.65 0 65116.5 0 101079.3 0 130233 29153.65 130233 65116.5 130233 101079.3 101079.3 130233 65116.5 130233 29153.65 130233 0 101079.3 0 65116.5Z'})
    g342 = E(g191, 'g', {'mask': 'url(#mask_103)'})
    g343 = E(g342, 'g', {'transform': 'matrix(.07013019,0,0,.07013018,298.0221,50.24446)'})
    E(g343, 'image', {'id': 'image_105', 'width': '240', 'height': '331', 'xlink:href': IMG('img_57e2c377b5.png')})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M980.2 475.4545H1213.218V351.9636H980.2Z', 'fill': P['c01']})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M979.2 351.9636V359.9636H979.8667V351.9636ZM980.5334 351.9636V359.9636H981.2V351.9636ZM979.2 365.9636V367.9636H979.8667V365.9636ZM980.5334 365.9636V367.9636H981.2V365.9636ZM979.2 373.9636V381.9636H979.8667V373.9636ZM980.5334 373.9636V381.9636H981.2V373.9636ZM979.2 387.9636V389.9636H979.8667V387.9636ZM980.5334 387.9636V389.9636H981.2V387.9636ZM979.2 395.9636V403.9636H979.8667V395.9636ZM980.5334 395.9636V403.9636H981.2V395.9636ZM979.2 409.9636V411.9636H979.8667V409.9636ZM980.5334 409.9636V411.9636H981.2V409.9636ZM979.2 417.9636V425.9636H979.8667V417.9636ZM980.5334 417.9636V425.9636H981.2V417.9636ZM979.2 431.9636V433.9636H979.8667V431.9636ZM980.5334 431.9636V433.9636H981.2V431.9636ZM979.2 439.9636V447.9636H979.8667V439.9636ZM980.5334 439.9636V447.9636H981.2V439.9636ZM979.2 453.9636V455.9636H979.8667V453.9636ZM980.5334 453.9636V455.9636H981.2V453.9636ZM979.2 461.9636V469.9636H979.8667V461.9636ZM980.5334 461.9636V469.9636H981.2V461.9636ZM980.7091 476.4545H982.7091V475.7879H980.7091ZM980.7091 475.1212H982.7091V474.4545H980.7091ZM988.7091 476.4545H996.7091V475.7879H988.7091ZM988.7091 475.1212H996.7091V474.4545H988.7091ZM1002.709 476.4545H1004.709V475.7879H1002.709ZM1002.709 475.1212H1004.709V474.4545H1002.709ZM1010.709 476.4545H1018.709V475.7879H1010.709ZM1010.709 475.1212H1018.709V474.4545H1010.709ZM1024.709 476.4545H1026.709V475.7879H1024.709ZM1024.709 475.1212H1026.709V474.4545H1024.709ZM1032.709 476.4545H1040.709V475.7879H1032.709ZM1032.709 475.1212H1040.709V474.4545H1032.709ZM1046.709 476.4545H1048.709V475.7879H1046.709ZM1046.709 475.1212H1048.709V474.4545H1046.709ZM1054.709 476.4545H1062.709V475.7879H1054.709ZM1054.709 475.1212H1062.709V474.4545H1054.709ZM1068.709 476.4545H1070.709V475.7879H1068.709ZM1068.709 475.1212H1070.709V474.4545H1068.709ZM1076.709 476.4545H1084.709V475.7879H1076.709ZM1076.709 475.1212H1084.709V474.4545H1076.709ZM1090.709 476.4545H1092.709V475.7879H1090.709ZM1090.709 475.1212H1092.709V474.4545H1090.709ZM1098.709 476.4545H1106.709V475.7879H1098.709ZM1098.709 475.1212H1106.709V474.4545H1098.709ZM1112.709 476.4545H1114.709V475.7879H1112.709ZM1112.709 475.1212H1114.709V474.4545H1112.709ZM1120.709 476.4545H1128.709V475.7879H1120.709ZM1120.709 475.1212H1128.709V474.4545H1120.709ZM1134.709 476.4545H1136.709V475.7879H1134.709ZM1134.709 475.1212H1136.709V474.4545H1134.709ZM1142.709 476.4545H1150.709V475.7879H1142.709ZM1142.709 475.1212H1150.709V474.4545H1142.709ZM1156.709 476.4545H1158.709V475.7879H1156.709ZM1156.709 475.1212H1158.709V474.4545H1156.709ZM1164.709 476.4545H1172.709V475.7879H1164.709ZM1164.709 475.1212H1172.709V474.4545H1164.709ZM1178.709 476.4545H1180.709V475.7879H1178.709ZM1178.709 475.1212H1180.709V474.4545H1178.709ZM1186.709 476.4545H1194.709V475.7879H1186.709ZM1186.709 475.1212H1194.709V474.4545H1186.709ZM1200.709 476.4545H1202.709V475.7879H1200.709ZM1200.709 475.1212H1202.709V474.4545H1200.709ZM1208.709 476.4545H1214.218V471.9637H1213.552V475.7879H1208.709ZM1208.709 475.1212H1212.885V471.9637H1212.218V474.4545H1208.709ZM1214.218 465.9637V463.9637H1213.552V465.9637ZM1212.885 465.9637V463.9637H1212.218V465.9637ZM1214.218 457.9637V449.9637H1213.552V457.9637ZM1212.885 457.9637V449.9637H1212.218V457.9637ZM1214.218 443.9637V441.9637H1213.552V443.9637ZM1212.885 443.9637V441.9637H1212.218V443.9637ZM1214.218 435.9637V427.9637H1213.552V435.9637ZM1212.885 435.9637V427.9637H1212.218V435.9637ZM1214.218 421.9637V419.9637H1213.552V421.9637ZM1212.885 421.9637V419.9637H1212.218V421.9637ZM1214.218 413.9637V405.9637H1213.552V413.9637ZM1212.885 413.9637V405.9637H1212.218V413.9637ZM1214.218 399.9637V397.9637H1213.552V399.9637ZM1212.885 399.9637V397.9637H1212.218V399.9637ZM1214.218 391.9637V383.9637H1213.552V391.9637ZM1212.885 391.9637V383.9637H1212.218V391.9637ZM1214.218 377.9637V375.9637H1213.552V377.9637ZM1212.885 377.9637V375.9637H1212.218V377.9637ZM1214.218 369.9637V361.9637H1213.552V369.9637ZM1212.885 369.9637V361.9637H1212.218V369.9637ZM1214.218 355.9637V353.9637H1213.552V355.9637ZM1212.885 355.9637V353.9637H1212.218V355.9637ZM1209.218 350.9636H1201.218V351.6303H1209.218ZM1209.218 352.2969H1201.218V352.9636H1209.218ZM1195.218 350.9636H1193.218V351.6303H1195.218ZM1195.218 352.2969H1193.218V352.9636H1195.218ZM1187.218 350.9636H1179.218V351.6303H1187.218ZM1187.218 352.2969H1179.218V352.9636H1187.218ZM1173.218 350.9636H1171.218V351.6303H1173.218ZM1173.218 352.2969H1171.218V352.9636H1173.218ZM1165.218 350.9636H1157.218V351.6303H1165.218ZM1165.218 352.2969H1157.218V352.9636H1165.218ZM1151.218 350.9636H1149.218V351.6303H1151.218ZM1151.218 352.2969H1149.218V352.9636H1151.218ZM1143.218 350.9636H1135.218V351.6303H1143.218ZM1143.218 352.2969H1135.218V352.9636H1143.218ZM1129.218 350.9636H1127.218V351.6303H1129.218ZM1129.218 352.2969H1127.218V352.9636H1129.218ZM1121.218 350.9636H1113.218V351.6303H1121.218ZM1121.218 352.2969H1113.218V352.9636H1121.218ZM1107.218 350.9636H1105.218V351.6303H1107.218ZM1107.218 352.2969H1105.218V352.9636H1107.218ZM1099.218 350.9636H1091.218V351.6303H1099.218ZM1099.218 352.2969H1091.218V352.9636H1099.218ZM1085.218 350.9636H1083.218V351.6303H1085.218ZM1085.218 352.2969H1083.218V352.9636H1085.218ZM1077.218 350.9636H1069.218V351.6303H1077.218ZM1077.218 352.2969H1069.218V352.9636H1077.218ZM1063.218 350.9636H1061.218V351.6303H1063.218ZM1063.218 352.2969H1061.218V352.9636H1063.218ZM1055.218 350.9636H1047.218V351.6303H1055.218ZM1055.218 352.2969H1047.218V352.9636H1055.218ZM1041.218 350.9636H1039.218V351.6303H1041.218ZM1041.218 352.2969H1039.218V352.9636H1041.218ZM1033.218 350.9636H1025.218V351.6303H1033.218ZM1033.218 352.2969H1025.218V352.9636H1033.218ZM1019.218 350.9636H1017.218V351.6303H1019.218ZM1019.218 352.2969H1017.218V352.9636H1019.218ZM1011.218 350.9636H1003.218V351.6303H1011.218ZM1011.218 352.2969H1003.218V352.9636H1011.218ZM997.2183 350.9636H995.2183V351.6303H997.2183ZM997.2183 352.2969H995.2183V352.9636H997.2183ZM989.2183 350.9636H981.2183V351.6303H989.2183ZM989.2183 352.2969H981.2183V352.9636H989.2183Z'})
    g344 = E(g191, 'g', {'mask': 'url(#mask_106)'})
    g345 = E(g344, 'g', {'transform': 'matrix(.070130188,0,0,.070130188,320.11314,46.176897)'})
    E(g345, 'image', {'id': 'image_108', 'width': '192', 'height': '191', 'xlink:href': IMG('img_a92e230f88.jpg')})
    g346 = E(g191, 'g', {'mask': 'url(#mask_109)'})
    g347 = E(g346, 'g', {'transform': 'matrix(.070130188,0,0,.070130188,331.75489,45.756135)'})
    E(g347, 'image', {'id': 'image_111', 'width': '192', 'height': '192', 'xlink:href': IMG('img_cec181721d.png')})
    x348 = E(g191, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 324.96595 263.3701)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x348, 't0028', x='0 41.250997 87.06699 114.53999 142.01299 175.71099 198.61898 221.52696 244.43495 267.34297 308.59397 349.84498 395.66096 441.47694 487.2929 510.20094 533.10897 578.9249 620.1759 643.0839 688.8999 711.8079 751.5649 797.38088 843.19686', y='-2818', n=25)
    x349 = E(g191, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 330.5942 270.313)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x349, 't0029', x='0 64.1673 87.083599 109.99989 155.82419 178.74048 201.65677 247.48107 288.74037 311.65666 334.57295 357.48924 380.40553 421.6648 462.92408 504.18336 527.0997 550.016 591.2753 637.0996 682.92398', y='-2818', n=21)
    x350 = E(g191, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 330.4849 277.25587)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x350, 't0030', x='0 45.832605 91.66521 132.9328 155.8574 201.69 224.61461 265.8822 307.1498 330.0744 352.999 394.2666 435.5342 458.4588 479.8894 521.157 544.0816 567.0062 589.93087 631.1984 663.25308', y='-2818', n=21)
    g351 = E(g191, 'g', {'mask': 'url(#mask_112)'})
    g352 = E(g351, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,228.31272,128.01883)'})
    E(g352, 'image', {'id': 'image_114', 'width': '1126', 'height': '599', 'xlink:href': IMG('img_733da64d96.png')})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M931.3423 211.4545C940.2509 211.4545 947.4728 204.2327 947.4728 195.3241V106.0576C947.4728 97.14902 940.2509 89.92718 931.3423 89.92718H727.094C718.1855 89.92718 710.9636 97.14902 710.9636 106.0576V195.3241C710.9636 204.2327 718.1855 211.4545 727.094 211.4545Z', 'fill': P['c15'], 'fill-opacity': '.9451', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(0,.00002530945,-.00002530945,-0,305.14619,128.83119)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 204856.3C0 91717.31 91717.35 0 204856.4 0H1338541C1451680 0 1543397 91717.31 1543397 204856.3V2798810C1543397 2911949 1451680 3003666 1338541 3003666H204856.4C91717.35 3003666 0 2911949 0 2798810Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M987.8364 216.0364H1220.855V67.67273H987.8364Z', 'fill': P['c01']})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M986.8364 67.67273V75.67273H987.5031V67.67273ZM988.1697 67.67273V75.67273H988.8364V67.67273ZM986.8364 81.67273V83.67273H987.5031V81.67273ZM988.1697 81.67273V83.67273H988.8364V81.67273ZM986.8364 89.67273V97.67273H987.5031V89.67273ZM988.1697 89.67273V97.67273H988.8364V89.67273ZM986.8364 103.6727V105.6727H987.5031V103.6727ZM988.1697 103.6727V105.6727H988.8364V103.6727ZM986.8364 111.6727V119.6727H987.5031V111.6727ZM988.1697 111.6727V119.6727H988.8364V111.6727ZM986.8364 125.6727V127.6727H987.5031V125.6727ZM988.1697 125.6727V127.6727H988.8364V125.6727ZM986.8364 133.6727V141.6727H987.5031V133.6727ZM988.1697 133.6727V141.6727H988.8364V133.6727ZM986.8364 147.6727V149.6727H987.5031V147.6727ZM988.1697 147.6727V149.6727H988.8364V147.6727ZM986.8364 155.6727V163.6727H987.5031V155.6727ZM988.1697 155.6727V163.6727H988.8364V155.6727ZM986.8364 169.6727V171.6727H987.5031V169.6727ZM988.1697 169.6727V171.6727H988.8364V169.6727ZM986.8364 177.6727V185.6727H987.5031V177.6727ZM988.1697 177.6727V185.6727H988.8364V177.6727ZM986.8364 191.6727V193.6727H987.5031V191.6727ZM988.1697 191.6727V193.6727H988.8364V191.6727ZM986.8364 199.6727V207.6727H987.5031V199.6727ZM988.1697 199.6727V207.6727H988.8364V199.6727ZM986.8364 213.6727V215.6727H987.5031V213.6727ZM988.1697 213.6727V215.6727H988.8364V213.6727ZM993.4728 217.0364H1001.473V216.3697H993.4728ZM993.4728 215.703H1001.473V215.0364H993.4728ZM1007.473 217.0364H1009.473V216.3697H1007.473ZM1007.473 215.703H1009.473V215.0364H1007.473ZM1015.473 217.0364H1023.473V216.3697H1015.473ZM1015.473 215.703H1023.473V215.0364H1015.473ZM1029.473 217.0364H1031.473V216.3697H1029.473ZM1029.473 215.703H1031.473V215.0364H1029.473ZM1037.473 217.0364H1045.473V216.3697H1037.473ZM1037.473 215.703H1045.473V215.0364H1037.473ZM1051.473 217.0364H1053.473V216.3697H1051.473ZM1051.473 215.703H1053.473V215.0364H1051.473ZM1059.473 217.0364H1067.473V216.3697H1059.473ZM1059.473 215.703H1067.473V215.0364H1059.473ZM1073.473 217.0364H1075.473V216.3697H1073.473ZM1073.473 215.703H1075.473V215.0364H1073.473ZM1081.473 217.0364H1089.473V216.3697H1081.473ZM1081.473 215.703H1089.473V215.0364H1081.473ZM1095.473 217.0364H1097.473V216.3697H1095.473ZM1095.473 215.703H1097.473V215.0364H1095.473ZM1103.473 217.0364H1111.473V216.3697H1103.473ZM1103.473 215.703H1111.473V215.0364H1103.473ZM1117.473 217.0364H1119.473V216.3697H1117.473ZM1117.473 215.703H1119.473V215.0364H1117.473ZM1125.473 217.0364H1133.473V216.3697H1125.473ZM1125.473 215.703H1133.473V215.0364H1125.473ZM1139.473 217.0364H1141.473V216.3697H1139.473ZM1139.473 215.703H1141.473V215.0364H1139.473ZM1147.473 217.0364H1155.473V216.3697H1147.473ZM1147.473 215.703H1155.473V215.0364H1147.473ZM1161.473 217.0364H1163.473V216.3697H1161.473ZM1161.473 215.703H1163.473V215.0364H1161.473ZM1169.473 217.0364H1177.473V216.3697H1169.473ZM1169.473 215.703H1177.473V215.0364H1169.473ZM1183.473 217.0364H1185.473V216.3697H1183.473ZM1183.473 215.703H1185.473V215.0364H1183.473ZM1191.473 217.0364H1199.473V216.3697H1191.473ZM1191.473 215.703H1199.473V215.0364H1191.473ZM1205.473 217.0364H1207.473V216.3697H1205.473ZM1205.473 215.703H1207.473V215.0364H1205.473ZM1213.473 217.0364H1221.855V215.4182H1221.188V216.3697H1213.473ZM1213.473 215.703H1220.521V215.4182L1219.855 215.0364H1213.473ZM1221.855 209.4182V207.4182H1221.188V209.4182ZM1220.521 209.4182V207.4182H1219.855V209.4182ZM1221.855 201.4182V193.4182H1221.188V201.4182ZM1220.521 201.4182V193.4182H1219.855V201.4182ZM1221.855 187.4182V185.4182H1221.188V187.4182ZM1220.521 187.4182V185.4182H1219.855V187.4182ZM1221.855 179.4182V171.4182H1221.188V179.4182ZM1220.521 179.4182V171.4182H1219.855V179.4182ZM1221.855 165.4182V163.4182H1221.188V165.4182ZM1220.521 165.4182V163.4182H1219.855V165.4182ZM1221.855 157.4182V149.4182H1221.188V157.4182ZM1220.521 157.4182V149.4182H1219.855V157.4182ZM1221.855 143.4182V141.4182H1221.188V143.4182ZM1220.521 143.4182V141.4182H1219.855V143.4182ZM1221.855 135.4182V127.4182H1221.188V135.4182ZM1220.521 135.4182V127.4182H1219.855V135.4182ZM1221.855 121.4182V119.4182H1221.188V121.4182ZM1220.521 121.4182V119.4182H1219.855V121.4182ZM1221.855 113.4182V105.4182H1221.188V113.4182ZM1220.521 113.4182V105.4182H1219.855V113.4182ZM1221.855 99.41816V97.41816H1221.188V99.41816ZM1220.521 99.41816V97.41816H1219.855V99.41816ZM1221.855 91.41816V83.41816H1221.188V91.41816ZM1220.521 91.41816V83.41816H1219.855V91.41816ZM1221.855 77.41816V75.41816H1221.188V77.41816ZM1220.521 77.41816V75.41816H1219.855V77.41816ZM1221.855 69.41816V66.67273H1214.6V67.3394H1221.188V69.41816ZM1220.521 69.41816V68.00607H1214.6V68.67273H1219.855V69.41816ZM1208.6 66.67273H1206.6V67.3394H1208.6ZM1208.6 68.00607H1206.6V68.67273H1208.6ZM1200.6 66.67273H1192.6V67.3394H1200.6ZM1200.6 68.00607H1192.6V68.67273H1200.6ZM1186.6 66.67273H1184.6V67.3394H1186.6ZM1186.6 68.00607H1184.6V68.67273H1186.6ZM1178.6 66.67273H1170.6V67.3394H1178.6ZM1178.6 68.00607H1170.6V68.67273H1178.6ZM1164.6 66.67273H1162.6V67.3394H1164.6ZM1164.6 68.00607H1162.6V68.67273H1164.6ZM1156.6 66.67273H1148.6V67.3394H1156.6ZM1156.6 68.00607H1148.6V68.67273H1156.6ZM1142.6 66.67273H1140.6V67.3394H1142.6ZM1142.6 68.00607H1140.6V68.67273H1142.6ZM1134.6 66.67273H1126.6V67.3394H1134.6ZM1134.6 68.00607H1126.6V68.67273H1134.6ZM1120.6 66.67273H1118.6V67.3394H1120.6ZM1120.6 68.00607H1118.6V68.67273H1120.6ZM1112.6 66.67273H1104.6V67.3394H1112.6ZM1112.6 68.00607H1104.6V68.67273H1112.6ZM1098.6 66.67273H1096.6V67.3394H1098.6ZM1098.6 68.00607H1096.6V68.67273H1098.6ZM1090.6 66.67273H1082.6V67.3394H1090.6ZM1090.6 68.00607H1082.6V68.67273H1090.6ZM1076.6 66.67273H1074.6V67.3394H1076.6ZM1076.6 68.00607H1074.6V68.67273H1076.6ZM1068.6 66.67273H1060.6V67.3394H1068.6ZM1068.6 68.00607H1060.6V68.67273H1068.6ZM1054.6 66.67273H1052.6V67.3394H1054.6ZM1054.6 68.00607H1052.6V68.67273H1054.6ZM1046.6 66.67273H1038.6V67.3394H1046.6ZM1046.6 68.00607H1038.6V68.67273H1046.6ZM1032.6 66.67273H1030.6V67.3394H1032.6ZM1032.6 68.00607H1030.6V68.67273H1032.6ZM1024.6 66.67273H1016.6V67.3394H1024.6ZM1024.6 68.00607H1016.6V68.67273H1024.6ZM1010.6 66.67273H1008.6V67.3394H1010.6ZM1010.6 68.00607H1008.6V68.67273H1010.6ZM1002.6 66.67273H994.6V67.3394H1002.6ZM1002.6 68.00607H994.6V68.67273H1002.6ZM988.6 66.67273H987.8364V67.3394H988.6ZM988.6 68.00607H987.8364V68.67273H988.6Z'})
    x353 = E(g191, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 321.88185 347.87693)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x353, 't0031', x='0 41.250997 87.06699 114.53999 155.79099 183.26398 200.11298 242.19399 288.00999 329.261 361.382 402.633 425.54103 466.79203 494.265 535.516 558.424 590.54507 613.45309 654.70407', y='-2818', n=20)
    x354 = E(g191, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 371.01564 347.87693)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x354, 't0032', x='0', y='-2818', n=1)
    x355 = E(g191, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 372.9442 347.87693)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x355, 't0033', x='0 44.346899', y='-2818', n=2)
    x356 = E(g191, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 378.9469 347.87693)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x356, 't0034', x='0', y='-2818', n=1)
    x357 = E(g191, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 380.87547 347.87693)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x357, 't0035', x='0 32.0795 55.029 96.238498 142.09601', y='-2818', n=5)
    x358 = E(g191, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 321.3595 354.81983)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x358, 't0036', x='0 22.916302 68.7406 100.7869 123.7032 151.1845 197.00879 238.2681 261.1844 284.10069 329.925 375.7493 407.7956 430.71189 476.5362 522.3605 545.2768 591.1011 635.9294 700.0967 723.013 745.9293 791.7536 814.6699 860.4942 892.54049 933.79977 956.71609 997.97537', y='-2818', n=29)
    x359 = E(g191, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 323.09364 361.7627)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x359, 't0037', x='0 22.916302 45.832605 73.3139 114.573207 155.8325 183.3138 252.04611 274.9624 297.8787 343.703 366.6193 407.87858 453.70289 522.4352 591.1675 614.0838 637.0001 659.91647 701.1757 724.09207 765.3513 792.83267 815.74899 884.48129 925.74057 948.65689', y='-2818', n=27)
    x360 = E(g191, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 330.00434 368.7056)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x360, 't0038', x='0 41.250997 64.159 105.40999 151.226 174.13399 219.95 242.85799 265.766 329.92503 371.17604 394.08406 416.99208 439.9001 462.8081 490.28114 531.5321 572.7831 600.2561 668.9801', y='-2818', n=20)
    x361 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 320.34593 332.37818)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x361, 't0039', x='0 61.2996 110.0872 154.8268 200.6704 231.05799 266.5976 312.4412 342.8288 368.0644 413.908 439.1436 464.37919 540.5828 591.5784 616.814 642.0496 718.25326 743.48886 789.33248 835.1761 860.4117 885.6473 936.6429 987.6385', y='-2818', n=25)
    x362 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 339.86488 340.1626)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x362, 't0040', x='0 41.8232 87.6944 118.01759 163.88878 209.75997 234.93117', y='-2818', n=7)
    x363 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 358.10603 340.1626)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x363, 't0041', x='0', y='-2818', n=1)
    x364 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 361.56138 341.49513)', 'font-size': '66.99999', 'font-family': F['f04']})
    S(x364, 't0042', x='0 37.238599 79.033199', y='-2818', n=3)
    x365 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 342.80534 305.9391)', 'font-size': '147', 'font-family': F['f06']})
    S(x365, 't0043', x='0', y='-2818', n=1)
    x366 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 349.35447 308.04304)', 'font-size': '107', 'font-family': F['f07']})
    S(x366, 't0044', x='0 59.0105 124.334018', y='-2818', n=3)
    x367 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 232.53626 334.5522)', 'font-size': '91.99999', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x367, 't0045', x='0 61.2996 112.2952 158.1388 209.1344 239.52199 263.1016 307.8412 353.68479 372.11238 413.90797 459.75157 495.29118 541.13479 586.9784 617.36599 642.60159 688.4452 734.2888 780.13247 814.568 858.7556', y='-2818', n=22)
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M721.5763 184.3167H771.2126 820.849 870.4854 920.1217V183.2257H870.4854 820.849 771.2126 721.5763Z', 'fill-rule': 'evenodd'})
    x368 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 232.53626 341.70549)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x368, 't0046', x='0 45.832605', y='-2818', n=2)
    x369 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 241.21488 341.70549)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x369, 't0047', x='0 68.7489 114.589809 137.5227 178.7986 220.0745 243.00739 265.94029 330.12419 371.40007 394.33296 440.17387 481.44975 504.38264 527.31558 550.2485 591.5244 632.80038 655.7333 678.6662 724.5071', y='-2818', n=21)
    x370 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 232.53626 348.64839)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x370, 't0048', x='0 45.832605', y='-2818', n=2)
    x371 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 241.21488 348.64839)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x371, 't0049', x='0 41.250997 82.50199 155.79099 178.69898 229.07997 270.33097 302.45198 348.26795 394.08393 439.8999 472.0209 513.2719 536.17996 591.2089 637.0249 659.9329 682.84097 724.0919 765.3429 788.2509 811.15896 856.9749', y='-2818', n=23)
    x372 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 232.53626 355.59126)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x372, 't0050', x='0 45.832605', y='-2818', n=2)
    x373 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 241.21488 355.59126)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x373, 't0051', x='0 50.414197 91.69839 123.769588 169.61879 215.46799 261.3172 293.3884 334.6726 357.6138 395.82704 437.11125 460.05244 482.99363 524.27786 551.78408 597.63327', y='-2818', n=17)
    x374 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 241.21488 362.53413)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x374, 't0052', x='0 41.250997 82.50199 105.409999 131.887 173.13799 214.38898 237.29697 260.205 306.02098', y='-2818', n=10)
    g375 = E(g191, 'g', {'mask': 'url(#mask_115)'})
    g376 = E(g375, 'g', {'transform': 'matrix(.07013019,0,0,.070130188,305.73643,141.41368)'})
    E(g376, 'image', {'id': 'image_117', 'width': '168', 'height': '285', 'xlink:href': IMG('img_7019f6804e.png')})
    g377 = E(g191, 'g', {'mask': 'url(#mask_118)'})
    g378 = E(g377, 'g', {'transform': 'matrix(.070130188,0,0,.070130188,216.2503,142.46567)'})
    E(g378, 'image', {'id': 'image_120', 'width': '179', 'height': '285', 'xlink:href': IMG('img_caefc10230.png')})
    g379 = E(g191, 'g', {'mask': 'url(#mask_121)'})
    g380 = E(g379, 'g', {'transform': 'matrix(.070130188,0,0,.070130188,27.249466,75.07055)'})
    E(g380, 'image', {'id': 'image_123', 'width': '285', 'height': '221', 'xlink:href': IMG('img_edcb8f95b0.png')})
    g381 = E(g191, 'g', {'mask': 'url(#mask_124)'})
    g382 = E(g381, 'g', {'transform': 'matrix(.07013019,0,0,.0701302,18.833844,94.075839)'})
    E(g382, 'image', {'id': 'image_126', 'width': '523', 'height': '513', 'xlink:href': IMG('img_d46c97754a.png')})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M150.5602 317.0545C158.0932 317.0545 164.2 310.9478 164.2 303.4147V227.9307C164.2 220.3976 158.0932 214.2909 150.5602 214.2909H72.89435C65.36129 214.2909 59.25454 220.3976 59.25454 227.9307V303.4147C59.25454 310.9478 65.36129 317.0545 72.89435 317.0545Z', 'fill': P['c16'], 'fill-opacity': '.9451', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(0,.00002530945,-.00002530945,-0,53.378805,94.88818)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 173225.6C0 77555.72 77555.78 0 173225.7 0H1131872C1227542 0 1305098 77555.72 1305098 173225.6V1159581C1305098 1255251 1227542 1332807 1131872 1332807H173225.7C77555.78 1332807 0 1255251 0 1159581Z'})
    g383 = E(g191, 'g', {'mask': 'url(#mask_127)'})
    g384 = E(g383, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,42.754095,102.63754)'})
    E(g384, 'use', {'xlink:href': '#image_84', 'x': '0', 'y': '0', 'width': '80', 'height': '83'})
    g385 = E(g191, 'g', {'mask': 'url(#mask_128)'})
    g386 = E(g385, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,42.754095,113.01684)'})
    E(g386, 'use', {'xlink:href': '#image_84', 'x': '0', 'y': '0', 'width': '80', 'height': '83'})
    g387 = E(g191, 'g', {'mask': 'url(#mask_129)'})
    g388 = E(g387, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,24.660498,102.63754)'})
    E(g388, 'use', {'xlink:href': '#image_84', 'x': '0', 'y': '0', 'width': '80', 'height': '83'})
    g389 = E(g191, 'g', {'mask': 'url(#mask_130)'})
    g390 = E(g389, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,24.660498,113.01684)'})
    E(g390, 'use', {'xlink:href': '#image_84', 'x': '0', 'y': '0', 'width': '80', 'height': '83'})
    g391 = E(g191, 'g', {'mask': 'url(#mask_131)'})
    g392 = E(g391, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,33.707288,97.44792)'})
    E(g392, 'use', {'xlink:href': '#image_84', 'x': '0', 'y': '0', 'width': '80', 'height': '83'})
    g393 = E(g191, 'g', {'mask': 'url(#mask_132)'})
    g394 = E(g393, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,33.707288,107.827198)'})
    E(g394, 'use', {'xlink:href': '#image_84', 'x': '0', 'y': '0', 'width': '80', 'height': '83'})
    g395 = E(g191, 'g', {'mask': 'url(#mask_133)'})
    g396 = E(g395, 'g', {'transform': 'matrix(.0701302,0,0,.07013018,33.707288,118.20645)'})
    E(g396, 'use', {'xlink:href': '#image_84', 'x': '0', 'y': '0', 'width': '80', 'height': '83'})
    g397 = E(g191, 'g', {'mask': 'url(#mask_134)'})
    g398 = E(g397, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,28.798178,100.95442)'})
    E(g398, 'use', {'xlink:href': '#image_24', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g399 = E(g191, 'g', {'mask': 'url(#mask_135)'})
    g400 = E(g399, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,28.798178,105.7233)'})
    E(g400, 'use', {'xlink:href': '#image_27', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g401 = E(g191, 'g', {'mask': 'url(#mask_136)'})
    g402 = E(g401, 'g', {'transform': 'matrix(.07013018,0,0,.070130188,27.255312,105.3025)'})
    E(g402, 'use', {'xlink:href': '#image_93', 'x': '0', 'y': '0', 'width': '142', 'height': '229'})
    g403 = E(g191, 'g', {'mask': 'url(#mask_137)'})
    g404 = E(g403, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,28.798178,111.614238)'})
    E(g404, 'use', {'xlink:href': '#image_44', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g405 = E(g191, 'g', {'mask': 'url(#mask_138)'})
    g406 = E(g405, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,28.93844,116.73372)'})
    E(g406, 'use', {'xlink:href': '#image_34', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g407 = E(g191, 'g', {'mask': 'url(#mask_139)'})
    g408 = E(g407, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,28.096877,99.20119)'})
    E(g408, 'use', {'xlink:href': '#image_51', 'x': '0', 'y': '0', 'width': '141', 'height': '230'})
    g409 = E(g191, 'g', {'mask': 'url(#mask_140)'})
    g410 = E(g409, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,38.19561,101.16483)'})
    E(g410, 'use', {'xlink:href': '#image_27', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g411 = E(g191, 'g', {'mask': 'url(#mask_141)'})
    g412 = E(g411, 'g', {'transform': 'matrix(.07013018,0,0,.07013019,38.19561,111.75447)'})
    E(g412, 'use', {'xlink:href': '#image_27', 'x': '0', 'y': '0', 'width': '100', 'height': '59'})
    g413 = E(g191, 'g', {'mask': 'url(#mask_142)'})
    g414 = E(g413, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,38.19561,105.512889)'})
    E(g414, 'use', {'xlink:href': '#image_44', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g415 = E(g191, 'g', {'mask': 'url(#mask_143)'})
    g416 = E(g415, 'g', {'transform': 'matrix(.070130188,0,0,.07013019,38.19561,116.593479)'})
    E(g416, 'use', {'xlink:href': '#image_44', 'x': '0', 'y': '0', 'width': '99', 'height': '59'})
    g417 = E(g191, 'g', {'mask': 'url(#mask_144)'})
    g418 = E(g417, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,36.442369,100.39339)'})
    E(g418, 'use', {'xlink:href': '#image_48', 'x': '0', 'y': '0', 'width': '144', 'height': '232'})
    g419 = E(g191, 'g', {'mask': 'url(#mask_145)'})
    g420 = E(g419, 'g', {'transform': 'matrix(.070130188,0,0,.070130188,35.530664,106.49472)'})
    E(g420, 'use', {'xlink:href': '#image_37', 'x': '0', 'y': '0', 'width': '141', 'height': '229'})
    g421 = E(g191, 'g', {'mask': 'url(#mask_146)'})
    g422 = E(g421, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,137.49411,165.25797)'})
    E(g422, 'image', {'id': 'image_148', 'width': '165', 'height': '161', 'xlink:href': IMG('img_dc7ceb7274.png')})
    x423 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 121.702709 360.64064)', 'font-size': '110', 'font-family': F['f01']})
    S(x423, 't0053', x='0 50.303007 105.30301 141.96602 196.96602 251.96602 282.32603', y='-2818', n=7)
    x424 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 143.63227 360.64064)', 'font-size': '110', 'font-family': F['f01']})
    S(x424, 't0054', x='0 55 116.303 177.60602 238.90903', y='-2818', n=5)
    x425 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 21.287404 360.21986)', 'font-size': '110', 'font-family': F['f01']})
    S(x425, 't0055', x='0 73.337009 103.69701 158.697 201.66301 244.62902 274.989 305.34904 335.70906 390.70906 452.01206', y='-2818', n=11)
    x426 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 26.610285 369.47703)', 'font-size': '110', 'font-family': F['f01']})
    S(x426, 't0056', x='0 55 116.303 177.60602 238.90903', y='-2818', n=5)
    x427 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 72.81696 366.25108)', 'font-size': '128', 'font-family': F['f09']})
    S(x427, 't0057', x='0', y='-2818', n=1)
    x428 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 78.52235 368.07444)', 'font-size': '92.99999', 'font-family': F['f10']})
    S(x428, 't0058', x='0 44.1192 79.682399 130.68361 182.2428 212.598 248.16121', y='-2818', n=7)
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M336.2364 232.0727C336.2364 251.714 352.1588 267.6364 371.8 267.6364 391.4413 267.6364 407.3636 251.714 407.3636 232.0727 407.3636 212.4314 391.4413 196.509 371.8 196.509 352.1588 196.509 336.2364 212.4314 336.2364 232.0727Z', 'fill': P['c01'], 'fill-opacity': '.1412', 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,108.67646,110.77264)', 'stroke-width': '22225', 'stroke-linecap': 'butt', 'stroke-dasharray': '66675,22225', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 451658.5C0 202214.4 202214.2 0 451658 0 701101.8 0 903316 202214.4 903316 451658.5 903316 701102.6 701101.8 903317 451658 903317 202214.2 903317 0 701102.6 0 451658.5Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M366.2364 231.6363C366.2364 234.468 368.4831 236.7636 371.2546 236.7636 374.0261 236.7636 376.2728 234.468 376.2728 231.6363 376.2728 228.8046 374.0261 226.509 371.2546 226.509 368.4831 226.509 366.2364 228.8046 366.2364 231.6363Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,118.31936,120.69609)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 65116.5C0 29153.65 28533.34 0 63731 0 98928.65 0 127462 29153.65 127462 65116.5 127462 101079.3 98928.65 130233 63731 130233 28533.34 130233 0 101079.3 0 65116.5Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M383.2546 216.5818C383.2546 219.4135 385.5501 221.709 388.3818 221.709 391.2135 221.709 393.5091 219.4135 393.5091 216.5818 393.5091 213.7501 391.2135 211.4545 388.3818 211.4545 385.5501 211.4545 383.2546 213.7501 383.2546 216.5818Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,123.78953,125.53509)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 65116C0 29153.43 29153.43 0 65116 0 101078.6 0 130232 29153.43 130232 65116 130232 101078.6 101078.6 130232 65116 130232 29153.43 130232 0 101078.6 0 65116Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M390.6728 216.8182 429.8147 216.8181V214.8181L390.6728 214.8182ZM428.8147 218.8181 434.8147 215.8181 428.8146 212.8181Z'})
    x429 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 148.33106 314.70536)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x429, 't0059', x='0 76.1944 127.1808 152.4072 177.63359 253.82799 279.0544 324.8888 370.7232 421.7096', y='-2818', n=10)
    x430 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 139.70871 322.41969)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x430, 't0060', x='0 45.834398 94.6128 139.3432 185.1776 215.556 251.08641 296.9208 327.2992 352.5256 398.36 423.5864 448.8128 474.0392 525.02566 570.86007 616.69448 667.68087', y='-2818', n=18)
    x431 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 154.59735 330.134)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x431, 't0061', x='0 44.730398 90.56479 136.39919 161.62558 212.61199', y='-2818', n=6)
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M497.0553 416.4684 373.3249 241.5321 374.9578 240.3772 498.6882 415.3135ZM372.27 243.5041 371.2546 236.8732 377.1685 240.0394Z'})
    E(g191, 'path', {'transform': 'matrix(-.00002530945,-0,0,-.00002530945,119.392848,122.22269)', 'stroke-width': '38100', 'stroke-linecap': 'butt', 'stroke-dasharray': '114300,38100', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M0 0 559189 744'})
    E(g191, 'path', {'transform': 'matrix(-.00002530945,-0,0,.00002530945,123.73566,127.814289)', 'stroke-width': '38100', 'stroke-linecap': 'butt', 'stroke-dasharray': '114300,38100', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M0 0 730777 1'})
    x432 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 69.81233 325.57554)', 'font-size': '128', 'font-family': F['f09']})
    S(x432, 't0062', x='0', y='-2818', n=1)
    x433 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 75.517749 327.39894)', 'font-size': '92.99999', 'font-family': F['f10']})
    S(x433, 't0063', x='0 51.559198 81.9144 112.82759 163.27079', y='-2818', n=5)
    g434 = E(g191, 'g', {'mask': 'url(#mask_149)'})
    g435 = E(g434, 'g', {'transform': 'matrix(.070130188,0,0,.070130188,26.478034,132.50717)'})
    E(g435, 'image', {'id': 'image_151', 'width': '285', 'height': '221', 'xlink:href': IMG('img_edcb8f95b0.png')})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,94.08939,122.20389)', 'stroke-width': '38100', 'stroke-linecap': 'butt', 'stroke-dasharray': '114300,38100', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M493222 221673C357022.5 221673 246611 213402.7 246611 203200.9V129308.6C246611 119106.7 136199.5 110836.5 0 110836.5 136199.5 110836.5 246611 102566.2 246611 92364.38V18472.12C246611 8270.25 357022.5 0 493222 0'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M353.4769 93.49996 344.4769 93.49995V90.49995L353.4769 90.49996ZM341.4769 93.49994 332.4769 93.49992V90.49992L341.4769 90.49994ZM329.4769 93.49992 320.4769 93.4999V90.4999L329.4769 90.49992ZM319.9273 96.4999 310.9273 91.99988 319.9273 87.4999Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M180.2364 95.68178 189.2364 95.68176V92.68176L180.2364 92.68178ZM192.2364 95.68176 201.2364 95.68174V92.68174L192.2364 92.68176ZM204.2364 95.68174 213.2364 95.68172V92.68172L204.2364 92.68174ZM213.406 98.68172 222.406 94.1817 213.406 89.68172Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M586.8182 352.1818H748.2728V316.4H586.8182Z', 'fill': P['c01']})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M585.8182 316.4V324.4H586.4849V316.4ZM587.1516 316.4V324.4H587.8182V316.4ZM585.8182 330.4V332.4H586.4849V330.4ZM587.1516 330.4V332.4H587.8182V330.4ZM585.8182 338.4V346.4H586.4849V338.4ZM587.1516 338.4V346.4H587.8182V338.4ZM587.0364 353.1818H589.0364V352.5151H587.0364ZM587.0364 351.8485H589.0364V351.1818H587.0364ZM595.0364 353.1818H603.0364V352.5151H595.0364ZM595.0364 351.8485H603.0364V351.1818H595.0364ZM609.0364 353.1818H611.0364V352.5151H609.0364ZM609.0364 351.8485H611.0364V351.1818H609.0364ZM617.0364 353.1818H625.0364V352.5151H617.0364ZM617.0364 351.8485H625.0364V351.1818H617.0364ZM631.0364 353.1818H633.0364V352.5151H631.0364ZM631.0364 351.8485H633.0364V351.1818H631.0364ZM639.0364 353.1818H647.0364V352.5151H639.0364ZM639.0364 351.8485H647.0364V351.1818H639.0364ZM653.0364 353.1818H655.0364V352.5151H653.0364ZM653.0364 351.8485H655.0364V351.1818H653.0364ZM661.0364 353.1818H669.0364V352.5151H661.0364ZM661.0364 351.8485H669.0364V351.1818H661.0364ZM675.0364 353.1818H677.0364V352.5151H675.0364ZM675.0364 351.8485H677.0364V351.1818H675.0364ZM683.0364 353.1818H691.0364V352.5151H683.0364ZM683.0364 351.8485H691.0364V351.1818H683.0364ZM697.0364 353.1818H699.0364V352.5151H697.0364ZM697.0364 351.8485H699.0364V351.1818H697.0364ZM705.0364 353.1818H713.0364V352.5151H705.0364ZM705.0364 351.8485H713.0364V351.1818H705.0364ZM719.0364 353.1818H721.0364V352.5151H719.0364ZM719.0364 351.8485H721.0364V351.1818H719.0364ZM727.0364 353.1818H735.0364V352.5151H727.0364ZM727.0364 351.8485H735.0364V351.1818H727.0364ZM741.0364 353.1818H743.0364V352.5151H741.0364ZM741.0364 351.8485H743.0364V351.1818H741.0364ZM749.2728 351.4182V343.4182H748.6061V351.4182ZM747.9394 351.4182V343.4182H747.2728V351.4182ZM749.2728 337.4182V335.4182H748.6061V337.4182ZM747.9394 337.4182V335.4182H747.2728V337.4182ZM749.2728 329.4182V321.4182H748.6061V329.4182ZM747.9394 329.4182V321.4182H747.2728V329.4182ZM747.291 315.4H745.291V316.0667H747.291ZM747.291 316.7333H745.291V317.4H747.291ZM739.291 315.4H731.291V316.0667H739.291ZM739.291 316.7333H731.291V317.4H739.291ZM725.291 315.4H723.291V316.0667H725.291ZM725.291 316.7333H723.291V317.4H725.291ZM717.291 315.4H709.291V316.0667H717.291ZM717.291 316.7333H709.291V317.4H717.291ZM703.291 315.4H701.291V316.0667H703.291ZM703.291 316.7333H701.291V317.4H703.291ZM695.291 315.4H687.291V316.0667H695.291ZM695.291 316.7333H687.291V317.4H695.291ZM681.291 315.4H679.291V316.0667H681.291ZM681.291 316.7333H679.291V317.4H681.291ZM673.291 315.4H665.291V316.0667H673.291ZM673.291 316.7333H665.291V317.4H673.291ZM659.291 315.4H657.291V316.0667H659.291ZM659.291 316.7333H657.291V317.4H659.291ZM651.291 315.4H643.291V316.0667H651.291ZM651.291 316.7333H643.291V317.4H651.291ZM637.291 315.4H635.291V316.0667H637.291ZM637.291 316.7333H635.291V317.4H637.291ZM629.291 315.4H621.291V316.0667H629.291ZM629.291 316.7333H621.291V317.4H629.291ZM615.291 315.4H613.291V316.0667H615.291ZM615.291 316.7333H613.291V317.4H615.291ZM607.291 315.4H599.291V316.0667H607.291ZM607.291 316.7333H599.291V317.4H607.291ZM593.291 315.4H591.291V316.0667H593.291ZM593.291 316.7333H591.291V317.4H593.291Z'})
    x436 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 197.17621 288.33644)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x436, 't0064', x='0 41.8232 92.8464 138.71759 184.58879 235.61199', y='-2818', n=6)
    x437 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 215.45752 288.33644)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x437, 't0065', x='0 44.730398 90.56479 136.39919 161.62558 212.61199', y='-2818', n=6)
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M653.9273 378.5818V357.0139H651.9273V378.5818ZM655.9273 358.0139 652.9273 352.0139 649.9273 358.0139Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M1097.227 340.2909V331.2909H1094.227V340.2909ZM1097.227 328.2909V319.2909H1094.227V328.2909ZM1097.227 316.2909V312.9365H1094.227V316.2909ZM1100.227 314.4365 1095.727 305.4365 1091.227 314.4365Z'})
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M1098.1 227.9712V236.9712H1095.1V227.9712ZM1098.1 239.9712V248.9712H1095.1V239.9712ZM1101.1 248.3818 1096.6 257.3818 1092.1 248.3818Z'})
    g438 = E(g191, 'g', {'mask': 'url(#mask_152)'})
    g439 = E(g438, 'g', {'transform': 'matrix(.070130188,0,0,.07013018,189.18006,140.85265)'})
    E(g439, 'image', {'id': 'image_154', 'width': '416', 'height': '331', 'xlink:href': IMG('img_a5905de03a.png')})
    g440 = E(g191, 'g', {'mask': 'url(#mask_155)'})
    g441 = E(g440, 'g', {'transform': 'matrix(.07013018,0,0,.07013018,.67012867,51.296434)'})
    E(g441, 'image', {'id': 'image_157', 'width': '415', 'height': '331', 'xlink:href': IMG('img_ed09b3e5f6.png')})
    x442 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 264.76557 386.44856)', 'font-size': '128', 'font-family': F['f11'], 'font-weight': 'bold'})
    S(x442, 't0066', x='0 71.616008 143.23201 207.42401 257.28 321.472 356.992 399.936 435.45603 542.656 614.27206 657.21609 692.736 799.93606 835.456 899.648 963.84 1006.78408 1042.3041 1113.92', y='-2818', n=20)
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M821.9312 22.04755H886.5676 951.204 1015.84 1080.477V20.73846H1015.84 951.204 886.5676 821.9312Z', 'fill-rule': 'evenodd'})
    x443 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 43.51434 386.3083)', 'font-size': '128', 'font-family': F['f11'], 'font-weight': 'bold'})
    S(x443, 't0067', x='0 71.616008 143.23201 207.42401 257.28 321.472 356.992 399.936 442.88 478.40003 585.60006 657.21609 700.1601 735.68008 842.88009 878.4 942.59207 1006.78408 1049.728 1085.248 1156.864', y='-2818', n=21)
    E(g191, 'path', {'transform': 'matrix(.32143,0,0,-.32143,.5999985,196.79901)', 'd': 'M133.4871 22.31282H200.4689 267.4507 334.4325 401.4143V21.00373H334.4325 267.4507 200.4689 133.4871Z', 'fill-rule': 'evenodd'})
    x444 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 323.99845 210.77243)', 'font-size': '91.99999', 'font-family': F['f02']})
    S(x444, 't0068', x='0 76.1944 106.57279 131.7992 177.63359 202.85999 253.84639 299.6808 324.9072 346.72959 406.36399 457.35038 508.33677 533.5632 584.54959 609.77597 685.97036 736.9567 782.79116 813.16958', y='-2818', n=20)
    x445 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 297.59757 222.7647)', 'font-size': '110', 'font-family': F['f12'], 'font-style': 'italic'})
    S(x445, 't0069', x='0 30.360005 91.66301 134.62902 167.28801 203.95102 265.25404 320.25404 352.91304 383.27305 444.57606 505.87907 536.2391 597.5421 657.51419 742.8742 773.23428 805.89328 867.1963 897.55636 958.8594 1001.8254 1056.8255 1087.1854 1142.1854', y='-2818', n=25)
    x446 = E(g191, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.07013018 0 -0 .07013018 294.67738 232.02188)', 'font-size': '110', 'font-family': F['f12'], 'font-style': 'italic'})
    S(x446, 't0070', x='0 30.360005 56.716009 93.379009 148.379 203.379 240.042 331.705 362.065 394.724 456.027 486.38703 541.387 602.69009 694.3531 786.0161 812.37216 845.0311 875.3912 930.3912 960.7512 1015.7512 1052.4142 1078.7702 1170.4331', y='-2818', n=25)
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,290.83964,38.9243)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-dasharray': '25400,25400', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M0 0 4037655 1'})
    E(g191, 'path', {'transform': 'matrix(.00002530945,0,0,.00002530945,290.83964,2.1760712)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-dasharray': '25400,25400', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c17'], 'd': 'M0 0 1 1451973'})
    # Vùng ảnh raster có trong bản in nhưng bị mất khi trích SVG: cắt từ ảnh bản in, đặt đúng vị trí.
    crops = E(root, 'g', {'id': 'print-crops', 'data-source': 'print-crop'})
    E(crops, 'image', {'x': '293.760', 'y': '3.840', 'width': '28.320', 'height': '14.880', 'preserveAspectRatio': 'none', 'data-source': 'print-crop', 'xlink:href': IMG('print_crop_1.png')})  # Biểu tượng sóng âm cạnh 'Original Audio Query' không có trong SVG tham chiếu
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
