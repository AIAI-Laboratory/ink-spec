"""Dựng lại hình acl25-0045_fig1 dưới dạng SVG có thể chỉnh sửa.

Distilling an End-to-End Voice Assistant Without Instruction Training Data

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
    'width': '384.96003',
    'height': '210.23999',
    'viewBox': '0 0 384.96003 210.23999',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#cc0000',
    'c02': '#1155cc',
    'c03': '#f4cccc',
    'c04': '#3c78d8',
    'c05': '#fff2cc',
    'c06': '#666666',
    'c07': '#ead1dc',
    'c08': '#ffffff',
    'c09': '#000000',
    'c10': '#c9daf8',
    'c11': '#3d85c6',
}
P = PALETTE

FONTS = {
    'f01': "Roboto-Regular, Roboto, 'Liberation Sans', sans-serif",  # PDF gốc: MUFUZY+Roboto-Regular, sans-serif
    'f02': "AnonymousPro-Regular, AnonymousPro, 'Anonymous Pro', 'Courier New', Courier, 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: MUFUZY+AnonymousPro-Regular, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Llama ',
    't0002': ' ',
    't0003': 'Decoder',
    't0004': 'Whisper Encoder',
    't0005': 'Stacked',
    't0006': 'Transformer ',
    't0007': 'Blocks',
    't0008': 'Stacked',
    't0009': 'Transformer ',
    't0010': 'Blocks',
    't0011': 'Convolution',
    't0012': 'Convolution',
    't0013': 'Hidden States',
    't0014': 'Linear',
    't0015': 'Embedding Layer',
    't0016': 'Transcription',
    't0017': 'Input Audio',
    't0018': 'Response to Audio',
    't0019': 'Response to Text',
    't0020': 'Q-Former',
    't0021': 'Initialized from ',
    't0022': 'Whisper Decoder',
    't0023': 'Minimize L2 ',
    't0024': 'Distance',
    't0025': 'Audio Tokens',
    't0026': 'Text Tokens',
    't0027': 'Minimize KL',
    't0028': 'Divergence',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-104.86,770.83)', 'd': 'M104.86 560.59H489.82V770.83H104.86Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(1.00005,0,0,-1.00005,-104.873,770.848)', 'd': 'M0 0H595.276V841.89H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.40538026,0,0,-.40538026,.0132369999,209.37)', 'd': 'M0 0H951V517H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M0 0H483205V263110H0V0Z'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M7004.1447 155654H137493.35V225272.69H7004.1447Z', 'clip-rule': 'evenodd'})
    g7 = E(root, 'g', {})
    g8 = E(g7, 'g', {'clip-path': 'url(#clip_1)'})
    g9 = E(g8, 'g', {})
    g10 = E(g9, 'g', {'clip-path': 'url(#clip_2)'})
    g11 = E(g10, 'g', {})
    g12 = E(g11, 'g', {'clip-path': 'url(#clip_3)'})
    g13 = E(g12, 'g', {'clip-path': 'url(#clip_4)'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M0 0H483205V263110H0Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M265339.5 196939V182806.74H327295.5V168679', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c01'], 'd': 'M265339.5 196939V182806.74H327295.5V172596.16'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M327295.5 172596.16 328580.9 173881.57 327295.5 170349.96 326010.1 173881.57Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M327295.5 172596.16 328580.9 173881.57 327295.5 170349.96 326010.1 173881.57Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M391884.5 196939V182806.74H327300.5V168679', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M391884.5 196939V182806.74H327300.5V172596.16'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M327300.5 172596.16 328585.9 173881.57 327300.5 170349.96 326015.1 173881.57Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M327300.5 172596.16 328585.9 173881.57 327300.5 170349.96 326015.1 173881.57Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M393780.14 155926.27V155926.27C393780.14 162966.83 388072.64 168674.33 381032.1 168674.33H273559.48C270178.48 168674.33 266935.98 167331.24 264545.23 164940.5 262154.5 162549.78 260811.4 159307.27 260811.4 155926.27V104935.6C260811.4 97895.05 266518.9 92187.558 273559.48 92187.558H381032.1C388072.64 92187.558 393780.14 97895.05 393780.14 104935.6Z', 'fill': P['c03'], 'fill-opacity': '.6516', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M393780.14 155926.27V155926.27C393780.14 162966.83 388072.64 168674.33 381032.1 168674.33H273559.48C270178.48 168674.33 266935.98 167331.24 264545.23 164940.5 262154.5 162549.78 260811.4 159307.27 260811.4 155926.27V104935.6C260811.4 97895.05 266518.9 92187.558 273559.48 92187.558H381032.1C388072.64 92187.558 393780.14 97895.05 393780.14 104935.6Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M396415.35 110095.949V150765.92H386471.45V110095.949Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x14 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .3040352 -.3040352 0 316.34977 87.64416)', 'font-size': '18.666666', 'font-family': F['f01']})
    S(x14, 't0001', x='27.76588 37.808549 42.325883 52.461885 68.81389 78.94989', y='26.919999', n=6)
    x15 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .3040352 -.3040352 0 316.34977 87.64416)', 'font-size': '18.666666', 'font-family': F['f01']})
    S(x15, 't0002', x='83.59799', y='26.919999', n=1)
    x16 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 .3040352 -.3040352 0 316.34977 87.64416)', 'font-size': '18.666666', 'font-family': F['f01']})
    S(x16, 't0003', x='18.752034 30.978699 40.853368 50.616037 61.256036 71.765369 81.64003', y='49.319997', n=7)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M6809.2185 23647.93V23647.93C6809.2185 12616.591 15751.885 3673.9234 26783.225 3673.9234H117315.83C122613.269 3673.9234 127693.73 5778.3215 131439.58 9524.174 135185.44 13270.027 137289.83 18350.495 137289.83 23647.93V103541.558C137289.83 114572.9 128347.167 123515.56 117315.83 123515.56H26783.225C15751.885 123515.56 6809.2185 114572.9 6809.2185 103541.558Z', 'fill': P['c05'], 'fill-opacity': '.457', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M6809.2185 23647.93V23647.93C6809.2185 12616.591 15751.885 3673.9234 26783.225 3673.9234H117315.83C122613.269 3673.9234 127693.73 5778.3215 131439.58 9524.174 135185.44 13270.027 137289.83 18350.495 137289.83 23647.93V103541.558C137289.83 114572.9 128347.167 123515.56 117315.83 123515.56H26783.225C15751.885 123515.56 6809.2185 114572.9 6809.2185 103541.558Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M10205.248 95456.18V31733.303H19963.084V95456.18Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x17 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(0 -.3040352 .3040352 0 8.15695 75.96174)', 'font-size': '18.666666', 'font-family': F['f01']})
    S(x17, 't0004', x='13.487251 30.044585 40.31125 44.828584 54.441919 64.91392 74.78858 81.097919 85.70858 96.31125 106.59658 116.359249 126.999248 137.50858 147.38324', y='26.919999', n=15)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M104160.51 34895.083V24107.083', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M104160.51 34895.083V26393.083'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M104789.82 26393.083 104160.51 24664.067 103531.199 26393.083Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M104789.82 26393.083 104160.51 24664.067 103531.199 26393.083Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M362240.17 127334.71V127334.71C365014.9 127334.71 367264.26 129584.08 367264.26 132358.82V152454.61C367264.26 153787.1 366734.95 155064.99 365792.76 156007.19 364850.54 156949.39 363572.64 157478.72 362240.17 157478.72H275844.39C273069.64 157478.72 270820.26 155229.35 270820.26 152454.61V132358.82C270820.26 129584.08 273069.64 127334.71 275844.39 127334.71Z', 'fill': P['c07'], 'fill-opacity': '.5701', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M362240.17 127334.71V127334.71C365014.9 127334.71 367264.26 129584.08 367264.26 132358.82V152454.61C367264.26 153787.1 366734.95 155064.99 365792.76 156007.19 364850.54 156949.39 363572.64 157478.72 362240.17 157478.72H275844.39C273069.64 157478.72 270820.26 155229.35 270820.26 152454.61V132358.82C270820.26 129584.08 273069.64 127334.71 275844.39 127334.71Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M366550.17 123556.21V123556.21C369324.9 123556.21 371574.26 125805.58 371574.26 128580.31V148676.11C371574.26 150008.6 371044.95 151286.49 370102.76 152228.69 369160.54 153170.89 367882.64 153700.22 366550.17 153700.22H280154.39C277379.64 153700.22 275130.26 151450.85 275130.26 148676.11V128580.31C275130.26 125805.58 277379.64 123556.21 280154.39 123556.21Z', 'fill': P['c07'], 'fill-opacity': '.5701', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M366550.17 123556.21V123556.21C369324.9 123556.21 371574.26 125805.58 371574.26 128580.31V148676.11C371574.26 150008.6 371044.95 151286.49 370102.76 152228.69 369160.54 153170.89 367882.64 153700.22 366550.17 153700.22H280154.39C277379.64 153700.22 275130.26 151450.85 275130.26 148676.11V128580.31C275130.26 125805.58 277379.64 123556.21 280154.39 123556.21Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M370871.76 120346.45V120346.45C373646.73 120346.45 375896.26 122596.01 375896.26 125370.98V145468.46C375896.26 146801.05 375366.9 148079.05 374424.64 149021.33 373482.35 149963.61 372204.35 150492.97 370871.76 150492.97H284477.29C281702.3 150492.97 279452.76 148243.42 279452.76 145468.46V125370.98C279452.76 122596.01 281702.3 120346.45 284477.29 120346.45Z', 'fill': P['c07'], 'fill-opacity': '.5701', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M370871.76 120346.45V120346.45C373646.73 120346.45 375896.26 122596.01 375896.26 125370.98V145468.46C375896.26 146801.05 375366.9 148079.05 374424.64 149021.33 373482.35 149963.61 372204.35 150492.97 370871.76 150492.97H284477.29C281702.3 150492.97 279452.76 148243.42 279452.76 145468.46V125370.98C279452.76 122596.01 281702.3 120346.45 284477.29 120346.45Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M302033.79 121131.089H353315.26V123385.558H302033.79Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x18 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 241.03397 96.45012)', 'font-size': '18.666666', 'font-family': F['f01']})
    S(x18, 't0005', x='33.9214 44.99073 51.076066 61.212068 70.97473 80.25207 90.12673', y='14.837246', n=7)
    x19 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 241.03397 96.45012)', 'font-size': '18.666666', 'font-family': F['f01']})
    S(x19, 't0006', x='16.080685 26.534016 32.48868 42.624685 52.910017 62.52335 69.00069 79.640689 85.95002 102.30202 112.17668 118.486019', y='37.237245', n=12)
    x20 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 241.03397 96.45012)', 'font-size': '18.666666', 'font-family': F['f01']})
    S(x20, 't0007', x='39.487249 51.097917 55.61525 66.25525 76.017917 85.46325', y='59.63724', n=6)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M327295.5 165894.1V158742.1', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M327295.5 165894.1V161028.1'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M327924.8 161028.1 327295.5 159299.08 326666.2 161028.1Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M327924.8 161028.1 327295.5 159299.08 326666.2 161028.1Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M315103.5 165894.1V158742.1', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M315103.5 165894.1V161028.1'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M315732.8 161028.1 315103.5 159299.08 314474.2 161028.1Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M315732.8 161028.1 315103.5 159299.08 314474.2 161028.1Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M339487.5 165894.1V158742.1', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M339487.5 165894.1V161028.1'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M340116.8 161028.1 339487.5 159299.08 338858.2 161028.1Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M340116.8 161028.1 339487.5 159299.08 338858.2 161028.1Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M351679.5 165894.1V158742.1', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M351679.5 165894.1V161028.1'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M352308.8 161028.1 351679.5 159299.08 351050.2 161028.1Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M352308.8 161028.1 351679.5 159299.08 351050.2 161028.1Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M302911.5 165894.1V158742.1', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M302911.5 165894.1V161028.1'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M303540.8 161028.1 302911.5 159299.08 302282.2 161028.1Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M303540.8 161028.1 302911.5 159299.08 302282.2 161028.1Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M327674.5 119735.97V112583.97', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M327674.5 119735.97V114869.97'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M328303.8 114869.97 327674.5 113140.95 327045.2 114869.97Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M328303.8 114869.97 327674.5 113140.95 327045.2 114869.97Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M315482.5 119735.97V112583.97', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M315482.5 119735.97V114869.97'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M316111.8 114869.97 315482.5 113140.95 314853.2 114869.97Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M316111.8 114869.97 315482.5 113140.95 314853.2 114869.97Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M339866.5 119735.97V112583.97', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M339866.5 119735.97V114869.97'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M340495.8 114869.97 339866.5 113140.95 339237.2 114869.97Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M340495.8 114869.97 339866.5 113140.95 339237.2 114869.97Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M352058.5 119735.97V112583.97', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M352058.5 119735.97V114869.97'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M352687.8 114869.97 352058.5 113140.95 351429.2 114869.97Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M352687.8 114869.97 352058.5 113140.95 351429.2 114869.97Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M79776.51 34895.083V24107.083', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M79776.51 34895.083V26393.083'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M80405.82 26393.083 79776.51 24664.067 79147.199 26393.083Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M80405.82 26393.083 79776.51 24664.067 79147.199 26393.083Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M79776.51 34895.083V24107.083', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M79776.51 34895.083V26393.083'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M80405.82 26393.083 79776.51 24664.067 79147.199 26393.083Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M80405.82 26393.083 79776.51 24664.067 79147.199 26393.083Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M303290.5 119735.97V112583.97', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M303290.5 119735.97V114869.97'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M303919.8 114869.97 303290.5 113140.95 302661.2 114869.97Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M303919.8 114869.97 303290.5 113140.95 302661.2 114869.97Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M116352.51 47087.083V36299.083', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M116352.51 47087.083V38585.083'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M116981.82 38585.083 116352.51 36856.068 115723.199 38585.083Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M116981.82 38585.083 116352.51 36856.068 115723.199 38585.083Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M55392.51 34895.083V24107.083', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M55392.51 34895.083V26393.083'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M56021.82 26393.083 55392.51 24664.067 54763.205 26393.083Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M56021.82 26393.083 55392.51 24664.067 54763.205 26393.083Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M91968.51 81953.95V71165.95', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M91968.51 81953.95V73451.95'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M92597.82 73451.95 91968.51 71722.94 91339.199 73451.95Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M92597.82 73451.95 91968.51 71722.94 91339.199 73451.95Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M79776.51 81953.95V71165.95', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M79776.51 81953.95V73451.95'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M80405.82 73451.95 79776.51 71722.94 79147.199 73451.95Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M80405.82 73451.95 79776.51 71722.94 79147.199 73451.95Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M104160.51 81953.95V71165.95', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M104160.51 81953.95V73451.95'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M104789.82 73451.95 104160.51 71722.94 103531.199 73451.95Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M104789.82 73451.95 104160.51 71722.94 103531.199 73451.95Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M116352.51 94145.95V83357.95', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M116352.51 94145.95V85643.95'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M116981.82 85643.95 116352.51 83914.94 115723.199 85643.95Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M116981.82 85643.95 116352.51 83914.94 115723.199 85643.95Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M55392.51 81953.95V71165.95', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M55392.51 81953.95V73451.95'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M56021.82 73451.95 55392.51 71722.94 54763.205 73451.95Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M56021.82 73451.95 55392.51 71722.94 54763.205 73451.95Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M114342.167 41098.71V41098.71C117116.9 41098.71 119366.269 43348.08 119366.269 46122.814V66218.61C119366.269 67551.089 118836.94 68828.988 117894.738 69771.19 116952.54 70713.39 115674.63 71242.71 114342.167 71242.71H27946.364C25171.629 71242.71 22922.264 68993.34 22922.264 66218.61V46122.814C22922.264 43348.08 25171.629 41098.71 27946.364 41098.71Z', 'fill': P['c07'], 'fill-opacity': '.5701', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M114342.167 41098.71V41098.71C117116.9 41098.71 119366.269 43348.08 119366.269 46122.814V66218.61C119366.269 67551.089 118836.94 68828.988 117894.738 69771.19 116952.54 70713.39 115674.63 71242.71 114342.167 71242.71H27946.364C25171.629 71242.71 22922.264 68993.34 22922.264 66218.61V46122.814C22922.264 43348.08 25171.629 41098.71 27946.364 41098.71Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M118652.167 37320.21V37320.21C121426.9 37320.21 123676.269 39569.58 123676.269 42344.314V62440.115C123676.269 63772.587 123146.94 65050.486 122204.738 65992.69 121262.54 66934.89 119984.63 67464.21 118652.167 67464.21H32256.364C29481.629 67464.21 27232.264 65214.849 27232.264 62440.115V42344.314C27232.264 39569.58 29481.629 37320.21 32256.364 37320.21Z', 'fill': P['c07'], 'fill-opacity': '.5701', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M118652.167 37320.21V37320.21C121426.9 37320.21 123676.269 39569.58 123676.269 42344.314V62440.115C123676.269 63772.587 123146.94 65050.486 122204.738 65992.69 121262.54 66934.89 119984.63 67464.21 118652.167 67464.21H32256.364C29481.629 67464.21 27232.264 65214.849 27232.264 62440.115V42344.314C27232.264 39569.58 29481.629 37320.21 32256.364 37320.21Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M122973.74 34110.458V34110.458C125748.71 34110.458 127998.269 36360.01 127998.269 39134.978V59232.458C127998.269 60565.04 127468.9 61843.048 126526.62 62785.33 125584.339 63727.61 124306.33 64256.978 122973.74 64256.978H36579.28C33804.314 64256.978 31554.76 62007.42 31554.76 59232.458V39134.978C31554.76 36360.01 33804.314 34110.458 36579.28 34110.458Z', 'fill': P['c07'], 'fill-opacity': '.5701', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M122973.74 34110.458V34110.458C125748.71 34110.458 127998.269 36360.01 127998.269 39134.978V59232.458C127998.269 60565.04 127468.9 61843.048 126526.62 62785.33 125584.339 63727.61 124306.33 64256.978 122973.74 64256.978H36579.28C33804.314 64256.978 31554.76 62007.42 31554.76 59232.458V39134.978C31554.76 36360.01 33804.314 34110.458 36579.28 34110.458Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M54135.767 34895.083H105417.26V37149.556H54135.767Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x21 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 43.21318 27.634425)', 'font-size': '18.666666', 'font-family': F['f01']})
    S(x21, 't0008', x='33.9214 44.99073 51.076066 61.212068 70.97473 80.25207 90.12673', y='14.837246', n=7)
    x22 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 43.21318 27.634425)', 'font-size': '18.666666', 'font-family': F['f01']})
    S(x22, 't0009', x='16.080685 26.534016 32.48868 42.624685 52.910017 62.52335 69.00069 79.640689 85.95002 102.30202 112.17668 118.486019', y='37.237245', n=12)
    x23 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 43.21318 27.634425)', 'font-size': '18.666666', 'font-family': F['f01']})
    S(x23, 't0010', x='39.487249 51.097917 55.61525 66.25525 76.017917 85.46325', y='59.63724', n=6)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M42732.83 104947.14V104947.14C42732.83 103706.71 43738.4 102701.14 44978.83 102701.14H114574.83C115170.51 102701.14 115741.78 102937.77 116162.99 103358.988 116584.199 103780.19 116820.83 104351.47 116820.83 104947.14V113931.14C116820.83 115171.58 115815.26 116177.14 114574.83 116177.14H44978.83C43738.4 116177.14 42732.83 115171.58 42732.83 113931.14Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M42732.83 104947.14V104947.14C42732.83 103706.71 43738.4 102701.14 44978.83 102701.14H114574.83C115170.51 102701.14 115741.78 102937.77 116162.99 103358.988 116584.199 103780.19 116820.83 104351.47 116820.83 104947.14V113931.14C116820.83 115171.58 115815.26 116177.14 114574.83 116177.14H44978.83C43738.4 116177.14 42732.83 115171.58 42732.83 113931.14Z'})
    x24 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 34.638666 82.268108)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x24, 't0011', x='39.487459 49.66079 59.83412 70.007457 80.180789 90.35412 100.52745 110.70078 120.874118 131.04746 141.2208', y='22.878447', n=11)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M42732.83 84264.64V84264.64C42732.83 83024.21 43738.4 82018.64 44978.83 82018.64H114574.83C115170.51 82018.64 115741.78 82255.27 116162.99 82676.488 116584.199 83097.69 116820.83 83668.97 116820.83 84264.64V93248.64C116820.83 94489.08 115815.26 95494.64 114574.83 95494.64H44978.83C43738.4 95494.64 42732.83 94489.08 42732.83 93248.64Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M42732.83 84264.64V84264.64C42732.83 83024.21 43738.4 82018.64 44978.83 82018.64H114574.83C115170.51 82018.64 115741.78 82255.27 116162.99 82676.488 116584.199 83097.69 116820.83 83668.97 116820.83 84264.64V93248.64C116820.83 94489.08 115815.26 95494.64 114574.83 95494.64H44978.83C43738.4 95494.64 42732.83 94489.08 42732.83 93248.64Z'})
    x25 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 34.638666 65.763629)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x25, 't0012', x='39.487459 49.66079 59.83412 70.007457 80.180789 90.35412 100.52745 110.70078 120.874118 131.04746 141.2208', y='22.878447', n=11)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M42732.83 12875.272V12875.272C42732.83 11634.841 43738.4 10629.272 44978.83 10629.272H114574.83C115170.51 10629.272 115741.78 10865.903 116162.99 11287.11 116584.199 11708.317 116820.83 12279.596 116820.83 12875.272V21859.272C116820.83 23099.704 115815.26 24105.272 114574.83 24105.272H44978.83C43738.4 24105.272 42732.83 23099.704 42732.83 21859.272Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M42732.83 12875.272V12875.272C42732.83 11634.841 43738.4 10629.272 44978.83 10629.272H114574.83C115170.51 10629.272 115741.78 10865.903 116162.99 11287.11 116584.199 11708.317 116820.83 12279.596 116820.83 12875.272V21859.272C116820.83 23099.704 115815.26 24105.272 114574.83 24105.272H44978.83C43738.4 24105.272 42732.83 23099.704 42732.83 21859.272Z'})
    x26 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 34.638666 8.795432)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x26, 't0013', x='29.30304 39.47637 49.649705 59.823038 69.99637 80.1697 90.34303 100.516368 110.6897 120.86303 131.03636 141.2097 151.38304', y='22.878447', n=13)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M290630.85 101190.94V101190.94C290630.85 99950.5 291636.4 98944.94 292876.85 98944.94H362472.85C363068.5 98944.94 363639.79 99181.56 364061 99602.77 364482.2 100023.98 364718.85 100595.26 364718.85 101190.94V110174.94C364718.85 111415.37 363713.26 112420.94 362472.85 112420.94H292876.85C291636.4 112420.94 290630.85 111415.37 290630.85 110174.94Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M290630.85 101190.94V101190.94C290630.85 99950.5 291636.4 98944.94 292876.85 98944.94H362472.85C363068.5 98944.94 363639.79 99181.56 364061 99602.77 364482.2 100023.98 364718.85 100595.26 364718.85 101190.94V110174.94C364718.85 111415.37 363713.26 112420.94 362472.85 112420.94H292876.85C291636.4 112420.94 290630.85 111415.37 290630.85 110174.94Z'})
    x27 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 232.45944 79.270679)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x27, 't0014', x='64.9485 75.12183 85.295169 95.4685 105.64183 115.81516', y='22.878447', n=6)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M91968.5 102701.1V95549.1', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M91968.5 102701.1V97835.1'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M92597.81 97835.1 91968.5 96106.089 91339.19 97835.1Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M92597.81 97835.1 91968.5 96106.089 91339.19 97835.1Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M79776.5 102701.1V95549.1', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M79776.5 102701.1V97835.1'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M80405.81 97835.1 79776.5 96106.089 79147.19 97835.1Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M80405.81 97835.1 79776.5 96106.089 79147.19 97835.1Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M104160.5 102701.1V95549.1', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M104160.5 102701.1V97835.1'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M104789.81 97835.1 104160.5 96106.089 103531.19 97835.1Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M104789.81 97835.1 104160.5 96106.089 103531.19 97835.1Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M55392.5 102701.1V95549.1', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M55392.5 102701.1V97835.1'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M56021.81 97835.1 55392.5 96106.089 54763.19 97835.1Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M56021.81 97835.1 55392.5 96106.089 54763.19 97835.1Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M7004.1447 155654H137493.35V225272.69H7004.1447Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'g', {'clip-path': 'url(#clip_5)'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M72248.74 155654 72044.74 123518', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M72248.74 155654 72059.25 125803.95'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M72688.558 125799.96 72048.28 124074.98 71429.95 125807.949Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M72688.558 125799.96 72048.28 124074.98 71429.95 125807.949Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M405075.35 222182.64V222182.64C405075.35 220942.22 406080.9 219936.64 407321.35 219936.64H476917.35C477513 219936.64 478084.29 220173.28 478505.5 220594.49 478926.7 221015.69 479163.35 221586.97 479163.35 222182.64V231166.64C479163.35 232407.08 478157.76 233412.64 476917.35 233412.64H407321.35C406080.9 233412.64 405075.35 232407.08 405075.35 231166.64Z', 'fill': P['c10'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M405075.35 222182.64V222182.64C405075.35 220942.22 406080.9 219936.64 407321.35 219936.64H476917.35C477513 219936.64 478084.29 220173.28 478505.5 220594.49 478926.7 221015.69 479163.35 221586.97 479163.35 222182.64V231166.64C479163.35 232407.08 478157.76 233412.64 476917.35 233412.64H407321.35C406080.9 233412.64 405075.35 232407.08 405075.35 231166.64Z'})
    x28 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 323.7853 175.82117)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x28, 't0015', x='19.118622 29.291954 39.465288 49.63862 59.81195 69.98528 80.158618 90.33195 100.50528 110.67861 120.851947 131.02529 141.19863 151.37197 161.5453', y='22.878447', n=15)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M405075.35 245149.14V245149.14C405075.35 243908.72 406080.9 242903.14 407321.35 242903.14H476917.35C477513 242903.14 478084.29 243139.78 478505.5 243560.99 478926.7 243982.19 479163.35 244553.47 479163.35 245149.14V254133.14C479163.35 255373.58 478157.76 256379.14 476917.35 256379.14H407321.35C406080.9 256379.14 405075.35 255373.58 405075.35 254133.14Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M405075.35 245149.14V245149.14C405075.35 243908.72 406080.9 242903.14 407321.35 242903.14H476917.35C477513 242903.14 478084.29 243139.78 478505.5 243560.99 478926.7 243982.19 479163.35 244553.47 479163.35 245149.14V254133.14C479163.35 255373.58 478157.76 256379.14 476917.35 256379.14H407321.35C406080.9 256379.14 405075.35 255373.58 405075.35 254133.14Z'})
    x29 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 323.7853 194.14827)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x29, 't0016', x='29.30304 39.47637 49.649705 59.823038 69.99637 80.1697 90.34303 100.516368 110.6897 120.86303 131.03636 141.2097 151.38304', y='22.878447', n=13)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M466503 241734.1V234582.1', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M466503 241734.1V236868.1'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M467132.3 236868.1 466503 235139.08 465873.7 236868.1Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M467132.3 236868.1 466503 235139.08 465873.7 236868.1Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M454311 241734.1V234582.1', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M454311 241734.1V236868.1'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M454940.3 236868.1 454311 235139.08 453681.7 236868.1Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M454940.3 236868.1 454311 235139.08 453681.7 236868.1Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M442119 241734.1V234582.1', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M442119 241734.1V236868.1'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M442748.3 236868.1 442119 235139.08 441489.7 236868.1Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M442748.3 236868.1 442119 235139.08 441489.7 236868.1Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M429927 241734.1V234582.1', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M429927 241734.1V236868.1'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M430556.3 236868.1 429927 235139.08 429297.7 236868.1Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M430556.3 236868.1 429927 235139.08 429297.7 236868.1Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M417735 241734.1V234582.1', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M417735 241734.1V236868.1'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M418364.3 236868.1 417735 235139.08 417105.7 236868.1Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M418364.3 236868.1 417735 235139.08 417105.7 236868.1Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M72101.36 231966.7V224814.7', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M72101.36 231966.7V227100.7'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M72730.67 227100.7 72101.36 225371.69 71472.05 227100.7Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M72730.67 227100.7 72101.36 225371.69 71472.05 227100.7Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M49220.63 231966.7V224814.7', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M49220.63 231966.7V227100.7'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M49849.939 227100.7 49220.63 225371.69 48591.32 227100.7Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M49849.939 227100.7 49220.63 225371.69 48591.32 227100.7Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M94982.089 231966.7V224814.7', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M94982.089 231966.7V227100.7'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M95611.4 227100.7 94982.089 225371.69 94352.77 227100.7Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M95611.4 227100.7 94982.089 225371.69 94352.77 227100.7Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M117862.808 231966.7V224814.7', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M117862.808 231966.7V227100.7'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M118492.12 227100.7 117862.808 225371.69 117233.49 227100.7Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M118492.12 227100.7 117862.808 225371.69 117233.49 227100.7Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M26339.903 231966.7V224814.7', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M26339.903 231966.7V227100.7'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M26969.213 227100.7 26339.903 225371.69 25710.592 227100.7Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M26969.213 227100.7 26339.903 225371.69 25710.592 227100.7Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M2581.5 235381.75V235381.75C2581.5 234141.32 3587.0684 233135.75 4827.5 233135.75H139376.46C139972.13 233135.75 140543.4 233372.38 140964.61 233793.6 141385.82 234214.8 141622.46 234786.08 141622.46 235381.75V244365.75C141622.46 245606.19 140616.88 246611.75 139376.46 246611.75H4827.5C3587.0684 246611.75 2581.5 245606.19 2581.5 244365.75Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M2581.5 235381.75V235381.75C2581.5 234141.32 3587.0684 233135.75 4827.5 233135.75H139376.46C139972.13 233135.75 140543.4 233372.38 140964.61 233793.6 141385.82 234214.8 141622.46 234786.08 141622.46 235381.75V244365.75C141622.46 245606.19 140616.88 246611.75 139376.46 246611.75H4827.5C3587.0684 246611.75 2581.5 245606.19 2581.5 244365.75Z'})
    x30 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 2.5981994 186.35398)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x30, 't0017', x='124.727558 134.9009 145.07424 155.24758 165.42092 175.59426 185.7676 195.94094 206.11428 216.28762 226.46096', y='22.878447', n=11)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M178154.5 51224V51224C178154.5 48449.32 180403.83 46200 183178.5 46200H292170.5C293502.95 46200 294780.8 46729.314 295723 47671.498 296665.2 48613.68 297194.5 49891.55 297194.5 51224V71320C297194.5 74094.68 294945.2 76344 292170.5 76344H183178.5C180403.83 76344 178154.5 74094.68 178154.5 71320Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c01'], 'd': 'M178154.5 51224V51224C178154.5 48449.32 180403.83 46200 183178.5 46200H292170.5C293502.95 46200 294780.8 46729.314 295723 47671.498 296665.2 48613.68 297194.5 49891.55 297194.5 51224V71320C297194.5 74094.68 294945.2 76344 292170.5 76344H183178.5C180403.83 76344 178154.5 74094.68 178154.5 71320Z'})
    x31 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 143.35346 37.829896)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x31, 't0018', x='65.79077 75.9641 86.137439 96.31077 106.4841 116.65743 126.830768 137.0041 147.17745 157.35079 167.52413 177.69747 187.8708 198.04415 208.21749 218.39083 228.56417', y='42.616907', n=17)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M357074.5 51224V51224C357074.5 48449.32 359323.8 46200 362098.5 46200H471090.5C472422.95 46200 473700.8 46729.314 474643 47671.498 475585.2 48613.68 476114.5 49891.55 476114.5 51224V71320C476114.5 74094.68 473865.2 76344 471090.5 76344H362098.5C359323.8 76344 357074.5 74094.68 357074.5 71320Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M357074.5 51224V51224C357074.5 48449.32 359323.8 46200 362098.5 46200H471090.5C472422.95 46200 473700.8 46729.314 474643 47671.498 475585.2 48613.68 476114.5 49891.55 476114.5 51224V71320C476114.5 74094.68 473865.2 76344 471090.5 76344H362098.5C359323.8 76344 357074.5 74094.68 357074.5 71320Z'})
    x32 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 286.13029 37.829896)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x32, 't0019', x='70.88298 81.05631 91.229648 101.40298 111.57631 121.74964 131.92298 142.09632 152.26966 162.443 172.61634 182.78968 192.96302 203.13636 213.3097 223.48303', y='42.616907', n=16)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M116820.83 17367.272H144814.1V131583.27H160800.83', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c01'], 'd': 'M116820.83 17367.272H144814.1V131583.27H156883.67'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M156883.67 131583.27 155598.27 132868.67 159129.88 131583.27 155598.27 130297.87Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M156883.67 131583.27 155598.27 132868.67 159129.88 131583.27 155598.27 130297.87Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M244496.44 116513.238V116513.238C247271.39 116513.238 249520.96 118762.79 249520.96 121537.75V141635.24C249520.96 142967.82 248991.58 144245.83 248049.3 145188.11 247107.02 146130.39 245829.02 146659.75 244496.44 146659.75H165828.25C163053.28 146659.75 160803.72 144410.2 160803.72 141635.24V121537.75C160803.72 118762.79 163053.28 116513.238 165828.25 116513.238Z', 'fill': P['c03'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c01'], 'd': 'M244496.44 116513.238V116513.238C247271.39 116513.238 249520.96 118762.79 249520.96 121537.75V141635.24C249520.96 142967.82 248991.58 144245.83 248049.3 145188.11 247107.02 146130.39 245829.02 146659.75 244496.44 146659.75H165828.25C163053.28 146659.75 160803.72 144410.2 160803.72 141635.24V121537.75C160803.72 118762.79 163053.28 116513.238 165828.25 116513.238Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M171679.02 115726H238453.58V141412.35H171679.02Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x33 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 137.01184 92.136898)', 'font-size': '18.666666', 'font-family': F['f01']})
    S(x33, 't0020', x='48.83338 61.657384 66.79072 76.90805 87.54805 93.85738 110.20938 120.084049', y='26.919999', n=8)
    x34 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 137.01184 92.136898)', 'font-size': '18.666666', 'font-family': F['f01']})
    S(x34, 't0021', x='25.90937 30.968037 41.25337 45.770704 51.856039 56.37337 66.50937 71.0267 75.54404 84.653369 94.52803 105.03736 109.648029 116.12536 122.26669 132.9067 149.2587', y='49.319997', n=17)
    x35 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 137.01184 92.136898)', 'font-size': '18.666666', 'font-family': F['f01']})
    S(x35, 't0022', x='16.881768 33.439104 43.70577 48.223104 57.836439 68.30844 78.183109 84.49244 89.1031 101.32977 111.20444 120.9671 131.6071 142.11644 151.9911', y='71.71999', n=15)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M293681.14 239313.63H364157.14V264801.64H293681.14Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x36 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 234.36862 190.75891)', 'font-size': '25.333334', 'font-family': F['f01']})
    S(x36, 't0023', x='24.177689 46.29369 52.42436 66.383029 72.513698 94.705699 100.836368 113.199039 126.60037 132.85771 146.48705 160.69905', y='26.32', n=12)
    x37 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 234.36862 190.75891)', 'font-size': '25.333334', 'font-family': F['f01']})
    S(x37, 't0024', x='43.229425 59.822759 65.95342 79.00009 87.25876 101.01476 114.97343 128.22277', y='56.72', n=8)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M299286.07 203821.67H358458.07', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M306144.07 203821.67H351600.07'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M306144.07 201933.74 300957.04 203821.67 306144.07 205709.61Z', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M306144.07 201933.74 300957.04 203821.67 306144.07 205709.61Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M351600.07 205709.61 356787.1 203821.67 351600.07 201933.74Z', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M351600.07 205709.61 356787.1 203821.67 351600.07 201933.74Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M328865.85 203821.82 328913.85 238957.82', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M328865.85 203821.82 328913.85 238957.82'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M232357.5 199633V199633C232357.5 198145.14 233563.64 196939 235051.5 196939H295627.5C296342 196939 297027.23 197222.83 297532.45 197728.05 298037.67 198233.28 298321.5 198918.5 298321.5 199633V210409C298321.5 211896.86 297115.35 213103 295627.5 213103H235051.5C233563.64 213103 232357.5 211896.86 232357.5 210409Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c01'], 'd': 'M232357.5 199633V199633C232357.5 198145.14 233563.64 196939 235051.5 196939H295627.5C296342 196939 297027.23 197222.83 297532.45 197728.05 298037.67 198233.28 298321.5 198918.5 298321.5 199633V210409C298321.5 211896.86 297115.35 213103 295627.5 213103H235051.5C233563.64 213103 232357.5 211896.86 232357.5 210409Z'})
    x38 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 186.06244 157.57393)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x38, 't0025', x='23.389435 33.562768 43.7361 53.90943 64.08276 74.256099 84.42943 94.60276 104.77609 114.949428 125.12276 135.2961', y='26.061612', n=12)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M358902.5 199633V199633C358902.5 198145.14 360108.67 196939 361596.5 196939H422172.5C422887 196939 423572.23 197222.83 424077.45 197728.05 424582.67 198233.28 424866.5 198918.5 424866.5 199633V210409C424866.5 211896.86 423660.35 213103 422172.5 213103H361596.5C360108.67 213103 358902.5 211896.86 358902.5 210409Z', 'fill': P['c08'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M358902.5 199633V199633C358902.5 198145.14 360108.67 196939 361596.5 196939H422172.5C422887 196939 423572.23 197222.83 424077.45 197728.05 424582.67 198233.28 424866.5 198918.5 424866.5 199633V210409C424866.5 211896.86 423660.35 213103 422172.5 213103H361596.5C360108.67 213103 358902.5 211896.86 358902.5 210409Z'})
    x39 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 287.04447 157.57393)', 'font-size': '18.666666', 'font-family': F['f02']})
    S(x39, 't0026', x='28.481644 38.654977 48.82831 59.00164 69.17497 79.348308 89.52164 99.69497 109.8683 120.04163 130.21497', y='26.061612', n=11)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M205162.35 146659.75V205015.75H232354.35', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c01'], 'd': 'M205162.35 146659.75V205015.75H228437.19'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M228437.19 205015.75 227151.78 206301.16 230683.39 205015.75 227151.78 203730.35Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M228437.19 205015.75 227151.78 206301.16 230683.39 205015.75 227151.78 203730.35Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M442119.35 219936.64V205020.64H424863.35', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M442119.35 219936.64V205020.64H428780.5'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M428780.5 205020.64 430065.9 203735.24 426534.3 205020.64 430065.9 206306.05Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M428780.5 205020.64 430065.9 203735.24 426534.3 205020.64 430065.9 206306.05Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M292058.14-215.7182H362534.14V25272.282H292058.14Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x40 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 233.07346 -.38373519)', 'font-size': '25.333334', 'font-family': F['f01']})
    S(x40, 't0027', x='23.349083 45.465085 51.595754 65.55442 71.68509 93.87709 100.00776 112.37043 125.77177 132.0291 147.88777', y='26.32', n=11)
    x41 = E(g13, 'text', {'xml:space': 'preserve', 'transform': 'matrix(.3040352 0 0 .3040352 233.07346 -.38373519)', 'font-size': '25.333334', 'font-family': F['f01']})
    S(x41, 't0028', x='30.039788 46.63312 52.76379 64.87312 78.27446 86.60913 100.82114 114.22247 128.18114 141.43047', y='56.72', n=10)
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M356929.23 60764.248H297757.23', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M350071.23 60764.248H304615.23'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M350071.23 62652.177 355258.26 60764.248 350071.23 58876.318Z', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M350071.23 62652.177 355258.26 60764.248 350071.23 58876.318Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M304615.23 58876.318 299428.2 60764.248 304615.23 62652.177Z', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c09'], 'd': 'M304615.23 58876.318 299428.2 60764.248 304615.23 62652.177Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M327349.45 60764.1 327301.45 25628.102', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c09'], 'd': 'M327349.45 60764.1 327301.45 25628.102'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M67584.51 81953.95V71165.95', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M67584.51 81953.95V73451.95'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M68213.82 73451.95 67584.51 71722.94 66955.199 73451.95Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M68213.82 73451.95 67584.51 71722.94 66955.199 73451.95Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M67584.5 102701.1V95549.1', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M67584.5 102701.1V97835.1'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M68213.81 97835.1 67584.5 96106.089 66955.19 97835.1Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M68213.81 97835.1 67584.5 96106.089 66955.19 97835.1Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M91968.51 34895.083V24107.083', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M91968.51 34895.083V26393.083'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M92597.82 26393.083 91968.51 24664.067 91339.199 26393.083Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M92597.82 26393.083 91968.51 24664.067 91339.199 26393.083Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M67584.51 34895.083V24107.083', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M67584.51 34895.083V26393.083'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M68213.82 26393.083 67584.51 24664.067 66955.199 26393.083Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M68213.82 26393.083 67584.51 24664.067 66955.199 26393.083Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M327127.79 92187.558 296467.79 75591.558', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c01'], 'd': 'M327127.79 92187.558 302498.9 78856.16'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M303397.64 77195.85 297937.29 76386.98 301600.23 80516.46Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c01'], 'd': 'M303397.64 77195.85 297937.29 76386.98 301600.23 80516.46Z'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M326947.79 92187.558 357607.79 75591.558', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c11'], 'd': 'M326947.79 92187.558 351576.67 78856.16'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'd': 'M352475.35 80516.46 356138.29 76386.98 350677.95 77195.85Z', 'fill': P['c11'], 'fill-rule': 'evenodd'})
    E(g13, 'path', {'transform': 'matrix(.00079799265,0,0,.00079799265,.0132369999,-.21159363)', 'stroke-width': '1143', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c11'], 'd': 'M352475.35 80516.46 356138.29 76386.98 350677.95 77195.85Z'})
    # Vùng ảnh raster có trong bản in nhưng bị mất khi trích SVG: cắt từ ảnh bản in, đặt đúng vị trí.
    crops = E(root, 'g', {'id': 'print-crops', 'data-source': 'print-crop'})
    E(crops, 'image', {'x': '5.760', 'y': '123.840', 'width': '105.120', 'height': '56.640', 'preserveAspectRatio': 'none', 'data-source': 'print-crop', 'xlink:href': IMG('print_crop_1.png')})  # Phổ âm thanh (spectrogram) là ảnh raster trong bài báo nhưng không có trong SVG tham chiếu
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
