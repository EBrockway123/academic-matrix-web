# Workflow: Render Only

## Overview

Receive pre-computed JSON data and render the webpage. This is the backward-
compatible mode — existing invocations with JSON data continue to work.

## Trigger

User provides JSON data (or a state file from a previous search) and wants
only the webpage rendering.

## Steps

### 1. Load Data

Read the JSON data from:
- Direct input (user provides JSON)
- State file (`pipeline-state.json` from a previous search run)

### 2. Detect Style

If style is `auto`, use `neon-blue` as default (or read from state file).

### 3. Detect Output Mode

Default: `correlation-matrix` + `blog-card-list` + `literature-graph`.
User can override to select specific components.

### 4. Load Fragments

Load:
- design-system.md (base tokens)
- Style fragment (color overrides)
- Output mode fragments (component specs)

### 5. Build Matrices (if not in data)

If the data doesn't include matrices, compute them from paper metadata:
- Paper × Method from `papers[].methods`
- Paper × Dataset from `papers[].datasets`
- Paper × Paper similarity from Jaccard

### 6. Build Graph (if not in data)

If the data doesn't include graph data, construct it:
- Create nodes from papers, methods, datasets
- Create edges from method/dataset usage
- Create clusters from paper topics

### 7. Render HTML

Generate structured project directory per the output contract (index.html + css/ + js/ + data/).

### 8. Self-Review

Invoke review-agent to validate output.

## Output

- `output/ref-matrix/` — Structured project directory (index.html + css/ + js/ + data/)

## Backward Compatibility

This mode is fully backward compatible with v1.0 invocations:
- Accepts the same JSON schema (papers, methods, datasets, matrices)
- Adds optional new fields (summary, graph) if present
- Falls back to computed values if new fields are missing
