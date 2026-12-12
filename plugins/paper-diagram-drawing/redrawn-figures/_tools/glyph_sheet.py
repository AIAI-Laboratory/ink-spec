"""Tạo bảng tra ký tự: với các font nghi mã hoá sai, cắt vùng bản in tại vị trí từng mã ký tự
để đọc đúng ký tự gốc. python3 glyph_sheet.py <id> [font_substring ...] -> /tmp/glyphs_<id>.png"""
import io, json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent))
import qa_batch as Q  # noqa

JS = """(fonts) => { const out = [];
  document.querySelectorAll('text').forEach((t, ti) => {
    const fam = t.getAttribute('font-family') || '';
    if (fonts.length && !fonts.some(f => fam.includes(f))) return;
    const ctm = t.getScreenCTM();
    t.querySelectorAll('tspan').forEach((s) => {
      const n = s.getNumberOfChars();
      for (let i = 0; i < n; i++) {
        let r; try { r = s.getExtentOfChar(i); } catch (e) { continue; }
        const p = [[r.x, r.y], [r.x + r.width, r.y + r.height]].map(([x, y]) => new DOMPoint(x, y).matrixTransform(ctm));
        out.push({ch: s.textContent[i], fam: fam.split(',')[0], x0: Math.min(p[0].x, p[1].x), y0: Math.min(p[0].y, p[1].y),
                  x1: Math.max(p[0].x, p[1].x), y1: Math.max(p[0].y, p[1].y), run: s.textContent});
      }
    });
  });
  return out; }"""


def sheet(fid, fonts, all_chars=False):
    item = {i['id']: i for i in json.loads((Q.REF / 'catalog.json').read_text())}[fid]
    pim = Image.open(Q.REF / item['image']).convert('RGB')
    size = pim.size
    ch = Q.Chrome()
    txt = (Q.ROOT / fid / 'fig.svg').read_text(encoding='utf-8')
    w, h = Q.css_size(txt)
    dpr = size[0] / w
    page = ch.browser.new_page(viewport={'width': int(w + 1), 'height': int(h + 1)}, device_scale_factor=1)
    page.goto((Q.ROOT / fid / 'fig.svg').resolve().as_uri())
    boxes = page.evaluate(JS, fonts)
    ch.close()
    seen, tiles = {}, []
    for b in boxes:
        key = (b['fam'], b['ch'])
        if not all_chars and not (re.match(r'[!-/:-@\[-`{-~]', b['ch']) or '' <= b['ch'] <= '' or b['ch'] == '�'):
            continue
        if seen.get(key, 0) >= 2:
            continue
        seen[key] = seen.get(key, 0) + 1
        x0, y0, x1, y1 = [v * dpr for v in (b['x0'], b['y0'], b['x1'], b['y1'])]
        pad = max(6, (y1 - y0) * .8)
        crop = pim.crop((int(x0 - 3 * pad), int(y0 - pad), int(x1 + 3 * pad), int(y1 + pad)))
        crop = crop.resize((crop.width * 3, crop.height * 3), Image.LANCZOS)
        d = ImageDraw.Draw(crop)
        cx0, cy0 = 3 * 3 * pad, 3 * pad
        d.rectangle([cx0, cy0, cx0 + 3 * (x1 - x0), cy0 + 3 * (y1 - y0)], outline=(255, 0, 0))
        tiles.append((f"{b['fam'][:22]} U+{ord(b['ch']):04X} {b['ch']!r} in {b['run'][:28]!r}", crop))
    if not tiles:
        print('no tiles'); return
    W = 760
    font = ImageFont.load_default()
    rows, y = [], 0
    for lab, c in tiles:
        c = c if c.width <= W else c.resize((W, int(c.height * W / c.width)))
        rows.append((y, lab, c)); y += c.height + 16
    out = Image.new('RGB', (W, y), 'white')
    d = ImageDraw.Draw(out)
    for yy, lab, c in rows:
        d.text((2, yy), lab, fill=(0, 0, 200), font=font); out.paste(c, (0, yy + 13))
    out.save(f'/tmp/glyphs_{fid}.png')
    print(len(tiles), 'tiles', out.size)


if __name__ == '__main__':
    sheet(sys.argv[1], sys.argv[2:])
