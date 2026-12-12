"""Dựng lại hình neurips24-0016_fig1 dưới dạng SVG có thể chỉnh sửa.

Aligner: Efficient Alignment by Learning to Correct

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
    'width': '390.24003',
    'height': '129.59998',
    'viewBox': '0 0 390.24003 129.59998',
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
    'c03': '#fbe5d6',
    'c04': '#c55a11',
    'c05': '#deebf7',
    'c06': '#2f5597',
    'c07': '#d75923',
    'c08': '#2e75b6',
    'c09': '#ed7d31',
    'c10': '#64310f',
    'c11': '#4472c4',
    'c12': '#172c51',
    'c13': '#00b050',
    'c14': '#404040',
    'c15': '#d0cece',
    'c16': '#223f59',
    'c17': '#9dc3e6',
    'c18': '#595959',
    'c19': '#d9d9d9',
    'c20': '#ab44fe',
    'c21': '#7030a0',
    'c22': '#434343',
    'c23': '#f4b183',
    'c24': '#905bb8',
    'c25': '#c55911',
}
P = PALETTE

FONTS = {
    'f01': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAC+TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f02': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAE+TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f03': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAG+TimesNewRomanPSMT, 'Times New Roman', Times, serif
    'f04': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAI+CambriaMath, sans-serif
    'f05': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAK+CambriaMath, sans-serif
    'f06': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAM+TimesNewRomanPSMT, 'Times New Roman', Times, serif
    'f07': "TimesNewRomanPS-BoldItal, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAO+TimesNewRomanPS-BoldItal, 'Times New Roman', Times, serif
    'f08': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAQ+TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f09': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAS+CambriaMath, sans-serif
    'f10': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAU+CambriaMath, sans-serif
    'f11': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAW+TimesNewRomanPSMT, 'Times New Roman', Times, serif
    'f12': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAY+CambriaMath, sans-serif
    'f13': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAABA+TimesNewRomanPSMT, 'Times New Roman', Times, serif
    'f14': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAABC+CambriaMath, sans-serif
    'f15': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAABE+TimesNewRomanPSMT, 'Times New Roman', Times, serif
    'f16': "TimesNewRomanPS-ItalicMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAABG+TimesNewRomanPS-ItalicMT, 'Times New Roman', Times, serif
    'f17': "TimesNewRomanPS-BoldItal, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAABI+TimesNewRomanPS-BoldItal, 'Times New Roman', Times, serif
    'f18': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAABK+TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f19': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAABM+TimesNewRomanPSMT, 'Times New Roman', Times, serif
}
F = FONTS

LABELS = {
    't0001': 'Sem',
    't0002': 'a',
    't0003': 'ntic Space',
    't0004': 'Aligned',
    't0005': 'LLM',
    't0006': 'Query ',
    't0007': '𝒙',
    't0008': 'Answer ',
    't0009': '𝒚',
    't0010': '𝒐',
    't0011': 'Correction ',
    't0012': '𝒚',
    't0013': '𝒄',
    't0014': 'correct existing answer',
    't0015': 'is',
    't0016': ' ',
    't0017': 'e',
    't0018': 'asier to ',
    't0019': 'l',
    't0020': 'earn',
    't0021': 'Aligner',
    't0022': 'Upstream ',
    't0023': 'LLM',
    't0024': 'generate aligned answer',
    't0025': 'd',
    't0026': 'irectly ',
    't0027': 'is',
    't0028': ' ',
    't0029': 'h',
    't0030': 'ard to ',
    't0031': 'l',
    't0032': 'earn',
    't0033': 'Generate',
    't0034': 'Correct',
    't0035': '𝒚',
    't0036': '𝒐',
    't0037': '𝒚',
    't0038': '𝒄',
    't0039': '𝒙',
    't0040': 'Unaligned',
    't0041': 'Distribution',
    't0042': 'Aligned',
    't0043': 'Distribution',
    't0044': '𝒙',
    't0045': 'Shortcut',
    't0046': 'Identity',
    't0047': ' ',
    't0048': 'or ',
    't0049': 'Projection',
    't0050': 'Residual Block',
    't0051': '𝒙',
    't0052': '𝒚',
    't0053': '𝒄',
    't0054': '𝒚',
    't0055': '𝒐',
    't0056': '𝒙',
    't0057': '′',
    't0058': '+',
    't0059': 'ResNet',
    't0060': ' ',
    't0061': 'Block',
    't0062': 'Aligner',
    't0063': ' ',
    't0064': 'Architecture',
    't0065': 'Upstream',
    't0066': 'LLM',
    't0067': 'Aligner',
    't0068': '𝒙',
    't0069': '𝒚',
    't0070': '𝒄',
    't0071': '𝒚',
    't0072': '𝒐',
    't0073': 'c',
    't0074': 'concat',
    't0075': 'Aligner',
    't0076': 'Upstream',
    't0077': ' ',
    't0078': 'LLM',
    't0079': 'Correction ',
    't0080': '𝒚',
    't0081': '𝒄',
    't0082': 'Autoregressive',
    't0083': ' ',
    't0084': 'Generate',
    't0085': 'Autoregressive',
    't0086': ' ',
    't0087': 'Generate',
    't0088': '𝒙',
    't0089': '𝒚',
    't0090': '𝒐',
    't0091': '𝒚',
    't0092': '𝒄',
    't0093': 'Copy',
    't0094': 'Correct',
    't0095': 'Internal',
    't0096': ' ',
    't0097': 'Behavior',
    't0098': ' ',
    't0099': 'in',
    't0100': ' ',
    't0101': 'Aligner',
    't0102': 'Query',
    't0103': '𝒙',
    't0104': 'Answer ',
    't0105': '𝒚',
    't0106': '𝒐',
    't0107': 'EOS',
    't0108': ' ',
    't0109': 'Token',
    't0110': 'Retokenize',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-112.68,715.8)', 'd': 'M112.68 586.2H502.92V715.8H112.68Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M0 0H1361V453H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M0 .1200101H1360.8V453H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M234.3257 125.8706 438.9122 152.6752 450.0081 67.98516 245.4217 41.18057Z'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M234.3257 125.8706 438.9122 152.6752 450.0081 67.98516 245.4217 41.18057Z'})
    g7 = E(g1, 'clipPath', {'id': 'clip_6'})
    E(g7, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M234.3257 125.8706 438.9122 152.6752 450.0081 67.98516 245.4217 41.18057Z'})
    g8 = E(g1, 'mask', {'id': 'mask_7'})
    g9 = E(g8, 'g', {'transform': 'matrix(59.524446,-7.7987959,3.2283667,24.640574,.7442591,74.13815)'})
    E(g9, 'image', {'id': 'image_8', 'width': '1', 'height': '1', 'xlink:href': IMG('img_1a7b34ed29.png')})
    g10 = E(g1, 'mask', {'id': 'mask_10'})
    g11 = E(g10, 'g', {'transform': 'matrix(59.524446,-7.7987959,.0051325384,.039174204,3.972626,98.778728)'})
    E(g11, 'image', {'id': 'image_11', 'width': '1', 'height': '629', 'xlink:href': IMG('img_033f253d72.png')})
    g12 = E(g1, 'mask', {'id': 'mask_13'})
    g13 = E(g12, 'g', {'transform': 'matrix(.044355029,-.0058113236,3.2283667,24.640574,60.268697,66.33936)'})
    E(g13, 'image', {'id': 'image_14', 'width': '1342', 'height': '1', 'xlink:href': IMG('img_8b7e34d5b1.png')})
    g14 = E(g1, 'mask', {'id': 'mask_16'})
    g15 = E(g14, 'g', {'transform': 'matrix(.044355029,-.0058113236,.0051325384,.039174204,63.49708,90.979938)'})
    E(g15, 'image', {'id': 'image_17', 'width': '1342', 'height': '629', 'xlink:href': IMG('img_60d1588eea.png')})
    g16 = E(g1, 'mask', {'id': 'mask_19'})
    g17 = E(g16, 'g', {'transform': 'matrix(59.524446,-7.7987959,3.2283667,24.640574,119.793148,58.540567)'})
    E(g17, 'use', {'xlink:href': '#image_8', 'x': '0', 'y': '0', 'width': '1', 'height': '1'})
    g18 = E(g1, 'mask', {'id': 'mask_20'})
    g19 = E(g18, 'g', {'transform': 'matrix(59.524446,-7.7987959,.0051325384,.039174204,123.02149,83.18114)'})
    E(g19, 'image', {'id': 'image_21', 'width': '1', 'height': '629', 'xlink:href': IMG('img_62aee02b84.png')})
    g20 = E(g1, 'clipPath', {'id': 'clip_23'})
    E(g20, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M279.84 403.8H608.88V138.84H279.84Z'})
    g21 = E(g1, 'clipPath', {'id': 'clip_24'})
    E(g21, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M280.1699 403.758H608.7211V139.1331H280.1699Z'})
    g22 = E(g1, 'mask', {'id': 'mask_25'})
    g23 = E(g22, 'g', {'transform': 'matrix(.07771705,0,0,.07777032,76.83543,10.128601)'})
    E(g23, 'image', {'id': 'image_26', 'width': '1230', 'height': '990', 'xlink:href': IMG('img_0f88147ee9.png')})
    g24 = E(g1, 'mask', {'id': 'mask_28'})
    g25 = E(g24, 'g', {'transform': 'matrix(.069827999,0,0,.069827999,42.244417,79.52541)'})
    E(g25, 'image', {'id': 'image_29', 'width': '66', 'height': '66', 'xlink:href': IMG('img_d91a83707b.png')})
    g26 = E(g1, 'mask', {'id': 'mask_31'})
    g27 = E(g26, 'g', {'transform': 'matrix(.069827999,0,0,.069827999,239.22922,52.01318)'})
    E(g27, 'image', {'id': 'image_32', 'width': '66', 'height': '66', 'xlink:href': IMG('img_43fb9291a2.png')})
    g28 = E(g1, 'mask', {'id': 'mask_34'})
    g29 = E(g28, 'g', {'transform': 'matrix(.069828,0,0,.069828,378.11714,80.014209)'})
    E(g29, 'image', {'id': 'image_35', 'width': '107', 'height': '107', 'xlink:href': IMG('img_224769c9b2.png')})
    g30 = E(root, 'g', {})
    g31 = E(g30, 'g', {'clip-path': 'url(#clip_1)'})
    g32 = E(g31, 'g', {'clip-path': 'url(#clip_2)'})
    g33 = E(g32, 'g', {'clip-path': 'url(#clip_3)'})
    E(g33, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M0 453H1360.8V.1200101H0Z', 'fill': P['c01']})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M0 453H1360.625V-.3750275H0Z', 'fill': P['c01']})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,176.94919,3.5271226)', 'stroke-width': '29209', 'stroke-linecap': 'butt', 'stroke-dasharray': '116836,87627', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0 1 5334747'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M228.5487 382.9831C228.5487 402.3417 244.242 418.035 263.6007 418.035H573.6691C593.0277 418.035 608.7211 402.3417 608.7211 382.9831V62.80477C608.7211 43.4461 593.0277 27.75278 573.6691 27.75278H263.6007C244.242 27.75278 228.5487 43.4461 228.5487 62.80477Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,61.816247,5.9747087)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 445160.3C0 199305.1 199305.2 0 445160.5 0H4383029C4628885 0 4828190 199305.1 4828190 445160.3V4511425C4828190 4757280 4628885 4956585 4383029 4956585H445160.5C199305.2 4956585 0 4757280 0 4511425Z'})
    x34 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 132.25272 245.92554)', 'font-size': '75', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x34, 't0001', x='0 41.670003 75.015', y='-1887', n=3)
    x35 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 141.85407 245.92554)', 'font-size': '75', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x35, 't0002', x='0', y='-1887', n=1)
    x36 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 144.47263 245.92554)', 'font-size': '75', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x36, 't0003', x='0 41.670007 66.6675 87.5025 120.832508 139.5825 181.2525 222.92252 260.42253 293.75254', y='-1887', n=10)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M22.12591 344.6758C22.12591 354.2968 29.92528 362.0962 39.5463 362.0962H193.6466C203.2676 362.0962 211.067 354.2968 211.067 344.6758V91.98064C211.067 82.35963 203.2676 74.56025 193.6466 74.56025H39.5463C29.92528 74.56025 22.12591 82.35963 22.12591 91.98064Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,1.7575331,22.2501)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 221239C0 99052.06 99052.07 0 221239 0H2178313C2300500 0 2399552 99052.06 2399552 221239V3430468C2399552 3552655 2300500 3651707 2178313 3651707H221239C99052.07 3651707 0 3552655 0 3430468Z'})
    x37 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 33.74088 162.0621)', 'font-size': '83.33333', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x37, 't0004', x='0 60.416669 83.333339 106.25 147.91666 194.26667 231.24167', y='-1887', n=7)
    x38 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 39.85083 169.0449)', 'font-size': '83.33333', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x38, 't0005', x='0 55.733335 111.46667', y='-1887', n=3)
    g39 = E(g32, 'g', {'clip-path': 'url(#clip_4)'})
    g40 = E(g39, 'g', {'clip-path': 'url(#clip_5)'})
    g41 = E(g40, 'g', {'clip-path': 'url(#clip_6)'})
    g42 = E(g41, 'g', {'mask': 'url(#mask_7)'})
    g43 = E(g42, 'g', {'transform': 'matrix(59.524446,-7.7987959,3.2283667,24.640574,.7442591,74.13815)'})
    E(g43, 'image', {'id': 'image_9', 'width': '1', 'height': '1', 'xlink:href': IMG('img_670ac757ab.png')})
    g44 = E(g41, 'g', {'mask': 'url(#mask_10)'})
    g45 = E(g44, 'g', {'transform': 'matrix(59.524446,-7.7987959,.0051325384,.039174204,3.972626,98.778728)'})
    E(g45, 'image', {'id': 'image_12', 'width': '1', 'height': '629', 'xlink:href': IMG('img_77c5b0318a.png')})
    g46 = E(g41, 'g', {'mask': 'url(#mask_13)'})
    g47 = E(g46, 'g', {'transform': 'matrix(.044355029,-.0058113236,3.2283667,24.640574,60.268697,66.33936)'})
    E(g47, 'image', {'id': 'image_15', 'width': '1342', 'height': '1', 'xlink:href': IMG('img_29159bd62d.png')})
    g48 = E(g41, 'g', {'mask': 'url(#mask_16)'})
    g49 = E(g48, 'g', {'transform': 'matrix(.044355029,-.0058113236,.0051325384,.039174204,63.49708,90.979938)'})
    E(g49, 'image', {'id': 'image_18', 'width': '1342', 'height': '629', 'xlink:href': IMG('img_2eb41bcda9.jpg')})
    g50 = E(g41, 'g', {'mask': 'url(#mask_19)'})
    g51 = E(g50, 'g', {'transform': 'matrix(59.524446,-7.7987959,3.2283667,24.640574,119.793148,58.540567)'})
    E(g51, 'use', {'xlink:href': '#image_9', 'x': '0', 'y': '0', 'width': '1', 'height': '1'})
    g52 = E(g41, 'g', {'mask': 'url(#mask_20)'})
    g53 = E(g52, 'g', {'transform': 'matrix(59.524446,-7.7987959,.0051325384,.039174204,123.02149,83.18114)'})
    E(g53, 'image', {'id': 'image_22', 'width': '1', 'height': '629', 'xlink:href': IMG('img_3790cdf453.png')})
    g54 = E(g32, 'g', {'clip-path': 'url(#clip_23)'})
    g55 = E(g54, 'g', {'clip-path': 'url(#clip_24)'})
    g56 = E(g55, 'g', {'mask': 'url(#mask_25)'})
    g57 = E(g56, 'g', {'transform': 'matrix(.07771705,0,0,.07777032,76.83543,10.128601)'})
    E(g57, 'image', {'id': 'image_27', 'width': '1230', 'height': '990', 'xlink:href': IMG('img_ecca6e9689.jpg')})
    x58 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 20.53346 247.60141)', 'font-size': '75', 'font-family': F['f03']})
    S(x58, 't0006', x='0 54.165006 91.66501 124.99501 149.99253 187.49253', y='-1887', n=6)
    x59 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 34.93549 247.60141)', 'font-size': '75', 'font-family': F['f04']})
    S(x59, 't0007', x='0', y='-1887', n=1)
    x60 = E(g32, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 17.600663 203.1908)', 'font-size': '75', 'font-family': F['f03']})
    S(x60, 't0008', x='0 54.165006 91.66501 120.83251 174.99752 208.32752 233.32503', y='-1887', n=7)
    x61 = E(g32, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 35.203134 203.1908)', 'font-size': '75', 'font-family': F['f04']})
    S(x61, 't0009', x='0', y='-1887', n=1)
    x62 = E(g32, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 38.330846 204.23822)', 'font-size': '54.16666', 'font-family': F['f05']})
    S(x62, 't0010', x='0', y='-1887', n=1)
    x63 = E(g32, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 14.691141 144.32579)', 'font-size': '75', 'font-family': F['f03']})
    S(x63, 't0011', x='0 50.002508 87.5025 112.5 137.49752 170.82752 204.15752 224.99253 245.82753 283.3275 320.8275', y='-1887', n=11)
    x64 = E(g32, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 38.403558 144.32579)', 'font-size': '75', 'font-family': F['f04']})
    S(x64, 't0012', x='0', y='-1887', n=1)
    x65 = E(g32, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 41.53127 145.37322)', 'font-size': '54.16666', 'font-family': F['f05']})
    S(x65, 't0013', x='0', y='-1887', n=1)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M388.4385 286.5656C388.4385 288.1311 389.7076 289.4002 391.2731 289.4002 392.8386 289.4002 394.1077 288.1311 394.1077 286.5656 394.1077 285.0001 392.8386 283.731 391.2731 283.731 389.7076 283.731 388.4385 285.0001 388.4385 286.5656Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,108.33618,43.401)', 'stroke-width': '15875', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 35999.5C0 16117.52 16117.52 0 35999.5 0 55881.47 0 71999 16117.52 71999 35999.5 71999 55881.47 55881.47 71999 35999.5 71999 16117.52 71999 0 55881.47 0 35999.5Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M498.4551 312.6512C498.4551 314.2167 499.7242 315.4858 501.2897 315.4858 502.8552 315.4858 504.1243 314.2167 504.1243 312.6512 504.1243 311.0857 502.8552 309.8166 501.2897 309.8166 499.7242 309.8166 498.4551 311.0857 498.4551 312.6512Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,140.34552,35.811395)', 'stroke-width': '15875', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 35999.5C0 16117.52 16117.52 0 35999.5 0 55881.47 0 71999 16117.52 71999 35999.5 71999 55881.47 55881.47 71999 35999.5 71999 16117.52 71999 0 55881.47 0 35999.5Z'})
    x66 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 108.13645 185.17517)', 'font-size': '58.33333', 'font-family': F['f06']})
    S(x66, 't0014', x='0 26.039999 55.206666 74.48 93.753337 119.793338 145.83333 161.97998 176.56331 202.6033 231.76996 247.91663 270.8358 286.98246 303.12913 332.29579 361.46244 376.04579 402.0858 431.25245 454.1716 496.35829 522.3983', y='-1887', n=23)
    x67 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 113.737239 189.85366)', 'font-size': '58.33333', 'font-family': F['f06']})
    S(x67, 't0015', x='0 16.146668', y='-1887', n=2)
    x68 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 116.46489 189.85366)', 'font-size': '58.33333', 'font-family': F['f06']})
    S(x68, 't0016', x='0', y='-1887', n=1)
    x69 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 117.483188 189.85366)', 'font-size': '58.33333', 'font-family': F['f06']})
    S(x69, 't0017', x='0', y='-1887', n=1)
    x70 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 119.30165 189.85366)', 'font-size': '58.33333', 'font-family': F['f06']})
    S(x70, 't0018', x='0 26.039999 48.959169 65.105838 91.145839 110.41917 125.0025 141.14917 170.31583', y='-1887', n=9)
    x71 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 132.21253 189.85366)', 'font-size': '58.33333', 'font-family': F['f06']})
    S(x71, 't0019', x='0', y='-1887', n=1)
    x72 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 133.34 189.85366)', 'font-size': '58.33333', 'font-family': F['f06']})
    S(x72, 't0020', x='0 26.04 52.08 71.35334', y='-1887', n=4)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M397.5618 286.7138 402.0108 285.0178 401.9942 285.0241 406.4355 283.3762 406.4015 283.3884 410.8273 281.8366 410.7746 281.8543 415.1772 280.4468 415.1038 280.4687 419.4753 279.2535 419.3786 279.2778 423.7114 278.303 423.5886 278.3266 427.8748 277.6403 427.7647 277.6548 429.888 277.4348 429.8047 277.4417 431.9134 277.3119 431.8206 277.3155 435.9877 277.2529 435.8809 277.2516 439.9859 277.4093 439.8665 277.4012 443.9219 277.8008 443.7923 277.7837 447.8104 278.4471 447.6739 278.4196 451.6672 279.3683 451.5278 279.3298 455.5088 280.5856 455.3708 280.5365 459.3517 282.1211 459.2518 282.0781 461.2461 283.0005 461.1818 282.9694 463.1808 283.9821 463.1099 283.9444 465.1102 285.0609 465.0381 285.0187 467.0356 286.2457 466.9728 286.2056 468.9675 287.5357 468.913 287.4981 470.9052 288.9241 470.8374 288.8734 474.815 291.9831 474.7449 291.9257 478.7147 295.3302 478.6638 295.285 482.6274 298.9252 482.5844 298.8845 487.3816 303.56 490.1734 300.6955 485.355 295.9992 481.3445 292.3159 477.3144 288.8598 473.2678 285.6961 471.2143 284.2262 469.1611 282.857 467.0963 281.5886 465.0244 280.4321 462.9577 279.385 460.8816 278.4248 456.782 276.793 452.6622 275.4933 448.5307 274.5118 444.3793 273.8265 440.1992 273.4146 435.981 273.2525 431.7141 273.3166 429.5173 273.4518 427.2973 273.6818 422.8944 274.3868 418.452 275.3863 413.9956 276.6251 409.5301 278.0527 405.061 279.6197 400.5943 281.277 396.137 282.9762ZM483.121 304.9569 495.8494 309.198 491.6052 296.4706Z', 'fill': P['c13']})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M51.3996 285.9838C51.3996 292.2461 56.47618 297.3227 62.73846 297.3227H170.4544C176.7166 297.3227 181.7932 292.2461 181.7932 285.9838V240.6301C181.7932 234.3678 176.7166 229.2912 170.4544 229.2912H62.73846C56.47618 229.2912 51.3996 234.3678 51.3996 240.6301Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,10.2747139,41.095956)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 144003.6C0 64472.62 64472.54 0 144003.5 0H1511996C1591526 0 1655999 64472.62 1655999 144003.6V719996.4C1655999 799527.4 1591526 864000 1511996 864000H144003.5C64472.54 864000 0 799527.4 0 719996.4Z'})
    x73 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 18.38765 185.245)', 'font-size': '100', 'font-family': F['f07'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x73, 't0021', x='0 66.670009 94.27001 121.87002 171.87003 227.60004 271.87004', y='-1887', n=7)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M51.3996 157.8448C51.3996 164.1071 56.47618 169.1837 62.73846 169.1837H170.4544C176.7166 169.1837 181.7932 164.1071 181.7932 157.8448V112.4911C181.7932 106.2288 176.7166 101.1522 170.4544 101.1522H62.73846C56.47618 101.1522 51.3996 106.2288 51.3996 112.4911Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,10.2747139,78.37799)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 144003.6C0 64472.62 64472.54 0 144003.5 0H1511996C1591526 0 1655999 64472.62 1655999 144003.6V719996.4C1655999 799527.4 1591526 864000 1511996 864000H144003.5C64472.54 864000 0 799527.4 0 719996.4Z'})
    x74 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 17.021639 218.55297)', 'font-size': '83.33333', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x74, 't0022', x='0 60.416669 106.775 139.06667 166.675 202.15834 239.13335 280.80003 350.075', y='-1887', n=9)
    x75 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 22.606423 225.53577)', 'font-size': '83.33333', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x75, 't0023', x='0 55.733335 111.46667', y='-1887', n=3)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M115.8466 60.94583 115.8465 96.15221H117.3465L117.3466 60.94583ZM113.5965 95.15219 116.5965 101.1522 119.5965 95.15222Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M117.3465 169.1837V179.6969H115.8465V169.1837ZM119.5965 178.6969 116.5965 184.6969 113.5965 178.697Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M115.8465 213.7782V224.2912H117.3465V213.7782ZM113.5965 223.2912 116.5965 229.2912 119.5965 223.2912Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M117.3465 297.3227V381.9161H115.8465V297.3227ZM119.5965 380.9161 116.5965 386.9161 113.5965 380.9161Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M339.3502 99.71636C339.3502 101.2819 340.6193 102.551 342.1848 102.551 343.7504 102.551 345.0194 101.2819 345.0194 99.71636 345.0194 98.15085 343.7504 96.88175 342.1848 96.88175 340.6193 96.88175 339.3502 98.15085 339.3502 99.71636Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,94.05394,97.76478)', 'stroke-width': '15875', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 35999.5C0 16117.52 16117.52 0 35999.5 0 55881.47 0 71999 16117.52 71999 35999.5 71999 55881.47 55881.47 71999 35999.5 71999 16117.52 71999 0 55881.47 0 35999.5Z'})
    x76 = E(g32, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 126.95582 224.41852)', 'font-size': '58.33333', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x76, 't0024', x='0 29.166665 55.206666 87.5 113.54 139.58 168.74668 188.02 214.06 228.64333 257.81 273.95668 290.10334 319.27 351.5633 377.6033 409.8966 424.47996 453.6466 485.93995 508.8591 551.0458 577.0858', y='-1887', n=23)
    x77 = E(g32, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 127.57409 229.09699)', 'font-size': '58.33333', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x77, 't0025', x='0', y='-1887', n=1)
    x78 = E(g32, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 129.82895 229.09699)', 'font-size': '58.33333', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x78, 't0026', x='0 16.146668 41.125005 67.165 93.205 112.47834 128.625 157.79166', y='-1887', n=8)
    x79 = E(g32, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 141.86554 229.09699)', 'font-size': '58.33333', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x79, 't0027', x='0 16.146668', y='-1887', n=2)
    x80 = E(g32, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 144.5932 229.09699)', 'font-size': '58.33333', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x80, 't0028', x='0', y='-1887', n=1)
    x81 = E(g32, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 145.61154 229.09699)', 'font-size': '58.33333', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x81, 't0029', x='0', y='-1887', n=1)
    x82 = E(g32, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 147.8664 229.09699)', 'font-size': '58.33333', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x82, 't0030', x='0 29.166665 55.206666 87.5 102.08333 121.35667 150.52333', y='-1887', n=7)
    x83 = E(g32, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 159.3953 229.09699)', 'font-size': '58.33333', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x83, 't0031', x='0', y='-1887', n=1)
    x84 = E(g32, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 160.52274 229.09699)', 'font-size': '58.33333', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x84, 't0032', x='0 26.039999 55.206666 81.246669', y='-1887', n=4)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M341.2155 107.1211 341.2194 109.801 341.234 112.6249 341.2594 115.58 341.2964 118.656 341.3451 121.842 341.4062 125.1284 341.567 131.9546 341.7822 139.0519 342.0554 146.3343 342.39 153.7169 342.7897 161.1145 343.258 168.4421 343.7985 175.6148 344.4145 182.5457 344.7524 185.8979 345.1104 189.1566 345.4893 192.3133 345.8895 195.3575 346.3116 198.2788 346.7561 201.0671 347.2236 203.7119 347.715 206.2034 348.231 208.5317 348.7685 210.6707 348.7633 210.6493 349.3063 213.0299 349.9507 215.4551 350.6865 217.9025 351.5099 220.3746 353.3852 225.3435 355.539 230.3537 357.9245 235.3705 360.4978 240.3655 363.2149 245.3103 366.0321 250.1759 368.9053 254.9335 371.7909 259.5539 374.6447 264.0077 377.4229 268.2655 380.0812 272.2972 382.577 276.0756 382.5737 276.0705 384.1912 278.5517 385.8666 277.4595 384.2474 274.9758 381.7509 271.1963 379.094 267.1666 379.0966 267.1706 376.322 262.9183 376.3265 262.9252 373.478 258.4798 373.4842 258.4896 370.6057 253.8805 370.6135 253.8932 367.7489 249.1499 367.7583 249.1658 364.9514 244.3178 364.9623 244.3373 362.257 239.4141 362.2696 239.4377 359.7097 234.4687 359.7239 234.4972 357.3533 229.512 357.3689 229.5465 355.2315 224.5744 355.2484 224.6162 353.3881 219.6868 353.4012 219.7239 352.5886 217.2844 352.5975 217.3125 351.8707 214.8947 351.8795 214.9258 351.2438 212.5335 351.2523 212.5679 350.7108 210.1939 350.1741 208.0579 350.1806 208.0853 349.6701 205.7821 349.6749 205.805 349.1878 203.3346 349.1914 203.354 348.727 200.7272 348.7298 200.7438 348.2878 197.9712 348.29 197.9856 347.8698 195.0778 347.8716 195.0905 347.473 192.0582 347.4744 192.0694 347.0968 188.9232 347.0979 188.9332 346.7409 185.6839 346.7419 185.6928 346.405 182.351 346.4061 182.3628 345.7912 175.4444 345.7923 175.4578 345.2528 168.2975 345.2536 168.3088 344.786 160.9918 344.7866 161.0016 344.3874 153.6133 344.3878 153.622 344.0535 146.2477 344.0538 146.2555 343.7809 138.9805 343.7812 138.9877 343.5661 131.8973 343.5663 131.9041 343.4057 125.0838 343.4058 125.0887 343.3448 121.8065 343.3449 121.8098 343.2962 118.627V118.6303L343.2593 115.5577 343.2594 115.5611 343.2339 112.6094V112.6128L343.2194 109.7926V109.7962L343.2155 107.1181ZM381.9663 278.7934 387.7419 282.2056 387.0063 275.5378Z'})
    x85 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 99.068759 200.677)', 'font-size': '58.33333', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x85, 't0033', x='0 45.31333 71.35333 103.64667 129.68666 155.72666 184.89331 204.16664', y='-1887', n=8)
    x86 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 116.433589 175.88806)', 'font-size': '58.33333', 'font-family': F['f08'], 'font-weight': 'bold'})
    S(x86, 't0034', x='0 42.186666 71.35333 97.39333 122.371669 148.41167 174.45166', y='-1887', n=7)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M117.3466 60.94583V84.53426H33.39929L34.14929 83.78426V263.3069L33.39929 262.5569H46.3996V264.0569H32.64929V83.03426H116.5966L115.8466 83.78426V60.94583ZM45.3996 260.3069 51.3996 263.3069 45.3996 266.3069Z'})
    x87 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 140.33527 164.85523)', 'font-size': '66.66666', 'font-family': F['f09']})
    S(x87, 't0035', x='0', y='-1887', n=1)
    x88 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 143.13565 165.83283)', 'font-size': '50', 'font-family': F['f10']})
    S(x88, 't0036', x='0', y='-1887', n=1)
    x89 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 104.59902 173.0251)', 'font-size': '66.66666', 'font-family': F['f09']})
    S(x89, 't0037', x='0', y='-1887', n=1)
    x90 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 107.39944 173.93286)', 'font-size': '50', 'font-family': F['f10']})
    S(x90, 't0038', x='0', y='-1887', n=1)
    x91 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 89.88774 231.61081)', 'font-size': '66.66666', 'font-family': F['f09']})
    S(x91, 't0039', x='0', y='-1887', n=1)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M349.7109 102.4119 355.4965 103.297 355.4432 103.2879 359.2738 104.0051 359.8719 100.8106 356.0147 100.0884 350.2024 99.19927ZM362.4168 104.6231 367.5841 105.7444 367.5446 105.7353 371.8805 106.7902 372.6488 103.6324 368.2932 102.5726 363.106 101.447ZM374.997 107.5755 380.249 108.9768 380.218 108.9682 384.3637 110.1626 385.2635 107.0396 381.1023 105.8408 375.8349 104.4354ZM387.4546 111.0682 393.1606 112.8235 393.135 112.8155 396.7292 113.9863 397.7359 110.8962 394.129 109.7211 388.4102 107.9619ZM399.7946 114.9884 405.9918 117.1132 405.9695 117.1053 408.9799 118.1866 410.0785 115.1279 407.057 114.0427 400.8486 111.9141ZM412.0385 119.2852 412.2755 119.3703 412.2542 119.3625 418.4172 121.6737 418.3965 121.6658 421.1127 122.7269 422.2953 119.6997 419.5688 118.6345 413.3848 116.3155 413.1372 116.2265ZM424.1399 123.9095 424.3763 124.0018 424.3558 123.9936 430.1122 126.3331 430.0914 126.3244 433.1151 127.6023 434.3803 124.6087 431.3463 123.3264 425.5692 120.9786 425.3225 120.8823ZM436.0839 128.8657 440.7519 130.9185 440.7348 130.9108 443.203 132.0304 443.191 132.0249 444.9515 132.8407 446.318 129.8919 444.5515 129.0733 442.0688 127.9472 437.3922 125.8907ZM447.8672 134.2282 450.0884 135.2925 450.0609 135.279 454.3682 137.4435 454.3379 137.4279 456.5181 138.5813 458.038 135.7086 455.8427 134.5472 451.5065 132.3682 449.2716 131.2973ZM459.3457 140.1054 462.2809 141.7464 462.2453 141.7258 465.9428 143.9175 465.905 143.8944 467.6722 145.0082 469.4051 142.2587 467.6191 141.1331 463.8848 138.9196 460.9317 137.2686ZM470.3634 146.7439 472.7509 148.3477 472.7099 148.3193 475.9267 150.6264 475.8851 150.5956 478.1986 152.3693 480.176 149.79 477.8419 148.0006 474.5838 145.6638 472.1756 144.0461ZM480.6902 154.3719 481.8966 155.361 481.8558 155.3264 484.7209 157.8373 484.6815 157.8016 487.458 160.4 487.4207 160.364 487.8297 160.772 490.125 158.4711 489.6977 158.0448 486.8829 155.4106 483.9778 152.8646 482.7506 151.8586ZM490.0956 163.0318 492.7306 165.8268 492.6988 165.792 495.2956 168.7117 495.2668 168.6786 496.556 170.2093 499.0419 168.1158 497.7386 166.5683 495.1116 163.6145 492.4604 160.8024ZM498.6056 172.6855 500.358 174.861 500.3383 174.8362 502.8624 178.0978 502.8413 178.0699 504.526 180.3466 507.1385 178.4133 505.4433 176.1226 502.8989 172.8346 501.1366 170.6467ZM506.4003 182.9543 507.7307 184.8439 507.7069 184.8093 510.0628 188.3463 510.038 188.3078 511.7303 191.0109 514.485 189.2863 512.7805 186.5637 510.4002 182.9901 509.0577 181.0833ZM513.3722 193.7573 514.4439 195.5919 514.4174 195.5447 516.4613 199.328 516.4343 199.2759 517.908 202.2566 520.8214 200.8162 519.3346 197.8091 517.2639 193.9761 516.1785 192.118ZM519.2411 205.1502 520.0711 207.0086 520.0445 206.9455 521.6325 210.9459 521.6069 210.8768 522.72 214.1005 525.792 213.0398 524.6669 209.7811 523.0526 205.7145 522.2085 203.8248ZM523.6473 217.1319 524.1911 218.9967 524.1696 218.9149 525.1578 223.1034 525.1396 223.0153 525.7543 226.465 528.9539 225.8949 528.3313 222.4009 527.323 218.1275 526.7673 216.222ZM526.169 229.5914 526.3905 231.4635 526.3811 231.3505 526.5909 235.7177 526.5896 235.5979 526.4997 239.0894 529.7486 239.1731 529.84 235.6216 529.6246 231.1379 529.3965 229.2096ZM526.2712 242.2222 526.0639 244.4725 526.0754 244.3778 525.3769 248.9814 525.3916 248.8987 524.8222 251.6748 528.006 252.3278 528.5838 249.5105 529.2958 244.8182 529.5075 242.5204ZM524.1277 254.7736 523.254 258.2312 523.2708 258.1696 521.8586 262.9589 521.875 262.9065 521.4999 264.0365 524.5843 265.0606 524.9681 263.9045 526.3972 259.0583 527.2786 255.5698ZM520.4758 267.121 520.2681 267.7465 520.2836 267.7022 518.5037 272.5872 518.5177 272.5502 517.0967 276.1733 520.1224 277.3599 521.5505 273.7184 523.3452 268.7928 523.5603 268.145ZM515.8877 279.1545 514.5377 282.4023 514.5481 282.3778 512.3789 287.3642 512.3905 287.3381 512.0606 288.0615 515.0176 289.41 515.3534 288.6737 517.5336 283.6621 518.8888 280.402ZM510.7121 291.0185 507.8143 297.3727 507.8228 297.3543 506.6437 299.8567 509.5837 301.2419 510.7671 298.7304 513.6691 292.367ZM504.2893 297.2287 504.5435 308.1265 513.1093 301.3844Z', 'fill-opacity': '.702'})
    g92 = E(g32, 'g', {'mask': 'url(#mask_28)'})
    g93 = E(g92, 'g', {'transform': 'matrix(.069827999,0,0,.069827999,42.244417,79.52541)'})
    E(g93, 'image', {'id': 'image_30', 'width': '66', 'height': '66', 'xlink:href': IMG('img_7e2e347381.png')})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,51.432096,11.80307)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-dasharray': '12700,12700', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0C576203 8937 1152407 17875 1715911 129823 2279415 241771 2830218 456730 3381022 671689'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,48.975198,42.43624)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-dasharray': '12700,12700', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 1180282C239889.1 1097497 479778.2 1014712 711200.3 835970.7 942622.4 657229.6 1155229 244243.2 1388534 107836.1 1621838-28571.02 1866430-5523.005 2111023 17525.02'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,41.772615,103.963108)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-dasharray': '12700,12700', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 467360C461432.8 480906 922866.6 494453 1264919 416560 1606972 338667 1829645 169333 2052319 0'})
    x94 = E(g32, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 82.76595 161.64315)', 'font-size': '62.5', 'font-family': F['f11']})
    S(x94, 't0040', x='0 45.312505 76.5625 104.16875 121.35625 138.54375 169.79375 201.04375 228.65', y='-1887', n=9)
    x95 = E(g32, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 81.3112 167.15955)', 'font-size': '62.5', 'font-family': F['f11']})
    S(x95, 't0041', x='0 45.312505 62.500009 86.981258 104.168758 125.00001 142.18752 173.43752 204.68752 221.87502 239.06252 270.3125', y='-1887', n=12)
    x96 = E(g32, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 149.63565 149.63272)', 'font-size': '62.5', 'font-family': F['f11']})
    S(x96, 't0042', x='0 45.312505 62.500009 79.68751 110.93751 142.1875 169.79375', y='-1887', n=7)
    x97 = E(g32, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 146.1268 155.14914)', 'font-size': '62.5', 'font-family': F['f11']})
    S(x97, 't0043', x='0 45.312505 62.500009 86.981258 104.168758 125.00001 142.18752 173.43752 204.68752 221.87502 239.06252 270.3125', y='-1887', n=12)
    x98 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 5.1710398 181.19498)', 'font-size': '58.33333', 'font-family': F['f12']})
    S(x98, 't0044', x='0', y='-1887', n=1)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M718.83 401.3239C718.83 405.6264 722.3179 409.1143 726.6205 409.1143H849.7062C854.0088 409.1143 857.4967 405.6264 857.4967 401.3239V370.1634C857.4967 365.8608 854.0088 362.3729 849.7062 362.3729H726.6205C722.3179 362.3729 718.83 365.8608 718.83 370.1634Z', 'fill': P['c15'], 'fill-opacity': '.6', 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,204.4636,8.57019)', 'stroke-width': '22225', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 98938.89C0 44296.45 44296.33 0 98938.63 0H1662127C1716770 0 1761066 44296.45 1761066 98938.89V494677.1C1761066 549319.5 1716770 593616 1662127 593616H98938.63C44296.33 593616 0 549319.5 0 494677.1Z'})
    x99 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 215.76215 146.8396)', 'font-size': '75', 'font-family': F['f03']})
    S(x99, 't0045', x='0 41.670007 79.170009 116.670009 141.66751 162.50252 195.83252 233.33252', y='-1887', n=8)
    x100 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 209.65219 151.51808)', 'font-size': '50', 'font-family': F['f13']})
    S(x100, 't0046', x='0 16.664999 41.665 64.060009 89.060009 103.12501 117.19001 131.255', y='-1887', n=8)
    x101 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 220.56284 151.51808)', 'font-size': '50', 'font-family': F['f13']})
    S(x101, 't0047', x='0', y='-1887', n=1)
    x102 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 221.43567 151.51808)', 'font-size': '50', 'font-family': F['f13']})
    S(x102, 't0048', x='0 25 41.665', y='-1887', n=3)
    x103 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 225.21805 151.51808)', 'font-size': '50', 'font-family': F['f13']})
    S(x103, 't0049', x='0 27.605004 44.270006 69.270008 83.33501 105.73001 128.12502 142.19002 156.25502 181.25502', y='-1887', n=10)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M718.83 343.6694C718.83 347.6074 722.0224 350.7998 725.9604 350.7998H850.3663C854.3043 350.7998 857.4967 347.6074 857.4967 343.6694V315.1487C857.4967 311.2107 854.3043 308.0184 850.3663 308.0184H725.9604C722.0224 308.0184 718.83 311.2107 718.83 315.1487Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,204.4636,25.536789)', 'stroke-width': '22225', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 90555.28C0 40542.98 40542.89 0 90555.08 0H1670511C1720523 0 1761066 40542.98 1761066 90555.28V452768.7C1761066 502781 1720523 543324 1670511 543324H90555.08C40542.89 543324 0 502781 0 452768.7Z'})
    x104 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 208.56113 165.34403)', 'font-size': '75', 'font-family': F['f03']})
    S(x104, 't0050', x='0 50.002508 83.332508 112.50001 133.335 170.835 208.335 241.66501 262.5 281.25 331.2525 352.0875 389.5875 422.9175', y='-1887', n=14)
    x105 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 182.08029 149.5629)', 'font-size': '100', 'font-family': F['f14']})
    S(x105, 't0051', x='0', y='-1887', n=1)
    x106 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 263.0604 149.5629)', 'font-size': '100', 'font-family': F['f14']})
    S(x106, 't0052', x='0', y='-1887', n=1)
    x107 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 267.2428 151.02928)', 'font-size': '75', 'font-family': F['f04']})
    S(x107, 't0053', x='0', y='-1887', n=1)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M660.2004 386.4936H710.2301V384.9936H660.2004ZM709.2301 388.7436 715.2301 385.7435 709.2301 382.7436Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M892.4343 384.7329 912.1365 384.9409 912.1206 386.4408 892.4185 386.2328ZM911.1603 382.6804 917.1283 385.7436 911.0969 388.6801Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M660.2004 386.4936H690.2652V329.4091L689.5152 330.1591H713.8301V328.6591H688.7652V385.7436L689.5152 384.9936H660.2004ZM712.8301 332.4091 718.8301 329.4091 712.8301 326.4091Z'})
    x108 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 245.9957 160.59572)', 'font-size': '100', 'font-family': F['f14']})
    S(x108, 't0054', x='0', y='-1887', n=1)
    x109 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 250.17813 161.99228)', 'font-size': '75', 'font-family': F['f04']})
    S(x109, 't0055', x='0', y='-1887', n=1)
    x110 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 245.96338 145.02408)', 'font-size': '100', 'font-family': F['f14']})
    S(x110, 't0056', x='0', y='-1887', n=1)
    x111 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 250.00034 142.44043)', 'font-size': '75', 'font-family': F['f04']})
    S(x111, 't0057', x='0', y='-1887', n=1)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M881.3879 385.7436C881.3879 390.3824 885.1484 394.1428 889.7871 394.1428 894.4259 394.1428 898.1863 390.3824 898.1863 385.7436 898.1863 381.1049 894.4259 377.3444 889.7871 377.3444 885.1484 377.3444 881.3879 381.1049 881.3879 385.7436Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,251.7598,12.926147)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c16'], 'd': 'M0 106670C0 47757.78 47757.78 0 106670 0 165582.2 0 213340 47757.78 213340 106670 213340 165582.2 165582.2 213340 106670 213340 47757.78 213340 0 165582.2 0 106670Z'})
    x112 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 251.651 150.26117)', 'font-size': '133.3333', 'font-family': F['f15']})
    S(x112, 't0058', x='0', y='-1887', n=1)
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,-.00002290945,244.80866,31.760415)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0H410089V608779'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,244.80866,15.369888)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0 303419 1'})
    x113 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 182.17639 136.99385)', 'font-size': '75', 'font-family': F['f03']})
    S(x113, 't0059', x='0 50.002508 83.35501 112.507518 166.71002 200.06252', y='-1887', n=6)
    x114 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 197.59674 136.99385)', 'font-size': '75', 'font-family': F['f03']})
    S(x114, 't0060', x='0', y='-1887', n=1)
    x115 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 198.906 136.99385)', 'font-size': '75', 'font-family': F['f03']})
    S(x115, 't0061', x='0 50.002508 70.83751 108.33751 141.66751', y='-1887', n=5)
    x116 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 182.17639 179.23979)', 'font-size': '75', 'font-family': F['f16'], 'font-style': 'italic'})
    S(x116, 't0062', x='0 45.8325 66.6675 87.5025 125.0025 162.5025 195.8325', y='-1887', n=7)
    x117 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 197.8877 179.23979)', 'font-size': '75', 'font-family': F['f03']})
    S(x117, 't0063', x='0', y='-1887', n=1)
    x118 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 198.90747 179.23979)', 'font-size': '75', 'font-family': F['f03']})
    S(x118, 't0064', x='0 54.165006 79.162509 112.49251 149.99251 170.82752 191.66252 224.99253 258.32255 279.15754 316.65754 341.65504', y='-1887', n=12)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M718.83 253.9235C718.83 259.276 723.1691 263.615 728.5215 263.615H847.8052C853.1576 263.615 857.4967 259.276 857.4967 253.9235V215.1585C857.4967 209.8061 853.1576 205.467 847.8052 205.467H728.5215C723.1691 205.467 718.83 209.8061 718.83 215.1585Z', 'fill': P['c15'], 'fill-opacity': '.6', 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,204.4636,50.903207)', 'stroke-width': '22225', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 123082.2C0 55105.8 55105.7 0 123082 0H1637984C1705960 0 1761066 55105.8 1761066 123082.2V615397.7C1761066 683374.2 1705960 738480 1637984 738480H123082C55105.7 738480 0 683374.2 0 615397.7Z'})
    x119 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 208.2702 192.92609)', 'font-size': '75', 'font-family': F['f03']})
    S(x119, 't0065', x='0 54.165006 91.66501 120.83251 141.66751 166.66503 199.99503 233.32503', y='-1887', n=8)
    x120 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 229.94596 192.92609)', 'font-size': '75', 'font-family': F['f03']})
    S(x120, 't0066', x='0 45.8325 91.665', y='-1887', n=3)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M718.83 180.213C718.83 183.3336 721.3598 185.8634 724.4804 185.8634H851.8463C854.9669 185.8634 857.4967 183.3336 857.4967 180.213V157.6121C857.4967 154.4915 854.9669 151.9617 851.8463 151.9617H724.4804C721.3598 151.9617 718.83 154.4915 718.83 157.6121Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,204.4636,73.52503)', 'stroke-width': '22225', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 71760.1C0 32128.09 32128.04 0 71759.97 0H1689306C1728938 0 1761066 32128.09 1761066 71760.1V358790.9C1761066 398422.9 1728938 430551 1689306 430551H71759.97C32128.04 430551 0 398422.9 0 358790.9Z'})
    x121 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 216.63501 212.05896)', 'font-size': '75', 'font-family': F['f03']})
    S(x121, 't0067', x='0 54.165006 75.00001 95.83501 133.335 170.835 204.16501', y='-1887', n=7)
    x122 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 182.08029 193.55454)', 'font-size': '100', 'font-family': F['f14']})
    S(x122, 't0068', x='0', y='-1887', n=1)
    x123 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 263.0604 193.55454)', 'font-size': '100', 'font-family': F['f14']})
    S(x123, 't0069', x='0', y='-1887', n=1)
    x124 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 267.2428 195.02094)', 'font-size': '75', 'font-family': F['f04']})
    S(x124, 't0070', x='0', y='-1887', n=1)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M857.4967 233.791H878.377L877.627 234.541V195.6653L878.377 196.4153H695.0392V168.1625H713.8301V169.6625H695.7892L696.5392 168.9125V195.6653L695.7892 194.9153H879.127V235.291H857.4967ZM712.8301 165.9125 718.83 168.9125 712.8301 171.9125Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M857.4967 168.1625H893.8222V234.541L893.0722 233.791H912.1282V235.291H892.3222V168.9125L893.0722 169.6625H857.4967ZM911.1282 231.541 917.1282 234.541 911.1282 237.541Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M660.2004 235.291H681.6255V168.9125L680.8755 169.6625H713.8301V168.1625H680.1255V234.541L680.8755 233.791H660.2004ZM712.8301 171.9125 718.8301 168.9125 712.8301 165.9125Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M660.2004 235.291H713.8301V233.791H660.2004ZM712.8301 237.541 718.8301 234.541 712.8301 231.541Z'})
    x125 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 245.9957 188.17778)', 'font-size': '100', 'font-family': F['f14']})
    S(x125, 't0071', x='0', y='-1887', n=1)
    x126 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 250.17813 189.57434)', 'font-size': '75', 'font-family': F['f04']})
    S(x126, 't0072', x='0', y='-1887', n=1)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M687.7293 168.9126C687.7293 173.5514 691.4898 177.3118 696.1285 177.3118 700.7673 177.3118 704.5277 173.5514 704.5277 168.9126 704.5277 164.2738 700.7673 160.5134 696.1285 160.5134 691.4898 160.5134 687.7293 164.2738 687.7293 168.9126Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,195.41486,76.01312)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c16'], 'd': 'M0 106670C0 47757.78 47757.78 0 106670 0 165582.2 0 213340 47757.78 213340 106670 213340 165582.2 165582.2 213340 106670 213340 47757.78 213340 0 165582.2 0 106670Z'})
    x127 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 196.76078 211.29087)', 'font-size': '75', 'font-family': F['f03']})
    S(x127, 't0073', x='0', y='-1887', n=1)
    x128 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 192.51859 216.59778)', 'font-size': '58.33333', 'font-family': F['f06']})
    S(x128, 't0074', x='0 26.039999 55.206666 84.37333 110.41333 136.45333', y='-1887', n=6)
    g129 = E(g32, 'g', {'mask': 'url(#mask_31)'})
    g130 = E(g129, 'g', {'transform': 'matrix(.069827999,0,0,.069827999,239.22922,52.01318)'})
    E(g130, 'image', {'id': 'image_33', 'width': '66', 'height': '66', 'xlink:href': IMG('img_73f20f0970.png')})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M973.0383 357.7523C973.0383 367.6079 981.0278 375.5973 990.8833 375.5973H1329.36C1339.215 375.5973 1347.205 367.6079 1347.205 357.7523V286.3749C1347.205 276.5194 1339.215 268.5299 1329.36 268.5299H990.8833C981.0278 268.5299 973.0383 276.5194 973.0383 286.3749Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,278.4255,18.32196)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 226631.2C0 101466.2 101466 0 226630.6 0H4525286C4650450 0 4751916 101466.2 4751916 226631.2V1133125C4751916 1258290 4650450 1359756 4525286 1359756H226630.6C101466 1359756 0 1258290 0 1133125Z'})
    x131 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 318.3644 169.11473)', 'font-size': '133.3333', 'font-family': F['f17'], 'font-weight': 'bold', 'font-style': 'italic'})
    S(x131, 't0075', x='0 89.06665 126.039989 163.0133 229.67996 303.63996 363.01329', y='-1887', n=7)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M972.6282 151.5314C972.6282 161.3869 980.6177 169.3764 990.4732 169.3764H1328.95C1338.805 169.3764 1346.795 161.3869 1346.795 151.5314V80.15395C1346.795 70.29844 1338.805 62.30898 1328.95 62.30898H990.4732C980.6177 62.30898 972.6282 70.29844 972.6282 80.15395Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,278.30619,78.32193)', 'stroke-width': '25400', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 226631.2C0 101466.2 101466 0 226630.6 0H4525286C4650450 0 4751916 101466.2 4751916 226631.2V1133125C4751916 1258290 4650450 1359756 4525286 1359756H226630.6C101466 1359756 0 1258290 0 1133125Z'})
    x132 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 305.3348 228.60819)', 'font-size': '116.6667', 'font-family': F['f18'], 'font-weight': 'bold'})
    S(x132, 't0076', x='0 84.37337 149.47339 194.78673 233.84676 283.3018 334.86848 393.2018', y='-1887', n=8)
    x133 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 339.593 228.60819)', 'font-size': '116.6667', 'font-family': F['f18'], 'font-weight': 'bold'})
    S(x133, 't0077', x='0', y='-1887', n=1)
    x134 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 341.62965 228.60819)', 'font-size': '116.6667', 'font-family': F['f18'], 'font-weight': 'bold'})
    S(x134, 't0078', x='0 77.6067 155.2134', y='-1887', n=3)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1120.27 400.7594C1120.27 402.7616 1121.893 404.3846 1123.895 404.3846H1128.881C1130.883 404.3846 1132.506 402.7616 1132.506 400.7594V395.7736C1132.506 393.7714 1130.883 392.1483 1128.881 392.1483H1123.895C1121.893 392.1483 1120.27 393.7714 1120.27 395.7736Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,321.26258,9.946289)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1269.145 400.7594C1269.145 402.7616 1270.768 404.3846 1272.77 404.3846H1277.756C1279.758 404.3846 1281.381 402.7616 1281.381 400.7594V395.7736C1281.381 393.7714 1279.758 392.1483 1277.756 392.1483H1272.77C1270.768 392.1483 1269.145 393.7714 1269.145 395.7736Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,364.57777,9.946289)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1194.707 400.7594C1194.707 402.7616 1196.33 404.3846 1198.333 404.3846H1203.318C1205.321 404.3846 1206.944 402.7616 1206.944 400.7594V395.7736C1206.944 393.7714 1205.321 392.1483 1203.318 392.1483H1198.333C1196.33 392.1483 1194.707 393.7714 1194.707 395.7736Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,342.92,9.946289)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1231.926 400.7594C1231.926 402.7616 1233.549 404.3846 1235.551 404.3846H1240.537C1242.539 404.3846 1244.162 402.7616 1244.162 400.7594V395.7736C1244.162 393.7714 1242.539 392.1483 1240.537 392.1483H1235.551C1233.549 392.1483 1231.926 393.7714 1231.926 395.7736Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,353.74888,9.946289)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1306.363 400.7594C1306.363 402.7616 1307.986 404.3846 1309.989 404.3846H1314.974C1316.977 404.3846 1318.6 402.7616 1318.6 400.7594V395.7736C1318.6 393.7714 1316.977 392.1483 1314.974 392.1483H1309.989C1307.986 392.1483 1306.363 393.7714 1306.363 395.7736Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,375.40635,9.946289)', 'stroke-width': '15875', 'stroke-linecap': 'butt', 'stroke-dasharray': '15875,15875', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1138.879 400.7594C1138.879 402.7616 1140.502 404.3846 1142.505 404.3846H1147.49C1149.493 404.3846 1151.116 402.7616 1151.116 400.7594V395.7736C1151.116 393.7714 1149.493 392.1483 1147.49 392.1483H1142.505C1140.502 392.1483 1138.879 393.7714 1138.879 395.7736Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,326.67686,9.946289)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1287.754 400.7594C1287.754 402.7616 1289.377 404.3846 1291.379 404.3846H1296.365C1298.367 404.3846 1299.99 402.7616 1299.99 400.7594V395.7736C1299.99 393.7714 1298.367 392.1483 1296.365 392.1483H1291.379C1289.377 392.1483 1287.754 393.7714 1287.754 395.7736Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,369.99205,9.946289)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1213.317 400.7594C1213.317 402.7616 1214.94 404.3846 1216.942 404.3846H1221.928C1223.93 404.3846 1225.553 402.7616 1225.553 400.7594V395.7736C1225.553 393.7714 1223.93 392.1483 1221.928 392.1483H1216.942C1214.94 392.1483 1213.317 393.7714 1213.317 395.7736Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,348.3346,9.946289)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1250.535 400.7594C1250.535 402.7616 1252.158 404.3846 1254.161 404.3846H1259.146C1261.149 404.3846 1262.772 402.7616 1262.772 400.7594V395.7736C1262.772 393.7714 1261.149 392.1483 1259.146 392.1483H1254.161C1252.158 392.1483 1250.535 393.7714 1250.535 395.7736Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,359.16319,9.946289)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1176.098 400.7594C1176.098 402.7616 1177.721 404.3846 1179.723 404.3846H1184.709C1186.711 404.3846 1188.334 402.7616 1188.334 400.7594V395.7736C1188.334 393.7714 1186.711 392.1483 1184.709 392.1483H1179.723C1177.721 392.1483 1176.098 393.7714 1176.098 395.7736Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,337.50575,9.946289)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1157.489 400.7594C1157.489 402.7616 1159.112 404.3846 1161.114 404.3846H1166.1C1168.102 404.3846 1169.725 402.7616 1169.725 400.7594V395.7736C1169.725 393.7714 1168.102 392.1483 1166.1 392.1483H1161.114C1159.112 392.1483 1157.489 393.7714 1157.489 395.7736Z', 'fill': P['c17'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,332.09144,9.946289)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    x135 = E(g32, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 335.67973 137.76197)', 'font-size': '75', 'font-family': F['f03']})
    S(x135, 't0079', x='0 50.002508 87.5025 112.5 137.49752 170.82752 204.15752 224.99253 245.82753 283.3275 320.8275', y='-1887', n=11)
    x136 = E(g32, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 359.39216 137.76197)', 'font-size': '75', 'font-family': F['f04']})
    S(x136, 't0080', x='0', y='-1887', n=1)
    x137 = E(g32, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 362.51988 138.87921)', 'font-size': '54.16666', 'font-family': F['f05']})
    S(x137, 't0081', x='0', y='-1887', n=1)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1000.503 11.75013 998.1469 11.91828 995.7571 12.42372 995.4169 12.54224 995.8281 13.72267 996.1308 13.6172 996.0546 13.63846 998.3635 13.15012 998.2787 13.16206 1000.592 12.99696ZM991.8811 13.97605 991.0386 14.38267 988.7193 15.80961 987.5484 16.68402 988.2963 17.68556 989.4447 16.82797 989.3982 16.85952 991.6665 15.46401 991.6107 15.49455 992.4244 15.10178ZM984.6239 19.10533 984.1777 19.49716 981.9619 21.73522 981.0804 22.74313 982.0213 23.56605 982.8901 22.57269 982.8637 22.60096 985.0507 20.39213 985.0189 20.42203 985.4487 20.0446ZM978.6661 25.65559 977.6569 26.94643 975.702 29.71884 976.7235 30.43919 978.6696 27.6794 978.6512 27.70418 979.6509 26.42549ZM973.6567 32.89498 973.5456 33.06851 971.5724 36.44541 971.1327 37.26678 972.2348 37.85663 972.6689 37.04557 972.6575 37.06596 974.6184 33.71014 974.6051 33.73183 974.7094 33.56901ZM969.373 40.60237 967.8115 43.77962 967.202 45.12828 968.3411 45.64306 968.9464 44.30361 968.9378 44.32189 970.4948 41.15371ZM965.6758 48.57409 964.3265 51.81923 963.7895 53.22365 964.9571 53.67005 965.4909 52.27405 965.4842 52.29079 966.83 49.05398ZM962.4626 56.74921 961.1522 60.48189 960.8275 61.49151 962.0175 61.87417 962.3396 60.87244 962.3343 60.88814 963.642 57.16327ZM959.676 65.07719 958.3238 69.68509 958.2688 69.89131 959.4767 70.21317 959.5296 70.01451 959.5254 70.02958 960.8755 65.42918ZM957.3032 73.51487 957.0504 74.46357 956.1079 78.38543 957.3233 78.67754 958.264 74.76314 958.2603 74.77802 958.5111 73.83673ZM955.2936 82.06127 954.8078 84.32255 954.304 86.97733 955.5321 87.2104 956.0345 84.56301 956.0315 84.57776 956.5158 82.32383ZM953.6331 90.68185 953.0006 94.51523 952.8436 95.63413 954.0815 95.80783 954.2375 94.69639 954.2352 94.71128 954.8665 90.88535ZM952.3225 99.34775 952.2716 99.71081 951.7377 104.3286 952.9795 104.4722 953.5124 99.8619 953.5105 99.87698 953.5604 99.52145ZM951.3821 108.0771 951.1851 110.2487 951 113.0778 952.2473 113.1594 952.432 110.3381 952.4307 110.3537 952.627 108.1899ZM950.7865 116.8374 950.6245 120.913 950.6119 121.8506 951.8618 121.8674 951.8743 120.938 951.8738 120.9544 952.0355 116.8871ZM950.5616 125.6003 950.5527 126.2659 950.6023 130.6154 951.8523 130.6012 951.8027 126.2594V126.275L951.8115 125.617ZM950.7071 134.3778 950.7943 136.9581 950.9295 139.3862 952.1776 139.3167 952.0428 136.8954 952.0434 136.909 951.9564 134.3355ZM951.1573 143.1425 951.4985 147.5649 951.555 148.1397 952.799 148.0174 952.7431 147.4491 952.7443 147.4622 952.4036 143.0463ZM951.922 151.8717 952.0144 152.8107 952.4968 156.8515 953.7379 156.7033 953.2563 152.6689 953.2577 152.6818 953.166 151.7494ZM952.9961 160.5809 953.3546 163.1349 953.7425 165.5377 954.9765 165.3384 954.5896 162.942 954.5915 162.9548 954.2339 160.4072ZM954.3642 169.2487 955.0803 173.1671 955.2866 174.176 956.5113 173.9256 956.3063 172.9231 956.3088 172.9359 955.5938 169.024ZM956.0378 177.85 956.0782 178.0478 957.142 182.7401 958.361 182.4638 957.2988 177.7779 957.3016 177.7909 957.2625 177.5996ZM958.0518 186.3921 958.325 187.4865 959.3504 191.2348 960.5561 190.9049 959.5326 187.1634 959.5361 187.177 959.2645 186.0893ZM960.4094 194.847 960.8811 196.4263 961.9225 199.6281 963.1112 199.2415 962.0721 196.0468 962.0767 196.0613 961.6072 194.4893ZM963.1515 203.1876 963.7163 204.7844 964.9089 207.8863 966.0756 207.4377 964.8861 204.3437 964.892 204.3596 964.33 202.7708ZM966.3384 211.3724 966.8009 212.4787 968.3841 215.9556 969.5217 215.4377 967.9426 211.9696 967.9504 211.9875 967.4916 210.8902ZM970.0596 219.3342 970.1057 219.427 971.8318 222.596 972.5197 223.7427 973.5916 223.0996 972.9104 221.9641 972.9233 221.9866 971.209 218.8394 971.2198 218.8601 971.1789 218.7778ZM974.5297 226.9417 975.4149 228.2727 977.2657 230.7601 977.5052 231.0445 978.4612 230.2392 978.2339 229.9693 978.2573 229.9988 976.4276 227.5397 976.4466 227.5667 975.5705 226.2495ZM980.0128 233.8883 981.0723 234.9819 983.0239 236.6951 983.8261 237.2752 984.5586 236.2624 983.7803 235.6995 983.8264 235.7362 981.9159 234.0592 981.9525 234.094 980.9106 233.0185ZM987.2242 239.3336 988.1671 239.5741 988.4761 238.3629 987.5332 238.1223ZM986.6357 241.6439 993.1777 240.1596 988.0651 235.8166Z'})
    x138 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 285.65977 214.71242)', 'font-size': '50', 'font-family': F['f13']})
    S(x138, 't0082', x='0 35.935 60.935 75.00001 100.00001 116.66501 139.06002 164.06002 180.725 203.12001 222.39002 241.66002 255.72502 280.72505', y='-1887', n=14)
    x139 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 306.82649 214.71242)', 'font-size': '50', 'font-family': F['f13']})
    S(x139, 't0083', x='0', y='-1887', n=1)
    x140 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 307.69935 214.71242)', 'font-size': '50', 'font-family': F['f13']})
    S(x140, 't0084', x='0 35.935 58.33 83.33 105.725009 122.39001 144.78502 158.85002', y='-1887', n=8)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1121.589 158.6553H1147.18V157.6553H1121.589ZM1146.18 161.1553 1152.18 158.1553 1146.18 155.1553Z'})
    x141 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 335.88194 155.14914)', 'font-size': '50', 'font-family': F['f13']})
    S(x141, 't0085', x='0 35.935 60.935 75.00001 100.00001 116.66501 139.06002 164.06002 180.725 203.12001 222.39002 241.66002 255.72502 280.72505', y='-1887', n=14)
    x142 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 357.04853 155.14914)', 'font-size': '50', 'font-family': F['f13']})
    S(x142, 't0086', x='0', y='-1887', n=1)
    x143 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 357.9214 155.14914)', 'font-size': '50', 'font-family': F['f13']})
    S(x143, 't0087', x='0 35.935 58.33 83.33 105.725009 122.39001 144.78502 158.85002', y='-1887', n=8)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1294.759 363.9613H1320.35V362.9613H1294.759ZM1319.35 366.4613 1325.35 363.4613 1319.35 360.4613Z'})
    g144 = E(g32, 'g', {'mask': 'url(#mask_34)'})
    g145 = E(g144, 'g', {'transform': 'matrix(.069828,0,0,.069828,378.11714,80.014209)'})
    E(g145, 'image', {'id': 'image_36', 'width': '107', 'height': '107', 'xlink:href': IMG('img_b81c34c78a.png')})
    x146 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 182.08029 238.45395)', 'font-size': '100', 'font-family': F['f14']})
    S(x146, 't0088', x='0', y='-1887', n=1)
    x147 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 180.2937 252.0704)', 'font-size': '100', 'font-family': F['f14']})
    S(x147, 't0089', x='0', y='-1887', n=1)
    x148 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 184.4761 253.46697)', 'font-size': '75', 'font-family': F['f04']})
    S(x148, 't0090', x='0', y='-1887', n=1)
    x149 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 263.0604 252.0704)', 'font-size': '100', 'font-family': F['f14']})
    S(x149, 't0091', x='0', y='-1887', n=1)
    x150 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 267.2428 253.46697)', 'font-size': '75', 'font-family': F['f04']})
    S(x150, 't0092', x='0', y='-1887', n=1)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M713.686 82.60672C713.686 89.83938 719.5492 95.70262 726.7819 95.70262H853.6609C860.8936 95.70262 866.7568 89.83938 866.7568 82.60672V30.22513C866.7568 22.99246 860.8936 17.12923 853.6609 17.12923H726.7819C719.5492 17.12923 713.686 22.99246 713.686 30.22513Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,202.96692,99.75731)', 'stroke-width': '22225', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 166317.9C0 74463.07 74463.04 0 166317.9 0H1777682C1869537 0 1944000 74463.07 1944000 166317.9V831564.1C1944000 923419 1869537 997882 1777682 997882H166317.9C74463.04 997882 0 923419 0 831564.1Z'})
    x151 = E(g32, 'text', {'fill': P['c18'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 220.61817 251.16263)', 'font-size': '66.66666', 'font-family': F['f19']})
    S(x151, 't0093', x='0 44.27333 77.60666 110.93999', y='-1887', n=4)
    x152 = E(g32, 'text', {'fill': P['c06'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 218.65424 237.26688)', 'font-size': '66.66666', 'font-family': F['f19']})
    S(x152, 't0094', x='0 44.27333 77.60666 99.99999 122.393329 152.07999 181.76667', y='-1887', n=7)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M860.9968 34.31072 912.1283 34.31065V32.81065L860.9968 32.81072ZM911.1282 36.56065 917.1282 33.56064 911.1282 30.56065Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M661.9223 79.40623 708.686 79.40616V77.90616L661.9223 77.90623ZM707.686 81.65616 713.686 78.65615 707.686 75.65616Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M663.0284 34.31072 766.2365 33.97847 766.2317 32.47848 663.0235 32.81073ZM765.2438 36.23168 771.2341 33.21238 765.2245 30.23171Z'})
    x153 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 182.17639 225.74524)', 'font-size': '75', 'font-family': F['f03']})
    S(x153, 't0095', x='0 24.9975 62.497499 83.332508 116.662509 141.66002 179.16002 212.49002', y='-1887', n=8)
    x154 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 198.46958 225.74524)', 'font-size': '75', 'font-family': F['f03']})
    S(x154, 't0096', x='0', y='-1887', n=1)
    x155 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 199.77887 225.74524)', 'font-size': '75', 'font-family': F['f03']})
    S(x155, 't0097', x='0 50.002508 83.332508 120.832508 154.1625 191.6625 212.49752 249.99752', y='-1887', n=8)
    x156 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 218.98157 225.74524)', 'font-size': '75', 'font-family': F['f03']})
    S(x156, 't0098', x='0', y='-1887', n=1)
    x157 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 220.29084 225.74524)', 'font-size': '75', 'font-family': F['f03']})
    S(x157, 't0099', x='0 20.835001', y='-1887', n=2)
    x158 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 224.36417 225.74524)', 'font-size': '75', 'font-family': F['f03']})
    S(x158, 't0100', x='0', y='-1887', n=1)
    x159 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 225.67343 225.74524)', 'font-size': '75', 'font-family': F['f16'], 'font-style': 'italic'})
    S(x159, 't0101', x='0 45.8325 66.6675 87.5025 125.0025 162.5025 195.8325', y='-1887', n=7)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M823.259 82.09005 825.1816 82.02561 827.1239 81.83267 829.0567 81.51647 829.3571 81.44837 829.0255 79.98548 828.7473 80.04855 828.792 80.03983 826.9051 80.34853 826.9521 80.34236 825.0577 80.53053 825.1068 80.52727 823.2087 80.59089ZM833.7708 80.21871 834.7595 79.87192 836.6163 79.10616 838.445 78.23873 839.358 77.74843 838.6484 76.42691 837.7518 76.90836 837.7852 76.89149 835.991 77.74259 836.0265 77.72686 834.2063 78.47752 834.244 78.46314 833.2743 78.80325ZM843.2575 75.33928 845.4067 73.83623 848.0435 71.62117 847.0787 70.47264 844.4673 72.66637 844.5198 72.62603 842.3979 74.11007ZM851.3197 68.4472 851.6323 68.13566 854.3969 64.87934 855.2184 63.73145 853.9986 62.8585 853.1952 63.98113 853.2334 63.9322 850.509 67.14106 850.5513 67.09524 850.2608 67.38476ZM857.7554 59.94331 859.0841 57.7131 860.5961 54.59127 859.2461 53.93742 857.7482 57.03011 857.7789 56.97317 856.4667 59.17558ZM862.2915 50.33508 862.4494 49.88541 863.0562 47.85456 863.5614 45.80204 863.827 44.42706 862.3542 44.14265 862.0922 45.499 862.1004 45.46195 861.6041 47.4782 861.6137 47.44275 861.0173 49.43892 861.0283 49.40503 860.8763 49.83788ZM866.2351 43.68193 863.7384 37.45567 860.2554 43.1888Z', 'fill': P['c11']})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M816.4179 34.31072 822.4179 34.31071V32.81071L816.4179 32.81072ZM826.9179 34.31071 832.9179 34.3107V32.8107L826.9179 32.81071ZM837.4179 34.31069 843.4179 34.31068V32.81068L837.4179 32.81069ZM847.9179 34.31067 853.9179 34.31066V32.81066L847.9179 32.81067ZM858.4179 34.31066 861.7569 34.31065V32.81065L858.4179 32.81066ZM860.7569 36.56065 866.7568 33.56064 860.7568 30.56065Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M792.4161 46.88963V52.88962L790.9161 52.88963V46.88963ZM792.4161 57.38963V63.0116H790.9161V57.38963ZM794.6661 62.01159 791.6661 68.0116 788.6661 62.01161Z', 'fill': P['c11']})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1234.32 40.82723C1234.32 45.31023 1237.955 48.94442 1242.438 48.94442H1335.99C1340.473 48.94442 1344.107 45.31023 1344.107 40.82723V8.35965C1344.107 3.876648 1340.473 .2424558 1335.99 .2424558H1242.438C1237.955 .2424558 1234.32 3.876648 1234.32 8.35965Z', 'fill': P['c19'], 'fill-opacity': '.6588', 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1116.536 195.5698H1141.922V170.1839H1116.536Z', 'fill': P['c01'], 'fill-opacity': '0'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,320.17616,70.70096)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'stroke-opacity': '0', 'd': 'M0 0H322400V322400H0Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M990.7592 252.8527H1016.145V227.4668H990.7592Z', 'fill': P['c01'], 'fill-opacity': '0'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,283.5814,54.034494)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'stroke-opacity': '0', 'd': 'M0 0H322400V322400H0Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M998.1429 37.31721C998.1429 39.31937 999.7659 40.94245 1001.768 40.94245H1006.754C1008.756 40.94245 1010.379 39.31937 1010.379 37.31721V32.3314C1010.379 30.32923 1008.756 28.70615 1006.754 28.70615H1001.768C999.7659 28.70615 998.1429 30.32923 998.1429 32.3314Z', 'fill': P['c20'], 'fill-opacity': '.4', 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,285.72969,115.68978)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'stroke-opacity': '.749', 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1035.362 37.31721C1035.362 39.31937 1036.985 40.94245 1038.987 40.94245H1043.973C1045.975 40.94245 1047.598 39.31937 1047.598 37.31721V32.3314C1047.598 30.32923 1045.975 28.70615 1043.973 28.70615H1038.987C1036.985 28.70615 1035.362 30.32923 1035.362 32.3314Z', 'fill': P['c20'], 'fill-opacity': '.4', 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,296.5586,115.68978)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'stroke-opacity': '.749', 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1072.58 37.31721C1072.58 39.31937 1074.203 40.94245 1076.205 40.94245H1081.191C1083.193 40.94245 1084.817 39.31937 1084.817 37.31721V32.3314C1084.817 30.32923 1083.193 28.70615 1081.191 28.70615H1076.205C1074.203 28.70615 1072.58 30.32923 1072.58 32.3314Z', 'fill': P['c20'], 'fill-opacity': '.4', 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,307.38716,115.68978)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'stroke-opacity': '.749', 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1016.752 37.31721C1016.752 39.31937 1018.375 40.94245 1020.377 40.94245H1025.363C1027.365 40.94245 1028.989 39.31937 1028.989 37.31721V32.3314C1028.989 30.32923 1027.365 28.70615 1025.363 28.70615H1020.377C1018.375 28.70615 1016.752 30.32923 1016.752 32.3314Z', 'fill': P['c20'], 'fill-opacity': '.4', 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,291.144,115.68978)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'stroke-opacity': '.749', 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1053.971 37.31721C1053.971 39.31937 1055.594 40.94245 1057.596 40.94245H1062.582C1064.584 40.94245 1066.207 39.31937 1066.207 37.31721V32.3314C1066.207 30.32923 1064.584 28.70615 1062.582 28.70615H1057.596C1055.594 28.70615 1053.971 30.32923 1053.971 32.3314Z', 'fill': P['c20'], 'fill-opacity': '.4', 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,301.97288,115.68978)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'stroke-opacity': '.749', 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1160.493 184.1204C1160.493 186.1225 1162.116 187.7456 1164.118 187.7456H1169.104C1171.106 187.7456 1172.729 186.1225 1172.729 184.1204V179.1345C1172.729 177.1324 1171.106 175.5093 1169.104 175.5093H1164.118C1162.116 175.5093 1160.493 177.1324 1160.493 179.1345Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,332.96546,72.9774)', 'stroke-width': '15875', 'stroke-linecap': 'butt', 'stroke-dasharray': '15875,15875', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c22'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1067.615 184.1204C1067.615 186.1225 1069.238 187.7456 1071.24 187.7456H1076.226C1078.228 187.7456 1079.851 186.1225 1079.851 184.1204V179.1345C1079.851 177.1324 1078.228 175.5093 1076.226 175.5093H1071.24C1069.238 175.5093 1067.615 177.1324 1067.615 179.1345Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,305.9426,72.9774)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1104.833 184.1204C1104.833 186.1225 1106.456 187.7456 1108.459 187.7456H1113.444C1115.447 187.7456 1117.07 186.1225 1117.07 184.1204V179.1345C1117.07 177.1324 1115.447 175.5093 1113.444 175.5093H1108.459C1106.456 175.5093 1104.833 177.1324 1104.833 179.1345Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,316.77119,72.9774)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1142.052 184.1204C1142.052 186.1225 1143.675 187.7456 1145.677 187.7456H1150.663C1152.665 187.7456 1154.288 186.1225 1154.288 184.1204V179.1345C1154.288 177.1324 1152.665 175.5093 1150.663 175.5093H1145.677C1143.675 175.5093 1142.052 177.1324 1142.052 179.1345Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,327.60005,72.9774)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1123.443 184.1204C1123.443 186.1225 1125.066 187.7456 1127.068 187.7456H1132.054C1134.056 187.7456 1135.679 186.1225 1135.679 184.1204V179.1345C1135.679 177.1324 1134.056 175.5093 1132.054 175.5093H1127.068C1125.066 175.5093 1123.443 177.1324 1123.443 179.1345Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,322.18577,72.9774)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1086.224 184.1204C1086.224 186.1225 1087.847 187.7456 1089.849 187.7456H1094.835C1096.837 187.7456 1098.46 186.1225 1098.46 184.1204V179.1345C1098.46 177.1324 1096.837 175.5093 1094.835 175.5093H1089.849C1087.847 175.5093 1086.224 177.1324 1086.224 179.1345Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,311.35688,72.9774)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M993.1775 242.6526C993.1775 244.6548 994.8006 246.2779 996.8028 246.2779H1001.789C1003.791 246.2779 1005.414 244.6548 1005.414 242.6526V237.6668C1005.414 235.6647 1003.791 234.0416 1001.789 234.0416H996.8028C994.8006 234.0416 993.1775 235.6647 993.1775 237.6668Z', 'fill': P['c20'], 'fill-opacity': '.4', 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,284.285,55.947435)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'stroke-opacity': '.749', 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1030.396 242.6526C1030.396 244.6548 1032.019 246.2779 1034.021 246.2779H1039.007C1041.009 246.2779 1042.632 244.6548 1042.632 242.6526V237.6668C1042.632 235.6647 1041.009 234.0416 1039.007 234.0416H1034.021C1032.019 234.0416 1030.396 235.6647 1030.396 237.6668Z', 'fill': P['c20'], 'fill-opacity': '.4', 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,295.1137,55.947435)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'stroke-opacity': '.749', 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1067.615 242.6526C1067.615 244.6548 1069.238 246.2779 1071.24 246.2779H1076.226C1078.228 246.2779 1079.851 244.6548 1079.851 242.6526V237.6668C1079.851 235.6647 1078.228 234.0416 1076.226 234.0416H1071.24C1069.238 234.0416 1067.615 235.6647 1067.615 237.6668Z', 'fill': P['c20'], 'fill-opacity': '.4', 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,305.9426,55.947435)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'stroke-opacity': '.749', 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1160.662 242.6526C1160.662 244.6548 1162.285 246.2779 1164.287 246.2779H1169.273C1171.275 246.2779 1172.898 244.6548 1172.898 242.6526V237.6668C1172.898 235.6647 1171.275 234.0416 1169.273 234.0416H1164.287C1162.285 234.0416 1160.662 235.6647 1160.662 237.6668Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,333.01463,55.947435)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1011.787 242.6526C1011.787 244.6548 1013.41 246.2779 1015.412 246.2779H1020.398C1022.4 246.2779 1024.023 244.6548 1024.023 242.6526V237.6668C1024.023 235.6647 1022.4 234.0416 1020.398 234.0416H1015.412C1013.41 234.0416 1011.787 235.6647 1011.787 237.6668Z', 'fill': P['c20'], 'fill-opacity': '.4', 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,289.69944,55.947435)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'stroke-opacity': '.749', 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1049.006 242.6526C1049.006 244.6548 1050.629 246.2779 1052.631 246.2779H1057.617C1059.619 246.2779 1061.242 244.6548 1061.242 242.6526V237.6668C1061.242 235.6647 1059.619 234.0416 1057.617 234.0416H1052.631C1050.629 234.0416 1049.006 235.6647 1049.006 237.6668Z', 'fill': P['c20'], 'fill-opacity': '.4', 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,300.5283,55.947435)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'stroke-opacity': '.749', 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1104.834 242.6526C1104.834 244.6548 1106.457 246.2779 1108.459 246.2779H1113.445C1115.447 246.2779 1117.07 244.6548 1117.07 242.6526V237.6668C1117.07 235.6647 1115.447 234.0416 1113.445 234.0416H1108.459C1106.457 234.0416 1104.834 235.6647 1104.834 237.6668Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,316.77146,55.947435)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1142.052 242.6526C1142.052 244.6548 1143.675 246.2779 1145.678 246.2779H1150.663C1152.666 246.2779 1154.289 244.6548 1154.289 242.6526V237.6668C1154.289 235.6647 1152.666 234.0416 1150.663 234.0416H1145.678C1143.675 234.0416 1142.052 235.6647 1142.052 237.6668Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,327.60005,55.947435)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1123.443 242.6526C1123.443 244.6548 1125.066 246.2779 1127.068 246.2779H1132.054C1134.056 246.2779 1135.679 244.6548 1135.679 242.6526V237.6668C1135.679 235.6647 1134.056 234.0416 1132.054 234.0416H1127.068C1125.066 234.0416 1123.443 235.6647 1123.443 237.6668Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,322.18577,55.947435)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1086.224 242.6526C1086.224 244.6548 1087.847 246.2779 1089.85 246.2779H1094.835C1096.837 246.2779 1098.461 244.6548 1098.461 242.6526V237.6668C1098.461 235.6647 1096.837 234.0416 1094.835 234.0416H1089.85C1087.847 234.0416 1086.224 235.6647 1086.224 237.6668Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,311.35688,55.947435)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    x160 = E(g32, 'text', {'fill': P['c24'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 289.62815 257.0282)', 'font-size': '75', 'font-family': F['f03']})
    S(x160, 't0102', x='0 54.165006 91.66501 124.99501 149.99253', y='-1887', n=5)
    x161 = E(g32, 'text', {'fill': P['c24'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 304.03019 257.0282)', 'font-size': '75', 'font-family': F['f04']})
    S(x161, 't0103', x='0', y='-1887', n=1)
    x162 = E(g32, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 308.80644 202.21321)', 'font-size': '75', 'font-family': F['f03']})
    S(x162, 't0104', x='0 54.165006 91.66501 120.83251 174.99752 208.32752 233.32503', y='-1887', n=7)
    x163 = E(g32, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 326.4089 202.21321)', 'font-size': '75', 'font-family': F['f04']})
    S(x163, 't0105', x='0', y='-1887', n=1)
    x164 = E(g32, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 329.5366 203.33045)', 'font-size': '54.16666', 'font-family': F['f05']})
    S(x164, 't0106', x='0', y='-1887', n=1)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1165.171 201.8096 1169.339 201.9183 1170.198 201.984 1170.103 203.2304 1169.259 203.1658 1169.291 203.1674 1165.138 203.0592ZM1173.965 202.2957 1177.575 202.7487 1178.946 202.9871 1178.732 204.2186 1177.375 203.9827 1177.405 203.9871 1173.81 203.536ZM1182.659 203.6871 1185.419 204.303 1187.543 204.8861 1187.212 206.0915 1185.103 205.5124 1185.132 205.5197 1182.387 204.9071ZM1191.158 205.9914 1192.616 206.472 1195.875 207.7469 1195.419 208.9109 1192.176 207.6423 1192.208 207.6538 1190.767 207.1785ZM1199.337 209.383 1201.644 210.6483 1203.664 211.9794 1202.977 213.0233 1200.977 211.7061 1201.021 211.7321 1198.736 210.4789ZM1206.651 214.4273 1207.007 214.7734 1207.797 215.6558 1208.482 216.5561 1209.058 217.4739 1209.518 218.4089 1209.635 218.7379 1208.457 219.1562 1208.352 218.8614 1208.38 218.9282 1207.95 218.0546 1207.982 218.1108 1207.438 217.2441 1207.47 217.2906 1206.817 216.4326 1206.849 216.4709 1206.09 215.6233 1206.121 215.6548 1205.78 215.3239ZM1210.053 222.6729 1210.026 223.1345 1209.714 224.9534 1209.211 226.7388 1208.835 227.7016 1207.671 227.2471 1208.035 226.3127 1208.016 226.3706 1208.501 224.646 1208.487 224.7096 1208.788 222.9573 1208.78 223.0266 1208.805 222.6ZM1207.087 231.1372 1206.703 231.7603 1205.58 233.2786 1204.335 234.697 1203.867 235.1478 1203 234.2478 1203.449 233.8151 1203.413 233.8528 1204.623 232.4736 1204.591 232.5141 1205.683 231.0382 1205.653 231.0821 1206.023 230.4816ZM1200.903 237.6052 1199.997 238.2182 1198.363 239.1166 1196.575 239.674 1196.203 238.4806 1197.931 237.942 1197.816 237.991 1199.369 237.1368 1199.32 237.1667 1200.202 236.5698ZM1198.014 241.7897 1191.507 240.1597 1196.716 235.932Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1000.548 25.06653H1025.933V-.3192931H1000.548Z', 'fill': P['c01'], 'fill-opacity': '0'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,286.42945,120.30888)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'stroke-opacity': '0', 'd': 'M0 0H322400V322400H0Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1265.126 16.66153C1265.126 18.6637 1266.749 20.28678 1268.751 20.28678H1273.737C1275.739 20.28678 1277.362 18.6637 1277.362 16.66153V11.67572C1277.362 9.673556 1275.739 8.050479 1273.737 8.050479H1268.751C1266.749 8.050479 1265.126 9.673556 1265.126 11.67572Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,363.40843,121.699558)', 'stroke-width': '15875', 'stroke-linecap': 'butt', 'stroke-dasharray': '15875,15875', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
    x165 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 368.84629 256.8187)', 'font-size': '50', 'font-family': F['f13']})
    S(x165, 't0107', x='0 30.73 66.66', y='-1887', n=3)
    x166 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 375.42903 256.8187)', 'font-size': '50', 'font-family': F['f13']})
    S(x166, 't0108', x='0', y='-1887', n=1)
    x167 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 376.30189 256.8187)', 'font-size': '50', 'font-family': F['f13']})
    S(x167, 't0109', x='0 30.73 55.73 80.729999 103.125', y='-1887', n=5)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1240.658 37.53624 1244.658 37.53623V36.53623L1240.658 36.53624ZM1247.658 37.53622H1251.658V36.53622H1247.658ZM1254.658 37.53621 1258.658 37.5362V36.5362L1254.658 36.53621ZM1261.658 37.5362 1265.658 37.53619V36.53619L1261.658 36.5362ZM1268.658 37.53618 1272.658 37.53617V36.53617L1268.658 36.53618ZM1271.876 40.03617 1277.876 37.03616 1271.876 34.03617Z'})
    x168 = E(g32, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.069827999 0 -0 .069827999 368.31416 249.69626)', 'font-size': '50', 'font-family': F['f13']})
    S(x168, 't0110', x='0 33.335004 55.730005 69.795009 94.795009 119.795009 142.19002 167.19002 181.25502 203.65003', y='-1887', n=10)
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1047.021 53.82191H1044.251V45.19041H1038.709V53.82191H1035.938L1041.48 59.36364Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(-.00002290945,-0,0,-.00002290945,299.95079,114.45384)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c24'], 'd': 'M0 109620.1H35190V0H105570V109620.1H140760L70380 180000Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1042.056 259.0381H1039.285V250.4066H1033.743V259.0381H1030.973L1036.514 264.5798Z', 'fill': P['c24'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(-.00002290945,-0,0,-.00002290945,298.5062,54.746194)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c24'], 'd': 'M0 109620.1H35190V0H105570V109620.1H140760L70380 180000Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1134.526 257.8027H1131.755V249.1712H1126.214V257.8027H1123.443L1128.985 263.3444Z', 'fill': P['c25'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(-.00002290945,-0,0,-.00002290945,325.41035,55.10563)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c25'], 'd': 'M0 109620.1H35190V0H105570V109620.1H140760L70380 180000Z'})
    E(g32, 'path', {'transform': 'matrix(.29095,0,0,-.29095,-4.6800005,127.60199)', 'd': 'M1179.271 242.6526C1179.271 244.6548 1180.894 246.2779 1182.896 246.2779H1187.882C1189.884 246.2779 1191.507 244.6548 1191.507 242.6526V237.6668C1191.507 235.6647 1189.884 234.0416 1187.882 234.0416H1182.896C1180.894 234.0416 1179.271 235.6647 1179.271 237.6668Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g32, 'path', {'transform': 'matrix(.00002290945,0,0,.00002290945,338.4289,55.947435)', 'stroke-width': '15875', 'stroke-linecap': 'butt', 'stroke-dasharray': '15875,15875', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c22'], 'd': 'M0 46040.6C0 20613.08 20613.08 0 46040.6 0H109360.4C134787.9 0 155401 20613.08 155401 46040.6V109360.4C155401 134787.9 134787.9 155401 109360.4 155401H46040.6C20613.08 155401 0 134787.9 0 109360.4Z'})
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
