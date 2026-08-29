# Diagrams

Architecture and data flow diagrams for the Tap-Shaman physics engine.

## Diagrams

| File | Description |
|------|-------------|
| [`system_overview.svg`](system_overview.svg) | Full system architecture — data layer, physics layer, equations, and output layer |
| [`formula_pipeline.svg`](formula_pipeline.svg) | Formula pipeline showing all 7 equations, their data dependencies, and inputs/outputs |
| [`data_contract.svg`](data_contract.svg) | Data contract reference — input fields (GridData) and output fields (GridResult) grouped by formula |

## Usage

These are SVG files that render in:
- GitHub/GitLab READMEs
- Web browsers (drag and drop)
- Markdown files with `![alt](diagrams/file.svg)`
- Presentation tools (Google Slides, Keynote)

## Regenerating

To update a diagram, edit the `.svg` file directly (they are plain XML text) or
use a tool like [draw.io](https://draw.io) / [Excalidraw](https://excalidraw.com)
and export as SVG.
