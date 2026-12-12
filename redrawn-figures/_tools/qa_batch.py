"""QA theo lô cho các hình đã dựng (một phiên Chrome dùng chung).

Với mỗi id:
  1. Chạy lại draw.py, xác nhận fig.svg / fig.pdf / fig.png được ghi mới.
  2. Render SVG tham chiếu và fig.svg trong CÙNG điều kiện: Chrome headless, cùng kích thước pixel
     với ảnh bản in, nền trắng, cùng chồng font (fonts.py). So từng pixel. Kiểm tra chéo bằng rsvg-convert.
  3. So nội dung: chuỗi chữ theo thứ tự, số phần tử từng loại, màu, ảnh nhúng, thứ tự lớp + thuộc tính.
  4. Đối chiếu với ảnh bản in: chỉ số sai khác có dung sai 2 px (bỏ qua khử răng cưa), ảnh chồng lớp,
     ảnh đặt cạnh nhau; kiểm tra độ phân giải ảnh nhúng so với bản in.
  5. Ghi qa.json và cập nhật progress.json.
"""
import base64, collections, datetime, hashlib, io, json, re, subprocess, sys, time
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from fonts import font_stack  # noqa: E402
from transpile import sanitize, qname, main as transpile  # noqa: E402
import xml.etree.ElementTree as ET  # noqa: E402

ROOT = TOOLS.parent                      # redrawn-figures/
REF = ROOT.parent / 'figgenie-references' / 'ung-vien-dung-truc-tiep'
TOL = 2           # bán kính dung sai (px) khi so với bản in
THR = 60          # ngưỡng mức xám


def map_fonts(svg_text):
    def rep(m):
        v = m.group(1).replace('&apos;', "'").replace('&quot;', '"')
        return 'font-family="' + font_stack(v).replace('"', '&quot;') + '"'
    return re.sub(r'font-family="([^"]*)"', rep, svg_text)


def css_size(svg_text):
    tag = re.search(r'<svg\b[^>]*>', svg_text).group(0)
    def g(k):
        m = re.search(r'\s' + k + r'="\s*([0-9.]+)\s*(pt|px)?"', tag)
        v = float(m.group(1))
        return v * 4 / 3 if m.group(2) == 'pt' else v
    return g('width'), g('height')


JS_TEXT = """() => [...document.querySelectorAll('tspan')].map(t => { const b = t.getBoundingClientRect();
  return {x: b.x, y: b.y, w: b.width, h: b.height, t: t.textContent}; })"""

JS_IMAGES = """async () => {
  const out = [];
  const load = (src) => new Promise(r => { const im = new Image(); im.onload = () => r([im.naturalWidth, im.naturalHeight]);
                                            im.onerror = () => r([0, 0]); im.src = src; });
  const els = [...document.querySelectorAll('image, use')];
  for (const el of els) {
    if (el.closest('mask, pattern, clipPath')) continue;
    let img = el;
    if (el.tagName === 'use') {
      const id = (el.getAttribute('xlink:href') || el.getAttribute('href') || '').slice(1);
      img = id ? document.getElementById(id) : null;
      if (!img || img.tagName !== 'image') continue;
    } else if (el.closest('defs')) continue;
    const href = img.getAttribute('xlink:href') || img.getAttribute('href') || '';
    const [nw, nh] = await load(href);
    const b = el.getBoundingClientRect();
    out.push({nw, nh, w: b.width, h: b.height, x: b.x, y: b.y});
  }
  return out;
}"""


class Chrome:
    def __init__(self):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.launch(executable_path='/usr/bin/google-chrome')

    def render(self, svg_path, size, images=False):
        txt = Path(svg_path).read_text(encoding='utf-8')
        w, h = css_size(txt)
        dpr = size[0] / w
        page = self.browser.new_page(viewport={'width': max(1, int(w + .999)), 'height': max(1, int(h + .999))},
                                     device_scale_factor=dpr)
        page.goto(Path(svg_path).resolve().as_uri())
        png = page.screenshot(clip={'x': 0, 'y': 0, 'width': w, 'height': h})
        info = dict(images=page.evaluate(JS_IMAGES), texts=page.evaluate(JS_TEXT)) if images else None
        page.close()
        a = np.array(Image.open(io.BytesIO(png)).convert('RGB'))
        return a, info, dpr

    def close(self):
        self.browser.close(); self.pw.stop()


def rsvg(svg_path, size):
    p = subprocess.run(['rsvg-convert', '-w', str(size[0]), '-h', str(size[1]), '-b', 'white', str(svg_path)],
                       capture_output=True, timeout=300)
    if p.returncode:
        raise RuntimeError(p.stderr.decode()[:200])
    return np.array(Image.open(io.BytesIO(p.stdout)).convert('RGB'))


def fit(a, size):
    if (a.shape[1], a.shape[0]) == tuple(size):
        return a
    return np.array(Image.fromarray(a).resize(tuple(size), Image.LANCZOS))


def canon(svg_text, skip_text=()):
    root = ET.fromstring(svg_text)
    for g in list(root):
        if g.get('data-source') == 'print-crop':
            root.remove(g)
    seq, texts, tags, colors, imgs = [], [], collections.Counter(), set(), []
    n_tspan = 0
    for el in root.iter():
        tag = qname(el.tag)
        tags[tag] += 1
        attrs = {}
        for k, v in el.attrib.items():
            k = qname(k)
            if v.startswith('data:'):
                v = 'sha1:' + hashlib.sha1(base64.b64decode(re.sub(r'\s+', '', v.split(',', 1)[1]))).hexdigest()
                imgs.append(v)
            if k in ('fill', 'stroke') and v.startswith('#'):
                colors.add(v.lower())
            attrs[k] = v
        txt = el.text if el.text and (el.text.strip() or tag in ('tspan', 'text', 'style')) else ''
        if tag == 'tspan':
            n_tspan += 1
            if f't{n_tspan:04d}' in skip_text:
                txt = '<corrected>'; attrs = {k: v for k, v in attrs.items() if k == 'y'}
            texts.append(txt)
        seq.append((tag, tuple(sorted(attrs.items())), txt))
    return dict(seq=seq, texts=texts, tags=tags, colors=colors, imgs=imgs)


def tolerant_mismatch(a, b):
    """% pixel mà mức xám nằm ngoài khoảng [min,max] lân cận (2*TOL+1)^2 của ảnh kia ± THR."""
    ga = Image.fromarray(a).convert('L'); gb = Image.fromarray(b).convert('L')
    k = 2 * TOL + 1
    A, B = np.asarray(ga, np.int16), np.asarray(gb, np.int16)
    minB, maxB = np.asarray(gb.filter(ImageFilter.MinFilter(k)), np.int16), np.asarray(gb.filter(ImageFilter.MaxFilter(k)), np.int16)
    minA, maxA = np.asarray(ga.filter(ImageFilter.MinFilter(k)), np.int16), np.asarray(ga.filter(ImageFilter.MaxFilter(k)), np.int16)
    m1 = (A < minB - THR) | (A > maxB + THR)     # có ở bản in mà bản dựng không có
    m2 = (B < minA - THR) | (B > maxA + THR)     # có ở bản dựng mà bản in không có
    return m1, m2


def overlay(print_img, new):
    gp = print_img.mean(axis=2); gn = new.mean(axis=2)
    o = np.stack([gn, np.minimum(gp, gn), gp], axis=2)   # đỏ = chỉ bản dựng ... xanh = chỉ bản in
    return np.clip(o, 0, 255).astype(np.uint8)


def side_by_side(print_img, new, m1, m2):
    mm = np.full(print_img.shape, 255, np.uint8)
    base = (print_img.mean(axis=2) * .25 + 191).astype(np.uint8)
    mm[...] = base[..., None]
    mm[m1] = [0, 90, 255]; mm[m2] = [255, 0, 0]
    sep = np.full((6, print_img.shape[1], 3), 120, np.uint8)
    return np.vstack([print_img, sep, new, sep, mm])


def process(fig_id, item, chrome, regenerate=True):
    fig_dir = ROOT / fig_id
    ref_svg = REF / item['svg']
    print_path = REF / item['image']
    qa = dict(id=fig_id, title=item.get('title'), paper_url=item.get('paper_url'),
              sources=dict(reference_svg=f"figgenie-references/ung-vien-dung-truc-tiep/{item['svg']}",
                           reference_image=f"figgenie-references/ung-vien-dung-truc-tiep/{item['image']}",
                           image_version=item.get('image_version'),
                           style_template='DiagramSkills/draw.py (mẫu dựng SVG bằng xml.etree)',
                           paper_pdf='không dùng — SVG vector trích từ PDF đã có sẵn'),
              method='Dựng lại toàn bộ phần tử vector của hình (khối, đường, mũi tên, chữ, ký hiệu) bằng phần tử SVG '
                     'chỉnh sửa được; ảnh raster chỉ dùng cho vùng hình gốc vốn là ảnh.',
              checks={}, remaining_differences=[], files={},
              checked_at=datetime.datetime.now().isoformat(timespec='seconds'))
    if regenerate:
        qa['transpile'] = transpile(ref_svg, fig_dir, fig_id, item.get('title', ''))
    before = {f: (fig_dir / f).stat().st_mtime_ns if (fig_dir / f).exists() else 0 for f in ('fig.svg', 'fig.pdf', 'fig.png')}
    t0 = time.time()
    r = subprocess.run([sys.executable, 'draw.py'], cwd=fig_dir, capture_output=True, text=True, timeout=900)
    ok = r.returncode == 0 and all((fig_dir / f).exists() and (fig_dir / f).stat().st_mtime_ns > before[f] for f in before)
    backend = (re.search(r'bằng (.+)$', r.stdout.strip().splitlines()[-1]) or [None, None])[1] if r.stdout.strip() else None
    qa['checks']['draw_py_rerun'] = dict(ok=ok, seconds=round(time.time() - t0, 2), renderer=backend,
                                         stdout=r.stdout[-300:], stderr=r.stderr[-500:])
    if not ok:
        qa['status'] = 'NEEDS_REVIEW'
        qa['remaining_differences'].append('draw.py chạy lỗi: ' + (r.stderr or r.stdout)[-300:])
        return qa
    new_svg = fig_dir / 'fig.svg'

    # SVG tham chiếu trong cùng cấu hình font (và đã gộp surrogate / bỏ mã XML không hợp lệ).
    ref_src = ref_svg.read_text(encoding='utf-8')
    ref_text = map_fonts(sanitize(ref_src))
    tmp_ref = Path('/tmp/qa_ref') / f'{fig_id}.svg'
    tmp_ref.parent.mkdir(exist_ok=True)
    tmp_ref.write_text(ref_text, encoding='utf-8')
    if sanitize(ref_src) != ref_src:
        qa['remaining_differences'].append('SVG tham chiếu có mã ký tự không hợp lệ trong XML (surrogate UTF-16 / U+FFFF); '
                                           'đã gộp cặp surrogate thành ký tự đúng và bỏ U+FFFF trước khi dựng.')

    pim = np.array(Image.open(print_path).convert('RGB'))
    size = (pim.shape[1], pim.shape[0])
    a, _, dpr = chrome.render(tmp_ref, size)
    b, imginfo, _ = chrome.render(new_svg, size, images=True)
    same_shape = a.shape == b.shape
    d = np.abs(a.astype(np.int16) - b.astype(np.int16)).max(axis=2) if same_shape else None
    ndiff = int((d > 0).sum()) if same_shape else -1
    qa['checks']['pixel_same_conditions'] = dict(
        renderer='Chrome headless', size=[int(b.shape[1]), int(b.shape[0])], device_scale=round(dpr, 4),
        background='white', fonts='cùng chồng font (fonts.py) cho cả hai', same_size=same_shape,
        differing_pixels=ndiff, max_channel_diff=int(d.max()) if same_shape else None)
    vis = (a.astype(np.float32) * .25 + 191).astype(np.uint8)
    if same_shape:
        vis[d > 0] = [255, 0, 0]
    Image.fromarray(vis).save(fig_dir / 'qa_diff_vs_reference_svg.png')
    qa['files']['diff_vs_reference_svg'] = 'qa_diff_vs_reference_svg.png (đỏ = pixel khác; toàn xám nhạt = trùng khớp)'

    try:
        ra, rb = rsvg(tmp_ref, size), rsvg(new_svg, size)
        rd = np.abs(ra.astype(np.int16) - rb.astype(np.int16)).max(axis=2)
        qa['checks']['pixel_cross_check_rsvg'] = dict(differing_pixels=int((rd > 0).sum()), max_channel_diff=int(rd.max()))
    except Exception as e:
        qa['checks']['pixel_cross_check_rsvg'] = dict(error=str(e)[:200])

    corr = (qa.get('transpile') or {}).get('corrections', [])
    corr_labels = {c['label'] for c in corr if 'label' in c}
    cr, cn = canon(ref_text, corr_labels), canon(new_svg.read_text(encoding='utf-8'), corr_labels)
    qa['corrections_vs_reference_svg'] = corr
    text_eq = cr['texts'] == cn['texts']
    seq_eq = cr['seq'] == cn['seq']
    first_bad = None
    if not seq_eq:
        for i, (x, y) in enumerate(zip(cr['seq'], cn['seq'])):
            if x != y:
                first_bad = dict(index=i, reference=str(x)[:300], redrawn=str(y)[:300]); break
    qa['checks']['text_content'] = dict(identical=text_eq, n_text_runs=len(cn['texts']),
                                        sample=[t for t in cn['texts'] if t.strip()][:40],
                                        mismatches=[(i, x, y) for i, (x, y) in enumerate(zip(cr['texts'], cn['texts'])) if x != y][:10])
    qa['checks']['element_counts'] = dict(identical=cr['tags'] == cn['tags'], counts=dict(cn['tags']))
    qa['checks']['colors'] = dict(identical=cr['colors'] == cn['colors'], n=len(cn['colors']))
    qa['checks']['embedded_images'] = dict(identical=cr['imgs'] == cn['imgs'], n=len(cn['imgs']))
    qa['checks']['geometry_layer_order'] = dict(
        identical=seq_eq, n_elements=len(cn['seq']), first_mismatch=first_bad,
        note='So từng phần tử theo thứ tự chồng lớp: thẻ, path/toạ độ, transform, clip, màu, nét, chữ, '
             'điểm đầu/cuối mũi tên. Riêng font-family được so sau khi áp cùng chồng font.')

    # Đối chiếu với bản in.
    b2 = fit(b, size)
    m1, m2 = tolerant_mismatch(pim, b2)
    pct1, pct2 = float(m1.mean() * 100), float(m2.mean() * 100)
    dd = np.abs(pim.astype(np.int16) - b2.astype(np.int16)).max(axis=2)
    lowres = []
    css_w = css_size(new_svg.read_text(encoding='utf-8'))[0]
    canvas_area = css_size(new_svg.read_text(encoding='utf-8'))
    canvas_area = canvas_area[0] * canvas_area[1]
    for im in (imginfo or {}).get('images', []):
        if im['w'] <= 0 or im['nw'] <= 0 or min(im['nw'], im['nh']) <= 2:
            continue  # ảnh 1-2 px: mảng màu/dải chuyển màu, độ phân giải không ảnh hưởng
        ratio = im['nw'] / (im['w'] * dpr)       # pixel ảnh / pixel bản in
        frac = im['w'] * im['h'] / canvas_area
        if ratio < 0.7 and frac > 0.01:
            bx0, by0 = max(0, int(im['x'] * dpr)), max(0, int(im['y'] * dpr))
            bx1, by1 = min(size[0], int((im['x'] + im['w']) * dpr)), min(size[1], int((im['y'] + im['h']) * dpr))
            mm_in = float((m1 | m2)[by0:by1, bx0:bx1].mean()) if bx1 > bx0 and by1 > by0 else 0.0
            lowres.append(dict(mismatch_in_box_pct=round(mm_in * 100, 2), box_print_px=[bx0, by0, bx1, by1],asset_px=[im['nw'], im['nh']], shown_print_px=[round(im['w'] * dpr), round(im['h'] * dpr)],
                               ratio=round(ratio, 3), area_pct=round(frac * 100, 1)))
    # Kiểm tra riêng từng dòng chữ so với bản in (bắt lỗi mã hoá font / ký hiệu sai / thiếu chữ).
    mm = m1 | m2
    suspects = []
    for k, t in enumerate((imginfo or {}).get('texts', [])):
        if not t['t'].strip() or t['w'] <= 0:
            continue
        x0, y0 = max(0, int(t['x'] * dpr) - 1), max(0, int(t['y'] * dpr) - 1)
        x1, y1 = min(size[0], int((t['x'] + t['w']) * dpr) + 2), min(size[1], int((t['y'] + t['h']) * dpr) + 2)
        if x1 - x0 < 2 or y1 - y0 < 2:
            continue
        frac = float(mm[y0:y1, x0:x1].mean())
        if frac > 0.06:
            suspects.append(dict(run=k + 1, label=f't{k + 1:04d}', text=t['t'][:60], mismatch=round(frac, 3),
                                 box_print_px=[x0, y0, x1, y1]))
    suspects.sort(key=lambda s: -s['mismatch'])
    qa['checks']['text_runs_vs_print'] = dict(n_checked=len((imginfo or {}).get('texts', [])), n_suspect=len(suspects),
                                              suspects=suspects[:25], threshold='>6% pixel lệch trong khung chữ (dung sai 2px)')
    # Vùng lớn có ở bản in nhưng thiếu ở bản dựng (vd. ảnh raster bị mất khi trích SVG).
    import cv2
    m1u = (m1.astype(np.uint8) * 255)
    m1c = cv2.morphologyEx(m1u, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats((m1c > 0).astype(np.uint8))
    blobs = []
    for j in range(1, n):
        x, y, w_, h_, area = st[j]
        dens = float(m1[y:y + h_, x:x + w_].mean())
        if w_ * h_ > 0.004 * size[0] * size[1] and dens > 0.25 and min(w_, h_) > 12:
            blobs.append(dict(box_print_px=[int(x), int(y), int(x + w_), int(y + h_)], density=round(dens, 3),
                              area_pct=round(w_ * h_ / (size[0] * size[1]) * 100, 2)))
    qa['checks']['vs_print_image_missing_regions'] = blobs
    qa['checks']['vs_print_image'] = dict(
        size=list(size), missing_in_redraw_pct=round(pct1, 3), extra_in_redraw_pct=round(pct2, 3),
        strict_pct_pixels_diff_gt64=round(float((dd > 64).mean() * 100), 3),
        tolerance=f'{TOL}px, ngưỡng xám {THR}', lowres_embedded_images=lowres,
        note='SVG tham chiếu render trong cùng điều kiện cho đúng các con số này (bản dựng trùng pixel với tham chiếu).')
    Image.fromarray(overlay(pim, b2)).save(fig_dir / 'qa_overlay_vs_print.png')
    Image.fromarray(side_by_side(pim, b2, m1, m2)).save(fig_dir / 'qa_compare_print.png')
    qa['files']['overlay_vs_print'] = 'qa_overlay_vs_print.png (đen = trùng, xanh dương = chỉ có ở bản in, đỏ = chỉ có ở bản dựng)'
    qa['files']['compare_print'] = 'qa_compare_print.png (trên: bản in; giữa: bản dựng; dưới: vùng lệch có dung sai)'
    confined = None
    if corr and same_shape and ndiff:
        allow = np.zeros(d.shape, bool)
        texts_bb = (imginfo or {}).get('texts', [])
        for c in corr:
            if 'label' in c:
                t = texts_bb[int(c['label'][1:]) - 1]
                x0, y0 = int(t['x'] * dpr) - 4, int(t['y'] * dpr) - 4
                x1, y1 = int((t['x'] + t['w']) * dpr) + 6, int((t['y'] + t['h']) * dpr) + 6
                # chữ đã sửa có thể rộng/hẹp hơn chữ cũ: nới theo chiều ngang
                pad = int((t['h'] * dpr) * 4)
                vpad = int(t['h'] * dpr * 1.2) + 4
                allow[max(0, y0 - vpad):y1 + vpad, max(0, x0 - pad):x1 + pad] = True
            if 'box_print_px' in c:
                x0, y0, x1, y1 = c['box_print_px']; allow[max(0, y0 - 2):y1 + 2, max(0, x0 - 2):x1 + 2] = True
        confined = bool(not (d > 0)[~allow].any())
        qa['checks']['pixel_same_conditions']['diff_confined_to_corrections'] = confined
    qa['_pix_ok'] = bool(same_shape and (ndiff == 0 or confined))
    qa['_corrected'] = bool(corr)
    qa['_struct_ok'] = bool(text_eq and seq_eq and cr['imgs'] == cn['imgs'])
    qa['_backend_ok'] = backend == 'chrome'
    return qa


def load_progress():
    p = ROOT / 'progress.json'
    return json.loads(p.read_text()) if p.exists() else {}


def save_progress(prog):
    p = ROOT / 'progress.json'
    p.write_text(json.dumps(dict(sorted(prog.items())), ensure_ascii=False, indent=1))
