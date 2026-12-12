# Diagram content

## Source and main message

- Source material or paper section:
- Main takeaway (one sentence):
- Open questions that affect meaning or flow direction:

## Components

Keep visible labels concise (target 2–5 words for titles; at most one short subtitle or compact symbol). Assign a concrete visual form so modules, data, operators, and outputs are visually distinct instead of uniform text boxes.

| ID | Visible label | Role | Visual form / glyph | Group or panel |
|---|---|---|---|---|
| | | | | |

## Flows and relationships

Assign a flow tier so the main forward path stands out from conditioning/skip signals and training/loss paths.

| Source ID | Target ID | Flow tier (`primary` / `context` / `training`) | Arrow label (short, optional) |
|---|---|---|---|
| | | | |

## Text budget and caption split

- **Keep in figure:** Core component names, essential short notation, and key directional labels.
- **Defer to caption / prose:** Hyperparameters, thresholds, long expanded equations, and implementation caveats (draft a short caption at delivery).
- **Required assets:** Any external images, examples, or plots needed from the user.

## Template and approval

- Style reference image or proposed visual direction:
- Corresponding `draw.py` or proposed new script:
- Layout and style features to reuse:
- Approval status: `pending` (do not draw until explicitly confirmed)

## Visual style

Record concrete style tokens from the approved reference before asking for approval. Keep the palette semantic (typically 3–4 functional colors + 1 accent; never reuse the same fill color for unrelated roles).

| Trait | Reference treatment to carry over |
|---|---|
| Typography | Font family, weights, panel headings, math labels, minimum readable size |
| Geometry and panels | Distinct shapes for modules, data/tensors, operators, and consistent panel framing |
| Strokes and flow hierarchy | Line weight, arrowheads, routing style, and visual encoding for `primary` vs `context` vs `training` edges |
| Semantic palette | Background, fills, and one-to-one mapping of each color to a functional role |
| Density and notation | Target label length, box padding, column gutters, and where glyphs replace prose |

- Proposed departures from the reference and reason for each:
