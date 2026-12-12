"""Dựng lại hình aaai25-0118_fig1 dưới dạng SVG có thể chỉnh sửa.

Mixture of Experts as Representation Learner for Deep Multi-View Clustering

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
    'width': '485.28',
    'height': '171.83997',
    'viewBox': '0 0 485.28 171.83997',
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
    'c03': '#fffcf6',
    'c04': '#172c51',
    'c05': '#fff2cc',
    'c06': '#f2f2f2',
    'c07': '#4472c4',
    'c08': '#ed7d31',
    'c09': '#5b53b7',
    'c10': '#0070c0',
    'c11': '#70ad47',
    'c12': '#ffd966',
    'c13': '#cddfeb',
    'c14': '#e3edd3',
    'c15': '#fff2cd',
    'c16': '#c00000',
    'c17': '#ed7b87',
    'c18': '#dae3f3',
    'c19': '#fbe5d6',
    'c20': '#c55a11',
    'c21': '#ff0000',
    'c22': '#e2f0d9',
    'c23': '#d0cece',
    'c24': '#f4b183',
    'c25': '#46a1b3',
    'c26': '#548235',
    'c27': '#deebf7',
    'c28': '#86b993',
    'c29': '#5dc8c1',
}
P = PALETTE

FONTS = {
    'f01': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath, sans-serif
    'f02': "CambriaMath2, CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath2, sans-serif
    'f03': "CambriaMath3, CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath3, sans-serif
    'f04': "TimesNewRoman, 'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', 'TeX Gyre Termes', serif",  # PDF gốc: DJXRLC+TimesNewRoman, 'Times New Roman', Times, serif
    'f05': "CambriaMath4, CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath4, sans-serif
    'f06': "CambriaMath5, CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: CambriaMath5, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'X',
    't0002': 'X',
    't0003': '1',
    't0004': 'X',
    't0005': 'X',
    't0006': '𝑉',
    't0007': '⋮',
    't0008': '𝐺',
    't0009': 'Expert 1',
    't0010': 'Expert 2',
    't0011': 'Expert ',
    't0012': '𝑀',
    't0013': '⋮',
    't0014': 'Expert Network',
    't0015': 'Multi-View',
    't0016': ' ',
    't0017': 'Data',
    't0018': 'Gating ',
    't0019': 'Network',
    't0020': '𝐄',
    't0021': '1',
    't0022': '𝐄',
    't0023': '2',
    't0024': '𝐄',
    't0025': '𝑀',
    't0026': '⋮',
    't0027': 'Top-',
    't0028': '𝐾',
    't0029': 'Fusion',
    't0030': '˜',
    't0031': 'X',
    't0032': '1',
    't0033': '˜',
    't0034': 'X',
    't0035': '𝑉',
    't0036': '⋮',
    't0037': 'Fused ',
    't0038': 'Feature ',
    't0039': '𝐇',
    't0040': 'Expert-Specified ',
    't0041': 'Features',
    't0042': 'View',
    't0043': '-Specified',
    't0044': 'Reconstruction',
    't0045': 'Center 1',
    't0046': 'Center 2',
    't0047': 'Data',
    't0048': ' ',
    't0049': 'Sample',
    't0050': 'Distinctiveness ',
    't0051': 'Enhancer',
    't0052': '𝒟',
    't0053': '1',
    't0054': '𝒟',
    't0055': '2',
    't0056': '𝒟',
    't0057': '𝑉',
    't0058': '⋮',
    't0059': '⋮',
    't0060': '𝐇',
    't0061': '1',
    't0062': '𝐇',
    't0063': '2',
    't0064': '𝐇',
    't0065': '𝑉',
    't0066': 'View',
    't0067': '-Specified ',
    't0068': 'Features',
    't0069': 'Decoder ',
    't0070': 'Network',
    't0071': '𝐄',
    't0072': '1',
    't0073': '𝐄',
    't0074': '2',
    't0075': '𝐄',
    't0076': '𝑚',
    't0077': 'Expert Distribution',
    't0078': '𝒜(⋅)',
    't0079': 'Aggregation',
    't0080': 'Function ',
    't0081': 'Equilibrium ',
    't0082': 'Loss',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-63.48,737.72)', 'd': 'M63.48 565.88H548.76V737.72H63.48Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,-125.63227,512.6263)', 'd': 'M-.25-.249985H960.25V540.25H-.25Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,-125.63227,512.6263)', 'd': 'M0 0H959.76V540H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(1,0,0,-1,-63.48,737.72)', 'd': 'M0 0H612V792H0Z'})
    g6 = E(root, 'g', {'clip-path': 'url(#clip_1)'})
    g7 = E(g6, 'g', {'clip-path': 'url(#clip_2)'})
    g8 = E(g7, 'g', {'clip-path': 'url(#clip_3)'})
    E(g8, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,-125.63227,-244.13513)', 'd': 'M0 0H959.76V-540H0Z', 'fill': P['c01']})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,-125.63227,-244.13513)', 'd': 'M0 0H960V-540H0Z', 'fill': P['c01']})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,2.1583863,2.5691224)', 'd': 'M0 0H343.22V-119.121H0Z', 'fill': P['c01']})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,2.1584397,2.5691224)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-dasharray': '25400,19050', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0H4358891V1512841H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,398.27943,35.81082)', 'd': 'M0 0C0 1.929 1.563 3.492 3.492 3.492H17.459C19.388 3.492 20.951 1.929 20.951 0V-56.001C20.951-57.93 19.388-59.493 17.459-59.493H3.492C1.563-59.493 0-57.93 0-56.001Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,398.27943,35.80838)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0C0-24492.442 19855.06-44347.48 44347.52-44347.48H221731.5C246223.9-44347.48 266079-24492.442 266079 0V711213C266079 735705.4 246223.9 755560.5 221731.5 755560.5H44347.52C19855.06 755560.5 0 735705.4 0 711213Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,335.12947,6.3676149)', 'd': 'M0 0H41.525V-35.763H0Z', 'fill': P['c05'], 'fill-opacity': '.298'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,247.79135,58.104616)', 'd': 'M0 0C0 3.401 2.757 6.158 6.158 6.158H35.367C38.768 6.158 41.525 3.401 41.525 0V-24.632C41.525-28.033 38.768-30.79 35.367-30.79H6.158C2.757-30.79 0-28.033 0-24.632Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,247.79135,58.10025)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0C0-43193.33 35015.07-78208.44 78208.36-78208.44H449155.6C492348.9-78208.44 527364-43193.33 527364 0V312825.07C527364 356018.48 492348.9 391033.57 449155.6 391033.57H78208.36C35015.07 391033.57 0 356018.48 0 312825.07Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,9.377739,15.4661259)', 'd': 'M0 0C0 2.195 1.78 3.975 3.975 3.975H19.874C22.07 3.975 23.849 2.195 23.849 0V-85.483C23.849-87.678 22.07-89.458 19.874-89.458H3.975C1.78-89.458 0-87.678 0-85.483Z', 'fill': P['c07'], 'fill-opacity': '.098', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,9.377693,15.463379)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0C0-27880.518 22601.67-50482.15 50482.25-50482.15H252404.7C280285.3-50482.15 302887-27880.518 302887 0V1085629.9C302887 1113509.9 280285.3 1136111.9 252404.7 1136111.9H50482.25C22601.67 1136111.9 0 1113509.9 0 1085629.9Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,23.519524,28.809113)', 'd': 'M0 0H8.61V-8.504H0Z', 'fill': P['c01'], 'fill-opacity': '.2196'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,23.519524,28.809113)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H109345V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,23.519524,40.726716)', 'd': 'M0 0H8.61V-8.504H0Z', 'fill': P['c07'], 'fill-opacity': '.5608'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,23.519524,40.726716)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H109345V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,23.519524,52.644166)', 'd': 'M0 0H8.61V-8.504H0Z', 'fill': P['c07'], 'fill-opacity': '.6314'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,23.519524,52.644166)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H109345V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,23.519524,17.105652)', 'd': 'M0 0H8.61V-8.504H0Z', 'fill': P['c07'], 'fill-opacity': '.749'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,23.519524,17.105652)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H109345V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,23.16201,95.96594)', 'd': 'M0 0H8.61V-8.504H0Z', 'fill': P['c08'], 'fill-opacity': '.6588'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,23.16201,95.96594)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H109345V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,23.16201,107.88339)', 'd': 'M0 0H8.61V-8.504H0Z', 'fill': P['c08'], 'fill-opacity': '.4314'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,23.16201,107.88339)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H109345V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,23.16201,119.80081)', 'd': 'M0 0H8.61V-8.504H0Z', 'fill': P['c08'], 'fill-opacity': '.1294'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,23.16201,119.80081)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H109345V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,23.16201,83.91644)', 'd': 'M0 0H8.61V-8.504H0Z', 'fill': P['c08'], 'fill-opacity': '.2'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,23.16201,83.91644)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H109345V108000H0Z'})
    x9 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.415349 0 -0 1.3876083 -125.63227 512.6263)', 'font-size': '5.940909', 'font-family': F['f01']})
    S(x9, 't0001', x='98.09985', y='-337.2793', n=1)
    x10 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.415349 0 -0 1.3876083 -125.63227 512.6263)', 'font-size': '5.940909', 'font-family': F['f01']})
    S(x10, 't0002', x='98.09985', y='-337.2793', n=1)
    x11 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x11, 't0003', x='102.6106', y='-332.64', n=1)
    x12 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.415349 0 -0 1.3876083 -125.63227 512.6263)', 'font-size': '5.940909', 'font-family': F['f01']})
    S(x12, 't0004', x='97.63606', y='-290.2562', n=1)
    x13 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.415349 0 -0 1.3876083 -125.63227 512.6263)', 'font-size': '5.940909', 'font-family': F['f01']})
    S(x13, 't0005', x='97.63606', y='-290.2562', n=1)
    x14 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x14, 't0006', x='102.2822', y='-286.08', n=1)
    x15 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '8', 'font-family': F['f03']})
    S(x15, 't0007', x='109.4831', y='-310.08', n=1)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,57.008874,11.430786)', 'd': 'M0 0C0 1.23 .997 2.228 2.228 2.228H13.566C14.796 2.228 15.794 1.23 15.794 0V-8.911C15.794-10.141 14.796-11.138 13.566-11.138H2.228C.997-11.138 0-10.141 0-8.911Z', 'fill': P['c09'], 'fill-opacity': '.298', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,57.008874,11.429291)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0C0-15625.501 12666.95-28292.46 28292.42-28292.46H172290.6C187916-28292.46 200583-15625.501 200583 0V113166.04C200583 128791.54 187916 141458.53 172290.6 141458.53H28292.42C12666.95 141458.53 0 128791.54 0 113166.04Z'})
    x16 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '6', 'font-family': F['f01']})
    S(x16, 't0008', x='136.2161', y='-350.88', n=1)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,83.296367,34.969148)', 'd': 'M0 0C0 3.739 3.031 6.77 6.77 6.77H33.85C37.589 6.77 40.621 3.739 40.621 0V-57.649C40.621-61.388 37.589-64.419 33.85-64.419H6.77C3.031-64.419 0-61.388 0-57.649Z', 'fill': P['c05'], 'fill-opacity': '.2', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,83.296367,34.964418)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0C0-47486.724 38495.59-85982.31 85982.31-85982.31H429899.7C477386.4-85982.31 515882-47486.724 515882 0V732144.4C515882 779631.09 477386.4 818126.7 429899.7 818126.7H85982.31C38495.59 818126.7 0 779631.09 0 732144.4Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,87.375469,35.314455)', 'd': 'M0 0C0 1.322 1.072 2.394 2.394 2.394H32.093C33.415 2.394 34.487 1.322 34.487 0V-9.576C34.487-10.898 33.415-11.97 32.093-11.97H2.394C1.072-11.97 0-10.898 0-9.576Z', 'fill': P['c10'], 'fill-opacity': '.2', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,87.375469,35.312715)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0C0-16792.11 13612.67-30404.81 30404.74-30404.81H407575.3C424367.3-30404.81 437980-16792.11 437980 0V121615.39C437980 138407.49 424367.3 152020.19 407575.3 152020.19H30404.74C13612.67 152020.19 0 138407.49 0 121615.39Z'})
    x17 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x17, 't0009', x='160.7387 163.7387 166.2387 168.7387 170.9887 172.6137 173.9887 175.2387', y='-333.84', n=8)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,87.56704,64.09729)', 'd': 'M0 0C0 1.295 1.05 2.344 2.344 2.344H32.054C33.348 2.344 34.398 1.295 34.398 0V-9.377C34.398-10.671 33.348-11.721 32.054-11.721H2.344C1.05-11.721 0-10.671 0-9.377Z', 'fill': P['c11'], 'fill-opacity': '.2', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,87.56704,64.09561)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0C0-16442.2 13329.03-29771.23 29771.22-29771.23H407079.8C423522-29771.23 436851-16442.2 436851 0V119082.56C436851 135524.77 423522 148853.77 407079.8 148853.77H29771.22C13329.03 148853.77 0 135524.77 0 119082.56Z'})
    x18 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x18, 't0010', x='160.8309 163.8309 166.3309 168.8309 171.0809 172.7059 174.0809 175.3309', y='-313.44', n=8)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,86.92112,102.7569)', 'd': 'M0 0C0 1.289 1.045 2.334 2.334 2.334H32.758C34.047 2.334 35.092 1.289 35.092 0V-9.335C35.092-10.624 34.047-11.669 32.758-11.669H2.334C1.045-11.669 0-10.624 0-9.335Z', 'fill': P['c12'], 'fill-opacity': '.2902', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,86.92112,102.75513)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0C0-16370.44 13270.85-29641.31 29641.28-29641.31H416030.7C432401.1-29641.31 445672-16370.44 445672 0V118560.39C445672 134930.78 432401.1 148201.69 416030.7 148201.69H29641.28C13270.85 148201.69 0 134930.78 0 118560.39Z'})
    x19 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x19, 't0011', x='159.7822 162.7822 165.2822 167.7822 170.0322 171.6572 173.0322', y='-285.84', n=7)
    x20 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f05']})
    S(x20, 't0012', x='174.2822', y='-285.84', n=1)
    x21 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '8', 'font-family': F['f03']})
    S(x21, 't0013', x='169.9301', y='-298.32', n=1)
    x22 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x22, 't0014', x='153.8208 156.8208 159.3208 161.8208 164.0708 165.6958 167.0708 168.3208 171.9458 174.1958 175.5708 179.1958 181.6958 183.3208', y='-268.08', n=14)
    S(x22, 't0015', x='98.480808 102.980808 105.480808 106.855808 108.230808 109.605808 111.230808 114.855808 116.230808 118.480808', y='-257.03999', n=10)
    x23 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x23, 't0016', x='122.104', y='-257.04', n=1)
    S(x23, 't0017', x='105.538997 109.163997 111.413997 112.788997', y='-251.04001', n=4)
    x24 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x24, 't0018', x='131.2346 134.8596 137.1096 138.4846 139.8596 142.3596 144.8596', y='-339.6', n=7)
    S(x24, 't0019', x='129.2946 132.9196 135.1696 136.5446 140.1696 142.6696 144.2946', y='-333.6', n=7)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,42.800394,75.71457)', 'd': 'M0 0H3.069V41.415L2.819 41.165H6.139V41.665H2.569V.25L2.819 .5H0ZM6.139 41.415 4.139 38.415 10.139 41.415 4.139 44.415Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,42.800394,75.013858)', 'd': 'M0 0H24.897V-.5H0ZM24.897-.25 22.897 2.75 28.897-.25 22.897-3.25Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,151.0422,36.124055)', 'd': 'M0 0C0 1.928 1.563 3.492 3.492 3.492H17.459C19.388 3.492 20.951 1.928 20.951 0V-56.001C20.951-57.93 19.388-59.493 17.459-59.493H3.492C1.563-59.493 0-57.93 0-56.001Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,151.0422,36.121583)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0C0-24492.442 19855.06-44347.48 44347.52-44347.48H221731.5C246223.9-44347.48 266079-24492.442 266079 0V711213C266079 735705.4 246223.9 755560.5 221731.5 755560.5H44347.52C19855.06 755560.5 0 735705.4 0 711213Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,153.71317,38.177675)', 'd': 'M0 0C0 1.261 1.022 2.283 2.283 2.283H14.601C15.862 2.283 16.884 1.261 16.884 0V-9.132C16.884-10.393 15.862-11.415 14.601-11.415H2.283C1.022-11.415 0-10.393 0-9.132Z', 'fill': P['c13'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,153.71317,38.176057)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0C0-16013.021 12981.1-28994.14 28994.1-28994.14H185427.9C201440.9-28994.14 214422-16013.021 214422 0V115973.769C214422 131986.77 201440.9 144967.86 185427.9 144967.86H28994.1C12981.1 144967.86 0 131986.77 0 115973.769Z'})
    x25 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f05']})
    S(x25, 't0020', x='205.6635', y='-331.92', n=1)
    x26 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x26, 't0021', x='208.5485', y='-330.96', n=1)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,154.1539,62.70584)', 'd': 'M0 0C0 1.261 1.022 2.283 2.283 2.283H14.286C15.547 2.283 16.569 1.261 16.569 0V-9.132C16.569-10.393 15.547-11.415 14.286-11.415H2.283C1.022-11.415 0-10.393 0-9.132Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,154.1539,62.704225)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0C0-16013.04 12981.12-28994.17 28994.14-28994.17H181433.9C197446.9-28994.17 210428-16013.04 210428 0V115973.628C210428 131986.74 197446.9 144967.83 181433.9 144967.83H28994.14C12981.12 144967.83 0 131986.74 0 115973.628Z'})
    x27 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f05']})
    S(x27, 't0022', x='205.7633', y='-314.4', n=1)
    x28 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x28, 't0023', x='208.7633', y='-313.44', n=1)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,154.1539,98.6936)', 'd': 'M0 0C0 1.255 1.018 2.273 2.273 2.273H14.297C15.552 2.273 16.569 1.255 16.569 0V-9.09C16.569-10.345 15.552-11.363 14.297-11.363H2.273C1.018-11.363 0-10.345 0-9.09Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,154.1539,98.691989)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0C0-15939.97 12921.88-28861.86 28861.82-28861.86H181566.2C197506.1-28861.86 210428-15939.97 210428 0V115443.238C210428 131383.24 197506.1 144305.14 181566.2 144305.14H28861.82C12921.88 144305.14 0 131383.24 0 115443.238Z'})
    x29 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f05']})
    S(x29, 't0024', x='205.7183', y='-288.72', n=1)
    x30 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x30, 't0025', x='208.7183', y='-287.76', n=1)
    x31 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '8', 'font-family': F['f03']})
    S(x31, 't0026', x='207.5272', y='-300.48', n=1)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,211.75748,75.48923)', 'd': 'M0 0C0 3.914 3.173 7.087 7.087 7.087 11 7.087 14.173 3.914 14.173 0 14.173-3.914 11-7.087 7.087-7.087 3.173-7.087 0-3.914 0 0Z', 'fill': P['c15'], 'fill-opacity': '.502', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,211.75748,75.48416)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0C0-49705.63 40294.37-90000 90000-90000 139705.6-90000 180000-49705.63 180000 0 180000 49705.595 139705.6 90000 90000 90000 40294.37 90000 0 49705.595 0 0Z'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,214.6661,68.46677)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0 127280 127280'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,-.00011029097,214.6661,82.51172)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0 127280 127280'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,231.62259,75.83957)', 'd': 'M0 0 7.54 .058 7.536 .558-.004 .5ZM7.538 .308 5.561-2.707 11.538 .339 5.514 3.293Z'})
    x32 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x32, 't0027', x='230.9123 233.9123 236.4123 238.9123', y='-346.08', n=4)
    x33 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f05']})
    S(x33, 't0028', x='240.5373', y='-346.08', n=1)
    x34 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x34, 't0029', x='230.73729 233.48729 235.98729 237.98729 239.36229 241.86229', y='-340.08', n=6)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,79.1426,17.32425)', 'd': 'M0 0H101.966V-30.418H101.466V-.25L101.716-.5H0ZM101.716-30.418 104.716-28.418 101.716-34.418 98.716-28.418Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,140.2225,75.013858)', 'd': 'M0 0H3.721V-.5H0ZM3.721-.25 1.721 2.75 7.721-.25 1.721-3.25Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,440.91438,15.153503)', 'd': 'M0 0C0 2.276 1.845 4.122 4.122 4.122H20.608C22.884 4.122 24.73 2.276 24.73 0V-85.189C24.73-87.465 22.884-89.311 20.608-89.311H4.122C1.845-89.311 0-87.465 0-85.189Z', 'fill': P['c16'], 'fill-opacity': '.098', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,440.91438,15.150543)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 0C0-28909.66 23435.94-52345.57 52345.63-52345.57H261720.4C290630.1-52345.57 314066-28909.66 314066 0V1081901.4C314066 1110811.4 290630.1 1134247.4 261720.4 1134247.4H52345.63C23435.94 1134247.4 0 1110811.4 0 1081901.4Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,448.08595,26.723816)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c07'], 'fill-opacity': '.3608'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,448.08595,26.723816)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,448.08595,38.641267)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c07'], 'fill-opacity': '.549'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,448.08595,38.641267)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,448.08595,50.55887)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c07'], 'fill-opacity': '.6588'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,448.08595,50.55887)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,448.08595,15.020355)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c07'], 'fill-opacity': '.8706'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,448.08595,15.020355)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,448.49714,94.86597)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c08'], 'fill-opacity': '.7686'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,448.49714,94.86597)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,448.49714,106.78342)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c08'], 'fill-opacity': '.502'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,448.49714,106.78342)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,448.49714,118.70099)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c03'], 'fill-opacity': '.051'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,448.49714,118.70099)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,448.49714,82.81653)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c08'], 'fill-opacity': '.2'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,448.49714,82.81653)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    x35 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '6', 'font-family': F['f01']})
    S(x35, 't0030', x='421.4156', y='-336.72', n=1)
    S(x35, 't0031', x='420.8996', y='-335.76', n=1)
    x36 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x36, 't0032', x='424.3106', y='-334.32', n=1)
    x37 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '6', 'font-family': F['f01']})
    S(x37, 't0033', x='421.5141', y='-288.24', n=1)
    S(x37, 't0034', x='420.9981', y='-287.03999', n=1)
    x38 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x38, 't0035', x='424.549', y='-285.84', n=1)
    x39 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '8', 'font-family': F['f03']})
    S(x39, 't0036', x='412.5682', y='-310.56', n=1)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,252.764,84.06207)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c17'], 'fill-opacity': '.7686'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,252.764,84.06207)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,252.764,60.22702)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c17']})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,252.764,60.22702)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,252.764,72.14462)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c17'], 'fill-opacity': '.3608'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,252.764,72.14462)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    x40 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x40, 't0037', x='343.0439 345.7939 348.2939 350.2939 352.5439 355.0439', y='-300.72', n=6)
    S(x40, 't0038', x='339.1039 341.8539 344.1039 346.3539 347.7289 350.2289 351.8539 354.1039', y='-294.72', n=8)
    x41 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f05']})
    S(x41, 't0039', x='355.3539', y='-294.72', n=1)
    x42 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x42, 't0040', x='190.59392 193.59392 196.09392 198.59392 200.84392 202.46892 203.84392 205.46892 208.21892 210.71892 212.96892 215.21892 216.59392 218.21892 219.59392 221.84392 224.34392', y='-272.4', n=17)
    S(x42, 't0041', x='198.96892 201.71892 203.96892 206.21892 207.59392 210.09392 211.71892 213.96892', y='-266.4', n=8)
    S(x42, 't0042', x='400.3689 403.9939 405.3689 407.6189', y='-256.8', n=4)
    x43 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x43, 't0043', x='411.2412 412.8662 415.6162 418.1162 420.3662 422.6162 423.9912 425.6162 426.9912 429.2412', y='-256.8', n=10)
    S(x43, 't0044', x='400.8662 404.2412 406.4912 408.7412 411.2412 413.7412 415.7412 417.1162 418.7412 421.2412 423.4912 424.8662 426.2412 428.7412', y='-250.79999', n=14)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,361.19023,38.66101)', 'd': 'M0 0V17.729H-.5V0ZM-.25 17.729 1.75 15.729-.25 21.729-2.25 15.729Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,360.67985,37.998994)', 'd': 'M0 0-11.565-5.943-11.337-6.387 .229-.445ZM-11.451-6.165-10.586-3.472-15.009-7.993-8.758-7.03Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,360.83988,37.960329)', 'd': 'M0 0H16.877V-.5H0ZM16.877-.25 14.877 1.75 20.877-.25 14.877-2.25Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,368.8771,25.355195)', 'd': 'M0 0C0 1.018 .825 1.842 1.842 1.842 2.86 1.842 3.685 1.018 3.685 0 3.685-1.018 2.86-1.843 1.842-1.843 .825-1.843 0-1.018 0 0Z', 'fill': P['c18'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,368.8771,25.353913)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0C0-12923.46 10476.54-23400 23400-23400 36323.46-23400 46800-12923.46 46800 0 46800 12923.461 36323.46 23400 23400 23400 10476.54 23400 0 12923.461 0 0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,348.01026,24.358643)', 'd': 'M0 0C0 1.018 .825 1.843 1.842 1.843 2.86 1.843 3.685 1.018 3.685 0 3.685-1.018 2.86-1.842 1.842-1.842 .825-1.842 0-1.018 0 0Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,348.01026,24.357209)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c20'], 'd': 'M0 0C0-12923.46 10476.54-23400 23400-23400 36323.46-23400 46800-12923.46 46800 0 46800 12923.461 36323.46 23400 23400 23400 10476.54 23400 0 12923.461 0 0Z'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,352.41813,26.184418)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-dasharray': '6350,6350', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0 76321 109891'})
    E(g7, 'path', {'transform': 'matrix(-.00011029097,-0,0,.00011029097,369.63346,27.181092)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-dasharray': '6350,6350', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0 82724 103172'})
    E(g7, 'path', {'transform': 'matrix(.00009417476,-.00005759795,.00005759795,.00009417476,356.42369,31.763947)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-dasharray': '19050,6350', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c21'], 'd': 'M0 0C36245.6 0 65628.5 24569.94 65628.5 54878.5'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,367.2383,44.523408)', 'd': 'M0 0C0 1.018 .825 1.842 1.842 1.842 2.86 1.842 3.685 1.018 3.685 0 3.685-1.018 2.86-1.843 1.842-1.843 .825-1.843 0-1.018 0 0Z', 'fill': P['c22'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,367.2383,44.522127)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M0 0C0-12923.46 10476.54-23400 23400-23400 36323.46-23400 46800-12923.46 46800 0 46800 12923.461 36323.46 23400 23400 23400 10476.54 23400 0 12923.461 0 0Z'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,360.83988,38.300996)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-dasharray': '6350,6350', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0 64838 39844'})
    E(g7, 'path', {'transform': 'matrix(.00008969024,.000064184579,-.000064184579,.00008969024,363.9553,34.944856)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-dasharray': '19050,6350', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c08'], 'd': 'M0 0C21660.329 0 39219.5 17684.75 39219.5 39500'})
    x44 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f04']})
    S(x44, 't0045', x='332.0166 334.6418 336.3918 338.3918 339.51704 341.26704 342.64064 343.64064', y='-351.6', n=8)
    S(x44, 't0046', x='347.3326 349.95783 351.70783 353.70783 354.83305 356.58305 357.95664 358.95664', y='-327.84', n=8)
    S(x44, 't0047', x='358.4966 361.3714 363.1222 364.249', y='-347.52', n=4)
    x45 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f04']})
    S(x45, 't0048', x='365.9963', y='-347.52', n=1)
    S(x45, 't0049', x='356.2443 358.4943 360.2443 363.3695 365.3695 366.49473', y='-342.47999', n=6)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,212.2691,116.86194)', 'd': 'M0 0C0 1.458 1.182 2.64 2.64 2.64H35.227C36.685 2.64 37.867 1.458 37.867 0V-10.56C37.867-12.019 36.685-13.201 35.227-13.201H2.64C1.182-13.201 0-12.019 0-10.56Z', 'fill': P['c19'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,212.2691,116.860019)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0C0-18518.262 15012.01-33530.28 33530.25-33530.28H447381.8C465900-33530.28 480912-18518.262 480912 0V134117.42C480912 152635.72 465900 167647.72 447381.8 167647.72H33530.25C15012.01 167647.72 0 152635.72 0 134117.42Z'})
    x46 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x46, 't0050', x='245.318 248.943 250.318 252.318 253.693 255.068 257.568 259.818 261.193 262.568 265.068 267.318 269.818 272.068 274.068 276.068', y='-277.92', n=16)
    S(x46, 't0051', x='251.258 254.258 256.758 259.258 261.508 264.008 266.258 268.508', y='-271.92', n=8)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,177.37415,104.71283)', 'd': 'M0 0H2V-.5H0ZM3.5 0H5.5V-.5H3.5ZM7 0H9V-.5H7ZM10.5 0H12.7V-.3H12.2V-.25L12.45-.5H10.5ZM12.7-1.8V-3.8H12.2V-1.8ZM12.7-5.3V-7.3H12.2V-5.3ZM12.7-8.8V-10.8H12.2V-8.8ZM12.7-12.3V-13.949L12.45-13.699H12.801V-14.199H12.2V-12.3ZM14.301-13.699H16.301V-14.199H14.301ZM17.801-13.699H19.801V-14.199H17.801ZM20.9-13.949 18.9-11.949 24.9-13.949 18.9-15.949Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,177.37415,68.75418)', 'd': 'M0 0H2V-.5H0ZM3.5 0H5.5V-.5H3.5ZM7 0H9V-.5H7ZM10.5 0H12.7V-.3H12.2V-.25L12.45-.5H10.5ZM12.7-1.8V-3.8H12.2V-1.8ZM12.7-5.3V-7.3H12.2V-5.3ZM12.7-8.8V-10.8H12.2V-8.8ZM12.7-12.3V-14.3H12.2V-12.3ZM12.7-15.8V-17.8H12.2V-15.8ZM12.7-19.3V-21.3H12.2V-19.3ZM12.7-22.8V-24.8H12.2V-22.8ZM12.7-26.3V-28.3H12.2V-26.3ZM12.7-29.8V-31.8H12.2V-29.8ZM12.7-33.3V-35.3H12.2V-33.3ZM12.7-36.8V-38.8H12.2V-36.8ZM13.142-39.358H15.142V-39.858H13.142ZM16.642-39.358H18.642V-39.858H16.642ZM20.142-39.358H20.9V-39.858H20.142ZM20.9-39.608 18.9-37.608 24.9-39.608 18.9-41.608Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,177.37415,44.226045)', 'd': 'M0 0H2V-.5H0ZM3.5 0H5.5V-.5H3.5ZM7 0H9V-.5H7ZM10.5 0H12.7V-.3H12.2V-.25L12.45-.5H10.5ZM12.7-1.8V-3.8H12.2V-1.8ZM12.7-5.3V-7.3H12.2V-5.3ZM12.7-8.8V-10.8H12.2V-8.8ZM12.7-12.3V-14.3H12.2V-12.3ZM12.7-15.8V-17.8H12.2V-15.8ZM12.7-19.3V-21.3H12.2V-19.3ZM12.7-22.8V-24.8H12.2V-22.8ZM12.7-26.3V-28.3H12.2V-26.3ZM12.7-29.8V-31.8H12.2V-29.8ZM12.7-33.3V-35.3H12.2V-33.3ZM12.7-36.8V-38.8H12.2V-36.8ZM12.7-40.3V-42.3H12.2V-40.3ZM12.7-43.8V-45.8H12.2V-43.8ZM12.7-47.3V-49.3H12.2V-47.3ZM12.7-50.8V-52.8H12.2V-50.8ZM12.7-54.3V-56.3H12.2V-54.3ZM13.139-56.861H15.139V-57.361H13.139ZM16.639-56.861H18.639V-57.361H16.639ZM20.139-56.861H20.9V-57.361H20.139ZM20.9-57.111 18.9-55.111 24.9-57.111 18.9-59.111Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,268.20668,121.366489)', 'd': 'M0 0H3.215V1.687L6.43-1.687 3.215-5.062V-3.375H0Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,268.20668,121.365299)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0H40829.55V-21431.25L81659 21431.25 40829.55 64293.75V42862.5H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,402.66078,40.57437)', 'd': 'M0 0C0 1.128 .915 2.043 2.043 2.043H12.245C13.373 2.043 14.288 1.128 14.288 0V-8.172C14.288-9.301 13.373-10.216 12.245-10.216H2.043C.915-10.216 0-9.301 0-8.172Z', 'fill': P['c10'], 'fill-opacity': '.2', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,402.66078,40.572816)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0C0-14330.739 11617.35-25948.1 25948.08-25948.1H155505.9C169836.6-25948.1 181454-14330.739 181454 0V103789.8C181454 118120.49 169836.6 129737.9 155505.9 129737.9H25948.08C11617.35 129737.9 0 118120.49 0 103789.8Z'})
    x47 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f05']})
    S(x47, 't0052', x='381.7514', y='-330.72', n=1)
    x48 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x48, 't0053', x='385.1464', y='-329.76', n=1)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,402.42634,65.77408)', 'd': 'M0 0C0 1.106 .896 2.002 2.002 2.002H12.286C13.391 2.002 14.288 1.106 14.288 0V-8.007C14.288-9.113 13.391-10.009 12.286-10.009H2.002C.896-10.009 0-9.113 0-8.007Z', 'fill': P['c14'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,402.42634,65.77258)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0C0-14040.97 11382.45-25423.43 25423.4-25423.43H156030.6C170071.6-25423.43 181454-14040.97 181454 0V101690.17C181454 115731.07 170071.6 127113.57 156030.6 127113.57H25423.4C11382.45 127113.57 0 115731.07 0 101690.17Z'})
    x49 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f05']})
    S(x49, 't0054', x='381.5265', y='-312.96', n=1)
    x50 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x50, 't0055', x='385.0365', y='-311.76', n=1)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,402.42634,98.67319)', 'd': 'M0 0C0 1.128 .915 2.043 2.043 2.043H12.245C13.373 2.043 14.288 1.128 14.288 0V-8.172C14.288-9.301 13.373-10.216 12.245-10.216H2.043C.915-10.216 0-9.301 0-8.172Z', 'fill': P['c15'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,402.42634,98.67163)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0C0-14330.739 11617.35-25948.1 25948.08-25948.1H155505.9C169836.6-25948.1 181454-14330.739 181454 0V103789.8C181454 118120.49 169836.6 129737.9 155505.9 129737.9H25948.08C11617.35 129737.9 0 118120.49 0 103789.8Z'})
    x51 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f05']})
    S(x51, 't0056', x='381.3465', y='-289.2', n=1)
    x52 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x52, 't0057', x='384.8565', y='-288.24', n=1)
    x53 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '8', 'font-family': F['f03']})
    S(x53, 't0058', x='382.7375', y='-300.48', n=1)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,288.58628,84.51276)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c12'], 'fill-opacity': '.549'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,288.58628,84.51276)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,288.58628,60.677736)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c12'], 'fill-opacity': '.8784'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,288.58628,60.677736)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,288.58628,72.595188)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c12'], 'fill-opacity': '.3608'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,288.58628,72.595188)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    x54 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 1.40141 -1.40141 0 -125.63227 512.6263)', 'font-size': '6', 'font-family': F['f01']})
    S(x54, 't0059', x='-310.08', y='-290.369', n=1)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,266.70426,84.06207)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c24'], 'fill-opacity': '.3412'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,266.70426,84.06207)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,266.70426,60.22702)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c24'], 'fill-opacity': '.6'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,266.70426,60.22702)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,266.70426,72.14462)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c24'], 'fill-opacity': '.898'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,266.70426,72.14462)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    x55 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f05']})
    S(x55, 't0060', x='271.9496', y='-324.48', n=1)
    x56 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x56, 't0061', x='275.4596', y='-323.28', n=1)
    x57 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f05']})
    S(x57, 't0062', x='281.7573', y='-324.48', n=1)
    x58 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x58, 't0063', x='285.3823', y='-323.28', n=1)
    x59 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f05']})
    S(x59, 't0064', x='297.5252', y='-324.48', n=1)
    x60 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x60, 't0065', x='301.1502', y='-323.28', n=1)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,180.4047,75.013858)', 'd': 'M0 0 18.373-.073 18.371-.573-.002-.5ZM18.372-.323 16.384 2.685 22.372-.339 16.36-3.315Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,368.61799,69.092227)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c25'], 'fill-opacity': '.7686'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,368.61799,69.092227)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,344.78294,69.092227)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c25'], 'fill-opacity': '.4392'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,344.78294,69.092227)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,356.70054,69.092227)', 'd': 'M0 0H8.504V-8.504H0Z', 'fill': P['c25'], 'fill-opacity': '.3608'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,356.70054,69.092227)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H108000V108000H0Z'})
    x61 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x61, 't0066', x='271.837 275.462 276.837 279.087', y='-338.16', n=4)
    x62 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x62, 't0067', x='282.712 284.337 287.087 289.587 291.837 294.087 295.462 297.087 298.462 300.712 303.212', y='-338.16', n=11)
    S(x62, 't0068', x='279.022 281.772 284.022 286.272 287.647 290.147 291.772 294.022', y='-332.16', n=8)
    S(x62, 't0069', x='376.247 379.872 382.122 384.372 386.872 389.372 391.622 393.247', y='-273.84', n=8)
    S(x62, 't0070', x='375.997 379.622 381.872 383.247 386.872 389.372 390.997', y='-267.84', n=7)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,427.64595,75.40137)', 'd': 'M0 0 5.472 .085 5.465 .585-.008 .5ZM5.468 .335 3.515-2.696 9.468 .396 3.422 3.303Z'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,308.17967,135.72214)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c12'], 'd': 'M0 0C20945.55 2531.688 41891.11 5063.391 61554.37-20253.5 81217.63-45570.408 100710-151564.03 117979.4-151901.69 135248.8-152239.33 147901.7-47258.408 165171.2-22279.008 182440.6 2700.391 206891.3-5232.109 221596-2025.313'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,298.07594,134.92584)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c26'], 'd': 'M0 0C13550.49 2531.688 27100.97 5063.391 39821.9-20253.5 52542.82-45570.408 65153.16-151564.03 76325.42-151901.69 87497.69-152239.33 95683.33-47258.408 106855.6-22279.008 118027.9 2700.391 133846-5232.109 143359-2025.313'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,280.74314,135.64926)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c10'], 'd': 'M0 0C27527.74 3512.406 55055.48 7024.813 80897.96-28099.188 106740.4-63223.095 132358.3-210275.66 155054.7-210744.08 177751.1-211212.52 194380.1-65565 217076.5-30909.297 239772.9 3746.5 271907.4-7258.891 291233-2809.891'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,309.29676,122.77728)', 'd': 'M0 0H.5V-.5H0ZM1 0H1.5V-.5H1ZM2 0H2.5V-.5H2ZM3 0H3.5V-.5H3ZM4 0H4.5V-.5H4ZM5 0H5.114V-.5H5ZM0-.25 2-2.25-2-.25 2 1.75ZM5.114-.25 3.114 1.75 7.114-.25 3.114-2.25Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,294.45399,127.19537)', 'd': 'M0 0H.5V-.5H0ZM1 0H1.5V-.5H1ZM2 0H2.5V-.5H2ZM3 0H3.5V-.5H3ZM4 0H4.5V-.5H4ZM5 0H5.5V-.5H5ZM6 0H6.5V-.5H6ZM7 0H7.5V-.5H7ZM8 0H8.5V-.5H8ZM9 0H9.5V-.5H9ZM10 0H10.5V-.5H10ZM11 0H11.5V-.5H11ZM12 0H12.5V-.5H12ZM13 0H13.5V-.5H13ZM14 0H14.5V-.5H14ZM15 0H15.068V-.5H15ZM0-.25 2-2.25-2-.25 2 1.75ZM15.068-.25 13.068 1.75 17.068-.25 13.068-2.25Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,295.05308,119.300937)', 'd': 'M0 0H.5V-.5H0ZM1 0H1.5V-.5H1ZM2 0H2.5V-.5H2ZM3 0H3.5V-.5H3ZM4 0H4.5V-.5H4ZM5 0H5.5V-.5H5ZM0-.25 2-2.25-2-.25 2 1.75ZM5.801-.25 3.801 1.75 7.801-.25 3.801-2.25Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,280.25294,106.858829)', 'd': 'M0 0H38.71V-23.199H0Z', 'fill': P['c27'], 'fill-opacity': '.298'})
    x63 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x63, 't0071', x='295.5254', y='-283.92', n=1)
    x64 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '3', 'font-family': F['f06']})
    S(x64, 't0072', x='297.8104', y='-283.2', n=1)
    x65 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x65, 't0073', x='308.6013', y='-282.48', n=1)
    x66 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '3', 'font-family': F['f06']})
    S(x66, 't0074', x='310.9763', y='-281.76', n=1)
    x67 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '4', 'font-family': F['f02']})
    S(x67, 't0075', x='321.3409', y='-278.64', n=1)
    x68 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '3', 'font-family': F['f06']})
    S(x68, 't0076', x='323.7159', y='-277.92', n=1)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,305.99235,75.71457)', 'd': 'M0 0 3.785 .083 3.774 .583-.011 .5ZM3.779 .333 1.846-2.71 7.779 .421 1.714 3.288Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,380.53544,74.70068)', 'd': 'M0 0H8.661V-.5H0ZM8.661-.25 6.662 2.75 12.661-.25 6.661-3.25Z'})
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,360.14366,66.76868)', 'd': 'M0 0V3.215H-1.687L1.687 6.43 5.062 3.215H3.375V0Z', 'fill': P['c23'], 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(0,-.00011029097,.00011029097,0,360.14247,66.76868)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0H40829.55V-21431.25L81659 21431.25 40829.55 64293.75V42862.5H0Z'})
    x69 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x69, 't0077', x='290.2414 293.2414 295.7414 298.2414 300.4914 302.1164 303.4914 304.7414 308.3664 309.7414 311.7414 313.1164 314.7414 316.1164 318.6164 321.1164 322.4914 323.8664 326.3664', y='-260.16', n=19)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,316.89323,69.543888)', 'd': 'M0 0C0 1.1 .891 1.991 1.991 1.991H10.134C11.234 1.991 12.125 1.1 12.125 0V-7.964C12.125-9.063 11.234-9.955 10.134-9.955H1.991C.891-9.955 0-9.063 0-7.964Z', 'fill': P['c28'], 'fill-opacity': '.4', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,316.89323,69.54248)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0C0-13965.03 11320.89-25285.92 25285.92-25285.92H128703.1C142668.1-25285.92 153989-13965.03 153989 0V101140.18C153989 115105.17 142668.1 126426.08 128703.1 126426.08H25285.92C11320.89 126426.08 0 115105.17 0 101140.18Z'})
    x70 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f05']})
    S(x70, 't0078', x='316.8434 321.5384 323.6634 325.0384', y='-310.56', n=4)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,333.88786,75.47452)', 'd': 'M0 0 3.776 .025 3.773 .525-.003 .5ZM3.775 .275 1.795-2.738 7.774 .302 1.754 3.262Z'})
    x71 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x71, 't0079', x='309.334 312.959 315.459 317.959 319.584 321.834 324.334 326.584 327.959 329.334 331.834', y='-300.96', n=11)
    S(x71, 't0080', x='312.959 315.709 318.209 320.709 322.959 324.334 325.709 328.209 330.709', y='-294.96', n=9)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,212.31439,146.78134)', 'd': 'M0 0C0 1.458 1.182 2.64 2.64 2.64H35.227C36.685 2.64 37.867 1.458 37.867 0V-10.561C37.867-12.019 36.685-13.201 35.227-13.201H2.64C1.182-13.201 0-12.019 0-10.561Z', 'fill': P['c29'], 'fill-opacity': '.298', 'fill-rule': 'evenodd'})
    E(g7, 'path', {'transform': 'matrix(.00011029097,0,0,.00011029097,212.31439,146.77942)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M0 0C0-18518.262 15012.01-33530.28 33530.25-33530.28H447381.8C465900-33530.28 480912-18518.262 480912 0V134117.42C480912 152635.72 465900 167647.72 447381.8 167647.72H33530.25C15012.01 167647.72 0 152635.72 0 134117.42Z'})
    x72 = E(g7, 'text', {'xml:space': 'preserve', 'transform': 'matrix(1.40141 0 -0 1.40141 -125.63227 512.6263)', 'font-size': '5', 'font-family': F['f04']})
    S(x72, 't0081', x='247.935 250.935 253.435 255.935 257.31 258.685 260.06 262.56 264.185 265.56 268.06 271.935', y='-256.56', n=12)
    S(x72, 't0082', x='255.185 258.185 260.685 262.685', y='-250.56', n=4)
    E(g7, 'path', {'transform': 'matrix(1.40141,0,0,-1.40141,177.37415,104.71283)', 'd': 'M0 0H2V-.5H0ZM3.5 0H5.5V-.5H3.5ZM7 0H9V-.5H7ZM10.5 0H12.716V-.284H12.216V-.25L12.466-.5H10.5ZM12.716-1.784V-3.784H12.216V-1.784ZM12.716-5.284V-7.284H12.216V-5.284ZM12.716-8.784V-10.784H12.216V-8.784ZM12.716-12.284V-14.284H12.216V-12.284ZM12.716-15.784V-17.784H12.216V-15.784ZM12.716-19.284V-21.284H12.216V-19.284ZM12.716-22.784V-24.784H12.216V-22.784ZM12.716-26.284V-28.284H12.216V-26.284ZM12.716-29.784V-31.784H12.216V-29.784ZM12.716-33.284V-35.284H12.216V-33.284ZM13.951-35.049H15.951V-35.549H13.951ZM17.451-35.049H19.451V-35.549H17.451ZM20.932-35.299 18.932-33.299 24.932-35.299 18.932-37.299Z'})
    E(g6, 'g', {'clip-path': 'url(#clip_4)'})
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
