#!/usr/bin/env python3
"""Automated geometry and readability linter for InkSpec SVG diagrams.

Uses headless Chromium via Playwright (the same renderer used by draw.py) to
measure real rendered bounding boxes of text, boxes, and connector paths.

Usage:
    python3 lint_svg.py path/to/fig.svg [--paper-width-mm 170] [--json] [--strict]
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path

# Unicode subscript/superscript letters & replacement chars that frequently render as tofu/black boxes in Chromium
BAD_UNICODE_RE = re.compile(r"[\u2090-\u209f\u1d2c-\u1d6a\u2071\u207f\u2c7c\u2c7d\ufffd]")


EXTRACT_JS = r"""
() => {
  const svg = document.querySelector('svg');
  if (!svg) return { error: 'No <svg> root element found' };

  const svgRect = svg.getBoundingClientRect();
  let vbX = 0, vbY = 0, vbW = svgRect.width, vbH = svgRect.height;
  const vbAttr = svg.getAttribute('viewBox');
  if (vbAttr) {
    const parts = vbAttr.trim().split(/[\s,]+/).map(Number);
    if (parts.length === 4 && parts.every(Number.isFinite) && parts[2] > 0 && parts[3] > 0) {
      [vbX, vbY, vbW, vbH] = parts;
    }
  }
  const scaleX = svgRect.width > 0 ? vbW / svgRect.width : 1;
  const scaleY = svgRect.height > 0 ? vbH / svgRect.height : 1;

  const toUser = (r) => ({
    x: vbX + (r.left - svgRect.left) * scaleX,
    y: vbY + (r.top - svgRect.top) * scaleY,
    w: r.width * scaleX,
    h: r.height * scaleY,
  });

  const isVisible = (el) => {
    const cs = window.getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) {
      return false;
    }
    return true;
  };

  // 1. Collect <text> elements
  const texts = [];
  for (const el of svg.querySelectorAll('text')) {
    if (!isVisible(el)) continue;
    const content = (el.textContent || '').replace(/\s+/g, ' ').trim();
    if (!content) continue;
    const r = el.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) continue;
    const cs = window.getComputedStyle(el);
    const box = toUser(r);
    const fontSizePx = parseFloat(cs.fontSize) || 0;
    const fontSizeUser = fontSizePx * scaleY;
    const paintOrder = (cs.paintOrder || '').toLowerCase();
    const hasHalo = paintOrder.includes('stroke') && cs.stroke && cs.stroke !== 'none' && parseFloat(cs.strokeWidth) >= 2;
    texts.push({
      id: el.getAttribute('id') || '',
      text: content,
      box,
      fontSize: fontSizeUser,
      hasHalo,
    });
  }

  // 2. Collect container <rect> elements
  const canvasArea = vbW * vbH;
  const rects = [];
  for (const el of svg.querySelectorAll('rect')) {
    if (!isVisible(el)) continue;
    const cs = window.getComputedStyle(el);
    const hasFill = cs.fill && cs.fill !== 'none' && cs.fill !== 'rgba(0, 0, 0, 0)';
    const hasStroke = cs.stroke && cs.stroke !== 'none' && parseFloat(cs.strokeWidth) > 0;
    if (!hasFill && !hasStroke) continue;
    const r = el.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) continue;
    const box = toUser(r);
    const area = box.w * box.h;
    if (canvasArea > 0 && area / canvasArea >= 0.85) continue; // skip canvas background
    rects.push({
      id: el.getAttribute('id') || '',
      box,
      area,
      dashed: Boolean(cs.strokeDasharray && cs.strokeDasharray !== 'none'),
    });
  }

  // 3. Sample stroked connector elements (<line>, <polyline>, open/unfilled <path>)
  const connectors = [];
  const sampleGeom = (el) => {
    try {
      const total = el.getTotalLength();
      if (!Number.isFinite(total) || total < 4) return null;
      const ctm = el.getScreenCTM();
      if (!ctm) return null;
      const step = Math.max(4, total / 80);
      const pts = [];
      for (let d = 0; d <= total; d += step) {
        const p = el.getPointAtLength(d);
        const sx = p.x * ctm.a + p.y * ctm.c + ctm.e;
        const sy = p.x * ctm.b + p.y * ctm.d + ctm.f;
        pts.push([
          vbX + (sx - svgRect.left) * scaleX,
          vbY + (sy - svgRect.top) * scaleY,
        ]);
      }
      const pEnd = el.getPointAtLength(total);
      const ex = pEnd.x * ctm.a + pEnd.y * ctm.c + ctm.e;
      const ey = pEnd.x * ctm.b + pEnd.y * ctm.d + ctm.f;
      pts.push([
        vbX + (ex - svgRect.left) * scaleX,
        vbY + (ey - svgRect.top) * scaleY,
      ]);
      return pts;
    } catch (e) {
      return null;
    }
  };

  for (const el of svg.querySelectorAll('line, polyline, path')) {
    if (!isVisible(el)) continue;
    if (el.closest('defs, marker, clipPath')) continue;
    const cs = window.getComputedStyle(el);
    const hasStroke = cs.stroke && cs.stroke !== 'none' && parseFloat(cs.strokeWidth) > 0;
    if (!hasStroke) continue;
    if (el.tagName.toLowerCase() === 'path') {
      const fill = (cs.fill || '').toLowerCase();
      const isFilled = fill && fill !== 'none' && fill !== 'rgba(0, 0, 0, 0)' && fill !== 'transparent';
      if (isFilled) continue; // skip filled shapes/boxes
      const dAttr = (el.getAttribute('d') || '').trim();
      if (/[zZ]\s*$/.test(dAttr)) continue; // skip closed outlines (boxes/circles/polygons)
    }
    const pts = sampleGeom(el);
    if (pts && pts.length >= 2) {
      const first = pts[0], last = pts[pts.length - 1];
      const closed = Math.hypot(first[0] - last[0], first[1] - last[1]) < 2.0;
      if (closed) continue; // skip geometrically closed outlines
      connectors.push({
        id: el.getAttribute('id') || '',
        tag: el.tagName.toLowerCase(),
        pts,
      });
    }
  }

  return {
    viewBox: { x: vbX, y: vbY, w: vbW, h: vbH },
    texts,
    rects,
    connectors,
  };
}
"""


def rect_intersection(a, b):
    x1 = max(a["x"], b["x"])
    y1 = max(a["y"], b["y"])
    x2 = min(a["x"] + a["w"], b["x"] + b["w"])
    y2 = min(a["y"] + a["h"], b["y"] + b["h"])
    if x2 <= x1 or y2 <= y1:
        return 0.0, 0.0
    return x2 - x1, y2 - y1


def point_to_box_dist(px, py, b):
    dx = max(b["x"] - px, 0.0, px - (b["x"] + b["w"]))
    dy = max(b["y"] - py, 0.0, py - (b["y"] + b["h"]))
    return math.hypot(dx, dy)


def segments_intersect(p1, p2, p3, p4, true_endpoints, eps=3.0):
    """Return (ix, iy) if segments (p1,p2) and (p3,p4) cross away from true connector endpoints."""
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4

    if max(x1, x2) < min(x3, x4) or max(x3, x4) < min(x1, x2):
        return None
    if max(y1, y2) < min(y3, y4) or max(y3, y4) < min(y1, y2):
        return None

    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denom) < 1e-6:
        return None

    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
    u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / denom
    if not (-1e-6 <= t <= 1.0 + 1e-6 and -1e-6 <= u <= 1.0 + 1e-6):
        return None

    ix = x1 + t * (x2 - x1)
    iy = y1 + t * (y2 - y1)
    # Ignore T-junctions or shared endpoints only at the true start/end of each connector
    for ex, ey in true_endpoints:
        if math.hypot(ix - ex, iy - ey) <= eps:
            return None
    return (ix, iy)


def analyze(data, paper_width_mm=170.0, min_box_pad=4.0, min_line_clear=2.5, min_font_pt=5.5, max_crossings=2):
    issues = []
    vb = data["viewBox"]
    texts = data["texts"]
    rects = data["rects"]
    connectors = data["connectors"]
    canvas_area = max(vb["w"] * vb["h"], 1.0)

    # 1. Canvas clipping & unsafe Unicode subscript/superscript letters
    for t in texts:
        b = t["box"]
        if (
            b["x"] < vb["x"] - 1.5
            or b["y"] < vb["y"] - 1.5
            or b["x"] + b["w"] > vb["x"] + vb["w"] + 1.5
            or b["y"] + b["h"] > vb["y"] + vb["h"] + 1.5
        ):
            issues.append({
                "severity": "ERROR",
                "code": "canvas_clip",
                "message": f'Text "{t["text"][:40]}" extends outside the SVG viewBox.',
            })
        bad_chars = BAD_UNICODE_RE.findall(t["text"])
        if bad_chars:
            codes = ", ".join(f"U+{ord(c):04X}" for c in sorted(set(bad_chars)))
            issues.append({
                "severity": "ERROR",
                "code": "unsafe_unicode_glyph",
                "message": f'Text "{t["text"][:36]}" uses Unicode sub/superscript or replacement char ({codes}) that may render as a tofu box; use <tspan dy="..." font-size="..."> instead.',
            })

    # 2. Text-text overlaps
    for i in range(len(texts)):
        a = texts[i]
        ab = a["box"]
        a_area = max(ab["w"] * ab["h"], 1e-6)
        for j in range(i + 1, len(texts)):
            b = texts[j]
            bb = b["box"]
            iw, ih = rect_intersection(ab, bb)
            if iw > 2.0 and ih > 2.5:
                b_area = max(bb["w"] * bb["h"], 1e-6)
                ratio = (iw * ih) / min(a_area, b_area)
                if ratio > 0.08:
                    issues.append({
                        "severity": "ERROR",
                        "code": "text_overlap",
                        "message": f'Text "{a["text"][:32]}" overlaps "{b["text"][:32]}" ({iw:.1f}x{ih:.1f}u).',
                    })

    # 3. Box containment, overflow, cramped padding, and text density
    box_texts = {}
    for idx, t in enumerate(texts):
        tb = t["box"]
        cx = tb["x"] + tb["w"] / 2.0
        cy = tb["y"] + tb["h"] / 2.0

        enclosing = []
        for r_idx, r in enumerate(rects):
            rb = r["box"]
            # Ignore tiny swatches/bullets and large group panels (>25% canvas)
            if rb["w"] < 24 or rb["h"] < 14:
                continue
            if r["area"] / canvas_area > 0.25:
                continue
            if rb["x"] <= cx <= rb["x"] + rb["w"] and rb["y"] <= cy <= rb["y"] + rb["h"]:
                enclosing.append((r["area"], r_idx, r))

        if not enclosing:
            continue
        enclosing.sort(key=lambda item: item[0])
        _, r_idx, inner = enclosing[0]
        rb = inner["box"]
        box_texts.setdefault(r_idx, []).append(t)

        pad_l = tb["x"] - rb["x"]
        pad_r = (rb["x"] + rb["w"]) - (tb["x"] + tb["w"])
        pad_t = tb["y"] - rb["y"]
        pad_b = (rb["y"] + rb["h"]) - (tb["y"] + tb["h"])
        min_pad = min(pad_l, pad_r, pad_t, pad_b)

        if min_pad < -1.5:
            issues.append({
                "severity": "ERROR",
                "code": "box_overflow",
                "message": f'Text "{t["text"][:36]}" overflows its container box by {-min_pad:.1f}u.',
            })
        elif min_pad < 1.5:
            issues.append({
                "severity": "ERROR",
                "code": "box_touching",
                "message": f'Text "{t["text"][:36]}" touches box border (min margin {min_pad:.1f}u).',
            })
        elif min_pad < min_box_pad:
            issues.append({
                "severity": "WARN",
                "code": "box_cramped",
                "message": f'Text "{t["text"][:36]}" is cramped inside box (min margin {min_pad:.1f}u < {min_box_pad:.0f}u).',
            })

    # 4. Text density per non-panel box
    for r_idx, items in box_texts.items():
        # Cluster unique y lines
        ys = sorted(t["box"]["y"] for t in items)
        n_lines = 0
        last_y = -1e9
        for y in ys:
            if y - last_y > 4.0:
                n_lines += 1
                last_y = y
        total_chars = sum(len(t["text"]) for t in items)
        if n_lines > 4 or total_chars > 110:
            sample = items[0]["text"][:32]
            issues.append({
                "severity": "WARN",
                "code": "dense_box",
                "message": f'Box "{sample}..." has high text density ({n_lines} lines, {total_chars} chars); consider deferring details to caption.',
            })

    # 5. Text vs connector line collisions
    for t in texts:
        if t["hasHalo"]:
            continue
        tb = t["box"]
        shrunk = {
            "x": tb["x"] + 1.0,
            "y": tb["y"] + 1.0,
            "w": max(tb["w"] - 2.0, 0.1),
            "h": max(tb["h"] - 2.0, 0.1),
        }
        hit_error = False
        hit_warn = False
        for conn in connectors:
            for px, py in conn["pts"]:
                if (
                    shrunk["x"] <= px <= shrunk["x"] + shrunk["w"]
                    and shrunk["y"] <= py <= shrunk["y"] + shrunk["h"]
                ):
                    hit_error = True
                    break
                if not hit_warn and point_to_box_dist(px, py, tb) < min_line_clear:
                    hit_warn = True
            if hit_error:
                break
        if hit_error:
            issues.append({
                "severity": "ERROR",
                "code": "text_line_collision",
                "message": f'Connector line cuts through text "{t["text"][:36]}".',
            })
        elif hit_warn:
            issues.append({
                "severity": "WARN",
                "code": "text_line_near",
                "message": f'Connector line passes within {min_line_clear:.1f}u of text "{t["text"][:36]}".',
            })

    # 6. Connector-connector edge crossings
    crossings = []
    # Simplify connectors to polylines of segments; skip adjacent points closer than 2u
    conn_segs = []
    for conn in connectors:
        pts = conn["pts"]
        segs = []
        prev = pts[0]
        for pt in pts[1:]:
            if math.hypot(pt[0] - prev[0], pt[1] - prev[1]) >= 2.0:
                segs.append((prev, pt))
                prev = pt
        if segs:
            conn_segs.append(segs)

    for i in range(len(conn_segs)):
        ep_i = (conn_segs[i][0][0], conn_segs[i][-1][1])
        for j in range(i + 1, len(conn_segs)):
            ep_ij = ep_i + (conn_segs[j][0][0], conn_segs[j][-1][1])
            found = None
            for p1, p2 in conn_segs[i]:
                for p3, p4 in conn_segs[j]:
                    hit = segments_intersect(p1, p2, p3, p4, ep_ij)
                    if hit:
                        found = hit
                        break
                if found:
                    break
            if found:
                # Deduplicate crossings that land at virtually the same point
                if all(math.hypot(found[0] - cx, found[1] - cy) > 4.0 for cx, cy in crossings):
                    crossings.append(found)

    if len(crossings) > max_crossings:
        coords = ", ".join(f"({x:.0f},{y:.0f})" for x, y in crossings[:5])
        issues.append({
            "severity": "ERROR",
            "code": "edge_crossings",
            "message": f'{len(crossings)} connector edge crossings detected (limit {max_crossings}), e.g. at {coords}. Merge parallel edges into a shared bus or reorder ports.',
        })
    elif crossings:
        coords = ", ".join(f"({x:.0f},{y:.0f})" for x, y in crossings)
        issues.append({
            "severity": "WARN",
            "code": "edge_crossings",
            "message": f'{len(crossings)} connector edge crossing(s) at {coords}; consider reordering ports or merging into a bus.',
        })

    # 7. Effective printed font size at paper width
    if vb["w"] > 0 and texts:
        small_texts = []
        min_pt_seen = 999.0
        for t in texts:
            if t["fontSize"] <= 0:
                continue
            eff_pt = (t["fontSize"] / vb["w"]) * paper_width_mm / 0.352778
            min_pt_seen = min(min_pt_seen, eff_pt)
            if eff_pt < min_font_pt:
                small_texts.append((eff_pt, t["text"][:28]))
        if small_texts:
            small_texts.sort(key=lambda x: x[0])
            examples = ", ".join(f'"{txt}" ({pt:.1f}pt)' for pt, txt in small_texts[:3])
            issues.append({
                "severity": "WARN",
                "code": "small_font",
                "message": f'{len(small_texts)} text elements render below {min_font_pt:.1f}pt at {paper_width_mm:.0f}mm width (e.g. {examples}).',
            })

    return issues


def extract_geometry(svg_path: Path):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError(
            "Playwright is not installed in this Python environment. "
            "Activate the project .venv or run: pip install playwright && playwright install chromium"
        ) from exc

    svg_uri = svg_path.resolve().as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1600, "height": 1200})
        page.goto(svg_uri, wait_until="load")
        data = page.evaluate(EXTRACT_JS)
        browser.close()
    if "error" in data:
        raise RuntimeError(data["error"])
    return data


def main():
    parser = argparse.ArgumentParser(description="Lint an SVG research diagram for geometry and readability defects.")
    parser.add_argument("svg", type=Path, help="Path to the rendered fig.svg")
    parser.add_argument("--paper-width-mm", type=float, default=170.0, help="Target printed width in mm (default: 170 full-width; use 82 for single column).")
    parser.add_argument("--min-box-pad", type=float, default=4.0, help="Minimum padding between text and enclosing box border in SVG units.")
    parser.add_argument("--min-line-clear", type=float, default=2.5, help="Minimum clearance between text and connector lines in SVG units.")
    parser.add_argument("--min-font-pt", type=float, default=5.5, help="Minimum effective font size in pt at paper width.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on WARN as well as ERROR.")
    args = parser.parse_args()

    if not args.svg.is_file():
        print(f"ERROR: File not found: {args.svg}", file=sys.stderr)
        return 2

    try:
        data = extract_geometry(args.svg)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    issues = analyze(
        data,
        paper_width_mm=args.paper_width_mm,
        min_box_pad=args.min_box_pad,
        min_line_clear=args.min_line_clear,
        min_font_pt=args.min_font_pt,
    )
    errors = [x for x in issues if x["severity"] == "ERROR"]
    warns = [x for x in issues if x["severity"] == "WARN"]

    summary = {
        "svg": str(args.svg),
        "viewBox": data["viewBox"],
        "counts": {
            "texts": len(data["texts"]),
            "rects": len(data["rects"]),
            "connectors": len(data["connectors"]),
            "errors": len(errors),
            "warnings": len(warns),
        },
        "issues": issues,
    }

    if args.as_json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        vb = data["viewBox"]
        print(
            f"Lint {args.svg.name} ({vb['w']:.0f}x{vb['h']:.0f}): "
            f"{len(errors)} error(s), {len(warns)} warning(s) "
            f"[texts={len(data['texts'])}, boxes={len(data['rects'])}, connectors={len(data['connectors'])}]"
        )
        for item in issues:
            print(f"  [{item['severity']}] {item['code']}: {item['message']}")

    if errors or (args.strict and warns):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
