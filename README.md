# academic-matrix-web

> A self-contained Claude Code skill that searches academic literature, builds correlation matrices, and renders interactive research dashboards — no API keys or external services required.

## What It Does

Given a research topic or document, this skill:

1. **Searches** CrossRef + arXiv for relevant papers
2. **Downloads** PDFs from open-access sources
3. **Extracts** methods, datasets, and key findings
4. **Generates** structured summaries per paper
5. **Builds** Paper×Method and Paper×Dataset correlation matrices
6. **Renders** an interactive webpage with three views:
   - **Matrix** — heatmap showing which papers use which methods
   - **Papers** — filterable card grid with expandable summaries
   - **Graph** — force-directed literature relationship visualization

## Quick Start

### Install

```bash
# Clone into your Claude Code skills directory
git clone https://github.com/YOUR_USERNAME/academic-matrix-web.git ~/.claude/skills/academic-matrix-web
```

Or copy the entire `academic-matrix-web/` folder into `~/.claude/skills/`.

### Use

In Claude Code, just describe what you want:

```
"基于解耦对抗对比学习的语音伪造检测框架研究"
```

```
"帮我搜索 speech deepfake detection 相关文献，生成关联矩阵"
```

```
"I have a research proposal at text/proposal.md — find related papers and build a dashboard"
```

The skill auto-detects your input type and runs the appropriate workflow.

## Workflows

| Workflow | Input | What Happens |
|----------|-------|--------------|
| **full-pipeline** | Topic string | Search → Download → Read → Summarize → Build → Render |
| **document-analysis** | Research document (.md/.pdf) | Extract keywords → Search → Download → Read → Build → Render |
| **search-only** | Topic string | Search → Download → Generate citations (BibTeX/RIS) |
| **render-only** | Pre-computed JSON | Render dashboard from existing data |
| **enhance-existing** | Existing library | Add new papers, summaries, or change theme |

## 8 Color Themes

| Theme | Name | Style |
|-------|------|-------|
| `deep-sea` | 深海柔白 | Navy + Cream, Dark |
| `neon-blue` | 霓虹电光 | Cyan + Purple, Dark |
| `neon-purple` | 霓虹帝王 | Purple + Lemon, Dark |
| `sweet-dark` | 炭黑甜酷 | Pink + Charcoal, Dark |
| `lime-pink` | 青柠芭乐 | Lime + Pink, Dark |
| `clear-blue` | 清水捣蓝 | Teal + Deep Blue, Dark |
| `sakura-green` | 樱花墨绿 | Sakura + Ink Green, Dark |
| `tea-red` | 茶花无白 | Red + Off-white, Light |
| `auto` | Auto | Selected by research domain |

## Architecture

```
academic-matrix-web/
├── SKILL.md                          # Router protocol (3 axes)
├── manifest.yaml                     # Axis declarations + always_load
├── README.md                         # This file
├── agents/
│   ├── academic-matrix-agent.md      # Full pipeline orchestrator
│   └── review-agent.md              # Output validation
├── scripts/
│   ├── academic_search.py            # CrossRef + arXiv search (Python, zero deps)
│   ├── download_pdfs.py              # Batch PDF downloader
│   └── generate_citations.py         # BibTeX/RIS generator
├── static/
│   ├── core/                         # Always-loaded specs
│   │   ├── design-system.md          # CSS tokens, glassmorphism
│   │   ├── layout-rules.md           # Grid, responsive, components
│   │   ├── animation-spec.md         # Particles, transitions
│   │   ├── output-contract.md        # JSON schema, HTML templates
│   │   ├── search-engine.md          # Search strategy + MCP fallback
│   │   ├── download-engine.md        # PDF download strategy
│   │   ├── reader-engine.md          # PDF extraction + summarization
│   │   └── citation-engine.md        # BibTeX/RIS generation
│   ├── fragments/                    # Conditionally loaded
│   │   ├── matrix/correlation-matrix.md
│   │   ├── blog/card-layout.md
│   │   ├── graph/literature-graph.md
│   │   └── styles/*.md              # 8 theme files
│   └── workflows/
│       ├── full-pipeline.md
│       ├── document-analysis.md
│       ├── search-only.md
│       ├── render-only.md
│       └── enhance-existing.md
└── references/
    ├── self-review-checklist.md       # Real-world error checklist
    ├── graph-algorithms.md            # Force-directed layout details
    ├── interaction-patterns.md        # Tooltip, keyboard, touch
    ├── accessibility.md               # WCAG compliance
    ├── example-output.md              # Worked example
    ├── summarization-prompts.md       # LLM prompt templates
    └── style-guide.md                 # How to create themes
```

### Design Principles

- **Self-contained** — no external skill dependencies. Search, download, reading, and citation are all built in.
- **Zero API keys** — uses free, no-auth APIs (CrossRef, arXiv). Python scripts work out of the box.
- **Static/dynamic split** — core specs always load, fragments load conditionally.
- **3-level matrix encoding** — distinguishes "use/propose" (2) from "mention/compare" (1) from "none" (0).
- **D3.js for graph** — force-directed layout via CDN, Canvas rendering for performance.
- **Dual output** — Mode B generates both a self-contained HTML (works on `file://`) and separated files (for editing).

## Requirements

- **Claude Code** (CLI, desktop app, or VS Code extension)
- **Python 3.8+** (for search/download/citation scripts — standard library only, no pip install)
- **Internet connection** (for CrossRef + arXiv API access)

## Output

The skill generates a structured project directory:

```
output/ref-matrix/
├── index.html              # Self-contained dashboard (works on file://)
├── serve.bat / serve.sh    # One-line local server launcher
├── css/style.css           # Styles
├── js/*.js                 # Modular JavaScript
├── data/matrix-data.json   # Structured data
├── references/             # Downloaded PDFs
│   ├── library.bib         # BibTeX citations
│   └── library.ris         # RIS citations
├── pipeline-state.json     # Full pipeline state
└── search-results.json     # Raw search results
```

Open `index.html` directly in a browser — no server needed.

## License

MIT
