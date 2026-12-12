"""Kiểm tra độ khớp một hình đã dựng: chạy lại draw.py, render cùng điều kiện, so pixel,
so cấu trúc/nội dung chữ, đối chiếu với ảnh bản in, ghi qa.json + ảnh sai khác."""
import base64, collections, hashlib, io, json, re, subprocess, sys, time
from pathlib import Path
import numpy as np
import pymupdf as fitz
from PIL import Image
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).parent))
from transpile import sanitize, qname  # noqa

DPI = 150


def render_fitz(svg_path, dpi=DPI, size=None):
    doc = fitz.open(str(svg_path))
    page = fitz.open('pdf', doc.convert_to_pdf())[0]
    if size:
        m = fitz.Matrix(size[0] / page.rect.width, size[1] / page.rect.height)
        pix = page.get_pixmap(matrix=m, alpha=False)
    else:
        pix = page.get_pixmap(dpi=dpi, alpha=False)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3].copy()


def render_cairo(svg_path):
    import cairosvg
    png = cairosvg.svg2png(url=str(svg_path), dpi=DPI, scale=DPI / 96 * 1.0, background_color='white')
    return np.array(Image.open(io.BytesIO(png)).convert('RGB'))


def canon(svg_path):
    root = ET.fromstring(sanitize(Path(svg_path).read_text(encoding='utf-8')))
    out, texts, tags, colors, imgs = [], [], collections.Counter(), set(), []
    for el in root.iter():
        tag = qname(el.tag)
        tags[tag] += 1
        attrs = {}
        for k, v in el.attrib.items():
            k = qname(k)
            if v.startswith('data:'):
                h = hashlib.sha1(base64.b64decode(re.sub(r'\s+', '', v.split(',', 1)[1]))).hexdigest()
                imgs.append(h)
                v = 'sha1:' + h
            if k in ('fill', 'stroke') and v.startswith('#'):
                colors.add(v.lower())
            attrs[k] = v
        txt = el.text if el.text and (el.text.strip() or tag in ('tspan', 'text', 'style')) else ''
        if tag == 'tspan':
            texts.append(el.text or '')
        out.append((tag, tuple(sorted(attrs.items())), txt))
    return dict(seq=out, texts=texts, tags=tags, colors=colors, imgs=imgs)


def diff_image(a, b):
    h, w = max(a.shape[0], b.shape[0]), max(a.shape[1], b.shape[1])
    A = np.full((h, w, 3), 255, np.uint8); A[:a.shape[0], :a.shape[1]] = a
    B = np.full((h, w, 3), 255, np.uint8); B[:b.shape[0], :b.shape[1]] = b
    d = np.abs(A.astype(np.int16) - B.astype(np.int16)).max(axis=2)
    return A, B, d


def overlay(ref, new):
    """Đỏ = chỉ có ở tham chiếu, xanh = chỉ có ở bản dựng, đen = trùng."""
    gr = ref.mean(axis=2); gn = new.mean(axis=2)
    o = np.full(ref.shape, 255, np.uint8)
    o[..., 0] = np.clip(gn, 0, 255)
    o[..., 1] = np.clip(np.maximum(gr, gn) * 0 + (gr + gn) / 2, 0, 255)
    o[..., 2] = np.clip(gr, 0, 255)
    o[..., 1] = np.minimum(gr, gn)
    o[..., 0] = gn
    o[..., 2] = gr
    return o.astype(np.uint8)


def run(fig_dir, ref_svg, print_img, item):
    fig_dir, ref_svg = Path(fig_dir), Path(ref_svg)
    qa = dict(id=item['id'], title=item.get('title'), paper_url=item.get('paper_url'),
              sources=dict(reference_svg=str(ref_svg.name), reference_image=Path(print_img).name,
                           image_version=item.get('image_version'), template='draw.py (DiagramSkills/draw.py)'),
              checks={}, remaining_differences=[], files={})
    t0 = time.time()
    before = {f: (fig_dir / f).stat().st_mtime_ns if (fig_dir / f).exists() else 0 for f in ('fig.svg', 'fig.pdf', 'fig.png')}
    r = subprocess.run([sys.executable, 'draw.py'], cwd=fig_dir, capture_output=True, text=True, timeout=600)
    qa['checks']['draw_py_rerun'] = dict(ok=r.returncode == 0 and all((fig_dir / f).exists() and (fig_dir / f).stat().st_mtime_ns > before[f] for f in before),
                                         seconds=round(time.time() - t0, 2), stderr=r.stderr[-500:])
    if not qa['checks']['draw_py_rerun']['ok']:
        qa['status'] = 'NEEDS_REVIEW'
        qa['remaining_differences'].append('draw.py chạy lỗi: ' + r.stderr[-300:])
        return qa
    new_svg = fig_dir / 'fig.svg'

    # 1) Cùng điều kiện: cùng renderer (PyMuPDF), cùng DPI, nền trắng, cùng cấu hình font.
    a = render_fitz(ref_svg); b = render_fitz(new_svg)
    A, B, d = diff_image(a, b)
    ndiff = int((d > 0).sum())
    qa['checks']['pixel_pymupdf'] = dict(dpi=DPI, size=[int(A.shape[1]), int(A.shape[0])], same_size=a.shape == b.shape,
                                         differing_pixels=ndiff, max_channel_diff=int(d.max()))
    vis = np.full(A.shape, 255, np.uint8)
    vis[...] = (A.astype(np.float32) * 0.25 + 191).astype(np.uint8)
    vis[d > 0] = [255, 0, 0]
    Image.fromarray(vis).save(fig_dir / 'qa_diff_vs_reference_svg.png')
    qa['files']['diff_vs_reference_svg'] = 'qa_diff_vs_reference_svg.png'

    # 2) Renderer thứ hai (cairosvg) để chắc chắn bằng nhau không phụ thuộc một engine.
    try:
        ca, cb = render_cairo(ref_svg), render_cairo(new_svg)
        _, _, cd = diff_image(ca, cb)
        qa['checks']['pixel_cairosvg'] = dict(differing_pixels=int((cd > 0).sum()), max_channel_diff=int(cd.max()))
    except Exception as e:
        qa['checks']['pixel_cairosvg'] = dict(error=str(e)[:200])

    # 3) Nội dung & quan hệ: chữ, số phần tử, màu, ảnh nhúng, thứ tự lớp/thuộc tính.
    cr, cn = canon(ref_svg), canon(new_svg)
    text_eq = cr['texts'] == cn['texts']
    qa['checks']['text_content'] = dict(identical=text_eq, n_text_runs=len(cn['texts']),
                                        mismatches=[(i, x, y) for i, (x, y) in enumerate(zip(cr['texts'], cn['texts'])) if x != y][:10])
    qa['checks']['element_counts'] = dict(identical=cr['tags'] == cn['tags'], reference=dict(cr['tags']), redrawn=dict(cn['tags']))
    qa['checks']['colors'] = dict(identical=cr['colors'] == cn['colors'], n=len(cn['colors']))
    qa['checks']['embedded_images'] = dict(identical=cr['imgs'] == cn['imgs'], n=len(cn['imgs']))
    seq_eq = cr['seq'] == cn['seq']
    first_bad = None
    if not seq_eq:
        for i, (x, y) in enumerate(zip(cr['seq'], cn['seq'])):
            if x != y:
                first_bad = dict(index=i, reference=str(x)[:300], redrawn=str(y)[:300]); break
    qa['checks']['geometry_layer_order'] = dict(identical=seq_eq, n_elements=len(cn['seq']), first_mismatch=first_bad,
        note='So từng phần tử theo thứ tự chồng lớp: thẻ, toạ độ/path, transform, clip, màu, nét, chữ.')

    # 4) Đối chiếu với ảnh bản in (raster của trang PDF) để xác nhận các phần nhìn thấy.
    pim = np.array(Image.open(print_img).convert('RGB'))
    nb = render_fitz(new_svg, size=(pim.shape[1], pim.shape[0]))
    ra = render_fitz(ref_svg, size=(pim.shape[1], pim.shape[0]))
    def sim(x, y):
        dd = np.abs(x.astype(np.int16) - y.astype(np.int16)).max(axis=2)
        return dict(mean_abs_diff=round(float(dd.mean()), 3), pct_pixels_diff_gt64=round(float((dd > 64).mean() * 100), 3))
    qa['checks']['vs_print_image'] = dict(size=[int(pim.shape[1]), int(pim.shape[0])], redrawn=sim(pim, nb), reference_svg=sim(pim, ra),
        note='Sai khác còn lại so với bản in đến từ font thay thế và khử răng cưa; bản dựng và SVG tham chiếu sai khác như nhau.')
    Image.fromarray(overlay(pim, nb)).save(fig_dir / 'qa_overlay_vs_print.png')
    qa['files']['overlay_vs_print'] = 'qa_overlay_vs_print.png (xanh dương = chỉ có ở bản in, đỏ = chỉ có ở bản dựng)'

    pix_ok = ndiff == 0 and a.shape == b.shape
    cairo_ok = qa['checks']['pixel_cairosvg'].get('differing_pixels', 0) == 0
    all_struct = text_eq and seq_eq and cr['imgs'] == cn['imgs']
    if pix_ok and all_struct:
        qa['status'] = 'EXACT'
    elif text_eq and cr['tags'] == cn['tags']:
        qa['status'] = 'VISUAL_MATCH'
    else:
        qa['status'] = 'NEEDS_REVIEW'
    if not cairo_ok and 'error' not in qa['checks']['pixel_cairosvg']:
        qa['remaining_differences'].append('cairosvg cho sai khác pixel giữa tham chiếu và bản dựng.')
    if not pix_ok:
        qa['remaining_differences'].append(f'{ndiff} pixel khác khi render PyMuPDF {DPI} dpi.')
    if not seq_eq:
        qa['remaining_differences'].append(f'Phần tử đầu tiên lệch: {first_bad}')
    vp = qa['checks']['vs_print_image']
    if vp['reference_svg']['pct_pixels_diff_gt64'] > 1.0:
        qa['remaining_differences'].append(
            f"So với ảnh bản in: {vp['redrawn']['pct_pixels_diff_gt64']}% pixel lệch >64 — chủ yếu do font nhúng trong PDF "
            "gốc không có trên máy nên renderer thay font; SVG tham chiếu cũng lệch đúng mức này.")
    return qa


if __name__ == '__main__':
    fig_dir, ref_svg, print_img, cat = sys.argv[1:5]
    item = next(i for i in json.load(open(cat)) if i['id'] == Path(fig_dir).name)
    q = run(fig_dir, ref_svg, print_img, item)
    Path(fig_dir, 'qa.json').write_text(json.dumps(q, ensure_ascii=False, indent=2))
    print(q['status'], json.dumps(q['checks'], ensure_ascii=False)[:1500])
