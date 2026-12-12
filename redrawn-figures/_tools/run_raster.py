"""Dựng + QA các hình chỉ có ảnh raster (ảnh lớn trong anh-lon/). Ghi qa.json, cập nhật progress.json.

python3 run_raster.py [--ids a,b] [--part k/n] [--redo]
"""
import argparse, datetime, fcntl, json, subprocess, sys, time, traceback
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import qa_batch as Q  # noqa: E402
import raster2svg as RS  # noqa: E402

MISMATCH_OK = 3.0     # % pixel lệch (dung sai 2px) tối đa cho VISUAL_MATCH


def lock_update(fid, entry):
    p = Q.ROOT / 'progress.json'
    with open(Q.ROOT / '.progress.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        prog = json.loads(p.read_text()) if p.exists() else {}
        prog[fid] = entry
        p.write_text(json.dumps(dict(sorted(prog.items())), ensure_ascii=False, indent=1))
        fcntl.flock(lk, fcntl.LOCK_UN)


def process(item, chrome):
    fid = item['id']
    d = Q.ROOT / fid
    ref = Q.REF / item['reference_image']
    src = item.get('reference_source', {})
    qa = dict(id=fid, title=item.get('title'), paper_url=item.get('paper_url'),
              sources=dict(reference_image=f"figgenie-references/ung-vien-dung-truc-tiep/{item['reference_image']}",
                           reference_resolution=item.get('reference_resolution'), reference_source=src,
                           reference_validation=item.get('reference_validation'),
                           thumbnail=f"figgenie-references/ung-vien-dung-truc-tiep/{item['image']}",
                           style_template='DiagramSkills/draw.py'),
              method=('Không có SVG/vector gốc: dựng lại từ ảnh raster lớn. Chữ được OCR hai lượt (phải đọc giống nhau), rồi kiểm chứng '
                      'bằng cách vẽ lại với font ứng viên và so từng ký tự, khoảng trắng với ảnh gốc; chỉ chữ qua kiểm chứng mới thành <text>. '
                      'Khối, viền, mũi tên, ký hiệu, công thức và chữ chưa kiểm chứng được vector hoá theo lớp màu thành <path>/<rect>. '
                      'Vùng ảnh chụp/render được nhúng nguyên trạng.'),
              checks={}, remaining_differences=[], files={},
              checked_at=datetime.datetime.now().isoformat(timespec='seconds'))
    t0 = time.time()
    info = RS.build(ref, d, fid, item.get('title', ''))
    tmask, regions = info.pop('text_mask'), info.pop('regions')
    qa['build'] = {k: v for k, v in info.items()}
    qa['build']['seconds'] = round(time.time() - t0, 1)

    before = {f: (d / f).stat().st_mtime_ns if (d / f).exists() else 0 for f in ('fig.svg', 'fig.pdf', 'fig.png')}
    r = subprocess.run([sys.executable, 'draw.py'], cwd=d, capture_output=True, text=True, timeout=900)
    ok = r.returncode == 0 and all((d / f).exists() and (d / f).stat().st_mtime_ns > before[f] for f in before)
    qa['checks']['draw_py_rerun'] = dict(ok=ok, stdout=r.stdout[-200:], stderr=r.stderr[-400:])
    if not ok:
        qa['status'], qa['status_reason'] = 'NEEDS_REVIEW', 'draw.py chạy lỗi.'
        return qa

    pim = np.array(Image.open(ref).convert('RGB'))
    size = (pim.shape[1], pim.shape[0])
    b, info2, _ = chrome.render(d / 'fig.svg', size, images=True)
    b = Q.fit(b, size)
    m1, m2 = Q.tolerant_mismatch(pim, b)
    p1, p2 = float(m1.mean() * 100), float(m2.mean() * 100)
    dd = np.abs(pim.astype(np.int16) - b.astype(np.int16)).max(axis=2)
    # vùng lệch lớn
    blobs = []
    mm = ((m1 | m2).astype(np.uint8)) * 255
    mm = cv2.morphologyEx(mm, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats((mm > 0).astype(np.uint8))
    for j in range(1, n):
        x, y, w, h, a = st[j]
        dens = float((m1 | m2)[y:y + h, x:x + w].mean())
        if w * h > 0.003 * size[0] * size[1] and dens > 0.2 and min(w, h) > 10:
            blobs.append(dict(box_px=[int(x), int(y), int(x + w), int(y + h)], density=round(dens, 3)))
    qa['checks']['vs_reference_image'] = dict(
        renderer='Chrome headless', size=list(size), missing_in_redraw_pct=round(p1, 3), extra_in_redraw_pct=round(p2, 3),
        strict_pct_pixels_diff_gt64=round(float((dd > 64).mean() * 100), 3), mean_abs_diff=round(float(dd.mean()), 2),
        tolerance=f'{Q.TOL}px, ngưỡng xám {Q.THR}', large_mismatch_regions=blobs[:20])
    texts = (info2 or {}).get('texts', [])
    qa['checks']['text'] = dict(
        n_ocr_words_agreed=info['n_ocr_words'], n_editable_text=info['n_text_elements'],
        mean_render_match=info['text_iou_mean'], labels=[t['t'] for t in texts][:80],
        note='Mỗi nhãn đã được vẽ lại và so từng ký tự với ảnh gốc (thiếu ≤20%, thừa ≤25% trong cột ký tự; '
             'khoảng trắng giữa từ phải trùng). Chữ không đạt được giữ dạng nét vector (đúng hình, chưa sửa được như chữ).')
    qa['checks']['shapes'] = dict(n=info['n_shapes'], n_rect=info['n_rects'])
    qa['checks']['embedded_images'] = dict(n=info['n_images'], regions_px=regions)
    Image.fromarray(Q.overlay(pim, b)).save(d / 'qa_overlay_vs_reference.png')
    Image.fromarray(Q.side_by_side(pim, b, m1, m2)).save(d / 'qa_compare_reference.png')
    qa['files'] = dict(compare='qa_compare_reference.png (trên: ảnh tham chiếu; giữa: bản dựng; dưới: vùng lệch)',
                       overlay='qa_overlay_vs_reference.png (đen = trùng, xanh dương = chỉ ở tham chiếu, đỏ = chỉ ở bản dựng)')
    # sai khác màu/vùng (ảnh làm mờ σ=2): bắt mất mảng màu nhạt, dải chuyển màu, chi tiết bị mất
    A = cv2.GaussianBlur(pim.astype(np.float32), (0, 0), 2); Bf = cv2.GaussianBlur(b.astype(np.float32), (0, 0), 2)
    cm = (np.abs(A - Bf).max(axis=2) > 20).astype(np.uint8)
    cm = cv2.morphologyEx(cm, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n2, _, st2, _ = cv2.connectedComponentsWithStats(cm)
    cblobs = [dict(box_px=[int(st2[j][0]), int(st2[j][1]), int(st2[j][0] + st2[j][2]), int(st2[j][1] + st2[j][3])])
              for j in range(1, n2) if st2[j][4] > 0.0015 * cm.size]
    cpct = float(cm.mean() * 100)
    qa['checks']['color_region_diff'] = dict(pct_area_blur_diff_gt20=round(cpct, 3), regions_px=cblobs[:12],
                                             note='So ảnh làm mờ σ=2px: vùng màu/dải chuyển màu/chi tiết lệch rõ.')
    blobs = blobs + [dict(box_px=c_['box_px'], density=None) for c_ in cblobs]
    mis = p1 + p2
    if mis <= MISMATCH_OK and cpct <= 0.8 and not blobs:
        qa['status'] = 'VISUAL_MATCH'
        qa['status_reason'] = (f'Bố cục, khối, đường nối, màu và chữ khớp ảnh tham chiếu; còn {mis:.2f}% pixel lệch sau dung sai 2px. '
                               'Không tính EXACT vì nguồn là ảnh raster, không có vector gốc để khớp từng pixel.')
    else:
        qa['status'] = 'NEEDS_REVIEW'
        qa['status_reason'] = (f'Còn {mis:.2f}% pixel lệch nét (dung sai 2px), {cpct:.2f}% diện tích lệch màu/vùng' +
                               (f', {len(blobs)} vùng lệch tập trung {[b_["box_px"] for b_ in blobs[:4]]}' if blobs else '') +
                               ' — thường do dải chuyển màu, mảng màu rất nhạt hoặc chi tiết nhỏ bị mất khi vector hoá (xem qa_compare_reference.png).')
    qa['remaining_differences'] += [
        f"Chữ chỉnh sửa được: {info['n_text_elements']} nhãn; phần chữ còn lại (công thức, ký hiệu, chữ nhỏ/mờ) ở dạng nét vector.",
        'Hình học được vector hoá từ ảnh ~150 dpi nên mép khối/đường mảnh có thể lệch ≤1–2 px và hơi gợn.',
        'Font: chọn font cùng loại khớp nhất (Arial/Liberation Sans, Times/Liberation Serif, Calibri/Carlito, Courier) — không phải font gốc của bài.',
    ]
    if blobs:
        qa['remaining_differences'].append(f'Vùng lệch tập trung (px): {[b_["box_px"] for b_ in blobs[:8]]}')
    return qa


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default='')
    ap.add_argument('--part', default='0/1')
    ap.add_argument('--redo', action='store_true')
    a = ap.parse_args()
    cat = json.loads((Q.REF / 'catalog.json').read_text())
    items = [i for i in cat if not i['svg']]
    if a.ids:
        want = set(a.ids.split(',')); items = [i for i in items if i['id'] in want]
    k, n = map(int, a.part.split('/'))
    items = items[k::n]
    prog = json.loads((Q.ROOT / 'progress.json').read_text())
    if not a.redo:
        items = [i for i in items if prog.get(i['id'], {}).get('status') == 'NEEDS_SOURCE']
    print(len(items), 'hình', flush=True)
    chrome = Q.Chrome()
    for it in items:
        t0 = time.time()
        try:
            qa = process(it, chrome)
        except Exception as e:
            qa = dict(id=it['id'], status='NEEDS_REVIEW', status_reason='Lỗi khi dựng: ' + repr(e)[:200],
                      trace=traceback.format_exc()[-1500:])
        (Q.ROOT / it['id']).mkdir(exist_ok=True)
        (Q.ROOT / it['id'] / 'qa.json').write_text(json.dumps(qa, ensure_ascii=False, indent=2))
        lock_update(it['id'], dict(status=qa['status'], reason=qa.get('status_reason', ''), qa=f"{it['id']}/qa.json",
                                   updated=datetime.datetime.now().isoformat(timespec='seconds')))
        print(it['id'], qa['status'], qa.get('status_reason', '')[:90], f'{time.time() - t0:.0f}s', flush=True)
    chrome.close()


if __name__ == '__main__':
    main()
