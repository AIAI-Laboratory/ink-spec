# InkSpec

**Turn paper methodologies and plain-language descriptions into editable, publication-ready research diagrams.**

[![Templates](https://img.shields.io/badge/templates-76-blue)](plugins/paper-diagram-drawing/references/README.md)
[![Venues](https://img.shields.io/badge/venues-NeurIPS%20%C2%B7%20ICML%20%C2%B7%20ICLR%20%C2%B7%20ACL%20%C2%B7%20AAAI%20%C2%B7%20CVPR-informational)](#template-library)
[![Outputs](https://img.shields.io/badge/output-SVG%20%C2%B7%20PNG%20%C2%B7%20PDF-success)](#render-a-template-locally)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](#installation)

InkSpec is an agent plugin and local template library for **Codex**, **Antigravity**, and **Claude Code** that generates editable academic diagrams. Instead of drawing from scratch or producing static raster images, InkSpec matches your method against **76 curated vector figures from top AI venues (2023–2026)**—each paired with a runnable Python script—and adapts the approved template to your content.

---

## Features

- **76 Curated Vector Templates** — Vector-sourced figures collected from ICML, NeurIPS, ICLR, AAAI, ACL, and CVPR (2023–2026), each paired with a standalone `draw.py` script.
- **Approval-First Workflow** — Inspect the proposed reference figure, Python script, and style traits before any drawing begins.
- **Editable Vector & Code Outputs** — Generates reusable Python source (`draw.py`) alongside editable `SVG`, preview `PNG`, and print-ready `PDF`.
- **Template Search & Local Galleries** — Filter templates from the CLI by diagram kind, structural variant, and keywords, or browse visually in local HTML galleries.
- **Built-in Visual QA & Revision Loop** — Checks rendered diagrams against `content.md` and the approved reference for overlaps, clipping, label accuracy, and style consistency.

---

## How It Works

```text
Methodology / Prompt ──▶ content.md ──▶ Template Proposal & Approval ──▶ Adapt draw.py & QA ──▶ SVG / PNG / PDF
```

1. **Define the content** — Provide a methodology section or plain-language description. InkSpec extracts components, roles, labels, and data flows into `content.md`.
2. **Approve a template** — InkSpec searches the library and presents the candidate reference image, its `draw.py` script, and the visual traits to carry over. Drawing starts only after you approve.
3. **Adapt, render, and check** — InkSpec copies and adapts `draw.py` to match `content.md`, renders the figure, and inspects it side-by-side against the approved reference to fix layout or style issues.
4. **Review and revise** — Inspect the generated SVG, PNG, PDF, and Python source. Request edits in plain language; InkSpec updates `content.md` and re-renders. Switching templates triggers a new approval step.

---

## Quick Start

### Installation

Clone the repository and set up the Python environment with Playwright (Chromium):

```sh
git clone https://github.com/AIAI-Laboratory/ink-spec.git
cd ink-spec

python3 -m venv .venv
source .venv/bin/activate
python -m pip install playwright pymupdf pillow
python -m playwright install chromium
```

### Use with Coding Agents

`plugins/paper-diagram-drawing/` is a **self-contained plugin** (it bundles the `draw-paper-diagram` skill, all 76 vector templates, `find_templates.py`, and `lint_svg.py`), so you can use it either inside this repo or in any external paper workspace.

#### Claude Code

- **Option 1 — Install via Marketplace (recommended, works in any project):**
  Inside Claude Code, run:
  ```text
  /plugin marketplace add AIAI-Laboratory/ink-spec
  /plugin install paper-diagram-drawing@inkspec
  ```
- **Option 2 — Load locally for a session:**
  ```sh
  claude --plugin-dir ./plugins/paper-diagram-drawing
  ```
  *(Pass the full path to `plugins/paper-diagram-drawing` when launching `claude` from another paper repository.)*

#### Codex

- **Option 1 — Local plugin marketplace:**
  1. Open the cloned `ink-spec` repository as a Codex workspace.
  2. Install `paper-diagram-drawing` from the local marketplace manifest ([`.agents/plugins/marketplace.json`](.agents/plugins/marketplace.json)).
- **Option 2 — Direct skill path:**
  Reference [`plugins/paper-diagram-drawing/skills/draw-paper-diagram/SKILL.md`](plugins/paper-diagram-drawing/skills/draw-paper-diagram/SKILL.md) directly in your Codex prompt.

#### Antigravity

- **Option 1 — Workspace (automatic):**
  Open the cloned `ink-spec` repository in Antigravity. [`.agents/plugins.json`](.agents/plugins.json) automatically registers `plugins/paper-diagram-drawing` and loads the `draw-paper-diagram` skill.
- **Option 2 — Global install (use in any paper workspace):**
  Symlink (or copy) the self-contained plugin folder into `~/.gemini/config/plugins/`:
  ```sh
  mkdir -p ~/.gemini/config/plugins
  ln -s "$(pwd)/plugins/paper-diagram-drawing" ~/.gemini/config/plugins/paper-diagram-drawing
  ```
  Antigravity picks up the plugin automatically on the next turn—manage it anytime from the Customizations page.

#### Example Prompt

Once enabled in **Claude Code**, **Codex**, or **Antigravity**, send a prompt with your methodology or diagram description:

> Use the `draw-paper-diagram` skill to turn this methodology into a research diagram. Show me the reference image and its corresponding script for approval before drawing.

By default, generated figures are written to `diagram-output/<figure-name>/` containing `content.md`, `draw.py`, `fig.svg`, `fig.png`, `fig.pdf`, and a caption draft (checked automatically with `lint_svg.py`).

---

## Template Library

The library contains **76 vector figures** across six major AI conferences (2023–2026) — see the **[full visual Figure Catalog](plugins/paper-diagram-drawing/references/README.md)** for names and preview images of every template:

| Venue | Count | | Diagram Kind | Count* |
|---|---:|---|---|---:|
| ICML | 20 | | `model-anatomy` | 56 |
| NeurIPS | 19 | | `stage-pipeline` | 37 |
| ICLR | 16 | | `worked-walkthrough` | 9 |
| AAAI | 9 | | `concept-schematic` | 6 |
| ACL | 9 | | `side-by-side-contrast` | 6 |
| CVPR | 3 | | `actor-interaction` | 4 |
| **Total** | **76** | | `scope-overview` | 3 |

*\*Figures can be tagged with multiple diagram kinds.*

### Browse Catalog & Galleries

| Resource | Description |
|---|---|
| **[Figure Catalog (Markdown)](plugins/paper-diagram-drawing/references/README.md)** | Browse all 76 figures directly on GitHub with names, tags, preview images, and script links |
| [Reference Gallery (HTML)](plugins/paper-diagram-drawing/references/index.html) | Local interactive gallery filtered by conference or diagram kind |
| [Comparison Gallery (HTML)](plugins/paper-diagram-drawing/redrawn-figures/compare.html) | Local side-by-side comparison of references, redraws, and QA overlays |
| [Template Catalog (JSON)](plugins/paper-diagram-drawing/references/catalog.json) | Machine-readable metadata: figure IDs, venues, tags, paper URLs, and reference paths |

### Search Templates via CLI

Query matching bundled reference image + `draw.py` pairs strictly inside the plugin folder:

```sh
python3 plugins/paper-diagram-drawing/skills/draw-paper-diagram/scripts/find_templates.py \
  --kind model-anatomy \
  --query "encoder attention fusion" \
  --limit 5
```

Available flags: `--kind`, `--variant`, `--query`, and `--limit`.

---

## Render a Template Locally

Each figure directory under `plugins/paper-diagram-drawing/redrawn-figures/` is self-contained. After installing the dependencies above, run any template directly:

```sh
cd plugins/paper-diagram-drawing/redrawn-figures/aaai23-0023_fig1
python draw.py
```

This generates `fig.svg`, `fig.png`, and `fig.pdf` in the current directory. When adapting a template manually, copy `draw.py` (and its `assets/` folder, if present) into your own working directory first.

For batch regeneration and QA tooling dependencies, see [redrawn-figures/README.md](plugins/paper-diagram-drawing/redrawn-figures/README.md).

---

## Repository Structure

```text
ink-spec/
├── .agents/
│   ├── plugins.json                      # Antigravity workspace plugin registration
│   └── plugins/marketplace.json          # Codex local plugin marketplace manifest
├── .claude-plugin/marketplace.json       # Claude Code plugin marketplace manifest
└── plugins/paper-diagram-drawing/        # Self-contained plugin (Codex / Antigravity / Claude Code)
    ├── plugin.json                       # Codex / Antigravity manifest
    ├── .claude-plugin/plugin.json        # Claude Code manifest
    ├── skills/draw-paper-diagram/
    │   ├── SKILL.md                      # End-to-end diagram drawing workflow
    │   ├── references/
    │   │   ├── content-template.md
    │   │   ├── agent-gemini.md           # Gemini / Antigravity optimization profile
    │   │   └── agent-gpt.md              # GPT / Codex optimization profile
    │   └── scripts/
    │       ├── find_templates.py         # Bundled template search CLI (plugin-scoped)
    │       └── lint_svg.py               # Automated Playwright SVG geometry linter
    ├── references/                       # 76 reference images, catalog & galleries
    │   ├── README.md                     # Visual Markdown catalog (all 76 figures + previews)
    │   ├── catalog.json
    │   ├── index.html
    │   └── SOURCES.md
    └── redrawn-figures/                  # 76 runnable Python scripts & QA outputs
        ├── compare.html
        ├── README.md
        └── <figure-id>/                  # draw.py, fig.{svg,png,pdf}, qa.json, assets/
```

---

## Acknowledgments & Sources

InkSpec takes inspiration from **FigGenie**'s exemplar selection and visual verification workflow. Source paper metadata and attribution for every reference figure are recorded in [`references/catalog.json`](plugins/paper-diagram-drawing/references/catalog.json) and [`references/SOURCES.md`](plugins/paper-diagram-drawing/references/SOURCES.md). Original papers and figures retain their respective authors' and publishers' rights.

- [FigGenie Paper Diagram Skill](https://github.com/Sleepy-Avacado/FigGenie-paper-diagram-skill)
- [Top-Conf Paper Figure Gallery](https://github.com/qwdwqfwq/topconf-paper-figure-gallery)
- [Reference Source Notes](plugins/paper-diagram-drawing/references/SOURCES.md)
