"""Sinh redrawn-figures/<id>/draw.py từ SVG tham chiếu (vector trích từ PDF bài báo).

Mỗi draw.py sinh ra là chương trình độc lập: nhãn (LABELS), bảng màu (PALETTE),
font (FONTS), canvas (CANVAS) đặt ở đầu file; phần thân dựng lại từng khối, đường,
chữ, ký hiệu bằng phần tử SVG có thể chỉnh sửa, đúng thứ tự lớp, transform và vùng cắt.
Ảnh nhúng của hình gốc được tách ra assets/ và nhúng lại đúng vị trí/kích thước/clip.
"""
import base64, hashlib, json, re, sys
from pathlib import Path
import xml.etree.ElementTree as ET
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fonts import font_stack  # noqa: E402

NS = {'http://www.w3.org/2000/svg': '', 'http://www.w3.org/1999/xlink': 'xlink:',
      'http://www.inkscape.org/namespaces/inkscape': 'inkscape:',
      'http://www.w3.org/XML/1998/namespace': 'xml:'}
COLOR_ATTRS = {'fill', 'stroke', 'stop-color', 'flood-color', 'lighting-color', 'color'}
HEX = re.compile(r'^(#[0-9a-fA-F]{3,8}|rgb\([^)]*\))$')


def is_valid_cp(v):
    return v in (9, 10, 13) or 0x20 <= v <= 0xD7FF or 0xE000 <= v <= 0xFFFD or 0x10000 <= v <= 0x10FFFF


def sanitize(src):
    """Gộp cặp surrogate UTF-16 (&#xd835;&#xdc82; -> 𝒂) và bỏ mã ký tự không hợp lệ trong XML (vd. &#xffff;)."""
    def pair(m):
        hi, lo = int(m.group(1), 16), int(m.group(2), 16)
        return f'&#x{0x10000 + ((hi - 0xD800) << 10) + (lo - 0xDC00):x};'
    src = re.sub(r'&#x(d[89ab][0-9a-f]{2});&#x(d[c-f][0-9a-f]{2});', pair, src, flags=re.I)

    def rep(m):
        s = m.group(0)
        v = int(s[3:-1], 16) if s[2] in 'xX' else int(s[2:-1])
        return s if is_valid_cp(v) else ''
    return re.sub(r'&#[xX]?[0-9a-fA-F]+;', rep, src)


def qname(tag):
    if tag.startswith('{'):
        uri, local = tag[1:].split('}')
        return NS.get(uri, '') + local
    return tag


SYMBOL = dict(zip(range(0x20, 0x7F), ' !∀#∃%&∋()∗+,−./0123456789:;<=>?≅ΑΒΧΔΕΦΓΗΙϑΚΛΜΝΟΠΘΡΣΤΥςΩΞΨΖ[∴]⊥_‾αβχδεφγηιϕκλμνοπθρστυϖωξψζ{|}∼'))
SYMBOL.update(zip(range(0xA0, 0xFF), '€ϒ′≤⁄∞ƒ♣♦♥♠↔←↑→↓°±″≥×∝∂•÷≠≡≈…⏐⎯↵ℵℑℜ℘⊗⊕∅∩∪⊃⊇⊄⊂⊆∈∉∠∇®©™∏√⋅¬∧∨⇔⇐⇑⇒⇓◊〈®©™∑⎛⎜⎝⎡⎢⎣⎧⎨⎩⎪ 〉∫⌠⎮⌡⎞⎟⎠⎤⎥⎦⎫⎬⎭'))
OVR_DIR = Path(__file__).resolve().parent / 'overrides'


def font_primary(fam):
    f = (fam or '').split(',')[0].strip().strip('\'"')
    return re.sub(r'^[A-Z]{6}\+', '', f)


RENDER_CODE = open(Path(__file__).resolve().parent / 'render_block.py.txt', encoding='utf-8').read()


def main(ref_svg, out_dir, fig_id, title=''):
    ref_svg, out_dir = Path(ref_svg), Path(out_dir)
    src = ref_svg.read_text(encoding='utf-8')
    root_open = re.search(r'<svg\b[^>]*>', src).group(0)
    xmlns = dict(re.findall(r'\b(xmlns(?::\w+)?)="([^"]*)"', root_open))
    root = ET.fromstring(sanitize(src))
    ovr_path = OVR_DIR / f'{fig_id}.json'
    ovr = json.loads(ovr_path.read_text(encoding='utf-8')) if ovr_path.exists() else {}
    corrections = []

    palette, labels, fonts, assets = {}, {}, {}, {}
    lines = []
    counter = [0]
    out_dir.mkdir(parents=True, exist_ok=True)

    def color_key(v):
        if v not in palette:
            palette[v] = f'c{len(palette) + 1:02d}'
        return f"P[{palette[v]!r}]"

    def font_key(v):
        if v not in fonts:
            fonts[v] = f'f{len(fonts) + 1:02d}'
        return f"F[{fonts[v]!r}]"

    def asset_key(v):
        m = re.match(r'data:image/([a-zA-Z+]+);base64,(.*)$', v.strip(), re.S)
        if not m:
            return repr(v)
        ext = {'jpeg': 'jpg', 'svg+xml': 'svg'}.get(m.group(1), m.group(1))
        data = base64.b64decode(re.sub(r'\s+', '', m.group(2)))
        h = hashlib.sha1(data).hexdigest()[:10]
        name = f'img_{h}.{ext}'
        (out_dir / 'assets').mkdir(exist_ok=True)
        (out_dir / 'assets' / name).write_bytes(data)
        assets[name] = m.group(1)
        return f"IMG({name!r})"

    def attrs_src(el):
        parts = []
        for k, v in el.attrib.items():
            k = qname(k)
            if k in COLOR_ATTRS and HEX.match(v.strip()):
                vs = color_key(v)
            elif k == 'font-family':
                vs = font_key(v)
            elif k in ('xlink:href', 'href') and v.startswith('data:'):
                vs = asset_key(v)
            else:
                vs = repr(v)
            parts.append(f'{k!r}: {vs}')
        return '{' + ', '.join(parts) + '}'

    def label_key(txt):
        k = f't{len(labels) + 1:04d}'
        labels[k] = txt
        return k

    def walk(el, parent_var, depth):
        tag = qname(el.tag)
        a = attrs_src(el)
        ind = '    '
        if tag == 'text':
            counter[0] += 1
            var = f'x{counter[0]}'
            extra = f', pre={el.text!r}' if el.text else ''
            lines.append(f'{ind}{var} = E({parent_var}, {tag!r}, {a}{extra})')
            for ch in el:
                ctag = qname(ch.tag)
                if ctag == 'tspan' and len(ch) == 0:
                    ca = dict((qname(k), v) for k, v in ch.attrib.items())
                    txt = ch.text or ''
                    fam = font_primary(el.get('font-family'))
                    k_next = f't{len(labels) + 1:04d}'
                    new = txt
                    if (fam.lower() in ('serif', 'symbol') or 'symbol' in fam.lower()) and any(0xF020 <= ord(c) <= 0xF0FE for c in new):
                        new = ''.join(SYMBOL.get(ord(c) - 0xF000, c) if 0xF020 <= ord(c) <= 0xF0FE else c for c in new)
                    raw_fam = (el.get('font-family') or '').split(',')[0].strip().strip('\'"')
                    cmap = ovr.get('charmap', {}).get(raw_fam) or ovr.get('charmap', {}).get(fam)
                    if cmap:
                        new = ''.join(cmap.get(c, c) for c in new)
                    if k_next in ovr.get('labels', {}):
                        new = ovr['labels'][k_next]
                    if new != txt:
                        corrections.append(dict(label=k_next, font=fam, reference=txt, corrected=new))
                    k = label_key(new)
                    other = {kk: vv for kk, vv in ca.items() if kk not in ('x', 'y')}
                    for kk, vv in ovr.get('label_attrs', {}).get(k, {}).items():
                        ch.set(kk, vv); other[kk] = vv
                        corrections.append(dict(label=k, attribute=kk, value=vv, note='thuộc tính chữ chỉnh theo bản in'))
                    other_src = attrs_src(ch) if other else '{}'
                    lines.append(
                        f'{ind}S({var}, {k!r}, x={ca.get("x")!r}, y={ca.get("y")!r}, n={len(new) if len(new) == len(txt) else -1}'
                        + (f', attrs={other_src}' if other else '')
                        + (f', tail={ch.tail!r}' if ch.tail else '') + ')')
                else:
                    walk(ch, var, depth + 1)
            return
        txt = el.text if (el.text and el.text.strip()) or tag == 'style' else None
        if len(el):
            counter[0] += 1
            var = f'g{counter[0]}'
            lines.append(f'{ind}{var} = E({parent_var}, {tag!r}, {a}' + (f', text={txt!r}' if txt else '') + ')')
            for ch in el:
                walk(ch, var, depth + 1)
        else:
            lines.append(f'{ind}E({parent_var}, {tag!r}, {a}' + (f', text={txt!r}' if txt else '') + ')')

    root_attrs = {qname(k): v for k, v in root.attrib.items()}
    for ch in root:
        walk(ch, 'root', 1)
    # Dấu mũ/dấu ngã toán (Cambria Math) hay bị ghi thành một ký tự Sinhala/Ethiopic riêng: bỏ ký tự đó
    # và gắn dấu kết hợp (U+0302 mũ, U+0303 ngã) vào ký tự đứng ngay sau.
    TILDE = {0x0DE4, 0x0DE9, 0x121A}
    HAT = {0x0DDC, 0x0DDD, 0x0DE0, 0x0DE1, 0x1218, 0x01B8}
    keys = list(labels)
    for i, k in enumerate(keys[:-1]):
        v = labels[k]
        if len(v) == 1 and (ord(v) in TILDE or ord(v) in HAT) and labels[keys[i + 1]]:
            nk = keys[i + 1]
            mark = '\u0303' if ord(v) in TILDE else '\u0302'
            corrections.append(dict(label=k, reference=v, corrected='', note='dấu mũ/ngã bị ghi thành ký tự lạ'))
            corrections.append(dict(label=nk, reference=labels[nk], corrected=labels[nk] + mark, note='gắn dấu mũ/ngã'))
            labels[k], labels[nk] = '', labels[nk] + mark

    crops = ovr.get('print_crops', [])
    texts_add = ovr.get('add_texts', [])
    if crops or texts_add:
        from PIL import Image
        cat = json.loads((ref_svg.parent / 'catalog.json').read_text())
        pimg = Image.open(ref_svg.parent / next(i['image'] for i in cat if i['id'] == fig_id)).convert('RGB')
        vb = [float(v) for v in root_attrs['viewBox'].replace(',', ' ').split()]
        sx, sy = vb[2] / pimg.width, vb[3] / pimg.height
        lines.append('    # Vùng ảnh raster có trong bản in nhưng bị mất khi trích SVG: cắt từ ảnh bản in, đặt đúng vị trí.')
        lines.append("    crops = E(root, 'g', {'id': 'print-crops', 'data-source': 'print-crop'})")
        (out_dir / 'assets').mkdir(exist_ok=True)
        for n, c in enumerate(crops, 1):
            x0, y0, x1, y1 = c['box']
            name = f'print_crop_{n}.png'
            pimg.crop((x0, y0, x1, y1)).save(out_dir / 'assets' / name)
            attrs = {'x': f'{vb[0] + x0 * sx:.3f}', 'y': f'{vb[1] + y0 * sy:.3f}', 'width': f'{(x1 - x0) * sx:.3f}',
                     'height': f'{(y1 - y0) * sy:.3f}', 'preserveAspectRatio': 'none', 'data-source': 'print-crop'}
            a = '{' + ', '.join(f'{k!r}: {v!r}' for k, v in attrs.items()) + ", 'xlink:href': IMG(" + repr(name) + ')}'
            lines.append(f'    E(crops, {"image"!r}, {a})  # {c.get("note", "")}')
            corrections.append(dict(print_crop=name, box_print_px=c['box'], note=c.get('note', '')))
        for c in texts_add:
            k = label_key(c['text'])
            attrs = {'x': f'{vb[0] + c["x_print"] * sx:.3f}', 'y': f'{vb[1] + c["y_print"] * sy:.3f}',
                     'font-size': f'{c["size_print"] * sy:.3f}', 'font-family': c.get('family', 'sans-serif'),
                     'font-weight': c.get('weight', 'normal'), 'fill': c.get('fill', '#000000'),
                     'text-anchor': c.get('anchor', 'middle'), 'data-source': 'print-crop'}
            if c.get('letter_spacing'):
                attrs['letter-spacing'] = f'{c["letter_spacing"] * sx:.3f}'
            a = '{' + ', '.join(f'{kk!r}: {v!r}' for kk, v in attrs.items()) + '}'
            lines.append(f'    t_add = E(crops, {"text"!r}, {a})  # {c.get("note", "")}')
            lines.append(f"    S(t_add, {k!r}, x=None, y=None, n=-1)")
            box = [int(c['x_print'] - c['size_print'] * len(c['text'])), int(c['y_print'] - c['size_print']),
                   int(c['x_print'] + c['size_print'] * len(c['text'])), int(c['y_print'] + c['size_print'] * .3)]
            corrections.append(dict(added_text=c['text'], label=k, box_print_px=box, note=c.get('note', '')))

    canvas = {k: root_attrs[k] for k in ('width', 'height', 'viewBox') if k in root_attrs}
    extra_root = {k: v for k, v in root_attrs.items() if k not in canvas}

    def dict_src(d, comment=None):
        out = ['{']
        for k, v in d.items():
            out.append(f'    {k!r}: {v!r},')
        out.append('}')
        return '\n'.join(out)

    pal_src = '{\n' + '\n'.join(f'    {k!r}: {v!r},' for v, k in palette.items()) + '\n}'
    font_src = '{\n' + '\n'.join(f'    {k!r}: {font_stack(v)!r},  # PDF gốc: {v}' for v, k in fonts.items()) + '\n}'
    lab_src = '{\n' + '\n'.join(f'    {k!r}: {v!r},' for k, v in labels.items()) + '\n}'

    code = f'''"""Dựng lại hình {fig_id} dưới dạng SVG có thể chỉnh sửa.

{title}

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

CANVAS = {dict_src(canvas)}
ROOT_ATTRS = {dict_src({**xmlns, **extra_root})}

PALETTE = {pal_src}
P = PALETTE

FONTS = {font_src}
F = FONTS

LABELS = {lab_src}
L = LABELS

_MIME = {{'png': 'png', 'jpg': 'jpeg', 'jpeg': 'jpeg', 'gif': 'gif', 'svg': 'svg+xml', 'webp': 'webp'}}


def IMG(name):
    """Nhúng một ảnh raster từ assets/ (đúng các vùng ảnh của hình gốc)."""
    data = (OUT / 'assets' / name).read_bytes()
    return f'data:image/{{_MIME[name.rsplit(".", 1)[1]]}};base64,' + base64.b64encode(data).decode()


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
    a = dict(attrs or {{}})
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
    root = ET.Element('svg', {{**ROOT_ATTRS, **CANVAS}})
{chr(10).join(lines)}
    return root


''' + RENDER_CODE + ''''''
    (out_dir / 'draw.py').write_text(code, encoding='utf-8')
    return dict(corrections=corrections, n_labels=len(labels), n_colors=len(palette), n_fonts=len(fonts), n_assets=len(assets),
                n_lines=len(lines))


if __name__ == '__main__':
    print(main(*sys.argv[1:]))
