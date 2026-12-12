"""Dựng lại hình aaai25-0005_fig1 dưới dạng SVG có thể chỉnh sửa.

DF-MIA: A Distribution-Free Membership Inference Attack on Fine-Tuned Large Language Models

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
    'width': '478.56',
    'height': '315.36',
    'viewBox': '0 0 478.56 315.36',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#ed7d31',
    'c03': '#dbdbdb',
    'c04': '#172c51',
    'c05': '#d77470',
    'c06': '#686c78',
    'c07': '#538234',
    'c08': '#7030a0',
    'c09': '#f5e7af',
    'c10': '#c00000',
    'c11': '#5b9bd5',
    'c12': '#f6e7af',
    'c13': '#dcc0e5',
    'c14': '#404040',
    'c15': '#cdeacd',
    'c16': '#002060',
    'c17': '#92d050',
    'c18': '#b4c7e7',
    'c19': '#4472c4',
    'c20': '#fcebde',
    'c21': '#111827',
}
P = PALETTE

FONTS = {
    'f01': "DengXian-Regular2, DengXian, 'Deng Xian', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: DengXian-Regular2, sans-serif
    'f02': "CambriaMath6, CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath6, sans-serif
    'f03': "CambriaMath7, CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath7, sans-serif
    'f04': "CambriaMath8, CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath8, sans-serif
    'f05': "DengXian-Bold, DengXian, 'Deng Xian', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: DengXian-Bold, sans-serif
    'f06': "DengXian-Regular, DengXian, 'Deng Xian', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: DengXian-Regular, sans-serif
    'f07': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath, sans-serif
    'f08': "CambriaMath2, CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath2, sans-serif
    'f09': "DengXian-Bold2, DengXian, 'Deng Xian', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: DengXian-Bold2, sans-serif
    'f10': "CambriaMath3, CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath3, sans-serif
    'f11': "CambriaMath4, CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath4, sans-serif
    'f12': "STZhongsong, SimSun, 'Songti SC', 'Noto Serif CJK SC', serif",  # PDF gốc: STZhongsong, sans-serif
    'f13': "DengXian-Regular3, DengXian, 'Deng Xian', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: DengXian-Regular3, sans-serif
    'f14': "DengXian-Bold3, DengXian, 'Deng Xian', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: DengXian-Bold3, sans-serif
    'f15': "DengXian-Regular4, DengXian, 'Deng Xian', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: DengXian-Regular4, sans-serif
    'f16': "DengXian-Bold4, DengXian, 'Deng Xian', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: DengXian-Bold4, sans-serif
    'f17': "DengXian-Regular5, DengXian, 'Deng Xian', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: DengXian-Regular5, sans-serif
    'f18': "DengXian-Regular6, DengXian, 'Deng Xian', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: DengXian-Regular6, sans-serif
    'f19': "CambriaMath5, CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath5, sans-serif
    'f20': "DengXian-Bold5, DengXian, 'Deng Xian', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: DengXian-Bold5, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Weight generation',
    't0002': '𝑠',
    't0003': '𝑜𝑓𝑡',
    't0004': '𝑚𝑎𝑥',
    't0005': '𝑃',
    't0006': '𝑖',
    't0007': '𝑤',
    't0008': '(',
    't0009': '𝑥',
    't0010': '1',
    't0011': ')',
    't0012': '𝑤',
    't0013': '(',
    't0014': '𝑥',
    't0015': '𝑛',
    't0016': ')',
    't0017': '.',
    't0018': '.',
    't0019': '.',
    't0020': 'Data augmentation',
    't0021': '⋃',
    't0022': '𝑖',
    't0023': '=',
    't0024': '1',
    't0025': '𝑛',
    't0026': '[',
    't0027': '𝐴𝑢𝑔',
    't0028': '𝑤',
    't0029': '𝑥',
    't0030': '𝑖',
    't0031': ',',
    't0032': '𝑥',
    't0033': '𝑖',
    't0034': ',',
    't0035': '𝑚',
    't0036': ']',
    't0037': 'Augmented Data',
    't0038': 'Sample ',
    't0039': '𝑥',
    't0040': '11',
    't0041': 'Sample ',
    't0042': '𝑥',
    't0043': '12',
    't0044': 'sample ',
    't0045': '𝑥',
    't0046': '𝑛𝑡',
    't0047': '−',
    't0048': '2',
    't0049': '.',
    't0050': '.',
    't0051': '.',
    't0052': 'sample ',
    't0053': '𝑥',
    't0054': '𝑛𝑡',
    't0055': '−',
    't0056': '1',
    't0057': 'sample ',
    't0058': '𝑥',
    't0059': '𝑛𝑡',
    't0060': 'Stage 1: ',
    't0061': 'weight',
    't0062': '-',
    't0063': 'based',
    't0064': ' ',
    't0065': 'data augmentation',
    't0066': 'Stage 2:',
    't0067': 'p',
    't0068': 'erturbation on',
    't0069': 'high',
    't0070': '-',
    't0071': 'weight ',
    't0072': 'd',
    't0073': 'ata',
    't0074': 'Fine',
    't0075': '-',
    't0076': 'tune',
    't0077': 'Reference ',
    't0078': 'Model ',
    't0079': '𝝍',
    't0080': 'Reference Dataset',
    't0081': 'Sample ',
    't0082': '𝑥',
    't0083': '𝑗1',
    't0084': 'Sample ',
    't0085': '𝑥',
    't0086': '𝑗2',
    't0087': '.',
    't0088': '.',
    't0089': '.',
    't0090': 'Membership ',
    't0091': 'inference',
    't0092': 'T',
    't0093': 'arget ',
    't0094': 'M',
    't0095': 'odel ',
    't0096': '𝜽',
    't0097': 'Neighbor ',
    't0098': '𝑥',
    't0099': '𝑘𝑡',
    't0100': '−',
    't0101': '2',
    't0102': 'Neighbor ',
    't0103': '𝑥',
    't0104': '𝑘𝑡',
    't0105': '−',
    't0106': '1',
    't0107': 'Neighbor ',
    't0108': '𝑥',
    't0109': '𝑘𝑡',
    't0110': '𝑳',
    't0111': '𝜽',
    't0112': '𝒙',
    't0113': '−',
    't0114': '𝑳',
    't0115': '𝝍',
    't0116': '𝒙',
    't0117': '<',
    't0118': '𝜸',
    't0119': '√',
    't0120': '√',
    't0121': ' ',
    't0122': 'member',
    't0123': '×',
    't0124': '×',
    't0125': ' ',
    't0126': 'nonmember',
    't0127': 'Loss Attack',
    't0128': 'LiRAs',
    't0129': 'Neighbor ',
    't0130': 'Attack',
    't0131': '…',
    't0132': 'Samples',
    't0133': ' ',
    't0134': 'to',
    't0135': ' ',
    't0136': 'Test',
    't0137': '(weight',
    't0138': '-',
    't0139': 'based)',
    't0140': 'Sample ',
    't0141': '𝑥',
    't0142': '1',
    't0143': '.',
    't0144': '.',
    't0145': '.',
    't0146': 'Sample ',
    't0147': '𝑥',
    't0148': '𝑛',
    't0149': 'Base ',
    't0150': 'Model ',
    't0151': 'ζ',
    't0152': 'Perturbation ',
    't0153': 'M',
    't0154': 'odel',
    't0155': 'R',
    't0156': 'aw',
    't0157': ': ',
    't0158': 'British scientists said on Wednesday they had received',
    't0159': '.',
    't0160': '.',
    't0161': '𝑥',
    't0162': '𝑘𝑡',
    't0163': '−',
    't0164': '1',
    't0165': ': ',
    't0166': 'American',
    't0167': 'scientists said on ',
    't0168': 'Monday',
    't0169': 'they had received',
    't0170': '..',
    't0171': '𝑥',
    't0172': '𝑘𝑡',
    't0173': ': British ',
    't0174': 'reseachers',
    't0175': 'said on Wednesday they had received',
    't0176': ' ',
    't0177': '..',
    't0178': 'Perturbation Examples',
    't0179': 'Primary',
    't0180': ' ',
    't0181': 'Attack',
    't0182': 'Perturbation',
    't0183': '𝐷',
    't0184': '𝑟𝑎𝑤',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-66.36,734.68)', 'd': 'M66.36 419.32H544.92V734.68H66.36Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M24.43 92.19H670.12V517.22H24.43Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M14 90.99999H777.92V521H14Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M14 90.99999H778V521H14Z'})
    g6 = E(g1, 'mask', {'id': 'mask_5'})
    g7 = E(g6, 'g', {'transform': 'matrix(.18,0,0,.18,99.124507,8.964489)'})
    E(g7, 'image', {'id': 'image_6', 'width': '194', 'height': '194', 'xlink:href': IMG('img_0a815769da.png')})
    g8 = E(g1, 'mask', {'id': 'mask_8'})
    g9 = E(g8, 'g', {'transform': 'matrix(.17999999,0,0,.17999998,36.484506,161.78449)'})
    E(g9, 'image', {'id': 'image_9', 'width': '118', 'height': '109', 'xlink:href': IMG('img_f096b642e3.png')})
    g10 = E(g1, 'mask', {'id': 'mask_11'})
    g11 = E(g10, 'g', {'transform': 'matrix(.17999999,0,0,.17999999,267.0645,217.58449)'})
    E(g11, 'image', {'id': 'image_12', 'width': '200', 'height': '200', 'xlink:href': IMG('img_e698af1d48.png')})
    g12 = E(g1, 'mask', {'id': 'mask_14'})
    g13 = E(g12, 'g', {'transform': 'matrix(.18,0,0,.18,102.9045,221.36447)'})
    E(g13, 'image', {'id': 'image_15', 'width': '166', 'height': '166', 'xlink:href': IMG('img_ea1eb9d3e7.png')})
    g14 = E(g1, 'mask', {'id': 'mask_17'})
    g15 = E(g14, 'g', {'transform': 'matrix(.18,0,0,.18,43.5045,278.6045)'})
    E(g15, 'image', {'id': 'image_18', 'width': '176', 'height': '176', 'xlink:href': IMG('img_7c5ea832fd.png')})
    g16 = E(g1, 'clipPath', {'id': 'clip_20'})
    E(g16, 'path', {'transform': 'matrix(1,0,0,-1,-66.36,734.68)', 'd': 'M0 0H612V792H0Z'})
    g17 = E(root, 'g', {})
    g18 = E(g17, 'g', {'clip-path': 'url(#clip_1)'})
    g19 = E(g18, 'g', {'clip-path': 'url(#clip_2)'})
    g20 = E(g19, 'g', {'clip-path': 'url(#clip_3)'})
    E(g20, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M14 521H777.92V90.99999H14Z', 'fill': P['c01']})
    g21 = E(g19, 'g', {'clip-path': 'url(#clip_4)'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M14 521H778V90.99998H14Z', 'fill': P['c01']})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M30.64652 338.9061C30.64652 349.2873 39.05721 357.7029 49.43233 357.7029H643.651C654.0261 357.7029 662.4368 349.2873 662.4368 338.9061V263.7196C662.4368 253.3384 654.0261 244.9228 643.651 244.9228H49.43233C39.05721 244.9228 30.64652 253.3384 30.64652 263.7196Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,2.1693917,116.31729)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-dasharray': '50800,38100', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 299787.2C0 134219.3 134218.8 0 299786.1 0H9782395C9947962 0 10082181 134219.3 10082181 299787.2V1498925C10082181 1664493 9947962 1798712 9782395 1798712H299786.1C134218.8 1798712 0 1664493 0 1498925Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M56.41296 327.8709H125.1499V268.2193H56.41296Z', 'fill': P['c03']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,21.49422,138.6913)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H1096912V951375H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M30.64645 486.2028C30.64645 499.3609 41.30699 510.0277 54.45743 510.0277H638.6257C651.7761 510.0277 662.4367 499.3609 662.4367 486.2028V390.9074C662.4367 377.7493 651.7761 367.0825 638.6257 367.0825H54.45743C41.30699 367.0825 30.64645 377.7493 30.64645 390.9074Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,2.1693383,2.0737)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-dasharray': '50800,38100', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 379979.2C0 170122.5 170122.1 0 379978.3 0H9702203C9912059 0 10082181 170122.5 10082181 379979.2V1899830C10082181 2109687 9912059 2279809 9702203 2279809H379978.3C170122.1 2279809 0 2109687 0 1899830Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M210.6563 152.4953C210.6563 158.8377 215.7948 163.9792 222.1335 163.9792H514.8205C521.1592 163.9792 526.2977 158.8377 526.2977 152.4953V106.5613C526.2977 100.2189 521.1592 95.0774 514.8205 95.0774H222.1335C215.7948 95.0774 210.6563 100.2189 210.6563 106.5613Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,137.17673,261.61009)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 183155.3C0 82001.4 82001.12 0 183154.6 0H4853887C4955041 0 5037042 82001.4 5037042 183155.3V915748.8C5037042 1016903 4955041 1098904 4853887 1098904H183154.6C82001.12 1098904 0 1016903 0 915748.8Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M148.2828 428.2522H232.624V433.5078L243.1289 422.9967 232.624 412.4856V417.7411H148.2828Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,90.39661,59.463624)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 83820.83H1345926V0L1513565 167640 1345926 335280V251460.8H0Z'})
    x22 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 95.631 516.8193)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x22, 't0001', x='0 36.474996 56.783327 65.50832 88.31665 110.29165 123.14165 133.90831 156.71665 177.02498 198.99997 219.3083 232.99164 252.88332 265.7333 274.45829 297.26664', y='-2433', n=17)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M217.478 442.2228H219.6557V432.9059H217.478V433.282H218.8452V441.8466H217.478ZM163.811 442.2228H165.9888V441.8466H164.6216V433.282H165.9888V432.9059H163.811Z', 'fill-rule': 'evenodd'})
    x23 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 103.71473 496.65925)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x23, 't0002', x='0', y='-2433', n=1)
    x24 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 106.997478 496.65925)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x24, 't0003', x='0 21.1375 43.10833', y='-2433', n=3)
    x25 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 117.59205 496.65925)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x25, 't0004', x='0 33.158334 55.10833', y='-2433', n=3)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M213.6222 442.1993C214.5727 441.9485 215.3027 441.407 215.8121 440.5748 216.3216 439.7426 216.5763 438.7386 216.5763 437.5628 216.5763 436.3837 216.3224 435.3797 215.8146 434.5508 215.3068 433.7218 214.576 433.182 213.6222 432.9312L213.505 433.3074C214.2569 433.5582 214.816 434.0533 215.1822 434.7926 215.5484 435.532 215.7316 436.4717 215.7316 437.6116 215.7316 438.7125 215.5493 439.627 215.1847 440.3549 214.8201 441.0829 214.2553 441.5723 213.4903 441.8231ZM206.971 442.1993 207.1029 441.8231C206.3412 441.5723 205.7772 441.0829 205.411 440.3549 205.0448 439.627 204.8617 438.7125 204.8617 437.6116 204.8617 436.4717 205.0448 435.532 205.411 434.7926 205.7772 434.0533 206.3363 433.5582 207.0882 433.3074L206.971 432.9312C206.0173 433.182 205.2865 433.7218 204.7787 434.5508 204.2708 435.3797 204.0169 436.3837 204.0169 437.5628 204.0169 438.7386 204.2717 439.7426 204.7811 440.5748 205.2905 441.407 206.0205 441.9485 206.971 442.1993Z', 'fill-rule': 'evenodd'})
    x26 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 134.51047 496.65925)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x26, 't0005', x='0', y='-2433', n=1)
    x27 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 144.64246 498.27925)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x27, 't0006', x='0', y='-2433', n=1)
    x28 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 161.68253 489.81929)', 'font-size': '58.33333', 'font-family': F['f04']})
    S(x28, 't0007', x='0', y='-2433', n=1)
    x29 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 169.90448 489.81929)', 'font-size': '58.33333', 'font-family': F['f04']})
    S(x29, 't0008', x='0', y='-2433', n=1)
    x30 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 174.38108 489.81929)', 'font-size': '58.33333', 'font-family': F['f04']})
    S(x30, 't0009', x='0', y='-2433', n=1)
    x31 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 179.7738 491.97926)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x31, 't0010', x='0', y='-2433', n=1)
    x32 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 184.76969 489.81929)', 'font-size': '58.33333', 'font-family': F['f04']})
    S(x32, 't0011', x='0', y='-2433', n=1)
    x33 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 160.71277 529.77926)', 'font-size': '58.33333', 'font-family': F['f04']})
    S(x33, 't0012', x='0', y='-2433', n=1)
    x34 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 168.93473 529.77926)', 'font-size': '58.33333', 'font-family': F['f04']})
    S(x34, 't0013', x='0', y='-2433', n=1)
    x35 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 173.41126 529.77926)', 'font-size': '58.33333', 'font-family': F['f04']})
    S(x35, 't0014', x='0', y='-2433', n=1)
    x36 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 179.05176 531.9393)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x36, 't0015', x='0', y='-2433', n=1)
    x37 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 184.70417 529.77926)', 'font-size': '58.33333', 'font-family': F['f04']})
    S(x37, 't0016', x='0', y='-2433', n=1)
    x38 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 174.15174 496.47926)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x38, 't0017', x='0', y='-2433', n=1)
    x39 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 174.15174 507.09925)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x39, 't0018', x='0', y='-2433', n=1)
    x40 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 174.15174 516.8193)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x40, 't0019', x='0', y='-2433', n=1)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M299.731 427.3718H397.7508V432.6273L408.2558 422.1162 397.7508 411.6051V416.8607H299.731Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,203.98276,60.124025)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 83820H1564212V0L1731852 167640 1564212 335280V251460H0Z'})
    x41 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 213.42038 517.8993)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x41, 't0020', x='0 27.35833 47.258329 60.11666 80.01666 90.79166 110.69166 132.67499 155.49166 189.0583 209.37496 231.35828 244.21662 264.1166 276.97496 285.6666 308.48326', y='-2433', n=17)
    x42 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 207.37305 492.51927)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x42, 't0021', x='0', y='-2433', n=1)
    x43 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 207.90427 501.51927)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x43, 't0022', x='0', y='-2433', n=1)
    x44 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 209.94855 501.51927)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x44, 't0023', x='0', y='-2433', n=1)
    x45 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 213.7537 501.51927)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x45, 't0024', x='0', y='-2433', n=1)
    x46 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 210.59616 481.71925)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x46, 't0025', x='0', y='-2433', n=1)
    x47 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 217.34387 492.33927)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x47, 't0026', x='0', y='-2433', n=1)
    x48 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 219.88059 492.33927)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x48, 't0027', x='0 25.28333 48.06666', y='-2433', n=3)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M391.6329 448.0285C392.5835 447.7777 393.3134 447.2362 393.8229 446.4041 394.3323 445.5719 394.587 444.5679 394.587 443.392 394.587 442.213 394.3331 441.209 393.8253 440.38 393.3175 439.5511 392.5867 439.0112 391.6329 438.7604L391.5158 439.1366C392.2677 439.3874 392.8268 439.8825 393.193 440.6219 393.5592 441.3612 393.7423 442.3009 393.7423 443.4409 393.7423 444.5418 393.56 445.4562 393.1954 446.1842 392.8309 446.9122 392.2661 447.4015 391.5011 447.6523ZM342.3331 448.0285 342.4649 447.6523C341.7032 447.4015 341.1393 446.9122 340.773 446.1842 340.4068 445.4562 340.2237 444.5418 340.2237 443.4409 340.2237 442.3009 340.4068 441.3612 340.773 440.6219 341.1393 439.8825 341.6983 439.3874 342.4503 439.1366L342.3331 438.7604C341.3793 439.0112 340.6485 439.5511 340.1407 440.38 339.6329 441.209 339.379 442.213 339.379 443.392 339.379 444.5679 339.6337 445.5719 340.1432 446.4041 340.6526 447.2362 341.3826 447.7777 342.3331 448.0285Z', 'fill-rule': 'evenodd'})
    x49 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 236.03199 492.33927)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x49, 't0028', x='0', y='-2433', n=1)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M362.1911 448.0285C363.1416 447.7777 363.8716 447.2362 364.381 446.4041 364.8905 445.5719 365.1452 444.5679 365.1452 443.392 365.1452 442.213 364.8913 441.209 364.3835 440.38 363.8757 439.5511 363.1449 439.0112 362.1911 438.7604L362.0739 439.1366C362.8259 439.3874 363.3849 439.8825 363.7512 440.6219 364.1174 441.3612 364.3005 442.3009 364.3005 443.4409 364.3005 444.5418 364.1182 445.4562 363.7536 446.1842 363.389 446.9122 362.8242 447.4015 362.0593 447.6523ZM353.6379 448.0285 353.7697 447.6523C353.008 447.4015 352.4441 446.9122 352.0778 446.1842 351.7116 445.4562 351.5285 444.5418 351.5285 443.4409 351.5285 442.3009 351.7116 441.3612 352.0778 440.6219 352.4441 439.8825 353.0031 439.3874 353.7551 439.1366L353.6379 438.7604C352.6841 439.0112 351.9533 439.5511 351.4455 440.38 350.9377 441.209 350.6838 442.213 350.6838 443.392 350.6838 444.5679 350.9385 445.5719 351.448 446.4041 351.9574 447.2362 352.6874 447.7777 353.6379 448.0285Z', 'fill-rule': 'evenodd'})
    x50 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 244.51065 492.33927)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x50, 't0029', x='0', y='-2433', n=1)
    x51 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 248.24707 493.77925)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x51, 't0030', x='0', y='-2433', n=1)
    x52 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 253.56226 492.33927)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x52, 't0031', x='0', y='-2433', n=1)
    x53 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 257.21806 492.33927)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x53, 't0032', x='0', y='-2433', n=1)
    x54 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 260.95457 493.77925)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x54, 't0033', x='0', y='-2433', n=1)
    x55 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 263.8941 492.33927)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x55, 't0034', x='0', y='-2433', n=1)
    x56 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 266.58009 492.33927)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x56, 't0035', x='0', y='-2433', n=1)
    x57 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 275.64363 492.33927)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x57, 't0036', x='0', y='-2433', n=1)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M417.4899 483.4695C417.4899 495.2896 427.0663 504.8716 438.8795 504.8716H524.578C536.3911 504.8716 545.9676 495.2896 545.9676 483.4695V397.8635C545.9676 386.0435 536.3911 376.4614 524.578 376.4614H438.8795C427.0663 376.4614 417.4899 386.0435 417.4899 397.8635Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,292.30195,5.9407656)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 341338.2C0 152822.3 152822.3 0 341338.1 0H1708924C1897440 0 2050262 152822.3 2050262 341338.2V1706655C2050262 1895171 1897440 2047993 1708924 2047993H341338.1C152822.3 2047993 0 1895171 0 1706655Z'})
    x58 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 302.10069 453.09925)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x58, 't0037', x='0 31.088747 58.00666 85.79541 126.829998 151.68541 178.60334 195.16292 220.01834 247.80709 260.65415 293.8054 317.83583 334.3954', y='-2433', n=14)
    x59 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 319.87049 472.35926)', 'font-size': '45.83333', 'font-family': F['f06']})
    S(x59, 't0038', x='0 24.039582 47.25416 86.23541 112.74999 123.13124 147.17082', y='-2433', n=7)
    x60 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 348.66969 472.35926)', 'font-size': '45.83333', 'font-family': F['f07']})
    S(x60, 't0039', x='0', y='-2433', n=1)
    x61 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 352.8717 474.15925)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x61, 't0040', x='0 19.48', y='-2433', n=2)
    x62 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 320.24073 484.05928)', 'font-size': '45.83333', 'font-family': F['f06']})
    S(x62, 't0041', x='0 24.039582 47.25416 86.23541 112.74999 123.13124 147.17082', y='-2433', n=7)
    x63 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 349.0399 484.05928)', 'font-size': '45.83333', 'font-family': F['f07']})
    S(x63, 't0042', x='0', y='-2433', n=1)
    x64 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 353.2419 485.85926)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x64, 't0043', x='0 19.48', y='-2433', n=2)
    x65 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 317.6817 516.27926)', 'font-size': '45.83333', 'font-family': F['f06']})
    S(x65, 't0044', x='0 19.066666 42.258329 81.21666 107.75416 118.11249 142.17499', y='-2433', n=7)
    x66 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 345.5857 516.27926)', 'font-size': '45.83333', 'font-family': F['f07']})
    S(x66, 't0045', x='0', y='-2433', n=1)
    x67 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 349.98167 517.8993)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x67, 't0046', x='0 21.966666', y='-2433', n=2)
    x68 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 356.786 517.8993)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x68, 't0047', x='0', y='-2433', n=1)
    x69 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 361.18803 517.8993)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x69, 't0048', x='0', y='-2433', n=1)
    x70 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 339.90235 490.89927)', 'font-size': '33.33333', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x70, 't0049', x='0', y='-2433', n=1)
    x71 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 339.90235 498.45927)', 'font-size': '33.33333', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x71, 't0050', x='0', y='-2433', n=1)
    x72 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 339.90235 505.11927)', 'font-size': '33.33333', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x72, 't0051', x='0', y='-2433', n=1)
    x73 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 317.00883 525.8193)', 'font-size': '45.83333', 'font-family': F['f06']})
    S(x73, 't0052', x='0 19.066666 42.258329 81.21666 107.75416 118.11249 142.17499', y='-2433', n=7)
    x74 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 344.91273 525.8193)', 'font-size': '45.83333', 'font-family': F['f07']})
    S(x74, 't0053', x='0', y='-2433', n=1)
    x75 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 349.30876 527.61929)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x75, 't0054', x='0 21.966666', y='-2433', n=2)
    x76 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 356.11308 527.61929)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x76, 't0055', x='0', y='-2433', n=1)
    x77 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 360.51506 527.61929)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x77, 't0056', x='0', y='-2433', n=1)
    x78 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 321.0017 536.2593)', 'font-size': '45.83333', 'font-family': F['f06']})
    S(x78, 't0057', x='0 19.066666 42.258329 81.21666 107.75416 118.11249 142.17499', y='-2433', n=7)
    x79 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 348.90565 536.2593)', 'font-size': '45.83333', 'font-family': F['f07']})
    S(x79, 't0058', x='0', y='-2433', n=1)
    x80 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 353.30165 537.8793)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x80, 't0059', x='0 21.966666', y='-2433', n=2)
    x81 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 412.31318 485.13926)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x81, 't0060', x='0 25.28625 41.864164 65.91291 93.674167 118.54791 131.41333 157.11209 168.28166', y='-2433', n=9)
    x82 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 402.42897 495.57926)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x82, 't0061', x='0 35.232084 60.10583 72.14625 99.90749 126.84374', y='-2433', n=6)
    x83 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 428.2438 495.57926)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x83, 't0062', x='0', y='-2433', n=1)
    x84 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 432.4219 495.57926)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x84, 't0063', x='0 27.770417 51.82833 71.715419 96.59833', y='-2433', n=5)
    x85 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 391.38679 505.47926)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x85, 't0064', x='0', y='-2433', n=1)
    x86 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 393.69966 505.47926)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x86, 't0065', x='0 27.770417 51.82833 68.41541 92.47333 105.34791 129.40583 156.35123 184.12165 225.13788 250.0208 276.96623 293.55329 317.6112 334.19828 346.20204 373.97245', y='-2433', n=17)
    x87 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 409.3942 588.4592)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x87, 't0066', x='0 25.28625 41.864164 65.91291 93.674167 118.54791 131.41333 157.11209', y='-2433', n=8)
    x88 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 394.58573 599.0792)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x88, 't0067', x='0', y='-2433', n=1)
    x89 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 399.58454 599.0792)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x89, 't0068', x='0 24.869166 41.854997 58.42833 85.36 102.34583 130.1025 154.14665 170.71999 182.75583 210.5125 237.44417 250.30501 278.06166', y='-2433', n=14)
    x90 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 392.79505 608.79928)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x90, 't0069', x='0 26.940833 38.94 66.70583', y='-2433', n=4)
    x91 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 409.6568 608.79928)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x91, 't0070', x='0', y='-2433', n=1)
    x92 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 413.8349 608.79928)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x92, 't0071', x='0 35.232084 60.10583 72.14625 99.90749 126.84374 143.42166', y='-2433', n=7)
    x93 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 441.96263 608.79928)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x93, 't0072', x='0', y='-2433', n=1)
    x94 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 446.96144 608.79928)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x94, 't0073', x='0 24.039582 40.60833', y='-2433', n=3)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M185.7327 332.13C185.7327 341.2082 193.0878 348.5676 202.1607 348.5676H272.4042C281.4772 348.5676 288.8323 341.2082 288.8323 332.13V266.3814C288.8323 257.3031 281.4772 249.9437 272.4042 249.9437H202.1607C193.0878 249.9437 185.7327 257.3031 185.7327 266.3814Z', 'fill': P['c12'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,118.48403,123.16879)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 262161.1C0 117373.5 117373.4 0 262160.8 0H1383114C1527902 0 1645275 117373.5 1645275 262161.1V1310775C1645275 1455562 1527902 1572936 1383114 1572936H262160.8C117373.4 1572936 0 1455562 0 1310775Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M337.1285 188.5911V194.3641H227.4643V205.9102H337.1285V211.6832L348.6677 200.1372Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(0,-.000047024999,.000046998,0,149.78272,243.15116)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 1750033H92072.72V0H276220.3V1750033H368293L184147.6 1934178Z'})
    x95 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 178.75217 666.21926)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x95, 't0074', x='0 19.066666 27.75833 49.74166', y='-2433', n=4)
    x96 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 191.36115 666.21926)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x96, 't0075', x='0', y='-2433', n=1)
    x97 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 194.94239 666.21926)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x97, 't0076', x='0 12.849998 34.824998 56.79999', y='-2433', n=4)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M364.489 238.834H451.324L461.5365 228.6156V177.5247H354.2765V228.6156Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,244.89188,205.46898)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M162971.5 0H1548695L1711667 162971.6V977811H0V162971.6Z'})
    x98 = E(g21, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 248.89359 654.8793)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x98, 't0077', x='0 29.012497 53.899995 70.079158 94.96665 111.97082 136.8583 163.8083 185.76247 210.64997', y='-2433', n=10)
    x99 = E(g21, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 289.10798 654.8793)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x99, 't0078', x='0 43.106248 70.85832 98.610408 123.47499 135.50624', y='-2433', n=6)
    x100 = E(g21, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 315.81819 654.8793)', 'font-size': '45.83333', 'font-family': F['f07']})
    S(x100, 't0079', x='0', y='-2433', n=1)
    x101 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 122.78161 570.27926)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x101, 't0080', x='0 29.012497 53.899995 70.079158 94.96665 111.97082 136.8583 163.8083 185.76247 210.64997 223.48329 256.62083 280.63749 297.22917 321.24583 341.13749 366.025', y='-2433', n=17)
    x102 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 140.84619 579.09927)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x102, 't0081', x='0 20.30833 40.199998 73.75833 96.566669 105.291667 125.59999', y='-2433', n=7)
    x103 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 165.39264 579.09927)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x103, 't0082', x='0', y='-2433', n=1)
    x104 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 168.49042 580.53927)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x104, 't0083', x='0 13.679169', y='-2433', n=2)
    x105 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 140.84619 588.09927)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x105, 't0084', x='0 20.30833 40.199998 73.75833 96.566669 105.291667 125.59999', y='-2433', n=7)
    x106 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 165.39264 588.09927)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x106, 't0085', x='0', y='-2433', n=1)
    x107 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 168.49042 589.53927)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x107, 't0086', x='0 13.679169', y='-2433', n=2)
    x108 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 156.14902 591.8793)', 'font-size': '33.33333', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x108, 't0087', x='0', y='-2433', n=1)
    x109 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 156.14902 599.4392)', 'font-size': '33.33333', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x109, 't0088', x='0', y='-2433', n=1)
    x110 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 156.14902 606.09927)', 'font-size': '33.33333', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x110, 't0089', x='0', y='-2433', n=1)
    x111 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 385.9776 694.29928)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x111, 't0090', x='0 43.106248 67.97083 109.01459 136.76668 161.63126 178.6125 198.52709 225.45417 237.48542 265.2375', y='-2433', n=11)
    x112 = E(g21, 'text', {'fill': P['c11'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 436.04048 694.29928)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x112, 't0091', x='0 12.022082 38.98583 55.13291 79.98833 96.96041 121.81583 148.77957 170.7475', y='-2433', n=9)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M66.55849 159.0601H146.4342L156.7612 148.7271V97.0627H56.23143V148.7271Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,21.358075,265.2994)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M164800.4 0H1439466L1604266 164800.5V988787H0V164800.5Z'})
    x113 = E(g21, 'text', {'fill': P['c16'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 30.153237 713.3793)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x113, 't0092', x='0', y='-2433', n=1)
    x114 = E(g21, 'text', {'fill': P['c16'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 34.77902 713.3793)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x114, 't0093', x='0 24.039582 41.02083 68.77291 93.63749 110.20624', y='-2433', n=6)
    x115 = E(g21, 'text', {'fill': P['c16'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 56.93798 713.3793)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x115, 't0094', x='0', y='-2433', n=1)
    x116 = E(g21, 'text', {'fill': P['c16'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 64.697399 713.3793)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x116, 't0095', x='0 27.770413 55.540826 80.42374 92.42748', y='-2433', n=5)
    x117 = E(g21, 'text', {'fill': P['c16'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 83.64817 713.3793)', 'font-size': '45.83333', 'font-family': F['f07']})
    S(x117, 't0096', x='0', y='-2433', n=1)
    x118 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 133.63254 612.21926)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x118, 't0097', x='0 29.016665 49.324998 58.049997 80.85832 102.83332 125.64165 148.44998 162.13332', y='-2433', n=9)
    x119 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 164.74463 612.21926)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x119, 't0098', x='0', y='-2433', n=1)
    x120 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 168.48105 613.6593)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x120, 't0099', x='0 17.409586', y='-2433', n=2)
    x121 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 174.06781 613.6593)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x121, 't0100', x='0', y='-2433', n=1)
    x122 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 177.87284 613.6593)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x122, 't0101', x='0', y='-2433', n=1)
    x123 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 133.63254 620.49929)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x123, 't0102', x='0 29.016665 49.324998 58.049997 80.85832 102.83332 125.64165 148.44998 162.13332', y='-2433', n=9)
    x124 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 164.74463 620.49929)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x124, 't0103', x='0', y='-2433', n=1)
    x125 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 168.48105 621.9392)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x125, 't0104', x='0 17.409586', y='-2433', n=2)
    x126 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 174.06781 621.9392)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x126, 't0105', x='0', y='-2433', n=1)
    x127 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 177.87284 621.9392)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x127, 't0106', x='0', y='-2433', n=1)
    x128 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 137.06452 629.49929)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x128, 't0107', x='0 29.016665 49.324998 58.049997 80.85832 102.83332 125.64165 148.44998 162.13332', y='-2433', n=9)
    x129 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 168.17664 629.49929)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x129, 't0108', x='0', y='-2433', n=1)
    x130 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 171.91306 630.9392)', 'font-size': '29.16667', 'font-family': F['f03']})
    S(x130, 't0109', x='0 17.409586', y='-2433', n=2)
    x131 = E(g21, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 148.17182 730.29928)', 'font-size': '66.66666', 'font-family': F['f10']})
    S(x131, 't0110', x='0', y='-2433', n=1)
    x132 = E(g21, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 154.96125 732.8193)', 'font-size': '50', 'font-family': F['f11']})
    S(x132, 't0111', x='0', y='-2433', n=1)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M258.5569 135.2464C260.0777 134.8451 261.2457 133.9787 262.0608 132.6472 262.8759 131.3157 263.2834 129.7093 263.2834 127.828 263.2834 125.9415 262.8772 124.3351 262.0647 123.0088 261.2522 121.6825 260.0829 120.8187 258.5569 120.4175L258.3694 121.0194C259.5725 121.4207 260.467 122.2128 261.053 123.3958 261.6389 124.5787 261.9319 126.0822 261.9319 127.9062 261.9319 129.6676 261.6402 131.1307 261.0569 132.2955 260.4735 133.4602 259.5699 134.2432 258.3459 134.6445ZM248.4244 135.2464 248.6353 134.6445C247.4165 134.2432 246.5142 133.4602 245.9283 132.2955 245.3423 131.1307 245.0494 129.6676 245.0494 127.9062 245.0494 126.0822 245.3423 124.5787 245.9283 123.3958 246.5142 122.2128 247.4087 121.4207 248.6119 121.0194L248.4244 120.4175C246.8983 120.8187 245.729 121.6825 244.9165 123.0088 244.104 124.3351 243.6978 125.9415 243.6978 127.828 243.6978 129.7093 244.1053 131.3157 244.9205 132.6472 245.7356 133.9787 246.9035 134.8451 248.4244 135.2464Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    x133 = E(g21, 'text', {'fill': P['c15'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 165.85727 730.29928)', 'font-size': '66.66666', 'font-family': F['f10']})
    S(x133, 't0112', x='0', y='-2433', n=1)
    x134 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 180.32849 730.29928)', 'font-size': '66.66666', 'font-family': F['f10']})
    S(x134, 't0113', x='0', y='-2433', n=1)
    x135 = E(g21, 'text', {'fill': P['c13'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 191.9347 730.29928)', 'font-size': '66.66666', 'font-family': F['f10']})
    S(x135, 't0114', x='0', y='-2433', n=1)
    x136 = E(g21, 'text', {'fill': P['c13'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 198.72415 732.8193)', 'font-size': '50', 'font-family': F['f11']})
    S(x136, 't0115', x='0', y='-2433', n=1)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M318.698 135.2464C320.2188 134.8451 321.3868 133.9787 322.2019 132.6472 323.017 131.3157 323.4245 129.7093 323.4245 127.828 323.4245 125.9415 323.0183 124.3351 322.2058 123.0088 321.3933 121.6825 320.224 120.8187 318.698 120.4175L318.5105 121.0194C319.7136 121.4207 320.6081 122.2128 321.1941 123.3958 321.78 124.5787 322.073 126.0822 322.073 127.9062 322.073 129.6676 321.7813 131.1307 321.198 132.2955 320.6146 133.4602 319.711 134.2432 318.487 134.6445ZM308.5655 135.2464 308.7764 134.6445C307.5577 134.2432 306.6553 133.4602 306.0694 132.2955 305.4834 131.1307 305.1905 129.6676 305.1905 127.9062 305.1905 126.0822 305.4834 124.5787 306.0694 123.3958 306.6553 122.2128 307.5499 121.4207 308.753 121.0194L308.5655 120.4175C307.0394 120.8187 305.8702 121.6825 305.0577 123.0088 304.2452 124.3351 303.8389 125.9415 303.8389 127.828 303.8389 129.7093 304.2465 131.3157 305.0616 132.6472 305.8767 133.9787 307.0446 134.8451 308.5655 135.2464Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    x137 = E(g21, 'text', {'fill': P['c13'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 210.96308 730.29928)', 'font-size': '66.66666', 'font-family': F['f10']})
    S(x137, 't0116', x='0', y='-2433', n=1)
    x138 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 226.0968 730.29928)', 'font-size': '66.66666', 'font-family': F['f10']})
    S(x138, 't0117', x='0', y='-2433', n=1)
    x139 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 238.3656 730.29928)', 'font-size': '66.66666', 'font-family': F['f10']})
    S(x139, 't0118', x='0', y='-2433', n=1)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M358.101 127.685 396.4653 140.9352 396.2056 141.6879 357.8414 128.4377ZM396.3622 138.7936 400.0969 142.6107 394.8042 143.3099Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M358.0973 128.439 394.8435 116.1551 394.5913 115.3999 357.8451 127.6837ZM394.7191 118.2956 398.4915 114.5159 393.206 113.7641Z'})
    x140 = E(g21, 'text', {'fill': P['c17'], 'xml:space': 'preserve', 'transform': 'matrix(.18179108 0 -0 .17833023 283.5547 720.03927)', 'font-size': '66.00983', 'font-family': F['f12']})
    S(x140, 't0119', x='0', y='-2458.1175', n=1)
    x141 = E(g21, 'text', {'fill': P['c17'], 'xml:space': 'preserve', 'transform': 'matrix(.18179108 0 -0 .17833023 283.5547 720.03927)', 'font-size': '66.00983', 'font-family': F['f12']})
    S(x141, 't0120', x='0', y='-2458.1175', n=1)
    x142 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 295.71595 720.03927)', 'font-size': '66.66666', 'font-family': F['f13']})
    S(x142, 't0121', x='0', y='-2433', n=1)
    x143 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 298.99879 720.03927)', 'font-size': '66.66666', 'font-family': F['f14'], 'font-weight': 'bold'})
    S(x143, 't0122', x='0 58.859998 94.119998 152.98 192.77333 228.03333', y='-2433', n=6)
    x144 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.18179108 0 -0 .17833023 282.35057 741.09927)', 'font-size': '66.00983', 'font-family': F['f12']})
    S(x144, 't0123', x='0', y='-2458.1175', n=1)
    x145 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.18179108 0 -0 .17833023 282.35057 741.09927)', 'font-size': '66.00983', 'font-family': F['f12']})
    S(x145, 't0124', x='0', y='-2458.1175', n=1)
    x146 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 294.51197 741.09927)', 'font-size': '66.66666', 'font-family': F['f14'], 'font-weight': 'bold'})
    S(x146, 't0125', x='0', y='-2433', n=1)
    x147 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 297.7947 741.09927)', 'font-size': '66.66666', 'font-family': F['f14'], 'font-weight': 'bold'})
    S(x147, 't0126', x='0 38.54666 78.35999 116.906658 175.78665 210.99997 269.87998 309.6933 344.90663', y='-2433', n=9)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M156.7612 128.6586 218.4961 128.6585V127.4641L156.7612 127.4642ZM217.7003 130.4502 222.4753 128.0613 217.7003 125.6724Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M408.5009 177.4691 408.4107 176.5038 408.1316 175.4964 407.6812 174.5094 407.0711 173.5443 406.3106 172.6006 405.4073 171.6771 404.3672 170.7728 403.1958 169.8874 401.8982 169.021 400.4795 168.1742 398.9447 167.3479 397.2988 166.5433 395.5469 165.7618 393.694 165.0047 391.7454 164.2735 389.7028 163.5688 385.3772 162.252 380.7484 161.0642 375.8625 160.0205 370.762 159.1347 365.4893 158.421 360.0871 157.8935 354.598 157.5665 349.0771 157.4545 343.5679 157.3428 343.5912 157.3437 338.1251 157.0181 338.1476 157.0198 332.7677 156.4945 332.7897 156.4971 327.5391 155.7863 327.5611 155.7897 322.4829 154.9078 322.5054 154.9122 317.6427 153.8734 317.6663 153.879 313.0621 152.6976 313.0876 152.7047 308.7851 151.395 308.8059 151.4017 306.7813 150.7032 306.7963 150.7086 304.8632 149.9833 304.8793 149.9896 303.0432 149.2393 303.0606 149.2467 301.3268 148.4733 301.3458 148.4822 299.7198 147.6873 299.7406 147.698 298.2277 146.8835 298.2507 146.8966 296.8563 146.0643 296.8818 146.0804 295.6114 145.2321 295.6398 145.2524 294.4987 144.3898 294.5304 144.4155 293.5239 143.5404 293.559 143.5735 292.6925 142.6877 292.7993 142.8373 292.3566 141.9559 291.29 142.4923 291.7744 143.4568 292.7227 144.4262 293.7628 145.3305 294.9342 146.216 296.2318 147.0824 297.6504 147.9291 299.1853 148.7554 300.8312 149.56 302.5831 150.3415 304.436 151.0986 306.3846 151.8298 308.4271 152.5345 312.7528 153.8513 317.3816 155.039 322.2674 156.0827 327.368 156.9685 332.6407 157.6822 338.0429 158.2097 343.532 158.5367 349.0529 158.6487 354.5621 158.7604 354.5387 158.7595 360.0049 159.0852 359.9824 159.0834 365.3623 159.6087 365.3402 159.6062 370.5909 160.3169 370.5688 160.3135 375.6471 161.1954 375.6245 161.191 380.4873 162.2298 380.4636 162.2243 385.0678 163.4057 385.0424 163.3985 389.3449 164.7083 389.324 164.7016 391.3487 165.4001 391.3337 165.3947 393.2668 166.12 393.2507 166.1137 395.0868 166.864 395.0694 166.8566 396.8031 167.63 396.7842 167.6212 398.4102 168.416 398.3894 168.4053 399.9023 169.2198 399.8793 169.2067 401.2737 170.039 401.2481 170.0229 402.5186 170.8712 402.4901 170.851 403.6313 171.7136 403.5996 171.6878 404.6061 172.5629 404.571 172.5298 405.4374 173.4156 405.3994 173.3727 406.1203 174.2674 406.0806 174.2118 406.6507 175.1136 406.6121 175.0424 407.0261 175.9495 406.9938 175.861 407.2461 176.7717 407.227 176.6678 407.3123 177.5803ZM294.3293 141.9927 290.2234 138.5786 289.9572 143.9137Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M162.2862 492.8276C162.2862 496.8601 165.5532 500.129 169.5833 500.129H245.508C249.5381 500.129 252.8052 496.8601 252.8052 492.8276V463.623C252.8052 459.5905 249.5381 456.3215 245.508 456.3215H169.5833C165.5532 456.3215 162.2862 459.5905 162.2862 463.623Z', 'fill': P['c18'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,100.89915,9.497742)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 116449C0 52135.98 52135.93 0 116448.9 0H1328064C1392377 0 1444513 52135.98 1444513 116449V582229C1444513 646542 1392377 698678 1328064 698678H116448.9C52135.93 698678 0 646542 0 582229Z'})
    g148 = E(g21, 'g', {'mask': 'url(#mask_5)'})
    g149 = E(g148, 'g', {'transform': 'matrix(.18,0,0,.18,99.124507,8.964489)'})
    E(g149, 'image', {'id': 'image_7', 'width': '194', 'height': '194', 'xlink:href': IMG('img_5742be67ed.jpg')})
    x150 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 135.83213 461.37928)', 'font-size': '25', 'font-family': F['f15']})
    S(x150, 't0127', x='0 12.435 27.77 38.555 49.34 56.800004 73.785 82.07001 90.35501 103.61501 115.62501', y='-2433', n=11)
    x151 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 141.83664 467.31929)', 'font-size': '25', 'font-family': F['f15']})
    S(x151, 't0128', x='0 12.435 18.245 33.58 50.565004', y='-2433', n=5)
    x152 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 130.49604 472.53926)', 'font-size': '25', 'font-family': F['f15']})
    S(x152, 't0129', x='0 19.4825 33.165 38.9725 54.305 68.8125 84.145 99.47749 108.60999', y='-2433', n=9)
    x153 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 151.38669 472.53926)', 'font-size': '25', 'font-family': F['f15']})
    S(x153, 't0130', x='0 16.995 25.29 33.585 46.855005 58.875', y='-2433', n=6)
    x154 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 144.93262 479.19926)', 'font-size': '25', 'font-family': F['f16'], 'font-weight': 'bold'})
    S(x154, 't0131', x='0', y='-2433', n=1)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M48.80405 472.5191C48.80405 481.3048 55.92211 488.427 64.70268 488.427H128.295C137.0756 488.427 144.1936 481.3048 144.1936 472.5191V403.5955C144.1936 394.8098 137.0756 387.6876 128.295 387.6876H64.70268C55.92211 387.6876 48.80405 394.8098 48.80405 403.5955Z', 'fill': P['c09'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,15.78754,18.274231)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 253712.1C0 113590.8 113590.8 0 253712.2 0H1268526C1408647 0 1522238 113590.8 1522238 253712.1V1352964C1522238 1493085 1408647 1606676 1268526 1606676H253712.2C113590.8 1606676 0 1493085 0 1352964Z'})
    x155 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 22.040627 466.41926)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x155, 't0132', x='0 25.28625 49.334997 90.38791 118.14916 130.18959 155.06334', y='-2433', n=7)
    x156 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 53.525774 466.41926)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x156, 't0133', x='0', y='-2433', n=1)
    x157 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 55.8387 466.41926)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x157, 't0134', x='0 16.577916', y='-2433', n=2)
    x158 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 63.821855 466.41926)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x158, 't0135', x='0', y='-2433', n=1)
    x159 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 66.13477 466.41926)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x159, 't0136', x='0 25.69875 50.5725 70.45042', y='-2433', n=4)
    x160 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 318.14665 461.55928)', 'font-size': '33.33333', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x160, 't0137', x='0 11.189999 36.479997 54.30333 62.99333 82.88332 102.37332', y='-2433', n=7)
    x161 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 338.73887 461.55928)', 'font-size': '33.33333', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x161, 't0138', x='0', y='-2433', n=1)
    x162 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 341.72319 461.55928)', 'font-size': '33.33333', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x162, 't0139', x='0 19.896666 37.29333 51.39 69.22 89.11667', y='-2433', n=6)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M126.4803 294.7555H175.4177V300.011L185.9227 289.4999 175.4177 278.9888V284.2444H126.4803Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,74.04473,159.58625)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 83820.26H780949.9V0L948589 167640.5 780949.9 335280V251459.7H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M482.9432 375.6732 482.7316 374.9355 482.0798 374.1684 481.1305 373.4903 479.8914 372.8514 478.361 372.2324 476.5426 371.6264 474.4428 371.0313 472.0702 370.4467 469.4343 369.8729 466.5452 369.3108 463.4135 368.7612 460.0497 368.2252 456.4647 367.7039 452.6693 367.1984 448.6745 366.7098 444.4913 366.2393 440.1307 365.7881 435.6036 365.3573 430.9212 364.9482 426.0946 364.5619 421.1347 364.1997 416.0527 363.8627 410.8596 363.5521 405.5656 363.269 394.7249 362.7906 383.6165 362.4371 372.3301 362.2179 360.9585 362.1427 349.5906 362.0675 349.5983 362.0676 338.3194 361.8486 338.3268 361.8488 327.2257 361.4954 327.233 361.4957 316.3988 361.0177 316.4043 361.0179 311.115 360.7351 311.1188 360.7354 305.9295 360.425 305.9334 360.4252 300.8553 360.0885 300.8593 360.0887 295.9034 359.7268 295.9076 359.7271 291.0851 359.3412 291.0895 359.3416 286.4115 358.9329 286.4161 358.9333 281.8938 358.503 281.8987 358.5035 277.5431 358.0528 277.5484 358.0534 273.3707 357.5835 273.3765 357.5842 269.3877 357.0963 269.394 357.0971 265.6054 356.5925 265.6125 356.5935 262.035 356.0733 262.043 356.0745 258.6879 355.5399 258.6971 355.5414 255.5754 354.9936 255.5862 354.9956 252.7091 354.4358 252.722 354.4385 250.1006 353.8679 250.1164 353.8716 247.7617 353.2914 247.7816 353.2967 245.7048 352.7081 245.7308 352.7161 243.943 352.1203 244.0684 352.1791 243.0281 351.535 242.4 352.5507 243.4996 353.2315 245.3664 353.8537 247.4662 354.4487 249.8389 355.0333 252.4748 355.6071 255.3638 356.1692 258.4955 356.7187 261.8593 357.2547 265.4443 357.776 269.2397 358.2816 273.2345 358.7702 277.4177 359.2406 281.7784 359.6918 286.3054 360.1226 290.9878 360.5317 295.8145 360.9179 300.7743 361.2802 305.8564 361.6172 311.0494 361.9278 316.3434 362.2108 327.1841 362.6892 338.2925 363.0427 349.5789 363.2619 360.9506 363.3371 372.3184 363.4122 372.3108 363.4121 383.5897 363.6312 383.5823 363.631 394.6833 363.9844 394.676 363.9841 405.5103 364.4622 405.5047 364.4619 410.794 364.7447 410.7903 364.7445 415.9795 365.0549 415.9757 365.0546 421.0537 365.3914 421.0498 365.3911 426.0056 365.7531 426.0015 365.7527 430.8239 366.1387 430.8196 366.1383 435.4975 366.547 435.4929 366.5466 440.0152 366.9769 440.0103 366.9764 444.3659 367.4271 444.3606 367.4265 448.5383 367.8964 448.5326 367.8957 452.5213 368.3836 452.515 368.3828 456.3036 368.8874 456.2966 368.8865 459.874 369.4067 459.866 369.4055 463.2211 369.9401 463.2119 369.9385 466.3336 370.4864 466.3228 370.4844 469.1999 371.0442 469.187 371.0415 471.8085 371.6121 471.7926 371.6084 474.1474 372.1886 474.1274 372.1833 476.2042 372.7719 476.1783 372.7639 477.9661 373.3597 477.931 373.3467 479.4187 373.9485 479.369 373.9257 480.5454 374.5323 480.472 374.4874 481.326 375.0976 481.2182 374.9984 481.7387 375.611 481.6197 375.3888 481.7957 376.0026ZM244.7885 350.6172 239.5396 349.6422 241.9094 354.4288Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M162.2605 478.822 159.5697 478.7056 156.8765 478.3632 154.2279 477.8114 151.6442 477.0651 149.1458 476.1393 146.753 475.0487 144.4861 473.8075 142.3656 472.4301 140.4118 470.9303 138.6456 469.3218 137.0877 467.6175 135.7598 465.8306 134.684 463.9734 133.8841 462.059 133.385 460.1015 133.2141 458.1315 133.299 456.185 133.5448 454.2686 133.9409 452.3846 134.4763 450.5472 135.1405 448.7707 135.923 447.0691 136.8136 445.4568 137.8024 443.9481 138.8797 442.5572 140.0361 441.2987 141.2626 440.1874 142.5795 439.2174 144.0843 438.5785 144.5506 439.678 143.1103 440.2896 143.2309 440.2208 141.9946 441.1314 142.0414 441.0932 140.8576 442.1657 140.8963 442.1272 139.7754 443.3471 139.8078 443.3087 138.7604 444.6611 138.7878 444.6228 137.8242 446.093 137.8475 446.0544 136.9784 447.6277 136.9983 447.5884 136.2341 449.2501 136.2509 449.2097 135.6022 450.945 135.6161 450.9029 135.0933 452.6971 135.1044 452.6528 134.7179 454.4912 134.7258 454.4443 134.4863 456.3121 134.4906 456.2622 134.4084 458.1447 134.4067 458.067 134.5701 459.9495 134.5538 459.8536 135.03 461.7214 135.0023 461.6386 135.7705 463.477 135.7362 463.4079 136.7755 465.2021 136.738 465.1452 138.0276 466.8805 137.989 466.8338 139.508 468.4954 139.4693 468.4568 141.1968 470.0301 141.1584 469.998 143.0736 471.4682 143.0352 471.4411 145.1173 472.7935 145.0788 472.7705 147.3068 473.9903 147.2677 473.9708 149.6209 475.0433 149.5807 475.0268 152.0382 475.9374 151.9964 475.9236 154.5373 476.6575 154.4934 476.6466 157.0968 477.189 157.0504 477.1813 159.6955 477.5175 159.6461 477.5133 162.312 477.6287ZM142.8842 437.0584 148.137 438.0119 144.2229 441.6446Z'})
    x163 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 30.470799 485.49928)', 'font-size': '58.33333', 'font-family': F['f17']})
    S(x163, 't0140', x='0 30.671664 60.52666 110.681659 145.08666 158.375 189.04666', y='-2433', n=7)
    x164 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 67.40243 485.49928)', 'font-size': '58.33333', 'font-family': F['f04']})
    S(x164, 't0141', x='0', y='-2433', n=1)
    x165 = E(g21, 'text', {'fill': P['c07'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 72.79523 487.65925)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x165, 't0142', x='0', y='-2433', n=1)
    x166 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 50.29312 494.13926)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x166, 't0143', x='0', y='-2433', n=1)
    x167 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 50.29312 504.75926)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x167, 't0144', x='0', y='-2433', n=1)
    x168 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 50.29312 514.47927)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x168, 't0145', x='0', y='-2433', n=1)
    x169 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 30.153237 524.3793)', 'font-size': '58.33333', 'font-family': F['f17']})
    S(x169, 't0146', x='0 30.671664 60.52666 110.681659 145.08666 158.375 189.04666', y='-2433', n=7)
    x170 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 67.08488 524.3793)', 'font-size': '58.33333', 'font-family': F['f04']})
    S(x170, 't0147', x='0', y='-2433', n=1)
    x171 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 72.72533 526.71926)', 'font-size': '41.66666', 'font-family': F['f02']})
    S(x171, 't0148', x='0', y='-2433', n=1)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M153.9555 232.127H215.3782L224.3047 223.1953V178.5382H145.029V223.1953Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,87.95626,210.49924)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M142450 0H1122641L1265091 142450.1V854680H0V142450.1Z'})
    x172 = E(g21, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 92.38665 658.6593)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x172, 't0149', x='0 28.187499 52.204164 72.095829 96.983318', y='-2433', n=5)
    x173 = E(g21, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 112.15807 658.6593)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x173, 't0150', x='0 43.106248 70.85832 98.610408 123.47499 135.50624', y='-2433', n=6)
    x174 = E(g21, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 138.86829 658.6593)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x174, 't0151', x='0', y='-2433', n=1)
    x175 = E(g21, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 23.289174 584.85928)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x175, 't0152', x='0 26.940833 51.81916 68.81416 85.39667 112.337497 129.33249 157.09832 181.15164 197.73415 209.73332 237.49916 264.44', y='-2433', n=13)
    x176 = E(g21, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 34.889436 595.29928)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x176, 't0153', x='0', y='-2433', n=1)
    x177 = E(g21, 'text', {'fill': P['c14'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 42.64881 595.29928)', 'font-size': '45.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x177, 't0154', x='0 27.770413 55.540826 80.42374', y='-2433', n=4)
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M281.8287 392.8485H287.4159V387.2142H281.8287Z', 'fill': P['c08']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,190.55603,89.9581)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M281.9578 399.8822H287.545V394.2479H281.9578Z', 'fill': P['c08']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,190.65287,84.68283)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M288.7411 392.8485H294.3283V387.2142H288.7411Z', 'fill': P['c08']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,195.74033,89.9581)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M288.8137 399.989H294.4008V394.3547H288.8137Z', 'fill': P['c08']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,195.79477,84.60272)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M285.7295 450.0417H291.3166V444.4074H285.7295Z', 'fill': P['c07']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,193.48163,47.063234)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M292.0205 450.0418H297.6077V444.4075H292.0205Z', 'fill': P['c07']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,198.19989,47.06311)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M285.4643 421.8646H291.0514V416.2302H285.4643Z', 'fill': P['c19']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,193.28272,68.196048)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M288.7767 428.8982H294.3639V423.2639H288.7767Z', 'fill': P['c19']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,195.76703,62.920839)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M292.3767 421.8646H297.9638V416.2302H292.3767Z', 'fill': P['c19']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,198.46704,68.196048)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M296.0628 392.8485H301.6499V387.2142H296.0628Z', 'fill': P['c08']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,201.2316,89.9581)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M296.1919 399.8822H301.779V394.2479H296.1919Z', 'fill': P['c08']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,201.32843,84.68283)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M519.316 463.1776H524.9031V457.5433H519.316Z', 'fill': P['c07']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,368.6715,37.211275)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M525.607 463.1777H531.1942V457.5433H525.607Z', 'fill': P['c07']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,373.38978,37.211214)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M515.8045 400.7586H521.3917V395.1242H515.8045Z', 'fill': P['c08']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,366.0379,84.02551)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M515.9336 407.7922H521.5207V402.1579H515.9336Z', 'fill': P['c08']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,366.1347,78.750339)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M522.717 400.7586H528.3041V395.1242H522.717Z', 'fill': P['c08']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,371.22224,84.02551)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M522.7895 407.899H528.3766V402.2647H522.7895Z', 'fill': P['c08']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,371.2766,78.67023)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M530.0386 400.7586H535.6257V395.1242H530.0386Z', 'fill': P['c08']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,376.71345,84.02551)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M530.1677 407.7922H535.7548V402.1579H530.1677Z', 'fill': P['c08']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,376.8103,78.750339)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M518.9847 434.0407H524.5718V428.4063H518.9847Z', 'fill': P['c19']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,368.42304,59.063966)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M522.2972 441.0744H527.8843V435.44H522.2972Z', 'fill': P['c19']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,370.9074,53.788698)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H89160V89861H0Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M525.8971 434.0407H531.4842V428.4063H525.8971Z', 'fill': P['c19']})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,373.60734,59.063966)', 'stroke-width': '19050', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M0 0H89160V89861H0Z'})
    g178 = E(g21, 'g', {'mask': 'url(#mask_8)'})
    g179 = E(g178, 'g', {'transform': 'matrix(.17999999,0,0,.17999998,36.484506,161.78449)'})
    E(g179, 'image', {'id': 'image_10', 'width': '118', 'height': '109', 'xlink:href': IMG('img_4b5ee6bc5a.png')})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M295.4703 350.2534H335.4962 395.5351 535.6258V307.0225 288.495 276.1433H395.5351L275.5974 258.6972 335.4962 276.1433H295.4703V288.495 307.0225Z', 'fill': P['c20'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,200.78723,121.90445)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H638738 1596845 3832428V689481.9 984974.2 1181969H1596845L-317135.1 1460215 638738 1181969H0V984974.2 689481.9Z'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M331.4424 308.9247H363.5049V318.93055H331.4424Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M425.4502 308.9247H453.35646V318.93055H425.4502Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M347.6575 289.9136H383.57939V299.91944H347.6575Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    x180 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 212.43256 575.3193)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x180, 't0155', x='0', y='-2433', n=1)
    x181 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 215.86457 575.3193)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x181, 't0156', x='0 16.58', y='-2433', n=2)
    x182 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 223.02713 575.3193)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x182, 't0157', x='0 7.4599997', y='-2433', n=2)
    x183 = E(g21, 'text', {'fill': P['c21'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 226.01145 575.3193)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x183, 't0158', x='0 18.65333 29.839995 37.293329 47.64666 55.09999 68.78665 87.00665 96.126659 109.81332 124.733318 132.18665 149.17331 167.39331 177.74665 185.19997 198.88663 209.23996 222.92662 232.04662 245.73328 262.31996 269.7733 288.8266 297.9466 316.9999 335.2199 344.3399 374.59324 391.5799 410.6332 428.8532 445.83988 459.52656 478.57987 495.16654 510.48655 519.60659 529.9599 548.1799 565.1665 580.4865 589.6065 607.8265 624.4131 643.46646 652.5864 663.7731 680.7597 695.6797 712.6663 720.1197 735.4397 752.42636', y='-2433', n=54)
    x184 = E(g21, 'text', {'fill': P['c21'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 366.57557 575.3193)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x184, 't0159', x='0', y='-2433', n=1)
    x185 = E(g21, 'text', {'fill': P['c21'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 367.91853 575.3193)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x185, 't0160', x='0', y='-2433', n=1)
    x186 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 211.04782 589.53927)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x186, 't0161', x='0', y='-2433', n=1)
    x187 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 214.19632 590.79928)', 'font-size': '25', 'font-family': F['f19']})
    S(x187, 't0162', x='0 14.507501', y='-2433', n=2)
    x188 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 218.86389 590.79928)', 'font-size': '25', 'font-family': F['f19']})
    S(x188, 't0163', x='0', y='-2433', n=1)
    x189 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 221.99747 590.79928)', 'font-size': '25', 'font-family': F['f19']})
    S(x189, 't0164', x='0', y='-2433', n=1)
    x190 = E(g21, 'text', {'fill': P['c21'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 224.78189 589.53927)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x190, 't0165', x='0 7.4599997', y='-2433', n=2)
    x191 = E(g21, 'text', {'fill': P['c21'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 227.76633 589.53927)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x191, 't0166', x='0 21.139998 48.913328 65.91999 77.126659 84.59999 99.50666 116.079998', y='-2433', n=8)
    x192 = E(g21, 'text', {'fill': P['c21'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 253.58118 589.53927)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x192, 't0167', x='0 13.679999 28.59333 36.039995 53.019994 71.26666 81.61333 89.06 102.74 113.08666 126.76666 135.87999 149.55998 166.13999 173.58664 192.66664 201.77997 220.85996 239.10662', y='-2433', n=19)
    x193 = E(g21, 'text', {'fill': P['c21'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 298.27217 589.53927)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x193, 't0168', x='0 28.599997 47.66666 65.89999 84.966648 101.53331', y='-2433', n=6)
    x194 = E(g21, 'text', {'fill': P['c21'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 320.95338 589.53927)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x194, 't0169', x='0 10.363333 28.59333 45.589994 60.91999 70.04999 88.27998 104.843318 123.90664 133.03664 144.2333 161.22998 176.15998 193.15665 200.61998 215.94998 232.94666', y='-2433', n=17)
    x195 = E(g21, 'text', {'fill': P['c21'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 367.95729 589.53927)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x195, 't0170', x='0 7.4599997', y='-2433', n=2)
    x196 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 211.57007 603.9392)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x196, 't0171', x='0', y='-2433', n=1)
    x197 = E(g21, 'text', {'fill': P['c08'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 214.71863 605.0193)', 'font-size': '25', 'font-family': F['f19']})
    S(x197, 't0172', x='0 14.507501', y='-2433', n=2)
    x198 = E(g21, 'text', {'fill': P['c21'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 219.63382 603.9392)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x198, 't0173', x='0 7.4599997 16.586667 35.246664 46.439996 53.899995 64.25999 71.719989 85.413318 103.63998', y='-2433', n=10)
    x199 = E(g21, 'text', {'fill': P['c21'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 239.92765 603.9392)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x199, 't0174', x='0 11.189999 28.179997 41.869997 58.859994 75.44999 90.37332 108.59665 125.58665 136.77664', y='-2433', n=10)
    x200 = E(g21, 'text', {'fill': P['c21'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 268.65226 603.9392)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x200, 't0175', x='0 13.679999 30.259999 37.70666 56.786657 65.89999 84.97999 103.226657 112.33999 142.58666 159.56665 178.64665 196.89331 213.8733 227.5533 246.6333 263.21333 278.56 287.67335 298.02003 316.2667 333.2467 348.59339 357.70674 375.9534 392.53343 411.6134 420.72676 431.90675 448.88676 463.80009 480.7801 488.22679 503.57344 520.5534', y='-2433', n=35)
    x201 = E(g21, 'text', {'fill': P['c21'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 365.79365 603.9392)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x201, 't0176', x='0', y='-2433', n=1)
    x202 = E(g21, 'text', {'fill': P['c21'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 367.43507 603.9392)', 'font-size': '33.33333', 'font-family': F['f18']})
    S(x202, 't0177', x='0 7.4599997', y='-2433', n=2)
    E(g21, 'path', {'transform': 'matrix(.000046998,0,0,.000047024999,127.15748,176.3365)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-dasharray': '50800,38100', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c05'], 'd': 'M0 62386.81C0 27931.53 27931.44 0 62386.62 0H1196608C1231064 0 1258995 27931.53 1258995 62386.81V311927.2C1258995 346382.5 1231064 374314 1196608 374314H62386.62C27931.44 374314 0 346382.5 0 311927.2Z'})
    x203 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 248.89359 567.7593)', 'font-size': '41.66666', 'font-family': F['f20'], 'font-weight': 'bold'})
    S(x203, 't0178', x='0 23.2125 44.341665 59.262498 73.76666 96.97916 111.89999 135.94582 156.65831 171.16248 181.54164 205.1708 228.38332 239.17914 259.89164 279.7708 300.4833 335.6958 359.7416 370.1208 391.24995', y='-2433', n=21)
    x204 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 126.2385 454.53926)', 'font-size': '33.33333', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x204, 't0179', x='0 19.48 31.926665 40.639997 70.05333 87.46666 99.91332', y='-2433', n=7)
    x205 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 147.27832 454.53926)', 'font-size': '33.33333', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x205, 't0180', x='0', y='-2433', n=1)
    x206 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 148.91977 454.53926)', 'font-size': '33.33333', 'font-family': F['f09'], 'font-weight': 'bold'})
    S(x206, 't0181', x='0 22.383332 34.399999 46.416666 63.83333 79.58333', y='-2433', n=6)
    g207 = E(g21, 'g', {'mask': 'url(#mask_11)'})
    g208 = E(g207, 'g', {'transform': 'matrix(.17999999,0,0,.17999999,267.0645,217.58449)'})
    E(g208, 'image', {'id': 'image_13', 'width': '200', 'height': '200', 'xlink:href': IMG('img_539058874f.jpg')})
    g209 = E(g21, 'g', {'mask': 'url(#mask_14)'})
    g210 = E(g209, 'g', {'transform': 'matrix(.18,0,0,.18,102.9045,221.36447)'})
    E(g210, 'image', {'id': 'image_16', 'width': '166', 'height': '166', 'xlink:href': IMG('img_3d5fcd87f5.jpg')})
    E(g21, 'path', {'transform': 'matrix(.75,0,0,-.75,-20.815499,384.59449)', 'd': 'M237.0683 252.3018 237.2123 250.7718 237.6441 249.2101 238.3339 247.6879 239.2587 246.2157 240.3977 244.8025 241.7313 243.4572 243.2415 242.189 244.9104 241.0077 246.7205 239.9235 248.6547 238.9471 250.6957 238.0892 252.8263 237.3613 255.0292 236.7746 257.2872 236.3408 259.5831 236.0717 261.8752 235.9802 264.1444 235.8897 264.0987 235.8932 266.3502 235.6293 266.3071 235.636 268.523 235.2103 268.4821 235.2196 270.6447 234.6437 270.6054 234.6556 272.6971 233.9409 272.6588 233.9555 274.6617 233.1137 274.624 233.1311 276.5205 232.1737 276.4828 232.1944 278.2549 231.133 278.2168 231.1579 279.8469 230.004 279.8079 230.0341 281.2783 228.7993 281.2383 228.8362 282.5312 227.532 282.4903 227.5777 283.5879 226.2158 283.518 226.325 284.4957 224.3553 285.5649 224.8867 284.5581 226.9148 283.4003 228.3514 282.0666 229.6967 280.5565 230.9649 278.8876 232.1462 277.0774 233.2304 275.1432 234.2068 273.1022 235.0647 270.9717 235.7926 268.7688 236.3793 266.5108 236.8131 264.2149 237.0822 261.9228 237.1737 259.6536 237.2642 259.6992 237.2607 257.4478 237.5246 257.4909 237.5179 255.2749 237.9436 255.3159 237.9343 253.1532 238.5102 253.1926 238.4983 251.1009 239.213 251.1391 239.1984 249.1362 240.0402 249.1739 240.0228 247.2775 240.9802 247.3152 240.9595 245.543 242.0209 245.5812 241.996 243.951 243.1499 243.99 243.1198 242.5196 244.3546 242.5597 244.3177 241.2668 245.6219 241.3077 245.5762 240.21 246.9381 240.2507 246.8811 239.3661 248.2892 239.4044 248.218 238.7506 249.6609 238.7822 249.5735 238.3769 251.0395 238.3959 250.9362 238.2568 252.4138ZM282.5157 224.7226 286.1354 220.7961 287.1029 226.0494Z'})
    g211 = E(g21, 'g', {'mask': 'url(#mask_17)'})
    g212 = E(g211, 'g', {'transform': 'matrix(.18,0,0,.18,43.5045,278.6045)'})
    E(g212, 'image', {'id': 'image_19', 'width': '176', 'height': '176', 'xlink:href': IMG('img_5ee09fa65a.jpg')})
    x213 = E(g21, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 75.2154 598.17929)', 'font-size': '41.66666', 'font-family': F['f01']})
    S(x213, 't0182', x='0 21.966666 42.266664 55.94166 68.783329 90.749988 104.42499 127.22498 147.10832 159.94998 168.66666 191.46665', y='-2433', n=12)
    x214 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 367.7476 454.17927)', 'font-size': '45.83333', 'font-family': F['f07']})
    S(x214, 't0183', x='0', y='-2433', n=1)
    x215 = E(g21, 'text', {'fill': P['c10'], 'xml:space': 'preserve', 'transform': 'matrix(.17999999 0 -0 .1801047 373.0777 455.97926)', 'font-size': '33.33333', 'font-family': F['f08']})
    S(x215, 't0184', x='0 17.823332 38.946664', y='-2433', n=3)
    E(g18, 'g', {'clip-path': 'url(#clip_20)'})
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
