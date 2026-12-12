# Redrawn figures

InkSpec ships with 76 vector figure directories. Each directory is named by the figure ID in the [reference catalog](../references/catalog.json). Open the [comparison gallery](compare.html) locally to view the reference, redraw, and available quality checks.

## Figure files

| File | Purpose |
|---|---|
| `draw.py` | Python script that builds and renders the figure |
| `fig.svg`, `fig.png`, `fig.pdf` | Rendered outputs |
| `assets/` | Figure-specific assets used by the script, when required |
| `qa.json` | Recorded reference, checks, and known differences |
| `qa_*.png` | Available comparisons, overlays, and difference images |

## Adapt a figure

Copy `draw.py` and its required assets into a new directory. Read the script's canvas settings, palette, labels, and layout before making changes. Run `python draw.py` from the new directory and inspect the resulting figure. Install the renderer dependencies in the [main README](../../../README.md#render-a-template-locally).

## Rebuild or check a reference redraw

Run the command below from `redrawn-figures/` to regenerate the selected figure in place from its reference SVG and update the stored checks:

```sh
python3 _tools/run_batch.py --redo --ids aaai23-0023_fig1
```

Batch tooling also requires PyMuPDF, Pillow, NumPy, OpenCV, scikit-image, and `rsvg-convert`.
