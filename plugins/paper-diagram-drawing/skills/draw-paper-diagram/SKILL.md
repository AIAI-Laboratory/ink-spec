---
name: draw-paper-diagram
description: Draw or revise editable research architecture diagrams, method pipelines, and mechanism figures from a description or a paper's methodology. Adapt a reusable Python script to the new content while preserving the approved reference figure's visual style.
---

# Draw a research diagram

Accept a description, a methodology section, or an existing figure with revision instructions. Produce a clean, publication-ready diagram that accurately represents the research alongside an editable Python script (`draw.py`).

**Agent-specific optimization profile (read before Step 1):**
- If you are running as **Gemini / Antigravity**, also read and apply [references/agent-gemini.md](references/agent-gemini.md).
- If you are running as **GPT / Codex**, also read and apply [references/agent-gpt.md](references/agent-gpt.md).

Use the output directory the user specifies. By default, create a new figure directory under `diagram-output/` in the workspace. For revisions, work in the existing figure directory.

## 1. Define content, text budget, and visual forms

Read the description and relevant paper sections. Identify the main message, required components, their roles and groups, flow directions, and whether training and inference differ. Ask when an unresolved detail would change the meaning of the figure and the supplied material cannot resolve it.

Distill the content before choosing a layout:
- **Enforce a text budget:** Keep block titles concise (target 2–5 words) with at most one short subtitle or compact formula/symbol. Move hyperparameters, long expanded equations, and implementation caveats to a **Deferred to caption** list rather than cramming them into boxes.
- **Assign visual forms:** Specify how each component should look (e.g., module card, tensor/token strip, matrix grid, circular operator $\oplus / \odot / \sigma$, stacked layers, mini chart) so the diagram shows mechanism rather than uniform text rectangles.
- **Tier the flows:** Label every edge as `primary` (main forward path), `context` (conditioning/skip), or `training` (loss/update).

Write `content.md` in the figure directory using the [content template](references/content-template.md).

## 2. Propose a reference image and script

Search for reference templates **strictly inside the plugin directory** (`<plugin-root>/references/` and `<plugin-root>/redrawn-figures/`) using `scripts/find_templates.py`. Do **not** search external directories or the user's workspace for templates (use an external image only if the user explicitly attaches or supplies one).

```sh
python3 "<skill-dir>/scripts/find_templates.py" \
  --kind model-anatomy --variant multi-branch-fusion --query "encoder attention fusion"
```

Inspect a few top results and their rendered previews (`fig.png`). Evaluate both visual style and structural fit (reading order, grouping, label density) against `content.md`. When the user explicitly supplies a style reference image, use that image to guide the style and pair it with the closest bundled script inside the plugin for structure.

## 3. Get explicit approval on template, style tokens, and density

Show the proposed reference image and identify its `draw.py` script. Record concrete style tokens and any departures in the **Visual style** section of `content.md`:
- **Semantic palette:** Map each fill/accent color to exactly one functional role (typically 3–4 functional colors + 1 accent; avoid reusing the same color for unrelated roles).
- **Flow hierarchy:** Define distinct stroke weights/styles for `primary`, `context`, and `training` edges.
- **Panel framing:** Keep column/group framing consistent across sibling stages; omit an outer full-figure dashed border unless the figure needs an explicit system boundary.
- **Density check:** If `content.md` exceeds ~12 blocks or ~20 edges, propose grouping or trimming labels before drawing.

Ask the user to approve the reference, script, style tokens, and any departures together. **Pause here until the user explicitly confirms.** Record the approval in `content.md` before drawing.

## 4. Build `draw.py` and render

Inspect the approved reference `draw.py` to extract its **style tokens** (canvas conventions, palette, typography, stroke weights, arrowheads, corner radii, and glyph primitives) and export pipeline.

Because transpiled reference scripts use absolute coordinates for the original figure, do **not** blindly patch hardcoded coordinates when the new topology differs. Instead, build a clean, parametric `draw.py` in the figure directory that applies the approved style tokens with explicit layout constants:
- Reserve generous padding and gutters (`BOX_PAD_X >= 12`, `BOX_PAD_Y >= 10`, `COL_GAP >= 44`, `ROW_GAP >= 24`) so text never crowds box borders or narrow edge corridors.
- Put an opaque background halo (`paint-order: stroke; stroke: <bg>; stroke-width: 4px`) behind arrow labels or place them in dedicated clear space so connector lines never cut through text.
- **Avoid edge spaghetti (target 0 crossings):** Merge parallel outputs from sibling blocks into a single shared trunk/bus (fan-in/fan-out), align port heights and block order to eliminate crossings, and use short reference badges instead of routing long cross-panel wires across multiple edges.
- **Use `<tspan>` for subscripts and superscripts:** Never use Unicode subscript/superscript letters (e.g., `ₑ`, `ₓ`, `ₐ`, `ₜ`, `ₙ`)—system fonts often lack those glyphs and render black tofu boxes (`■`). Always write `c<tspan dy="3" font-size="75%">ex</tspan>` instead.
- Keep all diagram elements and text editable in SVG; use raster assets only where original photographs/images are required. Resolve paths relative to the figure directory.

Run `python3 draw.py` to generate `fig.svg`, `fig.png`, and `fig.pdf` (when supported).

## 5. Run automated geometry lint and visual QA

1. **Automated geometry lint (mandatory):** Run the bundled Playwright linter on `fig.svg` to catch exact pixel collisions and cramped margins:

```sh
python3 "<skill-dir>/scripts/lint_svg.py" fig.svg --paper-width-mm 170
```

Fix every reported `ERROR` (text-text overlap, text overflowing or cramped inside a box, text colliding with connector lines, unsafe Unicode subscript/superscript glyphs, excessive connector edge crossings, canvas clipping) and review `WARN` items (small effective font size at paper width, overly dense text boxes). Re-render and re-run `lint_svg.py` until errors are resolved.

2. **Content & visual comparison:** Check `fig.png` against `content.md` (all required blocks, symbols, and edge directions) and side-by-side against the approved reference at intended display width. Verify every recorded style token (font, semantic palette, flow hierarchy, glyph vocabulary).

3. **Deliver:** Once both geometry lint and visual review pass, deliver `content.md`, `draw.py`, `fig.svg`, `fig.png`, `fig.pdf` (when available), and a concise **caption draft** covering the details deferred from the figure in Step 1.

## 6. Revise from feedback

Continue in the delivered figure directory. Update `content.md` before editing `draw.py` when feedback changes components, relationships, or style requirements. Repeat Steps 2 and 3 if a revision replaces the approved template. Re-run `python3 draw.py` and `lint_svg.py` after every revision.
