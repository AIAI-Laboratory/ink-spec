# InkSpec

InkSpec is a Codex plugin for turning a paper's methodology or a plain-language description into an editable research diagram. It uses a library of **305 reference figures**, each paired with a runnable Python script.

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

InkSpec waits for the user to approve the reference and its script before adapting or rendering the diagram. It checks the result against `content.md` and inspects the render for overlaps, clipped labels, and incorrect connectors. A different template requires a new confirmation.

## Get started

Clone the repository and open it as a Codex workspace.

```sh
git clone https://github.com/AIAI-Laboratory/ink-spec.git
cd ink-spec
```

Open the checkout in Codex and point it to the [`draw-paper-diagram` skill](plugins/paper-diagram-drawing/skills/draw-paper-diagram/SKILL.md). The [plugin package](plugins/paper-diagram-drawing/) is available for local installation. Try a request like this.

> Use the draw-paper-diagram skill to turn this methodology into a research diagram. Show me the reference image and its corresponding script for approval before drawing.

## Browse templates

Open the HTML pages locally for image previews and comparisons.

| Resource | Contents |
|---|---|
| [Reference gallery](references/index.html) | Browse all 305 figures by conference or diagram type |
| [Comparison gallery](redrawn-figures/compare.html) | Compare each reference and redraw side by side or inspect its QA overlays |
| [Template catalog](references/catalog.json) | Figure IDs, paper URLs, and preferred reference images |

From the repository root, use the Python helper to find a template by diagram type and keywords.

```sh
python3 plugins/paper-diagram-drawing/skills/draw-paper-diagram/scripts/find_templates.py \
  --workspace . --kind model-anatomy --query "encoder attention fusion"
```

Each result gives the reference image, the rendered preview, and the path to `draw.py`.

## Render a template locally

Install Python 3 and Chromium for Playwright, then run the script from its figure directory. To adapt a template, copy the script and any assets it uses into your figure directory first.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install playwright pymupdf pillow
python -m playwright install chromium

cd redrawn-figures/aaai23-0023_fig1
python draw.py
```

The script writes `fig.svg`, `fig.png`, and `fig.pdf` in that directory. See the [redrawing and QA notes](redrawn-figures/README.md) for batch tools and their dependencies.

## Sources

InkSpec takes inspiration from FigGenie's exemplar selection and visual checks. The reference catalog records the source paper for each figure. The source papers and their figures retain their respective attribution and rights. [FigGenie Paper Diagram Skill](https://github.com/Sleepy-Avacado/FigGenie-paper-diagram-skill) · [Top-Conf Paper Figure Gallery](https://github.com/qwdwqfwq/topconf-paper-figure-gallery) · [Reference source notes](references/SOURCES.md)
