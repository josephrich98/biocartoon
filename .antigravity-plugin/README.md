# BioCartoon

Search and compose biology figures from about 35,000 open-licensed scientific illustrations across NIH BioArt, Bioicons, Servier Medical Art, SciDraw, TogoTV, PhyloPic, Health Icons, Reactome, OpenMoji, Noto Emoji, and BioCartoon community contributions.

## Included Capabilities

- **Hosted MCP server (`https://mcp.biocartoon.com/mcp`)**: Connects over Streamable HTTP with no sign-in or API key required, compatible across the Antigravity App, Antigravity CLI (`agy`), Antigravity IDE, and Remote Agents.
- **Interactive MCP Apps gallery**: In the Antigravity App, `render_assets` and `compose_figure` display an interactive inline gallery with previews, filters, colour variants, credit lines, SVG/PNG downloads, and **Open in BioCartoon** links (`app.biocartoon.com`). Non-UI surfaces receive structured plain-text records and links.
- **Bundled skills**:
  - `/biocartoon-find-icons` — search, judge, preview, and download illustrations with ready-to-paste credit lines.
  - `/biocartoon-make-figure` — plan and compose multi-element scientific figures with labels, arrows, and editable BioCartoon share links.
  - `/biocartoon-create-icon` — draw or adapt SVG illustrations in BioCartoon style and optionally submit them for review.
  - `/biocartoon-upload` — batch-upload local image files or folders via the optional `biocartoon` CLI (`pip install biocartoon`).

## Example Prompts

- `Search BioCartoon for CC0 illustrations of mitochondria and show their credits.`
- `Make a figure of CAR-T cells killing a tumor cell, drawing any icons the library lacks.`
- `Make something like BioCartoon icon BA000483, but with the chromosomes in red and blue.`

## Licensing

Each illustration keeps the license of its upstream collection (public domain, CC0, CC BY, CC BY-SA, MIT, BSD, or Apache-2.0). Credit every asset according to its `credit` field when publishing figures.
