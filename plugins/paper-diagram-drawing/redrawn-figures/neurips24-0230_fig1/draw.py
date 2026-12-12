"""Dựng lại hình neurips24-0230_fig1 dưới dạng SVG có thể chỉnh sửa.

Watermarking Makes Language Models Radioactive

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
    'width': '397.44',
    'height': '74.880008',
    'viewBox': '0 0 397.44 74.880008',
}
ROOT_ATTRS = {
    'xmlns': 'http://www.w3.org/2000/svg',
    'xmlns:xlink': 'http://www.w3.org/1999/xlink',
    'xmlns:inkscape': 'http://www.inkscape.org/namespaces/inkscape',
    'version': '1.1',
}

PALETTE = {
    'c01': '#ffffff',
    'c02': '#ff9900',
    'c03': '#67788a',
    'c04': '#1c2b33',
    'c05': '#fce5cd',
    'c06': '#0064e0',
    'c07': '#c9daf8',
}
P = PALETTE

FONTS = {
    'f01': "OptimisticDisplay-Light, OptimisticDisplay, 'Optimistic Display', Arial, Helvetica, 'Liberation Sans', 'Nimbus Sans', 'TeX Gyre Heros', sans-serif",  # PDF gốc: MUFUZY+OptimisticDisplay-Light, sans-serif
    'f02': "CourierNew-Bold, CourierNew, 'Courier New', Courier, 'Liberation Mono', 'Nimbus Mono PS', 'DejaVu Sans Mono', monospace",  # PDF gốc: MUFUZY+CourierNew-Bold, 'Courier New', Courier, monospace
    'f03': "MS-PGothic, 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', sans-serif",  # PDF gốc: MUFUZY+MS-PGothic, sans-serif
}
F = FONTS

LABELS = {
    't0001': 'Closed-model',
    't0002': 'Generated texts',
    't0003': 'Fine-tuned ',
    't0004': 'LLM',
    't0005': 'Public ',
    't0006': 'LLM',
    't0007': 'Open-model',
    't0008': '✔',
    't0009': '  /  ',
    't0010': '✗',
    't0011': ' ',
    't0012': ' ',
    't0013': 'Statistical Test',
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
    E(g2, 'path', {'transform': 'matrix(1,0,0,-1,-106.86,324.12)', 'd': 'M106.86 249.23999H504.3V324.12H106.86Z', 'clip-rule': 'evenodd'})
    g3 = E(g1, 'clipPath', {'id': 'clip_2'})
    E(g3, 'path', {'transform': 'matrix(.61113,0,0,-.61113,1.1399994,73.868)', 'd': 'M0 0H647.998V129.826H0Z'})
    g4 = E(g1, 'clipPath', {'id': 'clip_3'})
    E(g4, 'path', {'transform': 'matrix(.61113,0,0,-.61113,1.1399994,82.52954)', 'd': 'M0 0H648V144H0Z'})
    g5 = E(g1, 'clipPath', {'id': 'clip_4'})
    E(g5, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M0 0H329184V73152H0V0Z'})
    g6 = E(g1, 'clipPath', {'id': 'clip_5'})
    E(g6, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M55532.947 9917.04H67476.93V21860.977H55532.947Z', 'clip-rule': 'evenodd'})
    g7 = E(g1, 'mask', {'id': 'mask_6'})
    g8 = E(g7, 'g', {'transform': 'matrix(.02806398,0,0,.02806386,67.94679,6.457142)'})
    E(g8, 'image', {'id': 'image_7', 'width': '512', 'height': '512', 'xlink:href': IMG('img_5a613596c0.png')})
    g9 = E(g1, 'clipPath', {'id': 'clip_9'})
    E(g9, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M279395.5 9373.907H292007.5V21988.307H279395.5Z', 'clip-rule': 'evenodd'})
    g10 = E(g1, 'mask', {'id': 'mask_10'})
    g11 = E(g10, 'g', {'transform': 'matrix(.029633549,0,0,.029639205,337.2561,5.8037445)'})
    E(g11, 'use', {'xlink:href': '#image_7', 'x': '0', 'y': '0', 'width': '512', 'height': '512'})
    g12 = E(root, 'g', {})
    g13 = E(g12, 'g', {'clip-path': 'url(#clip_1)'})
    g14 = E(g13, 'g', {'clip-path': 'url(#clip_2)'})
    g15 = E(g14, 'g', {})
    g16 = E(g15, 'g', {'clip-path': 'url(#clip_3)'})
    g17 = E(g16, 'g', {'clip-path': 'url(#clip_4)'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M0 0H329184V73152H0Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M-5239-3334H332897V38102H-5239Z', 'fill': P['c02'], 'fill-opacity': '.0443', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-dasharray': '762,2286', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c03'], 'd': 'M-5239-3334H332897V38102H-5239Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M219661.5 25110.286V40650.287', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M219661.5 25110.286V36078.287'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M218402.88 36078.287 219661.5 39536.318 220920.13 36078.287Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M218402.88 36078.287 219661.5 39536.318 220920.13 36078.287Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M223993 40978.748V25450.747', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M223993 40978.748V30022.747'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M225251.63 30022.747 223993 26564.715 222734.38 30022.747Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M225251.63 30022.747 223993 26564.715 222734.38 30022.747Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M295649 25279.393V40819.39', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M295649 25279.393V36247.39'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M294390.39 36247.39 295649 39705.42 296907.64 36247.39Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M294390.39 36247.39 295649 39705.42 296907.64 36247.39Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M299980.5 41147.85V25619.854', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M299980.5 41147.85V30191.854'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M301239.14 30191.854 299980.5 26733.823 298721.89 30191.854Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M301239.14 30191.854 299980.5 26733.823 298721.89 30191.854Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M247089 24001.95H304821V37549.95H247089Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x18 = E(g17, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 -.09166951 .4583475 298.391 23.401455)', 'font-size': '13.333333', 'font-family': F['f01']})
    S(x18, 't0001', x='36.45101 45.811014 48.99768 56.98435 63.67768 71.157688 79.30435 84.62435 97.01102 104.99768 113.14435 120.62435', y='21.8', n=12)
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M3018 18029.067V18029.067C3018 16191.026 4508.0266 14701 6346.0666 14701H44005.935C44888.59 14701 45735.099 15051.635 46359.23 15675.769 46983.369 16299.901 47334 17146.409 47334 18029.067V31340.934C47334 33178.974 45843.974 34669 44005.935 34669H6346.0666C4508.0266 34669 3018 33178.974 3018 31340.934Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M3018 18029.067V18029.067C3018 16191.026 4508.0266 14701 6346.0666 14701H44005.935C44888.59 14701 45735.099 15051.635 46359.23 15675.769 46983.369 16299.901 47334 17146.409 47334 18029.067V31340.934C47334 33178.974 45843.974 34669 44005.935 34669H6346.0666C4508.0266 34669 3018 33178.974 3018 31340.934Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M68637.83 24385.157V24385.157C68637.83 22267.325 70354.67 20550.48 72472.5 20550.48H148632.17C149649.19 20550.48 150624.55 20954.49 151343.69 21673.63 152062.83 22392.772 152466.85 23368.137 152466.85 24385.157V39723.396C152466.85 41841.228 150750 43558.07 148632.17 43558.07H72472.5C70354.67 43558.07 68637.83 41841.228 68637.83 39723.396Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M68637.83 24385.157V24385.157C68637.83 22267.325 70354.67 20550.48 72472.5 20550.48H148632.17C149649.19 20550.48 150624.55 20954.49 151343.69 21673.63 152062.83 22392.772 152466.85 23368.137 152466.85 24385.157V39723.396C152466.85 41841.228 150750 43558.07 148632.17 43558.07H72472.5C70354.67 43558.07 68637.83 41841.228 68637.83 39723.396Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M134007.9 34563.037H128653.83V29545.514H134007.9Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M134007.9 34563.037H128653.83V29545.514H134007.9Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M127637.62 34563.037H114661.32V29545.514H127637.62Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M127637.62 34563.037H114661.32V29545.514H127637.62Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M148345 34563.037H140378.19V29545.514H148345Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M148345 34563.037H140378.19V29545.514H148345Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M139288.89 34563.037H135097.19V29545.514H139288.89Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M139288.89 34563.037H135097.19V29545.514H139288.89Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M128088.51 22943.532H138796.64V27961.057H128088.51Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M128088.51 22943.532H138796.64V27961.057H128088.51Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M83590.4 23060.627H88944.47V28078.15H83590.4Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M83590.4 23060.627H88944.47V28078.15H83590.4Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M89960.68 23060.627H102936.97V28078.15H89960.68Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M89960.68 23060.627H102936.97V28078.15H89960.68Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M86203.14 29545.514H91557.21V34563.037H86203.14Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M86203.14 29545.514H91557.21V34563.037H86203.14Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M92573.42 29545.514H105549.72V34563.037H92573.42Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M92573.42 29545.514H105549.72V34563.037H92573.42Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M106359.34 36157.638H111713.417V41175.16H106359.34Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M106359.34 36157.638H111713.417V41175.16H106359.34Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M112729.628 36157.638H125705.917V41175.16H112729.628Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M112729.628 36157.638H125705.917V41175.16H112729.628Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M88824.89 36030.4H101801.18V41047.927H88824.89Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M88824.89 36030.4H101801.18V41047.927H88824.89Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M103953.18 23060.627H114661.32V28078.15H103953.18Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M103953.18 23060.627H114661.32V28078.15H103953.18Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M115677.53 22943.532H121031.61V27961.057H115677.53Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M115677.53 22943.532H121031.61V27961.057H115677.53Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M71866.04 29545.514H79832.86V34563.037H71866.04Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M71866.04 29545.514H79832.86V34563.037H71866.04Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M80922.15 29545.514H85113.85V34563.037H80922.15Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M80922.15 29545.514H85113.85V34563.037H80922.15Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M76452.97 6310H164592.97V21082H76452.97Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x19 = E(g17, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 93.11384 2.1178299)', 'font-size': '16', 'font-family': F['f02'], 'font-weight': 'bold'})
    S(x19, 't0002', x='43.65757 53.25757 62.857568 72.457569 82.05756 91.65756 101.25756 110.85756 120.45756 130.05756 139.65756 149.25757 158.85758 168.45758 178.05759', y='24.36', n=15)
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M42510.65 29774.032H34422.306C34222.857 29774.032 34032.12 29580.475 34029.7 29375.5 34025.345 29030.25 34123.619 28534.397 34614.978 28131.514 35039.537 27783.002 35778.755 27496.473 36372.748 27267.032L36373.23 27266.489C36724.205 27777.567 37506.509 28730.129 38465.994 28730.129 39427.416 28730.129 40219.888 27776.479 40572.314 27271.924 41164.369 27500.823 41896.326 27785.178 42317.978 28131.514 42809.34 28534.397 42907.61 29030.25 42903.255 29375.5 42900.833 29580.475 42710.099 29774.032 42510.65 29774.032ZM35334.35 24203.282C35334.35 24089.649 35348.39 22436.256 36039.2 21141.708 35900.26 21758.264 35856.21 22473.772 35856.21 22597.192 35856.21 24443.053 36597.369 25360.276 36998.205 25721.293 36985.619 25766.963 36972.064 25813.178 36958.99 25859.393 35780.208 25826.227 35334.35 25672.903 35334.35 24203.282ZM41597.154 24203.282C41597.154 25672.36 41151.298 25826.227 39972.51 25859.393 39959.44 25813.178 39946.37 25766.963 39933.3 25721.836 40324.939 25370.063 41040.439 24489.813 41075.294 22736.379 41075.294 22730.399 41073.84 22724.96 41073.84 22718.98 41073.357 22704.844 41072.388 22690.709 41070.455 22677.116 41069 22665.698 41067.064 22654.282 41064.64 22642.864 41061.74 22628.727 41057.38 22615.135 41052.54 22600.999 41049.154 22591.21 41045.76 22581.424 41041.408 22571.639 41035.115 22557.502 41028.337 22544.454 41020.59 22531.405 41015.75 22523.249 41010.908 22515.094 41005.583 22506.938 40996.384 22493.889 40986.22 22481.385 40975.568 22468.879 40969.759 22462.899 40964.435 22456.374 40958.626 22450.938 40946.525 22438.432 40933.45 22427.557 40919.416 22417.227 40913.6 22412.877 40907.31 22407.985 40901.017 22403.635 40886.494 22393.848 40871.005 22385.149 40855.029 22377.538 40848.25 22374.276 40841.474 22371.014 40834.21 22367.75 40817.75 22361.227 40800.81 22355.79 40783.38 22350.897 40775.634 22348.72 40767.89 22347.09 40760.146 22345.459 40751.916 22343.829 40744.654 22341.11 40736.42 22340.022 40586.837 22319.362 40431.439 22310.12 40267.33 22300.333 39483.087 22253.03 38951.064 22173.106 38704.17 21519.579 38422.91 20773.624 37870.068 20208.719 37187 19970.579 37164.736 19962.965 37141.98 19957.53 37119.71 19950.46 37487.63 19730.262 37930.095 19595.969 38465.994 19595.969 41561.814 19595.969 41597.154 24015.163 41597.154 24203.282ZM37545.236 26577.077C37650.77 26328.606 37805.197 25738.692 37822.626 25671.817 37865.71 25505.444 37791.158 25327.655 37644.96 25237.399 37603.814 25212.389 36639 24593.659 36639 22597.192 36639 22240.526 36784.716 21085.706 36959.958 20834.516 36980.775 20805.157 36994.814 20773.079 37006.435 20740.458 37287.697 20856.264 37722.416 21134.639 37971.728 21795.778 38415.65 22973.432 39501.486 23038.676 40219.888 23081.629 40238.287 23082.717 40255.228 23084.348 40272.658 23085.436 40133.72 24696.418 39324.3 25214.565 39291.384 25234.682 39139.376 25323.305 39064.826 25501.637 39108.88 25671.817 39126.306 25738.692 39280.736 26328.606 39386.267 26577.077 39452.59 26733.118 39586.2 26842.403 39826.798 26961.473 39497.126 27392.627 38959.779 27947.2 38465.994 27947.2 37973.18 27947.2 37441.638 27389.364 37115.84 26956.036 37349.177 26838.596 37480.369 26730.399 37545.236 26577.077ZM42814.666 27525.833C42302 27105.008 41515.826 26797.276 40874.876 26549.348 41838.72 26347.635 42379.94 25759.895 42379.94 24203.282 42379.94 22201.379 41555.52 18813.04 38465.994 18813.04 35375.986 18813.04 34551.564 22201.379 34551.564 24203.282 34551.564 25759.895 35093.27 26347.635 36057.115 26549.348 35416.65 26797.276 34630.955 27105.008 34118.294 27525.833 33547.54 27994.502 33238.2 28654.553 33246.91 29384.743 33254.17 30020.329 33792.494 30556.96 34422.306 30556.96H42510.65C43140.466 30556.96 43678.78 30020.329 43686.044 29384.743 43694.759 28654.553 43385.419 27994.502 42814.666 27525.833Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M69944.17 46634.47V46634.47C69944.17 48752.3 71661.019 50469.146 73778.84 50469.146H149938.52C150955.53 50469.146 151930.89 50065.138 152650.03 49345.998 153369.17 48626.85 153773.19 47651.49 153773.19 46634.47V31296.23C153773.19 29178.399 152056.35 27461.557 149938.52 27461.557H73778.84C71661.019 27461.557 69944.17 29178.399 69944.17 31296.23Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M69944.17 46634.47V46634.47C69944.17 48752.3 71661.019 50469.146 73778.84 50469.146H149938.52C150955.53 50469.146 151930.89 50065.138 152650.03 49345.998 153369.17 48626.85 153773.19 47651.49 153773.19 46634.47V31296.23C153773.19 29178.399 152056.35 27461.557 149938.52 27461.557H73778.84C71661.019 27461.557 69944.17 29178.399 69944.17 31296.23Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M109059.71 48587.806H121516.54V43570.28H109059.71Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M109059.71 48587.806H121516.54V43570.28H109059.71Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M114203.25 42103.15H127179.55V37085.626H114203.25Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M114203.25 42103.15H127179.55V37085.626H114203.25Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M131254.44 35491.025H136608.52V30473.5H131254.44Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M131254.44 35491.025H136608.52V30473.5H131254.44Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M138101.42 35491.025H151077.72V30473.5H138101.42Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M138101.42 35491.025H151077.72V30473.5H138101.42Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M112766.99 35485.955H125743.28V30468.43H112766.99Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M112766.99 35485.955H125743.28V30468.43H112766.99Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M122793.128 48588.037H133501.27V43570.51H122793.128Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M122793.128 48588.037H133501.27V43570.51H122793.128Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M92721.22 42097.845H98075.29V37080.32H92721.22Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M92721.22 42097.845H98075.29V37080.32H92721.22Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M99651.128 42097.845H112627.417V37080.32H99651.128Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M99651.128 42097.845H112627.417V37080.32H99651.128Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M77411.02 42097.845H85377.84V37080.32H77411.02Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M77411.02 42097.845H85377.84V37080.32H77411.02Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M86953.68 42097.845H91145.38V37080.32H86953.68Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M86953.68 42097.845H91145.38V37080.32H86953.68Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M98973.89 30478.34H88265.75V35495.865H98973.89Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M98973.89 30478.34H88265.75V35495.865H98973.89Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M107800.91 43692.447H94824.62V48709.97H107800.91Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M107800.91 43692.447H94824.62V48709.97H107800.91Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M111274.07 30478.34H105920V35495.865H111274.07Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M111274.07 30478.34H105920V35495.865H111274.07Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M128755.378 42039.529H132947.1V37022.005H128755.378Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M128755.378 42039.529H132947.1V37022.005H128755.378Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M127236.2 35523.525H129761.519V30506H127236.2Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M127236.2 35523.525H129761.519V30506H127236.2Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M100466.81 35502.32H104427.08V30484.795H100466.81Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M100466.81 35502.32H104427.08V30484.795H100466.81Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M138795.66 48571.669H144149.72V43554.146H138795.66Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M138795.66 48571.669H144149.72V43554.146H138795.66Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M134777.42 48604.169H137302.74V43586.646H134777.42Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M134777.42 48604.169H137302.74V43586.646H134777.42Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M71250.519 38200.67V38200.67C71250.519 36082.84 72967.36 34366 75085.19 34366H151244.86C152261.88 34366 153237.24 34770.009 153956.38 35489.15 154675.53 36208.29 155079.53 37183.654 155079.53 38200.67V53538.91C155079.53 55656.748 153362.69 57373.587 151244.86 57373.587H75085.19C72967.36 57373.587 71250.519 55656.748 71250.519 53538.91Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M71250.519 38200.67V38200.67C71250.519 36082.84 72967.36 34366 75085.19 34366H151244.86C152261.88 34366 153237.24 34770.009 153956.38 35489.15 154675.53 36208.29 155079.53 37183.654 155079.53 38200.67V53538.91C155079.53 55656.748 153362.69 57373.587 151244.86 57373.587H75085.19C72967.36 57373.587 71250.519 55656.748 71250.519 53538.91Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M136620.6 48378.556H131266.52V43361.03H136620.6Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M136620.6 48378.556H131266.52V43361.03H136620.6Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M130250.308 48378.556H117274.019V43361.03H130250.308Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M130250.308 48378.556H117274.019V43361.03H130250.308Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M150957.69 48378.556H142990.88V43361.03H150957.69Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M150957.69 48378.556H142990.88V43361.03H150957.69Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M141901.58 48378.556H137709.88V43361.03H141901.58Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M141901.58 48378.556H137709.88V43361.03H141901.58Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M130701.199 36759.05H141409.35V41776.576H130701.199Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M130701.199 36759.05H141409.35V41776.576H130701.199Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M86203.089 36876.146H91557.16V41893.669H86203.089Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M86203.089 36876.146H91557.16V41893.669H86203.089Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M92573.37 36876.146H105549.66V41893.669H92573.37Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M92573.37 36876.146H105549.66V41893.669H92573.37Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M88815.83 43361.03H94169.9V48378.556H88815.83Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M88815.83 43361.03H94169.9V48378.556H88815.83Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M95186.11 43361.03H108162.41V48378.556H95186.11Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M95186.11 43361.03H108162.41V48378.556H95186.11Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M108972.03 49973.154H114326.1V54990.677H108972.03Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M108972.03 49973.154H114326.1V54990.677H108972.03Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M115342.31 49973.154H128318.61V54990.677H115342.31Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M115342.31 49973.154H128318.61V54990.677H115342.31Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M91437.58 49845.919H104413.87V54863.44H91437.58Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M91437.58 49845.919H104413.87V54863.44H91437.58Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M106565.87 36876.146H117274.019V41893.669H106565.87Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M106565.87 36876.146H117274.019V41893.669H106565.87Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M118290.23 36759.05H123644.3V41776.576H118290.23Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M118290.23 36759.05H123644.3V41776.576H118290.23Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M74478.738 43361.03H82445.55V48378.556H74478.738Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M74478.738 43361.03H82445.55V48378.556H74478.738Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M83534.839 43361.03H87726.55V48378.556H83534.839Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M83534.839 43361.03H87726.55V48378.556H83534.839Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M72556.86 45107.947V45107.947C72556.86 42990.115 74273.7 41273.27 76391.54 41273.27H152551.2C153568.22 41273.27 154543.6 41677.28 155262.74 42396.42 155981.88 43115.564 156385.88 44090.927 156385.88 45107.947V60446.185C156385.88 62564.017 154669.03 64280.86 152551.2 64280.86H76391.54C74273.7 64280.86 72556.86 62564.017 72556.86 60446.185Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M72556.86 45107.947V45107.947C72556.86 42990.115 74273.7 41273.27 76391.54 41273.27H152551.2C153568.22 41273.27 154543.6 41677.28 155262.74 42396.42 155981.88 43115.564 156385.88 44090.927 156385.88 45107.947V60446.185C156385.88 62564.017 154669.03 64280.86 152551.2 64280.86H76391.54C74273.7 64280.86 72556.86 62564.017 72556.86 60446.185Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M111672.4 43154.615H124129.23V48172.138H111672.4Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M111672.4 43154.615H124129.23V48172.138H111672.4Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M116815.94 49639.27H129792.238V54656.794H116815.94Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M116815.94 49639.27H129792.238V54656.794H116815.94Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M133867.13 56251.39H139221.2V61268.916H133867.13Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M133867.13 56251.39H139221.2V61268.916H133867.13Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M140714.13 56251.39H153690.4V61268.916H140714.13Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M140714.13 56251.39H153690.4V61268.916H140714.13Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M115379.68 56256.46H128355.98V61273.986H115379.68Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M115379.68 56256.46H128355.98V61273.986H115379.68Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M125405.81 43154.384H136113.96V48171.908H125405.81Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M125405.81 43154.384H136113.96V48171.908H125405.81Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M95333.91 49644.57H100687.98V54662.095H95333.91Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M95333.91 49644.57H100687.98V54662.095H95333.91Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M102263.81 49644.57H115240.11V54662.095H102263.81Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M102263.81 49644.57H115240.11V54662.095H102263.81Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M80023.72 49644.57H87990.53V54662.095H80023.72Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M80023.72 49644.57H87990.53V54662.095H80023.72Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M89566.37 49644.57H93758.07V54662.095H89566.37Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M89566.37 49644.57H93758.07V54662.095H89566.37Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M101586.58 61264.076H90878.44V56246.55H101586.58Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M101586.58 61264.076H90878.44V56246.55H101586.58Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M110413.6 48049.974H97437.308V43032.447H110413.6Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M110413.6 48049.974H97437.308V43032.447H110413.6Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M113886.76 61264.076H108532.69V56246.55H113886.76Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M113886.76 61264.076H108532.69V56246.55H113886.76Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M131368.07 49702.888H135559.78V54720.41H131368.07Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M131368.07 49702.888H135559.78V54720.41H131368.07Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M129848.89 56218.89H132374.2V61236.416H129848.89Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M129848.89 56218.89H132374.2V61236.416H129848.89Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M103079.5 56240.099H107039.769V61257.62H103079.5Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M103079.5 56240.099H107039.769V61257.62H103079.5Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M141408.35 43170.748H146762.42V48188.27H141408.35Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M141408.35 43170.748H146762.42V48188.27H141408.35Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M137390.11 43138.248H139915.42V48155.77H137390.11Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M137390.11 43138.248H139915.42V48155.77H137390.11Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M55532.947 9917.04H67476.93V21860.977H55532.947Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g20 = E(g17, 'g', {'clip-path': 'url(#clip_5)'})
    g21 = E(g20, 'g', {'mask': 'url(#mask_6)'})
    g22 = E(g21, 'g', {'transform': 'matrix(.02806398,0,0,.02806386,67.94679,6.457142)'})
    E(g22, 'image', {'id': 'image_8', 'width': '512', 'height': '512', 'xlink:href': IMG('img_ab846f7a33.jpg')})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M47334 24685H66750', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M47334 24685H62178'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M62178 25943.622 65636.03 24685 62178 23426.379Z', 'fill': P['c02'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c02'], 'd': 'M62178 25943.622 65636.03 24685 62178 23426.379Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M323397.23 60445.7V60445.7C323397.23 62563.2 321680.67 64279.775 319563.14 64279.775H243402.11C242385.25 64279.775 241410.03 63875.83 240691 63156.8 239971.97 62437.77 239568.03 61462.56 239568.03 60445.7V45109.85C239568.03 42992.349 241284.61 41275.775 243402.11 41275.775H319563.14C321680.67 41275.775 323397.23 42992.349 323397.23 45109.85Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M323397.23 60445.7V60445.7C323397.23 62563.2 321680.67 64279.775 319563.14 64279.775H243402.11C242385.25 64279.775 241410.03 63875.83 240691 63156.8 239971.97 62437.77 239568.03 61462.56 239568.03 60445.7V45109.85C239568.03 42992.349 241284.61 41275.775 243402.11 41275.775H319563.14C321680.67 41275.775 323397.23 42992.349 323397.23 45109.85Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M278844.04 62398.615H265869.17V57382.615H278844.04Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M278844.04 62398.615H265869.17V57382.615H278844.04Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M275092.23 55908.248H262117.35V50892.248H275092.23Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M275092.23 55908.248H262117.35V50892.248H275092.23Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M261609.47 49301.248H256254.39V44285.248H261609.47Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M261609.47 49301.248H256254.39V44285.248H261609.47Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M255239.1 49301.248H242264.2V44285.248H255239.1Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M255239.1 49301.248H242264.2V44285.248H255239.1Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M280450.54 49301.248H267475.64V44285.248H280450.54Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M280450.54 49301.248H267475.64V44285.248H280450.54Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M264015.67 62398.615H253316.67V57382.615H264015.67Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M264015.67 62398.615H253316.67V57382.615H264015.67Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M297290.8 55908.248H291935.76V50892.248H297290.8Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M297290.8 55908.248H291935.76V50892.248H297290.8Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M290002.7 55908.248H277027.79V50892.248H290002.7Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M290002.7 55908.248H277027.79V50892.248H290002.7Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M313317.5 55908.248H305351.8V50892.248H313317.5Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M313317.5 55908.248H305351.8V50892.248H313317.5Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M303416.57 55908.248H299221.79V50892.248H303416.57Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M303416.57 55908.248H299221.79V50892.248H303416.57Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M289141.57 44283.583H299840.57V49299.583H289141.57Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M289141.57 44283.583H299840.57V49299.583H289141.57Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M287902.04 57380.955H300876.95V62396.955H287902.04Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M287902.04 57380.955H300876.95V62396.955H287902.04Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M281956 44283.583H287311.07V49299.583H281956Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M281956 44283.583H287311.07V49299.583H281956Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M260181.78 55908.248H247206.89V50892.248H260181.78Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M260181.78 55908.248H247206.89V50892.248H260181.78Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M286050.14 62398.615H280695.04V57382.615H286050.14Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M286050.14 62398.615H280695.04V57382.615H286050.14Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M308645.48 44283.814H320281.6V49299.814H308645.48Z', 'fill': P['c07'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M308645.48 44283.814H320281.6V49299.814H308645.48Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M306985.2 49301.478H302187.9V44285.478H306985.2Z', 'fill': P['c05'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '381', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c02'], 'd': 'M306985.2 49301.478H302187.9V44285.478H306985.2Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M222223.3 57647.25C222158.44 57717.728 222074.72 57754.29 222025.39 57754.29H212050.07C212012.92 57754.29 211950.83 57728.857 211897.61 57672.158 211849.92 57621.287 211830.52 57566.708 211832.74 57535.974 211872.1 56949.904 212048.96 56547.708 212389.36 56269.51 212820.69 55917.658 213870.16 55645.82 214636.89 55447.107 214772.17 55412.134 214889.14 55381.4 214998.36 55352.255 215208.49 55947.333 215806.67 56759.14 217038 56759.14 218252.69 56759.14 218914.1 55961.11 219173 55376.63 219267.8 55401.537 219370.36 55428.03 219482.9 55456.646 220246.32 55652.708 221290.8 55920.31 221718.25 56269.51 222060.32 56548.77 222240.49 56950.96 222284.28 57534.916 222285.39 57551.869 222269.88 57596.91 222223.3 57647.25ZM215150.27 52011.236C214877.5 51981.56 214724.49 51701.244 214697.88 51453.25 214681.25 51296.93 214716.17 51121.53 214814.86 51088.68 214916.32 51054.767 214998.36 50978.99 215039.94 50880.43 215082.08 50781.869 215079.32 50670.587 215033.3 50574.146 215023.32 50552.95 215015 50536.525 215005.57 50517.447 215337.66 50458.099 215630.38 50242.43 215875.99 49874.68 216030.66 49642.583 216181.46 49331.53 216282.9 49105.26 216710.9 49203.294 217504.82 49386.64 218086.92 49532.365 218915.2 49739.025 219057.13 50506.849 219048.82 50639.85 219048.82 50642.505 219049.36 50645.154 219049.36 50647.8 219047.14 50659.99 219043.82 50670.587 219042.16 50683.306 219016.66 50863.474 219124.77 51035.689 219298.3 51090.798 219426.9 51131.6 219441.33 51336.14 219430.24 51450.07 219404.74 51699.654 219246.74 51982.09 218958.44 52012.826 218792.67 52030.314 218659.07 52155.9 218630.24 52320.169 218566.49 52688.447 218214.44 53335.455 218085.27 53551.126 217952.77 53768.916 217817.49 54298.28 218150.13 54899.19 218208.35 55003.58 218296.49 55078.826 218452.28 55149.3 218288.74 55471.48 217887.89 56012.509 217038 56012.509 216143.2 56012.509 215816.66 55422.2 215707.44 55116.98 215826.64 55056.04 215900.38 54990.333 215951.94 54903.958 216282.9 54349.154 216147.64 53892.38 216073.35 53689.43 216064.47 53629.02 216040.64 53570.2 216002.94 53519.333 215870.99 53342.345 215520.61 52788.068 215481.8 52349.314 215465.72 52171.794 215327.13 52030.84 215150.27 52011.236ZM217042.99 47801.71H217065.17C217944.44 47801.71 218509.94 47960.68 218845.35 48301.935 219086.52 48547.279 219229.55 48910.26 219278.89 49402.009 219043.27 49142.357 218715.07 48919.798 218268.22 48807.99 217428.3 48598.15 216157.61 48311.474 216144.86 48308.294 215965.8 48267.494 215784.5 48363.404 215716.32 48534.03 215650.89 48696.71 215440.78 49181.04 215254.5 49460.826 215129.75 49647.88 215000.03 49759.16 214878.07 49782.478 214857.55 49786.716 214838.7 49786.185 214819.85 49785.126 214824.83 49092.548 214971.2 48603.45 215271.13 48298.755 215604.33 47959.62 216167.6 47801.71 217042.99 47801.71ZM222190.6 55691.39C221635.64 55238.326 220545.14 54958.54 219668.63 54733.86 219332.11 54647.49 218920.75 54541.509 218771.07 54475.27 218619.16 54155.74 218716.17 53953.849 218724.49 53936.89 218772.16 53857.408 219140.85 53232.654 219304.94 52696.396 219836.07 52515.169 220125.46 51992.16 220172.58 51525.318 220212.5 51131.6 220095.52 50790.345 219862.11 50574.677 219863.22 50573.087 219864.33 50570.966 219865.44 50569.376 219938.63 50427.896 220038.97 50233.95 220044.52 49922.9 220061.7 48954.244 219843.82 48252.654 219378.13 47778.92 218893.02 47285.056 218157.89 47055.08 217065.17 47055.08H217042.99C215953.6 47055.08 215221.24 47283.998 214738.35 47775.744 214273.2 48248.947 214055.33 48951.595 214072.52 49923.43 214073.07 49949.396 214075.85 49969.53 214076.96 49993.908 214070.86 50041.068 214074.17 50087.7 214085.83 50133.27 214108 50335.69 214156.78 50475.056 214219.44 50610.18 214014.86 50828.498 213915.63 51157.037 213955.53 51532.736 214004.33 51987.919 214280.97 52497.154 214782.14 52685.798 214905.78 53215.7 215222.35 53707.447 215353.17 53893.97 215358.17 53908.806 215362.61 53921.525 215366.49 53931.595 215404.19 54030.154 215471.83 54208.73 215342.1 54465.205 215195.74 54531.439 214785.47 54637.419 214449.5 54724.326 213569.67 54952.71 212474.74 55236.208 211917.57 55691.39 211412.5 56103.12 211141.4 56690.25 211088.19 57486.16 211071.55 57730.978 211168.02 57984.798 211352.63 58181.92 211542.24 58384.87 211796.7 58500.92 212050.07 58500.92H222025.39C222291.5 58500.92 222569.8 58371.626 222770.5 58154.896 222955.11 57956.185 223046.6 57716.138 223028.85 57478.744 222968.97 56687.6 222695.1 56103.12 222190.6 55691.39Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M169224 41695.5H210504V63859.5H169224Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x23 = E(g17, 'text', {'fill': P['c06'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 204.71848 44.687005)', 'font-size': '16', 'font-family': F['f01']})
    S(x23, 't0003', x='12.561764 22.833764 26.657763 36.097764 45.073766 51.457765 58.129766 67.56976 77.009769 85.98576 95.761768', y='24.36', n=11)
    x24 = E(g17, 'text', {'fill': P['c06'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 204.71848 44.687005)', 'font-size': '16', 'font-family': F['f01']})
    S(x24, 't0004', x='36.63345 46.74545 56.85745', y='43.56', n=3)
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M169223.5 45108.08V45108.08C169223.5 42990.576 170940.08 41274 173057.58 41274H223121.42C224138.28 41274 225113.5 41677.947 225832.53 42396.978 226551.55 43116.005 226955.5 44091.216 226955.5 45108.08V60443.92C226955.5 62561.427 225238.92 64278 223121.42 64278H173057.58C170940.08 64278 169223.5 62561.427 169223.5 60443.92Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M169223.5 45108.08V45108.08C169223.5 42990.576 170940.08 41274 173057.58 41274H223121.42C224138.28 41274 225113.5 41677.947 225832.53 42396.978 226551.55 43116.005 226955.5 44091.216 226955.5 45108.08V60443.92C226955.5 62561.427 225238.92 64278 223121.42 64278H173057.58C170940.08 64278 169223.5 62561.427 169223.5 60443.92Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M156385.88 52777.068H169225.88', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c06'], 'd': 'M156385.88 52777.068H164653.88'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M164653.88 54035.689 168111.9 52777.068 164653.88 51518.447Z', 'fill': P['c06'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c06'], 'd': 'M164653.88 54035.689 168111.9 52777.068 164653.88 51518.447Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M226955.5 52776H239567.5', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M226955.5 52776H234995.5'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M234995.5 54034.62 238453.53 52776 234995.5 51517.38Z', 'fill': P['c04'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-miterlimit': '10', 'stroke-linejoin': 'miter', 'fill': 'none', 'stroke': P['c04'], 'd': 'M234995.5 54034.62 238453.53 52776 234995.5 51517.38Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M4441 12985H31321V36385H4441Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x25 = E(g17, 'text', {'fill': P['c02'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 6.482575 10.147934)', 'font-size': '17.333334', 'font-family': F['f01']})
    S(x25, 't0005', x='10.28396 22.001294 32.22796 42.818628 46.961294 51.10396 60.290628', y='25.64', n=7)
    x26 = E(g17, 'text', {'fill': P['c02'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 6.482575 10.147934)', 'font-size': '17.333334', 'font-family': F['f01']})
    S(x26, 't0006', x='16.279482 27.23415 38.18882', y='46.44', n=3)
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M171736 23952.854H229468V37500.85H171736Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x27 = E(g17, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 -.09166951 .4583475 207.74044 23.342392)', 'font-size': '13.333333', 'font-family': F['f01']})
    S(x27, 't0007', x='40.849275 51.409276 59.555944 67.03594 74.90261 80.22261 92.609279 100.59594 108.74261 116.22261', y='21.8', n=10)
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M185318 6401H303278V24005H185318Z', 'fill': P['c01'], 'fill-rule': 'evenodd'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'stroke-width': '762', 'stroke-linecap': 'butt', 'stroke-linejoin': 'round', 'fill': 'none', 'stroke': P['c04'], 'd': 'M185318 6401H303278V24005H185318Z'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M279395.5 9373.907H292007.5V21988.307H279395.5Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    g28 = E(g17, 'g', {'clip-path': 'url(#clip_9)'})
    g29 = E(g28, 'g', {'mask': 'url(#mask_10)'})
    g30 = E(g29, 'g', {'transform': 'matrix(.029633549,0,0,.029639205,337.2561,5.8037445)'})
    E(g30, 'use', {'xlink:href': '#image_8', 'x': '0', 'y': '0', 'width': '512', 'height': '512'})
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M252242.44 8294.884H283178.45V23066.883H252242.44Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x31 = E(g17, 'text', {'fill': P['c02'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 304.59065 4.5056669)', 'font-size': '16', 'font-family': F['f03']})
    S(x31, 't0008', x='9', y='24.36', n=1)
    x32 = E(g17, 'text', {'fill': P['c02'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 304.59065 4.5056669)', 'font-size': '16', 'font-family': F['f01']})
    S(x32, 't0009', x='25 28.44 31.880002 38.488004 41.928', y='24.36', n=5)
    x33 = E(g17, 'text', {'fill': P['c02'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 304.59065 4.5056669)', 'font-size': '16', 'font-family': F['f03']})
    S(x33, 't0010', x='45.39972', y='24.36', n=1)
    x34 = E(g17, 'text', {'fill': P['c02'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 304.59065 4.5056669)', 'font-size': '16', 'font-family': F['f01']})
    S(x34, 't0011', x='61.39972', y='24.36', n=1)
    x35 = E(g17, 'text', {'fill': P['c02'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 304.59065 4.5056669)', 'font-size': '16', 'font-family': F['f01']})
    S(x35, 't0012', x='64.84767', y='24.36', n=1)
    E(g17, 'path', {'transform': 'matrix(.0012030118,0,0,.0012030118,1.1399994,-5.473175)', 'd': 'M187747.5 7816.853H245479.5V22588.854H187747.5Z', 'fill-opacity': '0', 'fill-rule': 'evenodd'})
    x36 = E(g17, 'text', {'fill': P['c04'], 'xml:space': 'preserve', 'transform': 'matrix(.4583475 0 0 .4583475 227.00247 3.9305917)', 'font-size': '16', 'font-family': F['f01']})
    S(x36, 't0013', x='20.01651 30.17651 36.84851 45.58451 52.25651 56.080514 64.11251 70.78451 74.608509 83.08851 91.82451 95.648509 99.08851 107.7925 116.7685 124.8005', y='24.36', n=16)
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
