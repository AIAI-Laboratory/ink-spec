"""Dựng lại một hình từ ảnh raster (ảnh lớn của bài báo) thành SVG chỉnh sửa được.

Các bước:
  1. OCR (tesseract, ảnh phóng 2x) lấy từ/dòng chữ + khung.
  2. Mỗi dòng/từ được KIỂM CHỨNG bằng cách vẽ lại với các font ứng viên (sans/serif/Calibri…, thường/đậm/nghiêng)
     và so mặt nạ mực với ảnh gốc (IoU). Chỉ những chữ khớp (IoU >= ngưỡng) mới thành phần tử <text> chỉnh sửa được;
     chữ OCR không chắc chắn (công thức, ký hiệu) được giữ nguyên dạng nét vector để không sai nội dung.
  3. Xoá chữ đã nhận khỏi ảnh (inpaint), tách các vùng ảnh chụp/render (nhiều màu, nhiều chi tiết) thành ảnh nhúng.
  4. Phần còn lại (khối, viền, mũi tên, biểu tượng, ký hiệu) được vector hoá theo lớp màu (vtracer, chế độ đa giác),
     các đa giác gần chữ nhật được đổi thành <rect>.
  5. Sinh draw.py độc lập: CANVAS, PALETTE, FONTS, LABELS ở đầu file; SHAPES, IMAGES, TEXTS là dữ liệu sửa được.
"""
import base64, io, json, re, sys
from pathlib import Path

import cv2
import numpy as np
import pytesseract
import vtracer
from PIL import Image, ImageDraw, ImageFont

FONTS = {  # khoá: (file ttf để chấm điểm, chồng font CSS, weight, style)
    'sans': ('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf', "Arial, Helvetica, 'Liberation Sans', sans-serif", 'normal', 'normal'),
    'sans-b': ('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', "Arial, Helvetica, 'Liberation Sans', sans-serif", 'bold', 'normal'),
    'sans-i': ('/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf', "Arial, Helvetica, 'Liberation Sans', sans-serif", 'normal', 'italic'),
    'sans-bi': ('/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf', "Arial, Helvetica, 'Liberation Sans', sans-serif", 'bold', 'italic'),
    'serif': ('/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf', "'Times New Roman', Times, 'Liberation Serif', serif", 'normal', 'normal'),
    'serif-b': ('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', "'Times New Roman', Times, 'Liberation Serif', serif", 'bold', 'normal'),
    'serif-i': ('/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf', "'Times New Roman', Times, 'Liberation Serif', serif", 'normal', 'italic'),
    'serif-bi': ('/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf', "'Times New Roman', Times, 'Liberation Serif', serif", 'bold', 'italic'),
    'calibri': ('/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf', "Calibri, Carlito, 'Segoe UI', sans-serif", 'normal', 'normal'),
    'calibri-b': ('/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf', "Calibri, Carlito, 'Segoe UI', sans-serif", 'bold', 'normal'),
    'calibri-i': ('/usr/share/fonts/truetype/crosextra/Carlito-Italic.ttf', "Calibri, Carlito, 'Segoe UI', sans-serif", 'normal', 'italic'),
    'mono': ('/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf', "'Courier New', Courier, 'Liberation Mono', monospace", 'normal', 'normal'),
}
_FCACHE = {}
IOU_OK = 0.9
MISS_MAX, EXTRA_MAX = 0.035, 0.07
K3 = np.ones((3, 3), np.uint8)


def pil_font(key, size):
    k = (key, int(round(size * 4)))
    if k not in _FCACHE:
        _FCACHE[k] = ImageFont.truetype(FONTS[key][0], max(4, size))
    return _FCACHE[k]


def ink_mask(img, box, pad=2):
    """Mặt nạ mực trong khung + màu nền + màu chữ."""
    x0, y0, x1, y1 = box
    H, W = img.shape[:2]
    X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
    crop = img[Y0:Y1, X0:X1].astype(np.int16)
    border = np.concatenate([crop[0], crop[-1], crop[:, 0], crop[:, -1]])
    bg = np.median(border, axis=0)
    dist = np.abs(crop - bg).max(axis=2)
    m = dist > 70
    if m.sum() < 3:
        return None
    sel = dist >= np.percentile(dist[m], 60)
    color = np.median(crop[sel & m], axis=0) if (sel & m).any() else np.median(crop[m], axis=0)
    full = max(30.0, float(np.abs(color - bg).max()))
    inten = np.clip(dist / full, 0, 1)
    return dict(mask=m, off=(X0, Y0), bg=bg, color=color, inten=inten)


def render_alpha(text, key, size, sx, shape, origin):
    """Như render_mask nhưng trả về độ phủ 0..1 (có khử răng cưa), đặt theo mép mực."""
    f = pil_font(key, size)
    l, t, r, b = f.getbbox(text)
    w, h = max(1, r - l), max(1, b - t)
    im = Image.new('L', (w + 4, h + 4), 0)
    ImageDraw.Draw(im).text((2 - l, 2 - t), text, font=f, fill=255)
    if abs(sx - 1) > 1e-3:
        im = im.resize((max(1, int(round((w + 4) * sx))), h + 4), Image.BILINEAR)
    a = np.asarray(im).astype(np.float32) / 255
    ys, xs = np.nonzero(a > 0.43)
    out = np.zeros(shape, np.float32)
    if not len(xs):
        return out
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    oy, ox = origin
    hh, ww = min(a.shape[0], shape[0] - oy), min(a.shape[1], shape[1] - ox)
    if hh > 0 and ww > 0:
        out[oy:oy + hh, ox:ox + ww] = a[:hh, :ww]
    return out


def render_mask(text, key, size, sx, shape, origin):
    """Vẽ chữ bằng PIL rồi co giãn ngang sx, đặt sao cho mép trái/đỉnh mực trùng origin trong khung shape."""
    f = pil_font(key, size)
    l, t, r, b = f.getbbox(text)
    w, h = max(1, r - l), max(1, b - t)
    im = Image.new('L', (w + 4, h + 4), 0)
    ImageDraw.Draw(im).text((2 - l, 2 - t), text, font=f, fill=255)
    if abs(sx - 1) > 1e-3:
        im = im.resize((max(1, int(round((w + 4) * sx))), h + 4), Image.BILINEAR)
    a = np.asarray(im) > 110
    ys, xs = np.nonzero(a)
    out = np.zeros(shape, bool)
    if not len(xs):
        return out
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    oy, ox = origin
    hh, ww = min(a.shape[0], shape[0] - oy), min(a.shape[1], shape[1] - ox)
    if hh > 0 and ww > 0:
        out[oy:oy + hh, ox:ox + ww] = a[:hh, :ww]
    return out


FAMILY_KEYS = {'sans': ['sans', 'sans-b', 'sans-i', 'sans-bi'], 'serif': ['serif', 'serif-b', 'serif-i', 'serif-bi'],
               'calibri': ['calibri', 'calibri-b', 'calibri-i'], 'mono': ['mono']}
PENALTY = {'b': 0.0, 'i': 0.0, 'bi': 0.0}


def stroke_width(mask):
    from skimage.morphology import skeletonize
    m = cv2.resize(mask.astype(np.uint8), None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST)
    sk = skeletonize(m > 0).sum()
    return m.sum() / max(1, sk) / 3.0


def char_ok(text, key, size, sx, ra, orig, dy, dx, ix0):
    """Kiểm từng ký tự: trong cột của mỗi ký tự, mực gốc phải được bản vẽ phủ và ngược lại."""
    f = pil_font(key, size)
    l = f.getbbox(text)[0]
    r = np.roll(np.roll(ra > 0.5, dy, 0), dx, 1)
    rd = cv2.dilate(r.astype(np.uint8), K3).astype(bool)
    od = cv2.dilate(orig.astype(np.uint8), K3).astype(bool)
    for i, ch in enumerate(text):
        if ch == ' ':
            continue
        a = (f.getlength(text[:i]) - l) * sx + ix0 + dx
        b = (f.getlength(text[:i + 1]) - l) * sx + ix0 + dx
        c0, c1 = int(max(0, np.floor(a))), int(min(orig.shape[1], np.ceil(b)))
        if c1 - c0 < 1:
            continue
        o, rr = orig[:, c0:c1], r[:, c0:c1]
        if o.sum() + rr.sum() < 4:
            continue
        miss = (o & ~rd[:, c0:c1]).sum() / max(1, o.sum())
        extra = (rr & ~od[:, c0:c1]).sum() / max(1, rr.sum())
        if miss > 0.2 or extra > 0.25:
            return False
    # khoảng trống giữa các từ phải trùng nhau (bắt lỗi thiếu/thừa dấu cách)
    h = max(1, orig.any(axis=1).sum())
    def gaps(m):
        col = m.any(axis=0); xs = np.nonzero(col)[0]
        if not len(xs):
            return []
        col = col[xs[0]:xs[-1] + 1]; out = []; start = None
        for j, v in enumerate(col):
            if not v and start is None:
                start = j
            if v and start is not None:
                if j - start >= max(3, 0.28 * h):
                    out.append((xs[0] + start, xs[0] + j))
                start = None
        return out
    go, gr = gaps(orig), gaps(r)
    def covered(g, others):
        return any(min(g[1], o[1]) - max(g[0], o[0]) >= 0.4 * (g[1] - g[0]) for o in others)
    if not all(covered(g, gr) for g in go) or not all(covered(g, go) for g in gr):
        return False
    return True


def fit_text(img, text, box, keys=None, decide=True, relax=0.0):
    """Tìm font/cỡ/co giãn khớp nhất với mực trong khung. Trả về dict hoặc None."""
    ik = ink_mask(img, box)
    if ik is None:
        return None
    m = ik['mask']
    ys, xs = np.nonzero(m)
    iy0, iy1, ix0, ix1 = ys.min(), ys.max(), xs.min(), xs.max()
    ink_h, ink_w = iy1 - iy0 + 1, ix1 - ix0 + 1
    best = None
    cand_all = {}
    for key in (keys or FONTS):
        f100 = pil_font(key, 100)
        l, t, r, b = f100.getbbox(text)
        if r - l <= 0 or b - t <= 0:
            continue
        size = 100 * ink_h / (b - t)
        if size < 4:
            continue
        f = pil_font(key, size)
        l, t, r, b = f.getbbox(text)
        sx = ink_w / max(1, r - l)
        if not 0.78 <= sx <= 1.28:
            continue
        ra = render_alpha(text, key, size, sx, m.shape, (iy0, ix0))
        inten = ik['inten']
        orig = inten > 0.5
        best_local = None
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                rr = np.roll(np.roll(ra > 0.5, dy, 0), dx, 1)
                miss = (orig & ~cv2.dilate(rr.astype(np.uint8), K3).astype(bool)).sum() / max(1, orig.sum())
                extra = (rr & ~cv2.dilate(orig.astype(np.uint8), K3).astype(bool)).sum() / max(1, rr.sum())
                mass = min(rr.sum(), orig.sum()) / max(rr.sum(), orig.sum(), 1)
                sc = 1 - (miss + extra) / 2 - 0.25 * (1 - mass)
                if best_local is None or sc > best_local[0]:
                    best_local = (sc, miss, extra, dy, dx)
        iou, miss, extra, ddy, ddx = best_local
        if iou >= IOU_OK - 0.05 and not char_ok(text, key, size, sx, ra, orig, ddy, ddx, ix0):
            iou = min(iou, IOU_OK - 0.05)
        iou -= PENALTY.get(key.split('-')[1] if '-' in key else '', 0.0)
        if miss > MISS_MAX + relax or extra > EXTRA_MAX + relax:
            iou = min(iou, IOU_OK - 0.05)
        cand_all[key] = iou
        if best is None or iou > best['iou']:
            asc = f.getmetrics()[0]
            best = dict(box=box, key=key, size=size, sx=sx, iou=float(iou), miss=float(miss), extra=float(extra), shift=(ddx, ddy), l=l, t=t, r=r, b=b, asc=asc,
                        ink=(ik['off'][0] + ix0, ik['off'][1] + iy0, ik['off'][0] + ix1 + 1, ik['off'][1] + iy1 + 1),
                        color=ik['color'], mask=m, moff=ik['off'])
    if best is None or not decide:
        return best
    # Kiểu chữ: ưu tiên chữ đứng nếu chữ đứng đã đạt kiểm chứng; đậm/thường theo độ dày nét đo được.
    fam = best['key'].split('-')[0]
    up_keys = [k for k in (fam, fam + '-b') if k in FONTS]
    it_keys = [k for k in (fam + '-i', fam + '-bi') if k in FONTS]
    up_pass = [k for k in up_keys if cand_all.get(k, -1) >= IOU_OK]
    pool = up_keys if up_pass or not any(cand_all.get(k, -1) >= IOU_OK for k in it_keys) else it_keys
    if len(pool) == 2:
        sw_o = stroke_width(ik['inten'] > 0.5)
        sws = []
        for k in pool:
            f100 = pil_font(k, 100); l, t, r, b = f100.getbbox(text)
            sz = 100 * ink_h / max(1, b - t); f = pil_font(k, sz); l, t, r, b = f.getbbox(text)
            sxk = ink_w / max(1, r - l)
            sws.append(stroke_width(cv2.GaussianBlur(render_alpha(text, k, sz, sxk, m.shape, (iy0, ix0)), (0, 0), 0.7) > 0.5))
        chosen = pool[1] if sw_o > sws[0] + 0.6 * (sws[1] - sws[0]) else pool[0]
    else:
        chosen = pool[0] if pool else best['key']
    if chosen != best['key']:
        alt = fit_text(img, text, box, [chosen], decide=False)
        if alt is not None and alt['iou'] >= IOU_OK:
            best = alt
    return best


def text_element(fit, text):
    """Toạ độ SVG: x tại mép trái mực trừ lề trái glyph, baseline từ đỉnh mực + (asc - t)."""
    x0, y0, x1, y1 = fit['ink']
    x0, y0 = x0 + fit['shift'][0], y0 + fit['shift'][1]
    s, sx = fit['size'], fit['sx']
    x = x0 - fit['l'] * sx
    y = y0 + (fit['asc'] - fit['t'])           # PIL: t đo từ đỉnh ascent
    length = (fit['r'] - fit['l']) * sx         # chiều dài mực sau co giãn
    adv = pil_font(fit['key'], s).getlength(text) * sx
    c = '#%02x%02x%02x' % tuple(int(v) for v in np.clip(fit['color'], 0, 255))
    return dict(text=text, x=round(float(x), 2), y=round(float(y), 2), size=round(float(s), 2), font=fit['key'],
                textLength=round(float(adv), 2), ink_length=round(float(length), 2), color=c, iou=round(fit['iou'], 3))


def ocr_lines(img, scale):
    up = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    d = pytesseract.image_to_data(Image.fromarray(up), config='--psm 11', output_type=pytesseract.Output.DICT)
    words = []
    for i, t in enumerate(d['text']):
        t = t.strip()
        if not t or float(d['conf'][i]) < 55 or '|' in t:
            continue
        x, y, w, h = (d[k][i] / scale for k in ('left', 'top', 'width', 'height'))
        words.append(dict(text=t, box=[int(x), int(y), int(np.ceil(x + w)), int(np.ceil(y + h))], conf=float(d['conf'][i]),
                          line=(d['block_num'][i], d['par_num'][i], d['line_num'][i])))
    return words


def ocr_agree(img, scale):
    """Hai lượt OCR (hai độ phóng khác nhau); chỉ giữ từ mà cả hai lượt đọc giống hệt nhau tại cùng vị trí."""
    A = ocr_lines(img, scale)
    B = ocr_lines(img, scale * 1.5)
    keep = []
    for w in A:
        x0, y0, x1, y1 = w['box']
        for v in B:
            u0, v0, u1, v1 = v['box']
            ix = max(0, min(x1, u1) - max(x0, u0)); iy = max(0, min(y1, v1) - max(y0, v0))
            if v['text'] == w['text'] and ix * iy > 0.5 * (x1 - x0) * (y1 - y0):
                w['conf'] = min(w['conf'], v['conf']); keep.append(w); break
    return keep


def group_lines(words):
    """Gộp các từ cùng hàng (gần nhau, cùng chiều cao) thành dòng."""
    words = sorted(words, key=lambda w: (w['box'][1], w['box'][0]))
    lines = []
    for w in sorted(words, key=lambda w: w['box'][0]):
        x0, y0, x1, y1 = w['box']; h = y1 - y0
        for L in lines:
            lx0, ly0, lx1, ly1 = L['box']; lh = ly1 - ly0
            cy, lcy = (y0 + y1) / 2, (ly0 + ly1) / 2
            if abs(cy - lcy) < 0.35 * max(h, lh) and 0.6 < h / max(1, lh) < 1.6 and 0 <= x0 - lx1 < 0.9 * max(h, lh):
                L['words'].append(w); L['box'] = [lx0, min(ly0, y0), x1, max(ly1, y1)]
                break
        else:
            lines.append(dict(words=[w], box=list(w['box'])))
    return lines


def line_one_color(img, box):
    """Dòng chữ chỉ có một màu mực? (nhiều màu -> tách từng từ để giữ đúng màu từng từ)"""
    ik = ink_mask(img, box)
    if ik is None:
        return True
    x0, y0 = ik['off']; m = ik['inten'] > 0.75
    h, w = m.shape
    px = img[y0:y0 + h, x0:x0 + w][m].astype(np.float32)
    if len(px) < 20:
        return True
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, lab, cen = cv2.kmeans(px, 2, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    frac = min((lab == 0).mean(), (lab == 1).mean())
    return not (np.abs(cen[0] - cen[1]).max() > 70 and frac > 0.12)


def detect_text(img):
    H, W = img.shape[:2]
    scale = 2.0 if W < 1600 else 1.4
    words = ocr_agree(img, scale)
    # Họ font chủ đạo của hình: bỏ phiếu trên các từ OCR chắc chắn
    votes = {f: 0.0 for f in FAMILY_KEYS}
    good = sorted([w for w in words if w['conf'] > 85 and len(w['text']) >= 4 and w['text'].isalpha()], key=lambda w: -w['conf'])[:25]
    for w in good:
        for fam, keys in FAMILY_KEYS.items():
            f = fit_text(img, w['text'], w['box'], keys)
            votes[fam] += f['iou'] if f else 0
    fam = max(votes, key=votes.get) if good else 'sans'
    keys = FAMILY_KEYS[fam]
    accepted = []
    for L in group_lines(words):
        text = ' '.join(w['text'] for w in L['words'])
        fit = fit_text(img, text, L['box']) if len(L['words']) > 1 and line_one_color(img, L['box']) else None
        if fit and fit['iou'] >= IOU_OK:
            accepted.append((text, fit, [w['conf'] for w in L['words']]))
            continue
        for w in L['words']:
            # ký tự đơn (O, D, A, ( …) dễ nhầm với hình vẽ: giữ ở dạng nét vector
            if len(w['text']) == 1 and (w['conf'] < 93 or not w['text'].isupper() or w['text'] in 'OIL'):
                continue
            if w['conf'] < 80:
                continue
            fw = fit_text(img, w['text'], w['box'])
            if fw and fw['iou'] >= IOU_OK:
                accepted.append((w['text'], fw, [w['conf']]))
    # Lượt 2 — kiểu chữ theo số đo, không theo điểm khớp:
    #   đậm  : độ dày nét gốc / độ dày nét bản vẽ thường > 1.25 × trung vị của hình;
    #   nghiêng: độ xiên (shear) làm cột mực sắc nét nhất ≥ 0.13.
    # Vẽ lại với kiểu đã quyết; nhãn nào không còn đạt kiểm chứng thì giữ dạng nét vector (không đoán).
    meas = []
    for text, fit, confs in accepted:
        fam_ = fit['key'].split('-')[0]
        ik = ink_mask(img, fit['box'])
        o = ik['inten'] > 0.5
        ys, xs = np.nonzero(ik['mask']); iy0, ix0 = ys.min(), xs.min()
        ink_h, ink_w = ys.max() - iy0 + 1, xs.max() - ix0 + 1
        f100 = pil_font(fam_, 100); l, t, r, b = f100.getbbox(text)
        sz = 100 * ink_h / max(1, b - t); f = pil_font(fam_, sz); l, t, r, b = f.getbbox(text)
        rr = cv2.GaussianBlur(render_alpha(text, fam_, sz, ink_w / max(1, r - l), o.shape, (iy0, ix0)), (0, 0), 0.7) > 0.5
        ratio = stroke_width(o) / max(1e-3, stroke_width(rr))
        best_sh, base = 0.0, None
        for sh in (0.0, 0.05, 0.1, 0.15, 0.2, 0.25):
            M = np.float32([[1, sh, -sh * o.shape[0] / 2], [0, 1, 0]])
            w_ = cv2.warpAffine(o.astype(np.uint8), M, (o.shape[1], o.shape[0]))
            v = float(np.var(w_.sum(axis=0)))
            if base is None:
                base = v
            if v > base * 1.15 and (best_sh == 0.0 or v > best_v):
                best_sh, best_v = sh, v
        meas.append((fam_, ratio, best_sh))
    if meas:
        med = float(np.median([m_[1] for m_ in meas]))
        if __import__('os').environ.get('R2S_DEBUG'):
            for (text, fit, _), m_ in zip(accepted, meas):
                print('STYLE', repr(text)[:30], fit['key'], round(m_[1], 2), m_[2])
        from collections import Counter
        famvote = Counter()
        for (text, fit, _), m_ in zip(accepted, meas):
            famvote[m_[0]] += len(text)
        domfam = famvote.most_common(1)[0][0]
        out = []
        for (text, fit, confs), (fam_, ratio, sh) in zip(accepted, meas):
            bold = (1.2 if med > 1.32 else 1.45) < ratio < 4.0
            ital = sh >= 0.13 and (fam_ + '-i') in FONTS
            key = fam_ + ('-b' if bold and not ital else '-i' if ital and not bold else '-bi' if bold and ital else '')
            if key not in FONTS:
                key = fam_ + ('-b' if bold else '')
            if key not in FONTS:
                key = fam_
            done = False
            if fam_ != domfam:   # thử họ font chủ đạo của hình trước
                k2 = domfam + key[len(fam_):]
                if k2 in FONTS:
                    alt = fit_text(img, text, fit['box'], [k2], decide=False, relax=0.04)
                    if alt is not None and alt['iou'] >= IOU_OK - 0.04:
                        out.append((text, alt, confs)); done = True
            if done:
                continue
            if key == fit['key']:
                out.append((text, fit, confs)); continue
            alt = fit_text(img, text, fit['box'], [key], decide=False, relax=0.04)
            if alt is not None and alt['iou'] >= IOU_OK - 0.04:
                out.append((text, alt, confs))
        accepted = out
    return accepted, len(words), fam


def photo_regions(img, text_mask):
    """Vùng ảnh chụp/render: phần lớn pixel không phẳng (kết cấu) và nhiều màu khác nhau trong ô 16x16."""
    H, W = img.shape[:2]
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32)
    mu = cv2.blur(g, (3, 3)); sd = np.sqrt(np.maximum(cv2.blur(g * g, (3, 3)) - mu * mu, 0))
    busy = sd > 6
    q = (img >> 5).astype(np.int32)
    code = q[..., 0] * 64 + q[..., 1] * 8 + q[..., 2]
    sat = (img.max(axis=2).astype(int) - img.min(axis=2)) > 40
    B = 16
    grid = np.zeros((H // B + 1, W // B + 1), np.uint8)
    for by in range(0, H, B):
        for bx in range(0, W, B):
            if text_mask[by:by + B, bx:bx + B].mean() > 0.1:
                continue
            bz = busy[by:by + B, bx:bx + B]
            if bz.mean() < 0.55:
                continue
            if len(np.unique(code[by:by + B, bx:bx + B][bz])) >= 14 or (sat[by:by + B, bx:bx + B].mean() > 0.4 and bz.mean() > 0.7):
                grid[by // B, bx // B] = 1
    grid = cv2.morphologyEx(grid, cv2.MORPH_CLOSE, np.ones((2, 2), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(grid)
    regs = []
    for j in range(1, n):
        x, y, w, h, a = st[j]
        if a >= 6 and w >= 3 and h >= 3 and a / (w * h) > 0.4:
            regs.append([int(x * B), int(y * B), int(min(W, (x + w) * B)), int(min(H, (y + h) * B))])
    return regs


def rectify(d):
    """Đa giác 4 đỉnh song song trục -> rect (x,y,w,h); ngược lại None."""
    nums = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', d)]
    if not re.fullmatch(r'\s*M[\d.\s,-]+(L[\d.\s,-]+){3,4}Z\s*', d) or len(nums) not in (8, 10):
        return None
    pts = list(zip(nums[0::2], nums[1::2]))[:4]
    xs, ys = sorted({round(p[0], 1) for p in pts}), sorted({round(p[1], 1) for p in pts})
    if len(xs) == 2 and len(ys) == 2:
        return xs[0], ys[0], xs[1] - xs[0], ys[1] - ys[0]
    return None


def vectorize(img_clean, up=2):
    """Vector hoá theo lớp màu (vtracer, xếp chồng từ lớn đến nhỏ, đa giác). Toạ độ trả về theo đơn vị ảnh gốc."""
    big = cv2.resize(img_clean, None, fx=up, fy=up, interpolation=cv2.INTER_LANCZOS4)
    ok, png = cv2.imencode('.png', cv2.cvtColor(big, cv2.COLOR_RGB2BGR))
    cfg = vtracer.Config(clustering='color-cluster', hierarchical='stacked', mode='polygon', filter_speckle=3,
                         color_precision=8, layer_difference=4, corner_threshold=60, length_threshold=4.0,
                         path_precision=1)
    svg = cfg.convert_bytes(png.tobytes(), format='png')
    shapes = []
    for m in re.finditer(r'<path d="([^"]+)" fill="(#[0-9A-Fa-f]{6})"(?: transform="translate\(([-\d.]+),([-\d.]+)\)")?', svg):
        d, fill = m.group(1).strip(), m.group(2).lower()
        tx, ty = float(m.group(3) or 0), float(m.group(4) or 0)
        rect = None
        mm = re.fullmatch(r'M(-?\d+),(-?\d+)L(-?\d+),(-?\d+)l0,(-?\d+)L(-?\d+),(-?\d+)Z', d)
        if mm:
            x0, y0, x1, y1, dh, x2, y2 = map(float, mm.groups())
            if y1 == y0 and x2 == x0 and y2 == y0 + dh:
                rect = ((x0 + tx) / up, (y0 + ty) / up, (x1 - x0) / up, dh / up)
        out = None
        shapes.append(dict(d=d, fill=fill, rect=rect, tx=round(tx / up, 2), ty=round(ty / up, 2), up=up))
    return shapes


def render_shapes(shapes, W, H, bg='#ffffff', grads=None):
    import subprocess
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             f'<rect width="{W}" height="{H}" fill="{bg}"/>']
    for s_ in shapes:
        if s_.get('grad') and grads:
            g_ = grads[s_['grad']]
            parts.append(f'<linearGradient id="{s_["grad"]}" gradientUnits="userSpaceOnUse" x1="{g_["x1"]}" y1="{g_["y1"]}" x2="{g_["x2"]}" y2="{g_["y2"]}"><stop offset="0" stop-color="{g_["c1"]}"/><stop offset="1" stop-color="{g_["c2"]}"/></linearGradient>')
        if s_.get('rect'):
            x, y, w, h = s_['rect']
            f_ = f'url(#{s_["grad"]})' if s_.get('grad') and grads else s_['fill']
            parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f_}"/>')
        elif s_.get('grad') and grads:
            parts.append(f'<path d="{s_["d"]}" fill="url(#{s_["grad"]})" transform="matrix(0.5 0 0 0.5 {s_["tx"]} {s_["ty"]})"/>')
        elif s_.get('abs'):
            parts.append(f'<path d="{s_["d"]}" fill="{s_["fill"]}" fill-rule="evenodd"/>')
        else:
            parts.append(f'<path d="{s_["d"]}" fill="{s_["fill"]}" transform="matrix(0.5 0 0 0.5 {s_["tx"]} {s_["ty"]})"/>')
    parts.append('</svg>')
    p = subprocess.run(['rsvg-convert', '-w', str(W), '-h', str(H)], input='\n'.join(parts).encode(), capture_output=True)
    return np.array(Image.open(io.BytesIO(p.stdout)).convert('RGB'))


def shape_mask(sh, W, H):
    if sh.get('rect'):
        x, y, w, h = sh['rect']; m = np.zeros((H, W), np.uint8)
        m[int(y):int(np.ceil(y + h)), int(x):int(np.ceil(x + w))] = 1
        return m.astype(bool)
    return render_shapes([dict(sh, fill='#000000')], W, H)[..., 0] < 128


def fit_gradients(shapes, img):
    """Vùng lớn có màu chuyển dần (gradient nền) bị vector hoá thành một màu phẳng: khớp một mặt phẳng màu
    c = a + b·x + c·y (bỏ ngoại lai) trên ảnh gốc và thay bằng linearGradient 2 điểm dừng nếu sai số giảm rõ."""
    H, W = img.shape[:2]
    grads = {}
    def bbox_area(sh):
        if sh['rect']:
            return sh['rect'][2] * sh['rect'][3]
        x = y = 0.0; xs = []; ys = []
        for cmd, a, b in re.findall(r'([MLml])\s*(-?\d+(?:\.\d+)?)\s*,?\s*(-?\d+(?:\.\d+)?)', sh['d']):
            a, b = float(a), float(b)
            if cmd in 'ML':
                x, y = a, b
            else:
                x, y = x + a, y + b
            xs.append(x); ys.append(y)
        if not xs:
            return 0
        return (max(xs) - min(xs)) * (max(ys) - min(ys)) / 4.0     # lưới 2x
    areas = [(bbox_area(sh), k) for k, sh in enumerate(shapes)]
    big = [k for a, k in sorted(areas, reverse=True)[:25] if a > 0.01 * W * H]
    cand = []
    for k in big:
        m = shape_mask(shapes[k], W, H)
        if m.sum() < 0.01 * W * H:
            continue
        cand.append((k, m))
    for k, m in cand:
        ys, xs = np.nonzero(m)
        sel = np.random.default_rng(0).choice(len(xs), min(len(xs), 40000), replace=False)
        X = np.stack([np.ones(len(sel)), xs[sel] / W, ys[sel] / H], 1)
        Y = img[ys[sel], xs[sel]].astype(np.float64)
        keep = np.ones(len(sel), bool)
        for _ in range(3):
            coef, *_ = np.linalg.lstsq(X[keep], Y[keep], rcond=None)
            res = np.abs(X @ coef - Y).max(axis=1)
            keep = res < max(6.0, 2.5 * np.median(res[keep]))
        flat = np.median(Y[keep], axis=0)
        e_flat = np.abs(Y[keep] - flat).max(axis=1).mean()
        e_plane = np.abs(X[keep] @ coef - Y[keep]).max(axis=1).mean()
        gx, gy = coef[1], coef[2]   # đổi màu trên toàn chiều rộng/cao
        span = np.abs(np.concatenate([gx, gy])).max()
        if keep.mean() > 0.8 and span > 14 and e_plane < 4.0 and e_plane < 0.5 * e_flat:
            x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
            # hướng gradient theo kênh có độ dốc lớn nhất
            ch = int(np.argmax(np.abs(gx) + np.abs(gy)))
            dx, dy = gx[ch] / W, gy[ch] / H
            n = np.hypot(dx, dy) + 1e-12; dx, dy = dx / n, dy / n
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            L = abs(dx) * (x1 - x0) / 2 + abs(dy) * (y1 - y0) / 2
            p0, p1 = (cx - dx * L, cy - dy * L), (cx + dx * L, cy + dy * L)
            col = lambda p: np.clip(coef[0] + coef[1] * p[0] / W + coef[2] * p[1] / H, 0, 255).astype(int)
            gid = f'g{len(grads) + 1:02d}'
            grads[gid] = dict(x1=round(float(p0[0]), 1), y1=round(float(p0[1]), 1), x2=round(float(p1[0]), 1), y2=round(float(p1[1]), 1),
                              c1='#%02x%02x%02x' % tuple(col(p0)), c2='#%02x%02x%02x' % tuple(col(p1)))
            shapes[k]['grad'] = gid
    return grads


def repair(shapes, clean, protect, up=2, grads=None):
    """Bù các chi tiết bị mất khi vector hoá theo lớp (nét mảnh, dấu bằng, chấm…): so ảnh vector với ảnh gốc đã làm sạch,
    vùng gốc đậm hơn rõ rệt được vẽ thêm thành path (theo màu) ở lớp trên cùng."""
    H, W = clean.shape[:2]
    ren = render_shapes(shapes, W, H, grads=grads)
    g0 = clean.astype(np.int16); g1 = ren.astype(np.int16)
    darker = (g1.mean(axis=2) - g0.mean(axis=2)) > 45
    colordiff = np.abs(g1 - g0).max(axis=2) > 90
    m = (darker | colordiff) & ~protect
    m = m.astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    added = []
    groups = {}
    for j in range(1, n):
        if st[j][4] < 3:
            continue
        sel = lab == j
        c = np.median(clean[sel], axis=0)
        c = (np.round(c / 24) * 24).clip(0, 255).astype(int)
        groups.setdefault(tuple(c), np.zeros_like(m))[sel] = 1
    for c, gm in groups.items():
        big = cv2.resize(gm, None, fx=up, fy=up, interpolation=cv2.INTER_NEAREST)
        big = cv2.morphologyEx(big, cv2.MORPH_CLOSE, np.ones((2, 2), np.uint8))
        cs, hier = cv2.findContours(big, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        if not cs:
            continue
        hier = hier[0]
        sel = gm.astype(bool)
        col = np.median(clean[sel], axis=0).clip(0, 255).astype(int)
        fill = '#%02x%02x%02x' % tuple(col)
        for i, h in enumerate(hier):
            if h[3] != -1:
                continue
            parts = [cs[i]]; k = h[2]
            while k != -1:
                parts.append(cs[k]); k = hier[k][0]
            ds = []
            for p in parts:
                p = cv2.approxPolyDP(p, 0.6, True).reshape(-1, 2)
                if len(p) < 3:
                    continue
                ds.append('M' + ' '.join(f'{x / up:.2f} {y / up:.2f}' for x, y in p) + 'Z')
            if ds:
                added.append(dict(d=' '.join(ds), fill=fill, rect=None, abs=True))
    return shapes + added, len(added)


def build(img_path, out_dir, fig_id, title=''):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    img = np.array(Image.open(img_path).convert('RGB'))
    H, W = img.shape[:2]
    # Làm sạch nhiễu nén JPEG nhẹ cho phần vector hoá
    den = img.copy()

    accepted, n_words, family = detect_text(img)
    tmask = np.zeros((H, W), np.uint8)
    texts = []
    for text, fit, confs in accepted:
        X0, Y0 = fit['moff']
        mh, mw = fit['mask'].shape
        # chỉ xoá phần mực mà chữ vẽ lại giải thích được (không xoá dấu chấm/ký hiệu sát bên mà OCR bỏ sót)
        m = fit['mask']; ys_, xs_ = np.nonzero(m)
        ra = render_alpha(text, fit['key'], fit['size'], fit['sx'], m.shape, (ys_.min(), xs_.min()))
        ra = np.roll(np.roll(ra, fit['shift'][1], 0), fit['shift'][0], 1)
        expl = cv2.dilate((ra > 0.25).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        tmask[Y0:Y0 + mh, X0:X0 + mw] |= (m & expl).astype(np.uint8)
        e = text_element(fit, text); e['ocr_conf'] = round(float(np.mean(confs)), 1)
        texts.append(e)
    tmask_d = cv2.dilate(tmask, np.ones((3, 3), np.uint8), iterations=2)
    clean = cv2.inpaint(den, tmask_d * 255, 3, cv2.INPAINT_TELEA)

    regs = photo_regions(img, tmask_d.astype(bool))
    images = []
    (out_dir / 'assets').mkdir(exist_ok=True)
    for k, (x0, y0, x1, y1) in enumerate(regs, 1):
        name = f'region_{k}.png'
        Image.fromarray(img[y0:y1, x0:x1]).save(out_dir / 'assets' / name)
        images.append(dict(file=name, x=x0, y=y0, w=x1 - x0, h=y1 - y0))
        # vùng ảnh: làm phẳng trong ảnh vector hoá để không sinh hàng nghìn mảnh
        bg = np.median(np.concatenate([clean[y0, x0:x1], clean[y1 - 1, x0:x1]]), axis=0)
        clean[y0:y1, x0:x1] = bg

    shapes = vectorize(clean)
    protect = cv2.dilate(tmask, np.ones((3, 3), np.uint8)).astype(bool)
    for (x0, y0, x1, y1) in regs:
        protect[y0:y1, x0:x1] = True
    grads = fit_gradients(shapes, clean)
    shapes, n_repair = repair(shapes, clean, protect, grads=grads)
    bgcolor = '#ffffff'
    up = 1
    for sh in shapes:
        rgb = [int(sh['fill'][i:i + 2], 16) for i in (1, 3, 5)]
        if min(rgb) >= 251:
            sh['fill'] = '#ffffff'
    # gộp màu gần nhau (nhiễu nén JPEG) về màu đại diện xuất hiện nhiều nhất
    from collections import Counter
    cnt = Counter(sh['fill'] for sh in shapes)
    reps = []
    remap = {}
    for c, _ in cnt.most_common():
        rgb = np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)])
        for rc, rrgb in reps:
            if np.abs(rgb - rrgb).max() <= 6:
                remap[c] = rc; break
        else:
            reps.append((c, rgb)); remap[c] = c
    for sh in shapes:
        sh['fill'] = remap[sh['fill']]
    palette = {bgcolor: 'c00'}
    for s in shapes:
        palette.setdefault(s['fill'], f'c{len(palette) + 1:02d}')
    for t in texts:
        palette.setdefault(t['color'], f'c{len(palette) + 1:02d}')
    if not images:
        try:
            (out_dir / 'assets').rmdir()
        except OSError:
            pass
    write_draw(out_dir, fig_id, title, W, H, palette, shapes, up, images, texts, grads)
    return dict(n_gradients=len(grads), n_repair_shapes=n_repair, font_family=family, n_ocr_words=n_words, n_text_elements=len(texts), n_shapes=len(shapes), n_rects=sum(1 for s in shapes if s['rect']),
                n_images=len(images), text_iou_mean=round(float(np.mean([t['iou'] for t in texts])), 3) if texts else None,
                text_mask=tmask, regions=regs)


def write_draw(out_dir, fig_id, title, W, H, palette, shapes, up, images, texts, grads=None):
    grads = grads or {}
    L = []
    labels = {}
    for i, t in enumerate(texts, 1):
        labels[f't{i:04d}'] = t['text']
    pal = '{\n' + ''.join(f'    {k!r}: {v!r},\n' for v, k in palette.items()) + '}'
    fonts_used = sorted({t['font'] for t in texts})
    fnt = '{\n' + ''.join(f'    {k!r}: {FONTS[k][1]!r},\n' for k in fonts_used) + '}'
    lab = '{\n' + ''.join(f'    {k!r}: {v!r},\n' for k, v in labels.items()) + '}'
    sh_lines = []
    for s in shapes:
        if s.get('abs'):
            sh_lines.append(f"    ('poly', {s['d']!r}, {palette[s['fill']]!r}),")
        elif s['rect']:
            x, y, w, h = s['rect']
            fk = ('grad:' + s['grad']) if s.get('grad') else palette[s['fill']]
            sh_lines.append(f"    ('rect', {x:.2f}, {y:.2f}, {w:.2f}, {h:.2f}, {fk!r}),")
        else:
            fillkey = ('grad:' + s['grad']) if s.get('grad') else palette[s['fill']]
            sh_lines.append(f"    ('path', {s['d']!r}, {s['tx']}, {s['ty']}, {fillkey!r}),")
    tx_lines = []
    for i, t in enumerate(texts, 1):
        weight, style = FONTS[t['font']][2], FONTS[t['font']][3]
        fam = 'sans' if t['font'].startswith('sans') else 'serif' if t['font'].startswith('serif') else t['font'].split('-')[0]
        tx_lines.append(f"    (f't{i:04d}', {t['x']}, {t['y']}, {t['size']}, {fam!r}, {weight!r}, {style!r}, {palette[t['color']]!r}, {t['textLength']}),")
    fam_map = {'sans': FONTS['sans'][1], 'serif': FONTS['serif'][1], 'calibri': FONTS['calibri'][1], 'mono': FONTS['mono'][1]}
    im_lines = [f"    ({im['file']!r}, {im['x']}, {im['y']}, {im['w']}, {im['h']})," for im in images]
    code = f'''"""Dựng lại hình {fig_id} dưới dạng SVG có thể chỉnh sửa (nguồn: ảnh raster lớn của bài báo).

{title}

Chỉnh sửa nhanh:
  * CANVAS  — kích thước (pixel của ảnh tham chiếu = đơn vị SVG).
  * PALETTE — màu; đổi một mã màu đổi mọi khối/nét/chữ dùng nó.
  * FAMILIES — chồng font cho 'sans' / 'serif' / 'calibri' / 'mono'.
  * LABELS  — nội dung từng dòng chữ (đã OCR và kiểm chứng bằng cách vẽ lại so với ảnh gốc).
  * TEXTS   — (nhãn, x, y baseline, cỡ chữ, họ font, đậm, nghiêng, màu, độ dài dòng).
              Đặt độ dài = None để chữ tự co theo nội dung mới khi sửa nhãn.
  * SHAPES  — khối/viền/mũi tên/ký hiệu: ('rect', x, y, w, h, màu) hoặc ('path', d, dx, dy, màu) hoặc ('poly', d, màu) cho chi tiết mảnh, xếp chồng từ vùng lớn đến nhỏ
              (thứ tự trong danh sách = thứ tự lớp).
  * IMAGES  — chỉ các vùng ảnh chụp/render của hình gốc (assets/), giữ đúng vị trí và kích thước.
Chữ mà OCR không đọc chắc chắn (công thức, ký hiệu đặc biệt) được giữ ở dạng nét vector trong SHAPES.

Chạy:  python3 draw.py  ->  fig.svg, fig.pdf, fig.png
"""
from pathlib import Path
import base64
import re
import xml.etree.ElementTree as ET

OUT = Path(__file__).resolve().parent
PNG_DPI = 300
CANVAS = {{'width': '{W}', 'height': '{H}', 'viewBox': '0 0 {W} {H}'}}
ROOT_ATTRS = {{'xmlns': 'http://www.w3.org/2000/svg', 'xmlns:xlink': 'http://www.w3.org/1999/xlink', 'version': '1.1'}}
BACKGROUND = 'c00'   # khoá màu nền trong PALETTE

PALETTE = {pal}
P = PALETTE

FAMILIES = {fam_map!r}

LABELS = {lab}
L = LABELS

GRADIENTS = {grads!r}   # nền chuyển màu: id -> (x1,y1)->(x2,y2), màu đầu c1, màu cuối c2

SHAPES = [
{chr(10).join(sh_lines)}
]

IMAGES = [
{chr(10).join(im_lines)}
]

TEXTS = [
{chr(10).join(tx_lines)}
]


def IMG(name):
    data = (OUT / 'assets' / name).read_bytes()
    return 'data:image/png;base64,' + base64.b64encode(data).decode()


def E(parent, tag, attrs):
    return ET.SubElement(parent, tag, {{k: str(v) for k, v in attrs.items()}})


def build():
    root = ET.Element('svg', {{**ROOT_ATTRS, **CANVAS}})
    E(root, 'rect', {{'x': 0, 'y': 0, 'width': CANVAS['width'], 'height': CANVAS['height'], 'fill': P[BACKGROUND]}})
    defs = E(root, 'defs', {{}})
    for gid, gr in GRADIENTS.items():
        lg = E(defs, 'linearGradient', {{'id': gid, 'gradientUnits': 'userSpaceOnUse', 'x1': gr['x1'], 'y1': gr['y1'],
                                        'x2': gr['x2'], 'y2': gr['y2']}})
        E(lg, 'stop', {{'offset': 0, 'stop-color': gr['c1']}}); E(lg, 'stop', {{'offset': 1, 'stop-color': gr['c2']}})
    fill_of = lambda c: f'url(#{{c[5:]}})' if c.startswith('grad:') else P[c]
    g = E(root, 'g', {{'id': 'shapes'}})
    for s in SHAPES:
        if s[0] == 'rect':
            _, x, y, w, h, c = s
            E(g, 'rect', {{'x': x, 'y': y, 'width': w, 'height': h, 'fill': fill_of(c)}})
        elif s[0] == 'poly':     # chi tiết bù (toạ độ ảnh, có lỗ)
            _, d, c = s
            E(g, 'path', {{'d': d, 'fill': P[c], 'fill-rule': 'evenodd'}})
        else:
            _, d, dx, dy, c = s     # d ở lưới 2x (vector hoá trên ảnh phóng 2 lần), dx/dy theo đơn vị ảnh
            E(g, 'path', {{'d': d, 'fill': fill_of(c), 'transform': f'matrix(0.5 0 0 0.5 {{dx}} {{dy}})'}})
    gi = E(root, 'g', {{'id': 'images'}})
    for name, x, y, w, h in IMAGES:
        E(gi, 'image', {{'x': x, 'y': y, 'width': w, 'height': h, 'preserveAspectRatio': 'none', 'xlink:href': IMG(name)}})
    gt = E(root, 'g', {{'id': 'texts'}})
    for key, x, y, size, fam, weight, style, c, length in TEXTS:
        a = {{'x': x, 'y': y, 'font-size': size, 'font-family': FAMILIES[fam], 'fill': P[c], 'xml:space': 'preserve'}}
        if weight != 'normal':
            a['font-weight'] = weight
        if style != 'normal':
            a['font-style'] = style
        if length:
            a['textLength'] = length
            a['lengthAdjust'] = 'spacingAndGlyphs'
        E(gt, 'text', a).text = LABELS[key]
    return root

''' + open(Path(__file__).resolve().parent / 'render_block.py.txt', encoding='utf-8').read()
    code = code.replace("units_per_inch = 72.0 if not CANVAS['width'].strip().endswith('px') else 96.0",
                        "units_per_inch = RASTER_DPI")
    code = code.replace("PNG_DPI = 300\n", f"PNG_DPI = 300\nRASTER_DPI = 150.0   # ảnh tham chiếu ~150 dpi: 1 đơn vị = 1 px của ảnh\n", 1)
    (out_dir / 'draw.py').write_text(code, encoding='utf-8')


if __name__ == '__main__':
    r = build(*sys.argv[1:4])
    r.pop('text_mask'); print(r)
