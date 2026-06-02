# Workflow: Enhance Existing

## Overview

Take an existing reference library and enhance it with new papers, summaries, graph
visualization, or a new style. Handles incremental updates with proper deduplication,
matrix rebuilding, and graph merging.

## Trigger

User has an existing library (from a previous run) and wants to:
- Add new papers from a topic or document
- Add structured summaries to papers that don't have them
- Add a graph visualization
- Change the style theme
- Re-render with new output modes

## Steps

### 1. Load Existing State

Read `pipeline-state.json` from the output directory.
Extract the existing paper list, extractions, matrices, graph, and any existing summaries.

```javascript
const existingState = loadJSON('pipeline-state.json');
const existingPapers = existingState.extraction?.papers || [];
const existingMatrices = existingState.matrices || null;
const existingGraph = existingState.graph || null;
```

### 2. Identify Enhancement Target

| User Request | Action |
|-------------|--------|
| "添加新论文" / topic string | Search → Download → Read → Merge → Rebuild → Render |
| "添加总结" | Add summaries to papers without them |
| "加图谱" | Build graph data and add graph tab |
| "换个风格" | Re-render with new style |
| "全部增强" | All of the above |

### 3. Search and Download New Papers (if topic provided)

Using **search-engine** and **download-engine**:
- Search for new papers on the topic
- Download PDFs

### 4. Deduplication

**Critical:** New papers must be deduplicated against the existing library before merging.

```javascript
function deduplicateAgainstLibrary(newPapers, existingPapers) {
  const existingDOIs = new Set(existingPapers.map(p => p.doi).filter(Boolean));
  const existingTitles = new Set(existingPapers.map(p => p.title.toLowerCase()));

  return newPapers.filter(p => {
    // DOI match
    if (p.doi && existingDOIs.has(p.doi)) return false;
    // Title match (Jaccard ≥ 0.85)
    if (existingTitles.has(p.title.toLowerCase())) return false;
    return true;
  });
}
```

**ID stability:** Existing papers keep their original IDs (P001, P002, ...).
New papers receive sequential IDs starting from the next available number.

```javascript
function assignNewIDs(newPapers, existingPapers) {
  const maxID = existingPapers.reduce((max, p) => {
    const num = parseInt(p.id.replace('P', ''));
    return Math.max(max, num);
  }, 0);

  return newPapers.map((p, i) => ({
    ...p,
    id: `P${String(maxID + i + 1).padStart(3, '0')}`,
    is_new: true,
    added_date: new Date().toISOString().split('T')[0]
  }));
}
```

### 5. Merge Papers

Combine existing and new papers into a single list:

```javascript
const allPapers = [
  ...existingPapers.map(p => ({ ...p, is_new: false })),  // mark existing as not new
  ...newPapersWithIDs
];
```

### 6. Generate Missing Summaries

For papers without summaries:
- If extracted.json exists: use extracted data to synthesize summary
- If only metadata: generate from abstract, mark confidence: "low"

### 7. Rebuild Matrices (Incremental)

**Strategy:** Rebuild the full matrix from all papers (existing + new). This ensures
consistency and avoids complex incremental update logic.

```javascript
function rebuildMatrices(allPapers) {
  const allMethods = [...new Set(allPapers.flatMap(p => p.methods || []))];
  const allDatasets = [...new Set(allPapers.flatMap(p => p.datasets || []))];

  const paperMethod = {
    rows: allPapers.map(p => p.id),
    cols: allMethods,
    values: allPapers.map(p =>
      allMethods.map(m => {
        if ((p.methods || []).includes(m)) return 2;  // use/propose
        // Check if mentioned in key_concepts or abstract
        if ((p.key_concepts || []).some(k => k.toLowerCase().includes(m.toLowerCase()))) return 1;
        return 0;
      })
    )
  };

  const paperDataset = {
    rows: allPapers.map(p => p.id),
    cols: allDatasets,
    values: allPapers.map(p =>
      allDatasets.map(d => (p.datasets || []).includes(d) ? 2 : 0)
    )
  };

  // Similarity matrix
  const paperSimilarity = computeJaccardSimilarity(allPapers, allMethods, allDatasets);

  return { paper_method: paperMethod, paper_dataset: paperDataset, paper_similarity: paperSimilarity };
}
```

### 8. Build Graph (Merge)

**Strategy:** Rebuild the graph from all papers to ensure consistency. Existing
cluster assignments are preserved where possible.

```javascript
function rebuildGraph(allPapers, existingGraph) {
  const nodes = [];
  const edges = [];
  const clusters = existingGraph?.clusters || [];

  // Paper nodes
  for (const paper of allPapers) {
    nodes.push({
      id: paper.id,
      type: 'paper',
      label: paper.title.slice(0, 40),
      group: assignCluster(paper, clusters),
      size: 6 + (paper.methods?.length || 0) * 2,
      year: paper.year,
      is_new: paper.is_new
    });
  }

  // Method nodes
  const allMethods = [...new Set(allPapers.flatMap(p => p.methods || []))];
  for (const method of allMethods) {
    const id = `M_${method.replace(/\s+/g, '_')}`;
    const usageCount = allPapers.filter(p => (p.methods || []).includes(method)).length;
    nodes.push({ id, type: 'method', label: method, group: 'methods', size: 8 + usageCount * 1.5 });
  }

  // Dataset nodes
  const allDatasets = [...new Set(allPapers.flatMap(p => p.datasets || []))];
  for (const dataset of allDatasets) {
    const id = `D_${dataset.replace(/\s+/g, '_')}`;
    const usageCount = allPapers.filter(p => (p.datasets || []).includes(dataset)).length;
    nodes.push({ id, type: 'dataset', label: dataset, group: 'datasets', size: 8 + usageCount * 1.5 });
  }

  // Edges
  for (const paper of allPapers) {
    for (const method of (paper.methods || [])) {
      edges.push({ source: paper.id, target: `M_${method.replace(/\s+/g, '_')}`, weight: 1, type: 'uses_method' });
    }
    for (const dataset of (paper.datasets || [])) {
      edges.push({ source: paper.id, target: `D_${dataset.replace(/\s+/g, '_')}`, weight: 1, type: 'uses_dataset' });
    }
  }

  // Similarity edges (weight > 0.2)
  for (let i = 0; i < allPapers.length; i++) {
    for (let j = i + 1; j < allPapers.length; j++) {
      const sim = jaccardSimilarity(allPapers[i], allPapers[j]);
      if (sim > 0.2) {
        edges.push({ source: allPapers[i].id, target: allPapers[j].id, weight: sim, type: 'similarity' });
      }
    }
  }

  return { nodes, edges, clusters };
}
```

### 9. Detect Style

If user requested a style change, use that style.
Otherwise keep the style from the previous run.

### 10. Render HTML

Regenerate the HTML with all enhancements (Mode B: structured project directory).

### 11. Self-Review

Invoke review-agent to validate output.

### 12. Update State

Write updated state with merged papers, rebuilt matrices, rebuilt graph, and new summaries.

```javascript
const updatedState = {
  ...existingState,
  run_id: String(parseInt(existingState.run_id || '0') + 1),
  completed_at: new Date().toISOString(),
  search: { status: 'done', new_papers: newPaperIDs, total: allPapers.length },
  extraction: { status: 'done', papers: allPapers },
  summaries: { status: 'done', count: allPapers.filter(p => p.summary).length },
  matrices: rebuiltMatrices,
  graph: rebuiltGraph
};
```

## Output

- `output/ref-matrix/index.html` — Updated webpage (self-contained)
- `output/ref-matrix/css/style.css` — Styles
- `output/ref-matrix/js/*.js` — JavaScript modules
- `output/ref-matrix/data/matrix-data.json` — Updated data
- `output/ref-matrix/pipeline-state.json` — Updated state
- `output/ref-matrix/serve.bat` / `serve.sh` — Local server launcher

## Error Handling

| Scenario | Action |
|----------|--------|
| No existing pipeline-state.json | Report error, suggest full-pipeline instead |
| All new papers are duplicates | Report "no new papers found", keep existing state |
| Matrix rebuild fails | Fall back to existing matrices + empty new rows |
| Style change requested | Re-render with new style, keep all data |
