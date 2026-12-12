# InkSpec

InkSpec is a Codex plugin for drawing editable diagrams from a paper's methodology or a plain-language description. It uses a library of Python drawing scripts to turn the research content into a figure whose text, shapes, and connectors can be edited.

## Workflow

```mermaid
flowchart TD
    A["Description or methodology"] --> B["Define components, labels, and flows in content.md"]
    B --> C["Propose a reference image and Python script"]
    C --> D{"User confirms the template"}
    D -->|Requests another template| C
    D -->|Confirms| E["Adapt a copy of draw.py"]
    E --> F["Render and check the figure"]
    F -->|Fix needed| E
    F -->|Ready| G["Deliver the diagram and source"]
    G -->|User feedback| H["Update content.md if the content changes"]
    H --> E
```

InkSpec checks the rendered diagram for overlapping labels, crossed or misdirected connectors, clipped content, and missing components. When the FigGenie linter is available and the SVG uses groups it recognizes, InkSpec can also run its automated checks. Replacing the approved template requires another confirmation.

## Get started

Clone the repository and open it as a Codex workspace.

```sh
git clone https://github.com/AIAI-Laboratory/ink-spec.git
cd ink-spec
```

Use the local plugin package in [`plugins/paper-diagram-drawing/`](plugins/paper-diagram-drawing/) or point Codex to the [`draw-paper-diagram` skill](plugins/paper-diagram-drawing/skills/draw-paper-diagram/SKILL.md) in the checkout. Try a request like this.

> Use the draw-paper-diagram skill to turn this methodology into a two-column figure. Show me the reference image and its Python script so I can confirm the template before you draw.

To run a template locally, install Python 3 and a renderer. Chromium is the preferred renderer for the included scripts.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install playwright pymupdf pillow
python -m playwright install chromium
```

From the repository root, you can shortlist existing templates by diagram type and keywords.

```sh
python plugins/paper-diagram-drawing/skills/draw-paper-diagram/scripts/find_templates.py \
  --workspace . --kind model-anatomy --query "encoder attention fusion"
```

Each result points to a reference image, a rendered preview, and its `draw.py`. Run an adapted script from its figure directory to produce SVG and PNG, plus PDF when the renderer supports it. See the [redrawing and QA notes](redrawn-figures/README.md) for batch tools and their additional dependencies.

## Reference library

The repository ships with **305 curated diagrams and 305 Python scripts**. Each figure has a reference image and SVG, PNG, and PDF outputs. Open the HTML pages locally in a browser to browse or compare them.

| Resource | Contents |
|---|---|
| [Reference gallery](figgenie-references/index.html) | Browse all 305 figures by conference or diagram type |
| [Comparison gallery](redrawn-figures/compare.html) | Compare the reference and redraw side by side, with QA overlays and differences |
| [Template catalog](figgenie-references/ung-vien-dung-truc-tiep/catalog.json) | Figure IDs, paper URLs, and paths to their preferred reference images |
| [QA report](redrawn-figures/report.json) | Recorded status for the 305 redraws |

The saved QA report records **40 EXACT**, **245 VISUAL_MATCH**, and **20 NEEDS_REVIEW**. These labels describe the included redraws against their recorded references. InkSpec checks each newly adapted diagram against its own `content.md` and render.

## Sources

InkSpec takes inspiration from FigGenie's exemplar selection and visual checks. The reference catalog records the source paper for each figure. The source papers and their figures retain their respective attribution and rights. [FigGenie Paper Diagram Skill](https://github.com/Sleepy-Avacado/FigGenie-paper-diagram-skill) · [Top-Conf Paper Figure Gallery](https://github.com/qwdwqfwq/topconf-paper-figure-gallery) · [Reference source notes](figgenie-references/assets/ai/SOURCES.md)
