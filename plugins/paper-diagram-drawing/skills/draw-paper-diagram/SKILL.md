---
name: draw-paper-diagram
description: Draw or revise editable research architecture diagrams, method pipelines, and mechanism figures from a description or a paper's methodology. Use the project's reference images and reusable Python drawing scripts to produce SVG and a rendered preview.
---

# Draw a research diagram

Accept a description, a methodology section, or an existing figure with revision instructions. Produce a diagram that accurately represents the research and a Python script the user can edit.

Use the output directory the user specifies. By default, create a new figure directory under `diagram-output/` in the workspace. For revisions, work in the existing figure directory.

## 1. Define the figure content

Read the description and relevant paper sections. Identify the main message, required components, their roles and groups, flow directions, visible labels, and data or examples. Distinguish training and inference when the method describes both. Preserve source terminology, notation, and values. Ask when an unresolved detail would change the meaning of the figure and the supplied material cannot resolve it.

Write `content.md` in the figure directory using the [content template](references/content-template.md). Define the content before choosing a layout.

## 2. Propose a reference image and script

Locate the project root containing `figgenie-references/ung-vien-dung-truc-tiep/catalog.json` and `redrawn-figures/`. Use a reference library or script supplied by the user when available.

Use the skill's `scripts/find_templates.py` to find existing image and script pairs. Pass the project root with `--workspace` and add `--kind`, `--variant`, or `--query` as appropriate. This command looks for an architecture with multiple branches that merge.

```sh
python3 "<skill-dir>/scripts/find_templates.py" --workspace "<project-root>" \
  --kind model-anatomy --variant multi-branch-fusion --query "encoder attention fusion"
```

Following FigGenie's exemplar selection, inspect a few of the closest results and their rendered previews. Recommend a pair based on the structure, reading order, grouping, and label density required by `content.md`. If the preferred image has no matching `draw.py`, pair it with the closest runnable script and identify both sources. If no suitable script exists, propose a supplied starter or a specific layout to use as the template for a new script.

## 3. Get the user's explicit approval

Show the proposed reference image or layout, identify the corresponding Python script or proposed new script, and briefly explain what the template contributes. Ask the user to confirm the proposed template. An explicit selection from the options shown counts as confirmation.

**Pause here until the user explicitly confirms the template.** After confirmation, record the approved image or layout and script in `content.md`. Then proceed to adaptation and rendering. If the user requests a different template, present the replacement and wait for confirmation again.

## 4. Adapt the script and render

Copy the approved `draw.py` and its required assets into the figure directory, or create the script for the approved layout. Inspect how the script builds and exports the figure. Adapt the copy according to `content.md`. Reuse suitable drawing functions and layout conventions. Update labels, notation, components, and connectors, and adjust dimensions and spacing for the new content. Use research content from the exemplar paper only when the user asks for it.

Keep text and diagram elements editable in SVG. Use raster assets for areas that require the original images. Resolve input and output paths within the figure directory. Run `python3 draw.py` and open the rendered SVG and PNG. Include PDF when the renderer supports it.

## 5. Check for overlaps and fix them

Check the diagram against `content.md` for required blocks, labels, notation, and flow directions. Check repeated labels across the main diagram and insets, including labels split across several text elements. Inspect the rendered figure at its intended display size for overlapping text, labels outside boxes, unintended shape intersections, arrows through labels or pointing to the wrong blocks, clipped content, and unreadable labels. Retain or add meaningful IDs and groups for blocks, containers, and edges where automated checks need them.

When FigGenie is available and the SVG uses groups its linter recognizes, run `python3 "<figgenie-skill>/scripts/check.py" fig.svg --out-dir qa --no-preview` to keep QA renders in `qa/`. Inspect the rendered figure to distinguish defects from intentional layering. For an adapted diagram, check meaning against `content.md` and layout against the new render.

Fix defects in `draw.py`, render again, and recheck affected areas. Deliver `content.md`, `draw.py`, SVG, PNG, and PDF when available once the labels are legible and the flow matches the content.

## 6. Revise from feedback

Continue in the delivered figure directory. Update `content.md` before editing the script when feedback changes components or relationships. For typography, color, or layout edits within the approved template, update the script and record presentation constraints when useful. Repeat steps 2 and 3 if a revision replaces the approved template. Render and check again after each revision.
