"""Dựng lại hình iclr26-0141_fig1 dưới dạng SVG có thể chỉnh sửa.

WAVE: Learning Unified & Versatile Audio-Visual Embeddings with Multimodal LLM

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
    'width': '394.56',
    'height': '197.76001',
    'viewBox': '0 0 394.56 197.76001',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#00b0b9',
    'c03': '#000000',
    'c04': '#55aeea',
    'c05': '#e89cae',
    'c06': '#042433',
    'c07': '#f1be48',
    'c08': '#7f7f7f',
    'c09': '#156082',
    'c10': '#64a708',
}
P = PALETTE

FONTS = {
    'f01': "DengXian-Regular, DengXian, 'Deng Xian', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: AAAAAC+DengXian-Regular, sans-serif
    'f02': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAE+TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f03': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAG+TimesNewRomanPSMT, 'Times New Roman', Times, serif
    'f04': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAI+TimesNewRomanPSMT, 'Times New Roman', Times, serif
    'f05': "DengXian-Regular, DengXian, 'Deng Xian', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: AAAAAK+DengXian-Regular, sans-serif
    'f06': "TimesNewRomanPS-ItalicMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAM+TimesNewRomanPS-ItalicMT, 'Times New Roman', Times, serif
    'f07': "TimesNewRomanPS-BoldMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAO+TimesNewRomanPS-BoldMT, 'Times New Roman', Times, serif
    'f08': "TimesNewRomanPSMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAQ+TimesNewRomanPSMT, 'Times New Roman', Times, serif
    'f09': "TimesNewRomanPS-ItalicMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAS+TimesNewRomanPS-ItalicMT, 'Times New Roman', Times, serif
    'f10': "TimesNewRomanPS-ItalicMT, TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: AAAAAU+TimesNewRomanPS-ItalicMT, 'Times New Roman', Times, serif
}
F = FONTS

LABELS = {
    't0001': '……',
    't0002': 'LLM Layer N',
    't0003': 'Visual ',
    't0004': 'Encoder',
    't0005': 'Speech',
    't0006': 'Encoder',
    't0007': 'Text',
    't0008': 'Embedding',
    't0009': 'Video',
    't0010': 'N',
    't0011': '2',
    't0012': '1',
    't0013': '…',
    't0014': 'Last Token',
    't0015': 'Last Token',
    't0016': 'Fusion',
    't0017': 'Modul',
    't0018': 'e',
    't0019': 'Classification',
    't0020': 'Retrieval',
    't0021': 'QA',
    't0022': '……',
    't0023': 'Audio',
    't0024': 'Encoder',
    't0025': 'LLM Layer 2',
    't0026': 'LLM Layer 1',
    't0027': 'Last Token',
    't0028': 'Visual input',
    't0029': 'token',
    't0030': 'Speech input',
    't0031': 'token',
    't0032': 'Audio input token',
    't0033': 'Text input token',
    't0034': 'Multimodal embedding',
    't0035': 'i',
    't0036': 'LLM ',
    't0037': 'i',
    't0038': 'th',
    't0039': 'layer output token',
    't0040': '/',
    't0041': 'Speech / Audio Event',
    't0042': 'Prompt (Text)',
    't0043': 'Describe the video. [EOS]',
    't0044': 'N',
    't0045': 'Otherwise',
    't0046': 'Visual',
    't0047': '-',
    't0048': 'Only',
    't0049': 'Audio',
    't0050': '-',
    't0051': 'Only',
    't0052': 'Audio',
    't0053': '-',
    't0054': 'Visual',
    't0055': 'Text',
    't0056': '-',
    't0057': 'Only',
    't0058': '……',
    't0059': '……',
    't0060': '……',
    't0061': '……',
    't0062': '……',
    't0063': '……',
    't0064': '……',
    't0065': 'If: ',
    't0066': 'Text Only',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-106.44,327.82)', 'd': 'M106.44 130.06H501V327.82H106.44Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M0 0H929V466H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M0 .181817H928.8V466.00004H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M58.54543 90.80001H106.9818V42.58182H58.54543Z'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M58.25455 42.50909H107.12728V91.163639H58.25455Z'})
    g7 = E(g1, 'mask', {'id': 'mask_6'})
    g8 = E(g7, 'g', {'transform': 'matrix(.080652248,0,0,.08028894,26.51616,160.06269)'})
    E(g8, 'image', {'id': 'image_7', 'width': '256', 'height': '256', 'xlink:href': IMG('img_4631950876.png')})
    g9 = E(g1, 'clipPath', {'id': 'clip_9'})
    E(g9, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M276.0728 85.56362H324.291V46.50905H276.0728Z'})
    g10 = E(g1, 'clipPath', {'id': 'clip_10'})
    E(g10, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M276 46.21818H324.65455V85.70909H276Z'})
    g11 = E(g1, 'mask', {'id': 'mask_11'})
    g12 = E(g11, 'g', {'transform': 'matrix(.06630313,0,0,.06659116,119.24156,162.2948)'})
    E(g12, 'image', {'id': 'image_12', 'width': '310', 'height': '250', 'xlink:href': IMG('img_86d1b73b9a.png')})
    g13 = E(g1, 'clipPath', {'id': 'clip_14'})
    E(g13, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M201.0182 91.89094H255.7818V37.12724H201.0182Z'})
    g14 = E(g1, 'clipPath', {'id': 'clip_15'})
    E(g14, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M200.9455 36.83636H255.9273V92.03636H200.9455Z'})
    g15 = E(g1, 'mask', {'id': 'mask_16'})
    g16 = E(g15, 'g', {'transform': 'matrix(.09118784,0,0,.09118798,87.24803,159.59766)'})
    E(g16, 'image', {'id': 'image_17', 'width': '256', 'height': '256', 'xlink:href': IMG('img_7d0ef7a4f4.png')})
    g17 = E(root, 'g', {})
    g18 = E(g17, 'g', {'clip-path': 'url(#clip_1)'})
    g19 = E(g18, 'g', {'clip-path': 'url(#clip_2)'})
    g20 = E(g19, 'g', {'clip-path': 'url(#clip_3)'})
    E(g20, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M0 466H928.8V.181817H0Z', 'fill': P['c01']})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M656.4728 389.8182 736.5455 354.5735V323.3902L656.4728 288.1455Z', 'fill': P['c02'], 'fill-opacity': '.6', 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(0,.000033564569,-.000033564569,-0,315.52726,32.60019)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 1016923 447608.7 0H843635.4L1291244 1016923Z'})
    g21 = E(g19, 'g', {'clip-path': 'url(#clip_4)'})
    g22 = E(g21, 'g', {'clip-path': 'url(#clip_5)'})
    g23 = E(g22, 'g', {'mask': 'url(#mask_6)'})
    g24 = E(g23, 'g', {'transform': 'matrix(.080652248,0,0,.08028894,26.51616,160.06269)'})
    E(g24, 'image', {'id': 'image_8', 'width': '256', 'height': '256', 'xlink:href': IMG('img_9466807dff.png')})
    g25 = E(g19, 'g', {'clip-path': 'url(#clip_9)'})
    g26 = E(g25, 'g', {'clip-path': 'url(#clip_10)'})
    g27 = E(g26, 'g', {'mask': 'url(#mask_11)'})
    g28 = E(g27, 'g', {'transform': 'matrix(.06630313,0,0,.06659116,119.24156,162.2948)'})
    E(g28, 'image', {'id': 'image_13', 'width': '310', 'height': '250', 'xlink:href': IMG('img_41d001269d.jpg')})
    x29 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 83.348339 237.1943)', 'font-size': '110', 'font-family': F['f01']})
    S(x29, 't0001', x='0 76.769008', y='-2135', n=2)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M1.054566 421.5998C1.054566 424.2911 3.23625 426.4728 5.927494 426.4728H406.3634C409.0547 426.4728 411.2364 424.2911 411.2364 421.5998V402.1093C411.2364 399.4181 409.0547 397.2364 406.3634 397.2364H5.927494C3.23625 397.2364 1.054566 399.4181 1.054566 402.1093Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,2.0095275,16.975434)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 61886.52C0 27707.54 27707.39 0 61886.18 0H5147423C5181602 0 5209309 27707.54 5209309 61886.52V309415.5C5209309 343594.5 5181602 371302 5147423 371302H61886.18C27707.39 371302 0 343594.5 0 309415.5Z'})
    x30 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 66.59141 224.6387)', 'font-size': '91.99999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x30, 't0002', x='0 61.2996 122.5992 209.1068 232.04239 293.34199 339.18559 385.02919 425.72077 464.75639 487.692', y='-2135', n=11)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M18.07275 114.6908C18.07275 127.5842 28.52489 138.0364 41.41826 138.0364H122.1456C135.0389 138.0364 145.4911 127.5842 145.4911 114.6908H145.4909C145.4909 101.7974 135.0388 91.34529 122.1454 91.34529L41.41826 91.34543C28.52489 91.34543 18.07275 101.7976 18.07275 114.691Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,9.263868,139.92722)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 296488.4C0 132742.4 132742.2 0 296488 0H1321725C1485471 0 1618213 132742.4 1618213 296488.4H1618211C1618211 460234.4 1485469 592976.8 1321723 592976.8L296488 592975C132742.2 592975 0 460232.6 0 296486.6Z'})
    x31 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 24.942349 346.47444)', 'font-size': '91.99999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x31, 't0003', x='0 63.066 88.32001 123.878009 174.89202 220.75402 246.00801', y='-2135', n=7)
    x32 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 20.973774 355.6819)', 'font-size': '91.99999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x32, 't0004', x='0 61.2996 112.2952 152.9868 198.8304 249.826 290.5176', y='-2135', n=7)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M145.9272 175.7818H171.6728V153.7454H145.9272Z', 'fill': P['c05']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,63.764387,123.837497)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326968V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M171.4546 176H197.2V153.9636H171.4546Z', 'fill': P['c07']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,74.64595,123.744487)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M145.4909 113.9272C145.4909 126.7603 155.8942 137.1636 168.7273 137.1636H249.2365C262.0696 137.1636 272.4729 126.7603 272.4729 113.9272H272.4728C272.4728 101.0941 262.0695 90.6908 249.2364 90.6908L168.7273 90.69094C155.8942 90.69094 145.4909 101.0942 145.4909 113.9273Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,63.578409,140.29927)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 295102.4C0 132121.8 132121.7 0 295102.2 0H1317569C1480549 0 1612671 132121.8 1612671 295102.4H1612669C1612669 458082.9 1480547 590204.8 1317567 590204.8L295102.2 590203C132121.7 590203 0 458081.1 0 295100.6Z'})
    x33 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 77.8012 346.75343)', 'font-size': '91.99999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x33, 't0005', x='0 50.9864 101.9728 142.6552 183.3376 224.02', y='-2135', n=6)
    x34 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 75.1903 355.96089)', 'font-size': '91.99999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x34, 't0006', x='0 61.2996 112.2952 152.9868 198.8304 249.826 290.5176', y='-2135', n=7)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M400.109 115.0181C400.109 127.8513 410.5123 138.2546 423.3454 138.2546H504.0728C516.9059 138.2546 527.3092 127.8513 527.3092 115.0181H527.309C527.309 102.185 516.9058 91.78168 504.0727 91.78168L423.3454 91.78182C410.5123 91.78182 400.109 102.1851 400.109 115.0183Z', 'fill': P['c08'], 'fill-opacity': '.6', 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,172.11447,139.83422)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 295102.9C0 132122.1 132121.8 0 295102.2 0H1320340C1483320 0 1615442 132122.1 1615442 295102.9H1615440C1615440 458083.7 1483318 590205.8 1320338 590205.8L295102.2 590204C132121.8 590204 0 458081.9 0 295101.1Z'})
    x35 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 191.26651 346.28843)', 'font-size': '91.99999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x35, 't0007', x='0 52.890798 93.54559 139.35239', y='-2135', n=4)
    x36 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 178.0884 355.49586)', 'font-size': '91.99999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x36, 't0008', x='0 61.2996 137.5032 188.49881 229.19042 280.186 331.1816 356.4172 407.4128', y='-2135', n=9)
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,9.263868,181.87221)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H1607127V401782H0Z'})
    x37 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 26.041872 390.18647)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x37, 't0009', x='0 60.959199 86.1304 132.0016 172.7208', y='-2135', n=5)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M497.8546 453.3091H523.6V431.2728H497.8546Z', 'fill': P['c04']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,213.78049,5.535919)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279861H0Z'})
    x38 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 216.45409 211.6181)', 'font-size': '82.99999', 'font-family': F['f04']})
    S(x38, 't0010', x='0', y='-2135', n=1)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M497.8546 397.0182H523.6V374.9818H497.8546Z', 'fill': P['c04']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,213.78049,29.531052)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    x39 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 217.30664 235.61322)', 'font-size': '82.99999', 'font-family': F['f04']})
    S(x39, 't0011', x='0', y='-2135', n=1)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M497.8546 353.1636H523.6V331.1272H497.8546Z', 'fill': P['c04']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,213.78049,48.22496)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    x40 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 217.30664 254.2141)', 'font-size': '82.99999', 'font-family': F['f04']})
    S(x40, 't0012', x='0', y='-2135', n=1)
    x41 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 215.7449 222.77863)', 'font-size': '82.99999', 'font-family': F['f05']})
    S(x41, 't0013', x='0', y='-2135', n=1)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M391.1636 436.8228 481.445 436.8227V435.3227L391.1636 435.3228ZM480.445 439.0727 486.445 436.0727 480.445 433.0727Z', 'fill': P['c09']})
    x42 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 179.39739 207.71192)', 'font-size': '72.99999', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x42, 't0014', x='0 40.675603 77.3362 105.9668 126.5674 144.905 178.8646 215.52519 248.17079 280.81639', y='-2135', n=10)
    x43 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 179.39739 232.17206)', 'font-size': '72.99999', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x43, 't0015', x='0 40.675603 77.3362 105.9668 126.5674 144.905 178.8646 215.52519 248.17079 280.81639', y='-2135', n=10)
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,212.19936,2.3738099)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H432262V1701338H0Z'})
    x44 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 286.48646 250.0289)', 'font-size': '82.99999', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x44, 't0016', x='0 50.414197 96.2634 128.3346 151.2758 192.55998', y='-2135', n=6)
    x45 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 284.9945 259.23634)', 'font-size': '82.99999', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x45, 't0017', x='0 77.920398 119.15479 164.95418 210.75357', y='-2135', n=5)
    x46 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 306.73429 259.23634)', 'font-size': '82.99999', 'font-family': F['f07'], 'font-weight': 'bold'})
    S(x46, 't0018', x='0', y='-2135', n=1)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M744.4 348.3636H770.1454V326.5454H744.4Z', 'fill': P['c02'], 'fill-opacity': '.6'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,318.8754,50.271059)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V277091H0Z'})
    x47 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 345.59156 219.24446)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x47, 't0019', x='0 61.2996 86.5352 127.2268 162.76639 198.30599 223.54158 253.92917 279.16477 319.85636 360.54795 385.78355 411.01914 456.86274', y='-2135', n=14)
    x48 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 345.59156 232.07906)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x48, 't0020', x='0 61.2996 101.991199 127.22679 157.61438 182.84998 223.54158 269.38517 310.07676', y='-2135', n=9)
    x49 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 345.59156 244.82065)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x49, 't0021', x='0 66.4608', y='-2135', n=2)
    x50 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 345.1737 254.5861)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x50, 't0022', x='0 91.66879', y='-2135', n=2)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M273.1273 114.3636C273.1273 127.1967 283.5305 137.6 296.3637 137.6H377.091C389.9241 137.6 400.3274 127.1967 400.3274 114.3636H400.3273C400.3273 101.5304 389.924 91.12711 377.0909 91.12711L296.3637 91.12725C283.5305 91.12725 273.1273 101.5306 273.1273 114.3637Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,117.98597,140.11325)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 295102.9C0 132122.1 132121.8 0 295102.2 0H1320340C1483320 0 1615442 132122.1 1615442 295102.9H1615440C1615440 458083.7 1483318 590205.8 1320338 590205.8L295102.2 590204C132121.8 590204 0 458081.9 0 295101.1Z'})
    x51 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 133.93367 346.5674)', 'font-size': '91.99999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x51, 't0023', x='0 66.4608 117.4656 168.4704 193.7152', y='-2135', n=5)
    x52 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 129.67098 355.77485)', 'font-size': '91.99999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x52, 't0024', x='0 61.2996 112.2952 152.9868 198.8304 249.826 290.5176', y='-2135', n=7)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M197.2 176H222.9454V153.9636H197.2Z', 'fill': P['c10']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,85.620449,123.744487)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M281.6364 176H307.3818V153.9636H281.6364Z', 'fill': P['c05']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,121.61315,123.744487)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M307.6 176H333.3454V153.9636H307.6Z', 'fill': P['c07']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,132.68065,123.744487)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M333.1273 176H358.8728V153.9636H333.1273Z', 'fill': P['c10']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,143.56217,123.744487)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326968V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M2.145432 367.4907C2.145432 370.1819 4.327123 372.3636 7.018375 372.3636H406.3634C409.0547 372.3636 411.2364 370.1819 411.2364 367.4907V348.0002C411.2364 345.3089 409.0547 343.1272 406.3634 343.1272H7.018375C4.327123 343.1272 2.145432 345.3089 2.145432 348.0002Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,2.474531,40.040575)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 61886.51C0 27707.53 27707.47 0 61886.37 0H5133568C5167747 0 5195455 27707.53 5195455 61886.51V309415.5C5195455 343594.5 5167747 371302 5133568 371302H61886.37C27707.47 371302 0 343594.5 0 309415.5Z'})
    x53 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 66.86162 247.7038)', 'font-size': '91.99999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x53, 't0025', x='0 61.2996 122.5992 209.1068 232.04239 293.34199 339.18559 385.02919 425.72077 464.75639 487.692', y='-2135', n=11)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M1.054566 319.927C1.054566 322.6183 3.23625 324.8 5.927494 324.8H406.3634C409.0547 324.8 411.2364 322.6183 411.2364 319.927V300.4366C411.2364 297.7453 409.0547 295.5636 406.3634 295.5636H5.927494C3.23625 295.5636 1.054566 297.7453 1.054566 300.4366Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,2.0095275,60.315507)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 61886.52C0 27707.54 27707.39 0 61886.18 0H5147423C5181602 0 5209309 27707.54 5209309 61886.52V309415.5C5209309 343594.5 5181602 371302 5147423 371302H61886.18C27707.39 371302 0 343594.5 0 309415.5Z'})
    x54 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 66.56745 267.97874)', 'font-size': '91.99999', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x54, 't0026', x='0 61.2996 122.5992 209.1068 232.04239 293.34199 339.18559 385.02919 425.72077 464.75639 487.692', y='-2135', n=11)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M391.1636 380.75 481.445 380.7499V379.2499L391.1636 379.25ZM480.445 382.9999 486.445 379.9999 480.445 376.9999Z', 'fill': P['c09']})
    x55 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 179.66089 252.35402)', 'font-size': '72.99999', 'font-family': F['f06'], 'font-style': 'italic'})
    S(x55, 't0027', x='0 40.675603 77.3362 105.9668 126.5674 144.905 178.8646 215.52519 248.17079 280.81639', y='-2135', n=10)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M390.9454 334.4954H481.2268V332.9954H390.9454ZM480.2269 336.7454 486.2269 333.7454 480.2269 330.7454Z', 'fill': P['c09']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,168.2083,12.88324)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 1 122031'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,168.2083,56.50235)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 1 115083'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,168.48734,37.064439)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0 1 85706'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M627.2364 226.4H652.9818V204.3636H627.2364Z', 'fill': P['c05']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,268.93208,102.260478)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    x56 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 288.40357 308.06364)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x56, 't0028', x='0 60.959199 86.1304 121.6976 167.5688 208.288 233.4592 256.4224 281.5936 327.46479 373.33598 419.20716', y='-2135', n=12)
    x57 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 331.85108 308.06364)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x57, 't0029', x='0 25.208 71.023998 116.83999 157.504', y='-2135', n=5)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M626.8 197.8182H652.5454V175.7818H626.8Z', 'fill': P['c07']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,268.74604,114.44404)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    x58 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 288.59944 320.43324)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x58, 't0030', x='0 50.9864 96.8208 137.5032 178.18561 218.86801 264.7024 287.6288 312.85523 358.68965 404.52406 450.35847', y='-2135', n=12)
    x59 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 334.9563 320.43324)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x59, 't0031', x='0 25.208 71.023998 116.83999 157.504', y='-2135', n=5)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M627.0182 169.4546H652.7636V147.4182H627.0182Z', 'fill': P['c10']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,268.83906,126.53459)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    x60 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 288.21098 333.36079)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x60, 't0032', x='0 66.4608 112.3136 158.1664 183.41121 229.26399 252.2088 277.45359 323.3064 369.1592 415.01203 440.2568 463.2016 488.44639 534.29916 580.1519 620.8527', y='-2135', n=17)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M626.8 140H652.5454V117.9636H626.8Z', 'fill': P['c08'], 'fill-opacity': '.6'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,268.74604,139.09021)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    x61 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 288.59944 345.45143)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x61, 't0033', x='0 49.753595 90.39919 136.1968 161.3864 184.276 209.4656 255.2632 301.06083 346.85844 372.04804 394.93763 420.12724 465.92485 511.72245 552.36807', y='-2135', n=16)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M626.8 84.80001H652.5454V62.76363H626.8Z', 'fill': P['c02'], 'fill-opacity': '.6'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,268.74604,162.6203)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    x62 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 288.5995 370.28355)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x62, 't0034', x='0 81.3556 127.199199 152.4348 177.6704 202.90599 273.95759 319.80119 365.64479 406.33638 431.572 454.5076 495.1992 566.2508 612.09439 652.78598 698.6295 744.47317 769.70877 815.55239', y='-2135', n=20)
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,262.51475,99.74937)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H3743498V2241666H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M626.3636 112.509H652.1091V90.47275H626.3636Z', 'fill': P['c04']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,268.56,150.80879)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279861H0Z'})
    x63 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 272.92573 356.8909)', 'font-size': '82.99999', 'font-family': F['f04']})
    S(x63, 't0035', x='0', y='-2135', n=1)
    x64 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 288.56083 358.193)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x64, 't0036', x='0 56.147596 112.29519 193.6508', y='-2135', n=4)
    x65 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 308.7021 358.193)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x65, 't0037', x='0', y='-2135', n=1)
    x66 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 311.0465 355.58888)', 'font-size': '61', 'font-family': F['f08']})
    S(x66, 't0038', x='0 17.189803', y='-2135', n=2)
    x67 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 317.6004 358.193)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x67, 't0039', x='0 25.208 65.872 111.687999 152.352 182.71199 205.62 251.43599 297.25199 322.46 368.27598 414.09196 439.29997 462.20796 487.41596 533.232 579.04806 619.71206', y='-2135', n=18)
    x68 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 112.30477 375.0268)', 'font-size': '220', 'font-family': F['f09'], 'font-style': 'italic'})
    S(x68, 't0040', x='0', y='-2135', n=1)
    g69 = E(g19, 'g', {'clip-path': 'url(#clip_14)'})
    g70 = E(g69, 'g', {'clip-path': 'url(#clip_15)'})
    g71 = E(g70, 'g', {'mask': 'url(#mask_16)'})
    g72 = E(g71, 'g', {'transform': 'matrix(.09118784,0,0,.09118798,87.24803,159.59766)'})
    E(g72, 'image', {'id': 'image_18', 'width': '256', 'height': '256', 'xlink:href': IMG('img_9466807dff.png')})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,63.113386,181.77919)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H3250276V399011H0Z'})
    x73 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 80.59689 390.09346)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x73, 't0041', x='0 50.9864 96.8208 137.5032 178.18561 218.86801 264.7024 287.6288 312.85523 330.72166 397.16404 442.9984 488.83283 514.0592 559.8936 582.82 638.9584 684.7928 725.47518 771.3096', y='-2135', n=20)
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,172.11447,181.77919)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H1870364V399011H0Z'})
    x74 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 179.52973 390.09346)', 'font-size': '91.99999', 'font-family': F['f03']})
    S(x74, 't0042', x='0 50.9864 81.3648 127.199199 198.2416 244.07599 269.3024 292.22883 322.6072 372.39759 413.08 458.91438 484.14079', y='-2135', n=13)
    x75 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 163.6466 372.23664)', 'font-size': '82.99999', 'font-family': F['f04']})
    S(x75, 't0043', x='0 59.585699 96.2634 128.3761 165.0538 192.51851 215.41822 256.66093 293.3386 313.99729 336.89698 378.13969 414.81736 435.47605 476.71876 499.61845 540.86117 577.5389 618.7816 639.4403 660.099 687.5637 737.9364 797.5221 843.3298', y='-2135', n=25)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M744.4 453.3091H770.1454V431.2728H744.4Z', 'fill': P['c04']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,318.8754,5.535919)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279861H0Z'})
    x76 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 321.5424 211.6181)', 'font-size': '82.99999', 'font-family': F['f04']})
    S(x76, 't0044', x='0', y='-2135', n=1)
    x77 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 236.05603 254.02808)', 'font-size': '91.99999', 'font-family': F['f10'], 'font-style': 'italic'})
    S(x77, 't0045', x='0 66.4608 91.705608 137.5584 178.25919 213.80799 275.11677 300.36155 335.91035', y='-2135', n=9)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M145.9272 210.2546H171.6728V188.2182H145.9272Z', 'fill': P['c07']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,63.764387,109.14278)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326968V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M171.4546 210.2546H197.2V188.2182H171.4546Z', 'fill': P['c10']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,74.64595,109.14278)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M255.8909 210.2546H281.6364V188.2182H255.8909Z', 'fill': P['c07']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,110.63861,109.14278)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M281.6364 210.2546H307.3818V188.2182H281.6364Z', 'fill': P['c10']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,121.61315,109.14278)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M255.8909 242.5454H281.6364V220.5091H255.8909Z', 'fill': P['c05']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,110.63861,95.37818)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    x78 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 17.165139 301.2743)', 'font-size': '91.99999', 'font-family': F['f10'], 'font-style': 'italic'})
    S(x78, 't0046', x='0 49.339597 74.575199 110.1148 155.9584 201.802', y='-2135', n=6)
    x79 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 38.271898 301.2743)', 'font-size': '91.99999', 'font-family': F['f10'], 'font-style': 'italic'})
    S(x79, 't0047', x='0', y='-2135', n=1)
    x80 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 41.095937 301.2743)', 'font-size': '91.99999', 'font-family': F['f10'], 'font-style': 'italic'})
    S(x80, 't0048', x='0 66.4608 112.3136 137.5584', y='-2135', n=4)
    x81 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 17.150624 316.155)', 'font-size': '91.99999', 'font-family': F['f10'], 'font-style': 'italic'})
    S(x81, 't0049', x='0 56.147596 101.99119 147.8348 173.07039', y='-2135', n=5)
    x82 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 37.50501 316.155)', 'font-size': '91.99999', 'font-family': F['f10'], 'font-style': 'italic'})
    S(x82, 't0050', x='0', y='-2135', n=1)
    x83 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 40.329057 316.155)', 'font-size': '91.99999', 'font-family': F['f10'], 'font-style': 'italic'})
    S(x83, 't0051', x='0 66.4608 112.3136 137.5584', y='-2135', n=4)
    x84 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 16.106862 330.4777)', 'font-size': '91.99999', 'font-family': F['f10'], 'font-style': 'italic'})
    S(x84, 't0052', x='0 56.147596 101.99119 147.8348 173.07039', y='-2135', n=5)
    x85 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 36.461256 330.4777)', 'font-size': '91.99999', 'font-family': F['f10'], 'font-style': 'italic'})
    S(x85, 't0053', x='0', y='-2135', n=1)
    x86 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 39.285295 330.4777)', 'font-size': '91.99999', 'font-family': F['f10'], 'font-style': 'italic'})
    S(x86, 't0054', x='0 49.339597 74.575199 110.1148 155.9584 201.802', y='-2135', n=6)
    x87 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 18.292153 287.69569)', 'font-size': '91.99999', 'font-family': F['f10'], 'font-style': 'italic'})
    S(x87, 't0055', x='0 42.577604 83.223209 123.86881', y='-2135', n=4)
    x88 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 32.16298 287.69569)', 'font-size': '91.99999', 'font-family': F['f10'], 'font-style': 'italic'})
    S(x88, 't0056', x='0', y='-2135', n=1)
    x89 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 34.987016 287.69569)', 'font-size': '91.99999', 'font-family': F['f10'], 'font-style': 'italic'})
    S(x89, 't0057', x='0 66.4608 112.3136 137.5584', y='-2135', n=4)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M374.3636 176H400.1091V153.9636H374.3636Z', 'fill': P['c08'], 'fill-opacity': '.6'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,161.13997,123.744487)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M399.8909 176H425.6364V153.9636H399.8909Z', 'fill': P['c08'], 'fill-opacity': '.6'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,172.0215,123.744487)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    x90 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 154.89385 299.2282)', 'font-size': '82.99999', 'font-family': F['f04']})
    S(x90, 't0058', x='0 82.50199', y='-2135', n=2)
    x91 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 90.076969 312.80683)', 'font-size': '82.99999', 'font-family': F['f04']})
    S(x91, 't0059', x='0 82.50199', y='-2135', n=2)
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M298.8728 242.5454H324.6182V220.5091H298.8728Z', 'fill': P['c08'], 'fill-opacity': '.6'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,128.96051,95.37818)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M324.4 242.5454H350.1454V220.5091H324.4Z', 'fill': P['c08'], 'fill-opacity': '.6'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,139.84198,95.37818)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M323.9636 210.2546H349.7091V188.2182H323.9636Z', 'fill': P['c08'], 'fill-opacity': '.6'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,139.65596,109.14278)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M349.4909 210.2546H375.2364V188.2182H349.4909Z', 'fill': P['c08'], 'fill-opacity': '.6'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,150.53749,109.14278)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M146.1454 277.2364H171.8909V255.2H146.1454Z', 'fill': P['c08'], 'fill-opacity': '.6'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,63.8574,80.59045)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326968V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M171.4546 277.2364H197.2V255.2H171.4546Z', 'fill': P['c08'], 'fill-opacity': '.6'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,74.64595,80.59045)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
    x92 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 89.600528 283.9755)', 'font-size': '82.99999', 'font-family': F['f04']})
    S(x92, 't0060', x='0 82.50199', y='-2135', n=2)
    x93 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 90.32949 299.2282)', 'font-size': '82.99999', 'font-family': F['f04']})
    S(x93, 't0061', x='0 82.50199', y='-2135', n=2)
    x94 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 167.46817 312.80683)', 'font-size': '82.99999', 'font-family': F['f04']})
    S(x94, 't0062', x='0 82.50199', y='-2135', n=2)
    x95 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 101.19435 327.31553)', 'font-size': '82.99999', 'font-family': F['f04']})
    S(x95, 't0063', x='0 82.50199', y='-2135', n=2)
    x96 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 188.79718 327.40855)', 'font-size': '82.99999', 'font-family': F['f04']})
    S(x96, 't0064', x='0 82.50199', y='-2135', n=2)
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,12.70501,92.49502)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-dasharray': '38100,28575', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 6449168 1'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,12.333014,107.09668)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-dasharray': '38100,28575', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 6449168 1'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,12.984034,122.16345)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-dasharray': '38100,28575', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 6449168 1'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,12.984034,135.18404)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-dasharray': '38100,28575', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 6449168 1'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,12.984034,78.07938)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-dasharray': '38100,28575', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0 6449168 1'})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,6.65973,76.8703)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M47106 1756756C34098.04 1756756 23553 1754999 23553 1752831V882303C23553 880135.3 13007.96 878378 0 878378 13007.96 878378 23553 876620.7 23553 874453V3925.036C23553 1757.298 34098.04 0 47106 0'})
    x97 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 238.19841 210.96707)', 'font-size': '91.99999', 'font-family': F['f10'], 'font-style': 'italic'})
    S(x97, 't0065', x='0 30.359999 55.568 85.928', y='-2135', n=4)
    x98 = E(g19, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.09300436 0 -0 .09300436 248.32233 210.96707)', 'font-size': '91.99999', 'font-family': F['f10'], 'font-style': 'italic'})
    S(x98, 't0066', x='0 42.577604 83.223209 123.86881 149.05843 171.94803 238.44562 284.24324 309.4328', y='-2135', n=9)
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,232.19536,2.18779)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M44334 1756756C32091.5 1756756 22167 1755102 22167 1753062V882072.5C22167 880032.1 12242.5 878378 0 878378 12242.5 878378 22167 876723.9 22167 874683.5V3694.49C22167 1654.08 32091.5 0 44334 0'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M668.9091 443.15 718.8385 443.1499V441.6499L668.9091 441.65ZM717.8384 445.3999 723.8384 442.3999 717.8384 439.3999Z', 'fill': P['c09']})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M638.3636 341.9136H645.481V340.4136H638.3636ZM644.481 344.1636 650.481 341.1635 644.481 338.1636Z', 'fill': P['c09']})
    E(g19, 'path', {'transform': 'matrix(-.000033564569,-0,0,-.000033564569,337.0112,61.152528)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M47105 1756756C34097.31 1756756 23552.5 1754999 23552.5 1752831V882303C23552.5 880135.3 13007.69 878378 0 878378 13007.69 878378 23552.5 876620.7 23552.5 874453V3925.036C23552.5 1757.298 34097.31 0 47105 0'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M145.9272 242.7636H171.6728V220.7272H145.9272Z', 'fill': P['c05']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,63.764387,95.285167)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326968V279862H0Z'})
    E(g19, 'path', {'transform': 'matrix(.42627,0,0,-.42627,1.5599976,198.768)', 'd': 'M171.4546 242.7636H197.2V220.7272H171.4546Z', 'fill': P['c05']})
    E(g19, 'path', {'transform': 'matrix(.000033564569,0,0,.000033564569,74.64595,95.285167)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M0 0H326967V279862H0Z'})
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
