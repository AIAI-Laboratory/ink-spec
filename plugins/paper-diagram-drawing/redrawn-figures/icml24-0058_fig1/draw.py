"""Dựng lại hình icml24-0058_fig1 dưới dạng SVG có thể chỉnh sửa.

NaturalSpeech 3: Zero-Shot Speech Synthesis with Factorized Codec and Diffusion Models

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
    'width': '230.87998',
    'height': '175.20001',
    'viewBox': '0 0 230.87998 175.20001',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#fbe5d6',
    'c03': '#172c51',
    'c04': '#000000',
    'c05': '#dae3f3',
    'c06': '#d9d9d9',
    'c07': '#f8cbad',
    'c08': '#ffe699',
    'c09': '#fff2cc',
    'c10': '#e2f0d9',
}
P = PALETTE

FONTS = {
    'f01': "Calibri-Bold, Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAC+Calibri-Bold, Calibri, 'Segoe UI', sans-serif
    'f02': "Calibri-Bold, Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAE+Calibri-Bold, Calibri, 'Segoe UI', sans-serif
    'f03': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAG+CambriaMath, sans-serif
    'f04': "CambriaMath, 'Cambria Math', Cambria, Caladea, 'STIX Two Math', STIXGeneral, serif",  # PDF gốc: AAAAAI+CambriaMath, sans-serif
    'f05': "Calibri-Bold, Calibri, 'Segoe UI', Carlito, sans-serif",  # PDF gốc: AAAAAK+Calibri-Bold, Calibri, 'Segoe UI', sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Factorized',
    't0002': ' ',
    't0003': 'Diffusion',
    't0004': 'IC',
    't0005': 'In',
    't0006': '-',
    't0007': 'Context Learning',
    't0008': 'Codec Decoder',
    't0009': 'Codec Encoder',
    't0010': 'S',
    't0011': 'peech',
    't0012': '𝒙',
    't0013': 'S',
    't0014': 'peech',
    't0015': '𝒙',
    't0016': '𝒛',
    't0017': '𝒑',
    't0018': '𝒛',
    't0019': '𝒄',
    't0020': '𝒛',
    't0021': '𝒅',
    't0022': '𝒉',
    't0023': '𝒕',
    't0024': 'Text',
    't0025': '𝒚',
    't0026': 'Prosody/Content/Detail Codes',
    't0027': 'Timbre Embedding',
    't0028': '𝒛',
    't0029': '𝒑',
    't0030': '/',
    't0031': '𝒄',
    't0032': '/',
    't0033': '𝒅',
    't0034': '𝒉',
    't0035': '𝒕',
    't0036': 'Detail',
    't0037': ' ',
    't0038': 'Diffusion',
    't0039': 'Content',
    't0040': ' ',
    't0041': 'Diffusion',
    't0042': 'Prosody',
    't0043': ' ',
    't0044': 'Diffusion',
    't0045': 'Duration',
    't0046': ' ',
    't0047': 'Diffusion',
    't0048': 'IC',
    't0049': 'Phoneme',
    't0050': ' ',
    't0051': 'Encoder',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-308.72,576.14)', 'd': 'M308.72 400.94H539.6V576.14H308.72Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,176.12003)', 'd': 'M0 0H168.944V128.07H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M0 0H468V227H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M0 .2000051H467.76V227.00002H0Z'})
    g6 = E(root, 'g', {'clip-path': 'url(#clip_1)'})
    g7 = E(g6, 'g', {'clip-path': 'url(#clip_2)'})
    g8 = E(g7, 'g', {'clip-path': 'url(#clip_3)'})
    g9 = E(g8, 'g', {'clip-path': 'url(#clip_4)'})
    E(g9, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M0 227H467.76V.2000051H0Z', 'fill': P['c01']})
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M0 227H467.75V.2500059H0Z', 'fill': P['c01']})
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M2.698583 193.8099H68.18535V110.5456H2.698583Z', 'fill': P['c02']})
    E(g8, 'path', {'transform': 'matrix(.00010907087,0,0,.00010907087,2.4580785,44.69101)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H831682V1057457H0Z'})
    x10 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 13.270765 374.38233)', 'font-size': '25', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x10, 't0001', x='0 11.4575 23.965 34.372499 43.23 56.762498 65.619998 71.877498 81.759998 94.267498', y='-945', n=10)
    x11 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 49.11282 374.38233)', 'font-size': '25', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x11, 't0002', x='0', y='-945', n=1)
    x12 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 51.017469 374.38233)', 'font-size': '25', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x12, 't0003', x='0 15.625002 21.875002 29.7 37.525 51.075 60.975004 67.225 80.775', y='-945', n=9)
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M10.08961 221.1147C10.08961 223.0478 11.65668 224.6149 13.58976 224.6149 15.52285 224.6149 17.08992 223.0478 17.08992 221.1147 17.08992 219.1816 15.52285 217.6146 13.58976 217.6146 11.65668 217.6146 10.08961 219.1816 10.08961 221.1147Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.00010907087,0,0,.00010907087,12.69613,2.019928)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 44452C0 19901.84 19901.84 0 44452 0 69002.16 0 88904 19901.84 88904 44452 88904 69002.16 69002.16 88904 44452 88904 19901.84 88904 0 69002.16 0 44452Z'})
    x13 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 14.381267 324.18269)', 'font-size': '25', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x13, 't0004', x='0 6.7700006', y='-945', n=2)
    x14 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 27.489193 324.51515)', 'font-size': '25', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x14, 't0005', x='0 6.7700006', y='-945', n=2)
    x15 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 34.242044 324.51515)', 'font-size': '25', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x15, 't0006', x='0', y='-945', n=1)
    x16 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 36.839296 324.51515)', 'font-size': '25', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x16, 't0007', x='0 13.020001 26.565003 40.110006 48.955007 61.450006 72.895008 81.740009 87.46001 97.88001 110.375019 122.87002 131.71503 145.26003 151.50504 165.05004', y='-945', n=16)
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M104.8712 188.5872H164.0247V177.3017H104.8712Z', 'fill': P['c05']})
    E(g8, 'path', {'transform': 'matrix(.00010907087,0,0,.00010907087,143.9876,51.925508)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H751250V143326H0Z'})
    x17 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 154.82913 377.7068)', 'font-size': '29.16667', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x17, 't0008', x='0 15.624586 31.249173 46.873758 61.44834 73.42709 80.18501 98.40543 112.98002 124.95877 140.58336 156.20795 170.78253', y='-945', n=13)
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M134.823 188.5872V193.9409H134.073V188.5872ZM136.448 192.9408 134.448 196.9409 132.448 192.9409Z'})
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M105.1128 130.8249H164.0247V119.1738H105.1128Z', 'fill': P['c05']})
    E(g8, 'path', {'transform': 'matrix(.00010907087,0,0,.00010907087,144.32225,131.93784)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 0H748181V147969H0Z'})
    x18 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 155.51605 458.15925)', 'font-size': '29.16667', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x18, 't0009', x='0 15.624586 31.249173 46.873758 61.44834 73.42709 80.18501 94.234607 109.85919 121.837947 137.46254 153.08713 167.66172', y='-945', n=13)
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M134.9438 110.5455 134.9439 116.1738H134.1939L134.1938 110.5455ZM136.5689 115.1738 134.5689 119.1738 132.5689 115.1738Z'})
    x19 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 169.20058 352.1083)', 'font-size': '25', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x19, 't0010', x='0', y='-945', n=1)
    x20 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 173.18303 352.1083)', 'font-size': '25', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x20, 't0011', x='0 13.5425009 26.035 38.5275 48.945', y='-945', n=5)
    x21 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 195.86569 352.1083)', 'font-size': '25', 'font-family': F['f03']})
    S(x21, 't0012', x='0', y='-945', n=1)
    x22 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 168.41574 483.09284)', 'font-size': '25', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x22, 't0013', x='0', y='-945', n=1)
    x23 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 172.39818 483.09284)', 'font-size': '25', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x23, 't0014', x='0 13.5425009 26.035 38.5275 48.945', y='-945', n=5)
    x24 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 195.08084 483.09284)', 'font-size': '25', 'font-family': F['f03']})
    S(x24, 't0015', x='0', y='-945', n=1)
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M84.40992 158.6434C84.40992 159.8066 85.35289 160.7496 86.5161 160.7496H123.2262C124.3894 160.7496 125.3324 159.8066 125.3324 158.6434V150.219C125.3324 149.0558 124.3894 148.1128 123.2262 148.1128H86.5161C85.35289 148.1128 84.40992 149.0558 84.40992 150.219Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.00010907087,0,0,.00010907087,115.64462,90.486148)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-dasharray': '28575,9525', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 26748.59C0 11975.75 11975.71 0 26748.5 0H492966.5C507739.3 0 519715 11975.75 519715 26748.59V133738.4C519715 148511.3 507739.3 160487 492966.5 160487H26748.5C11975.71 160487 0 148511.3 0 133738.4Z'})
    x25 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 127.71135 416.27076)', 'font-size': '25', 'font-family': F['f03']})
    S(x25, 't0016', x='0', y='-945', n=1)
    x26 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 132.0401 417.933)', 'font-size': '16.66667', 'font-family': F['f04']})
    S(x26, 't0017', x='0', y='-945', n=1)
    x27 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 140.005 416.27076)', 'font-size': '25', 'font-family': F['f03']})
    S(x27, 't0018', x='0', y='-945', n=1)
    x28 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 144.33376 417.933)', 'font-size': '16.66667', 'font-family': F['f04']})
    S(x28, 't0019', x='0', y='-945', n=1)
    x29 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 151.60605 416.27076)', 'font-size': '25', 'font-family': F['f03']})
    S(x29, 't0020', x='0', y='-945', n=1)
    x30 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 155.9348 417.933)', 'font-size': '16.66667', 'font-family': F['f04']})
    S(x30, 't0021', x='0', y='-945', n=1)
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M145.8835 158.6435C145.8835 159.8067 146.8265 160.7496 147.9897 160.7496H180.0597C181.2229 160.7496 182.1658 159.8067 182.1658 158.6435V150.219C182.1658 149.0558 181.2229 148.1128 180.0597 148.1128H147.9897C146.8265 148.1128 145.8835 149.0558 145.8835 150.219Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.00010907087,0,0,.00010907087,200.79782,90.486148)', 'stroke-width': '12700', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M0 26748.17C0 11975.56 11975.53 0 26748.11 0H434036.9C448809.5 0 460785 11975.56 460785 26748.17V133738.8C460785 148511.4 448809.5 160487 434036.9 160487H26748.11C11975.53 160487 0 148511.4 0 133738.8Z'})
    x31 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 220.90554 416.6032)', 'font-size': '25', 'font-family': F['f03']})
    S(x31, 't0022', x='0', y='-945', n=1)
    x32 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 226.10002 418.26545)', 'font-size': '16.66667', 'font-family': F['f04']})
    S(x32, 't0023', x='0', y='-945', n=1)
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M134.9438 130.8248V139.8438H104.8712L105.2462 139.4688V145.1128H104.4962V139.0938H134.5688L134.1938 139.4688V130.8248ZM106.8712 144.1128 104.8712 148.1128 102.8712 144.1128Z'})
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M134.1938 130.8248V139.8438H164.0248L163.6498 139.4688V145.1128H164.3998V139.0938H134.5688L134.9438 139.4688V130.8248ZM162.0248 144.1128 164.0248 148.1128 166.0248 144.1128Z'})
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M104.4961 160.7496V169.4006H134.4479L134.0729 169.0256V174.3017H134.8229V168.6506H104.8711L105.2461 169.0256V160.7496ZM132.4479 173.3017 134.4479 177.3017 136.4479 173.3017Z'})
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M164.3998 160.7496V169.4007H134.448L134.823 169.0257V174.3018H134.073V168.6507H164.0248L163.6498 169.0257V160.7496ZM136.448 173.3018 134.448 177.3018 132.448 173.3018Z'})
    x33 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 37.018815 485.41999)', 'font-size': '25', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x33, 't0024', x='0 12.500002 25.000002 36.45', y='-945', n=4)
    x34 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 53.987516 485.41999)', 'font-size': '25', 'font-family': F['f03']})
    S(x34, 't0025', x='0', y='-945', n=1)
    x35 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 27.489193 335.15345)', 'font-size': '25', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x35, 't0026', x='0 13.5425009 22.385 35.927499 45.819997 59.362497 72.905 84.8975 95.84 108.8575 122.4 135.9425 144.81 157.3025 170.845 179.7125 190.65499 206.27249 218.765 227.63249 240.12499 246.3675 252.61 258.3525 271.37 284.9125 298.45503 310.9475', y='-945', n=28)
    x36 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 27.488972 347.78648)', 'font-size': '25', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x36, 't0027', x='0 12.500002 18.750002 39.050004 52.600004 61.45 73.950008 79.675 91.65 111.950008 125.50001 138.00002 151.55002 165.10002 171.35002 184.90003', y='-945', n=16)
    x37 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 2.1580234 333.4912)', 'font-size': '25', 'font-family': F['f03']})
    S(x37, 't0028', x='0', y='-945', n=1)
    x38 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 6.4867737 335.15345)', 'font-size': '16.66667', 'font-family': F['f04']})
    S(x38, 't0029', x='0', y='-945', n=1)
    x39 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 10.296073 335.15345)', 'font-size': '16.66667', 'font-family': F['f04']})
    S(x39, 't0030', x='0', y='-945', n=1)
    x40 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 13.239626 335.15345)', 'font-size': '16.66667', 'font-family': F['f04']})
    S(x40, 't0031', x='0', y='-945', n=1)
    x41 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 16.356328 335.15345)', 'font-size': '16.66667', 'font-family': F['f04']})
    S(x41, 't0032', x='0', y='-945', n=1)
    x42 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 19.299876 335.15345)', 'font-size': '16.66667', 'font-family': F['f04']})
    S(x42, 't0033', x='0', y='-945', n=1)
    x43 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 15.668686 347.12159)', 'font-size': '25', 'font-family': F['f03']})
    S(x43, 't0034', x='0', y='-945', n=1)
    x44 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 20.863186 348.7838)', 'font-size': '16.66667', 'font-family': F['f04']})
    S(x44, 't0035', x='0', y='-945', n=1)
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M6.69811 180.6954H64.47417V172.4193H6.69811Z', 'fill': P['c06']})
    E(g8, 'path', {'transform': 'matrix(.00010907087,0,0,.00010907087,7.9982235,62.857225)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H733756V105107H0Z'})
    x45 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 24.984972 385.3531)', 'font-size': '20.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x45, 't0036', x='0 13.541665 24.479163 31.77083 42.708333 47.916669', y='-945', n=6)
    x46 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 42.64627 385.3531)', 'font-size': '20.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x46, 't0037', x='0', y='-945', n=1)
    x47 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 44.204626 385.3531)', 'font-size': '20.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x47, 't0038', x='0 13.541665 18.749999 25.520833 32.291666 43.749998 52.604166 57.812498 69.27083', y='-945', n=9)
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M6.69811 166.6544H64.47417V158.3783H6.69811Z', 'fill': P['c07']})
    E(g8, 'path', {'transform': 'matrix(.00010907087,0,0,.00010907087,7.9982235,82.30681)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H733756V105107H0Z'})
    x48 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 21.95482 404.96754)', 'font-size': '20.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x48, 't0039', x='0 11.458333 22.916666 34.374998 41.66666 52.60416 64.06249', y='-945', n=7)
    x49 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 45.676374 404.96754)', 'font-size': '20.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x49, 't0040', x='0', y='-945', n=1)
    x50 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 47.234724 404.96754)', 'font-size': '20.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x50, 't0041', x='0 13.541665 18.749999 25.520833 32.291666 43.749998 52.604166 57.812498 69.27083', y='-945', n=9)
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M6.69811 153.0246H64.47417V144.7485H6.69811Z', 'fill': P['c08']})
    E(g8, 'path', {'transform': 'matrix(.00010907087,0,0,.00010907087,7.9982235,101.18681)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H733756V105107H0Z'})
    x51 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 21.695067 423.58464)', 'font-size': '20.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x51, 't0042', x='0 11.458332 19.27083 30.729165 39.583333 51.041666 62.499998', y='-945', n=7)
    x52 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 45.93607 423.58464)', 'font-size': '20.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x52, 't0043', x='0', y='-945', n=1)
    x53 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 47.49442 423.58464)', 'font-size': '20.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x53, 't0044', x='0 13.541665 18.749999 25.520833 32.291666 43.749998 52.604166 57.812498 69.27083', y='-945', n=9)
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M6.69811 138.9836H64.47417V130.7075H6.69811Z', 'fill': P['c09']})
    E(g8, 'path', {'transform': 'matrix(.00010907087,0,0,.00010907087,7.9982235,120.63641)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H733756V105107H0Z'})
    x54 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 20.656167 443.19905)', 'font-size': '20.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x54, 't0045', x='0 13.541665 24.999995 32.812494 43.749994 51.041658 56.24999 67.70832', y='-945', n=8)
    x55 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 46.97497 443.19905)', 'font-size': '20.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x55, 't0046', x='0', y='-945', n=1)
    x56 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 48.53332 443.19905)', 'font-size': '20.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x56, 't0047', x='0 13.541665 18.749999 25.520833 32.291666 43.749998 52.604166 57.812498 69.27083', y='-945', n=9)
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M35.96114 166.6544 35.96118 169.4193H35.21118L35.21114 166.6544ZM37.58616 168.4193 35.58622 172.4193 33.58616 168.4193Z'})
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M35.96114 153.0246 35.96118 155.3783H35.21118L35.21114 153.0247ZM37.58616 154.3782 35.58622 158.3783 33.58616 154.3783Z'})
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M35.96114 138.9836 35.96118 141.7485H35.21118L35.21114 138.9836ZM37.58616 140.7485 35.58622 144.7485 33.58616 140.7485Z'})
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M3.634882 189.4442C3.634882 191.3773 5.201956 192.9443 7.135039 192.9443 9.068123 192.9443 10.6352 191.3773 10.6352 189.4442 10.6352 187.5111 9.068123 185.944 7.135039 185.944 5.201956 185.944 3.634882 187.5111 3.634882 189.4442Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g8, 'path', {'transform': 'matrix(.00010907087,0,0,.00010907087,3.7550398,45.890047)', 'stroke-width': '6350', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M0 44452C0 19901.84 19901.84 0 44452 0 69002.16 0 88904 19901.84 88904 44452 88904 69002.16 69002.16 88904 44452 88904 19901.84 88904 0 69002.16 0 44452Z'})
    x57 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 5.440184 368.0658)', 'font-size': '25', 'font-family': F['f01'], 'font-weight': 'bold'})
    S(x57, 't0048', x='0 6.7700006', y='-945', n=2)
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M64.47417 162.8913H74.81705V154.4312L74.44205 154.8062H81.40992V154.0562H74.06705V162.5163L74.44205 162.1413H64.47417ZM80.40992 156.4312 84.40992 154.4312 80.40992 152.4312Z'})
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M64.47417 148.5115H74.81705V154.4312L74.44205 154.0562H81.40992V154.8062H74.06705V148.8865L74.44205 149.2615H64.47417ZM80.40992 152.4312 84.40992 154.4312 80.40992 156.4312Z'})
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M64.47417 176.9323H74.81705V154.4312L74.44205 154.8062H81.40992V154.0562H74.06705V176.5573L74.44205 176.1823H64.47417ZM80.40992 156.4312 84.40992 154.4312 80.40992 152.4312Z'})
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M6.69811 124.7642H64.47417V116.488H6.69811Z', 'fill': P['c10']})
    E(g8, 'path', {'transform': 'matrix(.00010907087,0,0,.00010907087,7.9982235,140.33313)', 'stroke-width': '9525', 'stroke-linecap': 'butt', 'stroke-miterlimit': '8', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c03'], 'd': 'M0 0H733756V105107H0Z'})
    x58 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 21.002467 462.8135)', 'font-size': '20.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x58, 't0049', x='0 11.458332 22.916665 34.374998 45.833326 56.770826 74.47916', y='-945', n=7)
    x59 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 49.39907 462.8135)', 'font-size': '20.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x59, 't0050', x='0', y='-945', n=1)
    x60 = E(g8, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.332448 0 -0 .332448 50.95742 462.8135)', 'font-size': '20.83333', 'font-family': F['f05'], 'font-weight': 'bold'})
    S(x60, 't0051', x='0 10.416666 21.874999 30.729165 42.187498 53.64583 64.58333', y='-945', n=7)
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M35.96114 124.7642 35.96118 127.7075H35.21118L35.21114 124.7642ZM37.58617 126.7075 35.58622 130.7075 33.58617 126.7075Z'})
    E(g8, 'path', {'transform': 'matrix(1.3852,0,0,-1.3852,-1.2799988,313.1565)', 'd': 'M35.96114 108.9137 35.96119 113.488H35.21119L35.21114 108.9137ZM37.58618 112.488 35.58622 116.488 33.58618 112.4881Z'})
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
