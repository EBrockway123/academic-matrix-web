# Search Engine — 文献搜索引擎

## Overview

自包含的多源学术文献搜索引擎。支持三种搜索方式，按优先级降级：
1. **Python 脚本**（推荐）— `scripts/academic_search.py`，直接调用 CrossRef + arXiv API，无需任何配置
2. **MCP 工具**（可选）— 如果用户配置了 MCP 服务，可直接调用
3. **WebSearch + WebFetch**（降级）— 通过网页搜索和抓取获取文献信息

---

## 搜索方式选择

```python
# 优先使用 Python 脚本（零配置，跨平台）
python scripts/academic_search.py --query "{query}" --max 30 --years 2020-2026
```

**选择逻辑：**

| 条件 | 使用方式 |
|------|----------|
| Python 可用（绝大多数环境） | `scripts/academic_search.py` |
| Python 不可用 + MCP 可用 | MCP 工具直接调用 |
| Python 不可用 + MCP 不可用 | WebSearch + WebFetch |

---

## Python 搜索脚本

### 调用方式

```bash
# 基本搜索
python scripts/academic_search.py --query "voice forgery detection" --max 30

# 指定年份范围
python scripts/academic_search.py --query "WavLM anti-spoofing" --max 20 --years 2020-2026

# 从 BibTeX 导入（补充已有文献）
python scripts/academic_search.py --query "contrastive learning" --bib existing.bib --max 50

# 输出到文件
python scripts/academic_search.py --query "deepfake detection" --max 30 --output results.json

# 详细日志
python scripts/academic_search.py --query "ASVspoof" --max 20 --verbose
```

### 输出格式

```json
{
  "meta": {
    "query": "voice forgery detection",
    "total": 30,
    "sources": ["arxiv", "crossref"],
    "searched_at": "2026-06-02T12:00:00",
    "year_range": "2020-2026"
  },
  "papers": [
    {
      "id": "P001",
      "title": "...",
      "authors": ["Author1", "Author2"],
      "year": 2024,
      "venue": "IEEE/ACM TASLP",
      "abstract": "...",
      "doi": "10.xxx/yyy",
      "arxiv_id": "2401.xxxxx",
      "pdf_url": "https://arxiv.org/pdf/...",
      "citations": 15,
      "source": "arxiv",
      "subjects": ["cs.SD", "eess.AS"]
    }
  ]
}
```

### 技术细节

- **CrossRef**: 期刊论文、会议论文、DOI 解析（无需 API key）
- **arXiv**: CS/AI/EE 预印本（无需 API key）
- **去重**: DOI 精确匹配 + 标题 Jaccard ≥ 0.80
- **排序**: 相关性 (0.5) + 时效性 (0.3) + 引用数 (0.2)
- **并发**: CrossRef 和 arXiv 并行查询
- **零依赖**: 仅使用 Python 标准库（urllib, json, xml）

### 从 Agent 调用

```javascript
// Step 2: Search Literature
const searchCmd = `python scripts/academic_search.py --query "${query}" --max 30 --years 2020-2026 --output ${outputDir}/search-results.json`;
await exec(searchCmd);
const results = JSON.parse(readFile(`${outputDir}/search-results.json`));
```

---

## MCP 工具清单（可选）

| 工具 | 来源 | 用途 | 限制 |
|------|------|------|------|
| `mcp__pubmed__search` | PubMed | 生物医学文献 | 最多 10000 条结果 |
| `mcp__pubmed__fetch_details` | PubMed | 获取摘要/MeSH | 每次最多 200 条 |
| `mcp__crossref__search_works` | CrossRef | 期刊论文/DOI | 每页最多 1000 条 |
| `mcp__arxiv__search` | arXiv | CS/AI 预印本 | 每次最多 100 条 |
| `mcp__semantic_scholar__search` | Semantic Scholar | 跨学科搜索 | 每次最多 100 条 |

---

## 搜索策略

### 查询构建

从关键词组生成 4-6 个查询组，每组覆盖一个研究维度：

```
Group 1 (Core): "{核心主题}" OR "{同义词1}" OR "{同义词2}"
Group 2 (Methods): "{方法1} {领域}" OR "{方法2} {领域}"
Group 3 (Datasets): "{数据集1}" OR "{数据集2}"
Group 4 (Domain): "{应用域1}" OR "{应用域2}"
Group 5 (Technique): "{技术1}" OR "{技术2}"  (可选)
Group 6 (Related): "{相关方法1}" OR "{相关方法2}"  (可选)
```

**规则：**
- 每组最多 3-4 个检索词（避免零结果）
- 优先使用英文关键词（学术数据库覆盖率更高）
- 中文关键词可作为补充（用于 Semantic Scholar）

### 多源并行执行

```
并行执行:
  ├── arXiv: 所有查询组（CS/AI 领域首选）
  ├── Semantic Scholar: 所有查询组（引用图谱、相关性排序）
  ├── CrossRef: 所有查询组（DOI、期刊论文）
  └── PubMed: 查询组 1, 3（生物医学领域）
```

每个源独立执行，某源失败不影响其他源。

### 源选择指南

| 研究领域 | 主源 | 辅源 |
|----------|------|------|
| CS/AI/ML | arXiv | Semantic Scholar, CrossRef |
| 生物医学 | PubMed | CrossRef, Semantic Scholar |
| 通用工程 | CrossRef | Semantic Scholar, arXiv |
| 跨学科 | Semantic Scholar | CrossRef, arXiv |

---

## 去重算法

### 主去重：DOI 匹配

```javascript
function dedupByDOI(results) {
  const seen = new Map();
  for (const paper of results) {
    if (paper.doi) {
      const key = paper.doi.toLowerCase();
      if (!seen.has(key)) seen.set(key, paper);
    }
  }
  return Array.from(seen.values());
}
```

### 辅去重：标题+作者 Jaccard

当 DOI 不可用时，使用标题和第一作者的 Jaccard 相似度：

```javascript
function jaccardSimilarity(a, b) {
  const setA = new Set(a.toLowerCase().split(/\s+/));
  const setB = new Set(b.toLowerCase().split(/\s+/));
  const intersection = new Set([...setA].filter(x => setB.has(x)));
  const union = new Set([...setA, ...setB]);
  return intersection.size / union.size;
}

// 阈值: ≥ 0.85 判定为重复
function dedupByTitleAuthor(results) {
  const unique = [];
  for (const paper of results) {
    const isDup = unique.some(u =>
      jaccardSimilarity(paper.title, u.title) >= 0.85 &&
      (paper.authors[0] || '').toLowerCase() === (u.authors[0] || '').toLowerCase()
    );
    if (!isDup) unique.push(paper);
  }
  return unique;
}
```

---

## 相关性排序

```javascript
function rankPapers(papers, keywords) {
  return papers.map(p => ({
    ...p,
    relevance: computeRelevance(p, keywords)
  })).sort((a, b) => b.relevance - a.relevance);
}

function computeRelevance(paper, keywords) {
  const keywordScore = matchKeywords(paper, keywords);  // 0-1
  const recencyScore = computeRecency(paper.year);       // 0-1
  const citationScore = normalizeCitations(paper.citations); // 0-1

  return 0.5 * keywordScore + 0.3 * recencyScore + 0.2 * citationScore;
}

function computeRecency(year) {
  const currentYear = new Date().getFullYear();
  return Math.max(0, 1 - (currentYear - year) / 10);
}

function normalizeCitations(count) {
  return Math.min(1, count / 100);
}
```

**目标：** 25-40 篇去重后的论文。

---

## 数据标准化

所有源的结果统一为以下格式：

```json
{
  "id": "P001",
  "title": "<title>",
  "authors": ["<author1>", "<author2>"],
  "year": 2024,
  "venue": "<journal/conference>",
  "abstract": "<abstract text>",
  "doi": "<doi or null>",
  "arxiv_id": "<arxiv id or null>",
  "pdf_url": "<pdf url or null>",
  "citations": 0,
  "source": "arxiv | crossref | pubmed | semantic_scholar"
}
```

---

## 错误处理

| 场景 | 处理 |
|------|------|
| 单个源 API 超时 | 记录失败，继续其他源 |
| 单个源返回 0 结果 | 放宽查询词，重试一次 |
| 所有 MCP 工具不可用 | 降级到 WebSearch 方案 |
| 所有源返回 0 结果 | 报告错误，建议用户修改关键词 |
| API 速率限制 | 等待后重试（指数退避，max 3 次） |
| 结果 < 10 篇 | 自动扩展同义词查询 |

---

## 降级方案 1：WebSearch + WebFetch

当 MCP 工具不可用时，使用内置的 WebSearch 和 WebFetch 工具：

```javascript
async function searchViaWebSearch(query, maxResults = 20) {
  const results = [];

  // 1. 使用 WebSearch 搜索学术数据库
  const searchQueries = [
    `site:arxiv.org ${query}`,
    `site:scholar.google.com ${query}`,
    `site:semanticscholar.org ${query}`
  ];

  for (const sq of searchQueries) {
    const webResults = await WebSearch(sq);
    for (const result of webResults) {
      // 解析搜索结果，提取论文信息
      const paper = await parseSearchResult(result);
      if (paper) results.push(paper);
    }
  }

  // 2. 使用 WebFetch 抓取详情页
  for (const paper of results.slice(0, maxResults)) {
    if (paper.url) {
      const details = await WebFetch(paper.url, "Extract paper title, authors, abstract, year, DOI");
      Object.assign(paper, details);
    }
  }

  return dedupByTitleAuthor(results);
}
```

**WebSearch 查询模板：**
```
"voice forgery detection" site:arxiv.org 2020..2026
"WavLM anti-spoofing" filetype:pdf
"ASVspoof benchmark" site:semanticscholar.org
```

---

## 降级方案 2：BibTeX 导入

当用户提供了 `.bib` 文件时，直接导入已有文献：

```javascript
async function importFromBibTeX(bibContent) {
  const papers = [];
  const entries = parseBibTeX(bibContent);

  for (const entry of entries) {
    papers.push({
      id: generateID(entry),
      title: entry.title || '',
      authors: entry.author ? entry.author.split(' and ') : [],
      year: parseInt(entry.year) || null,
      venue: entry.journal || entry.booktitle || '',
      abstract: entry.abstract || '',
      doi: entry.doi || null,
      arxiv_id: extractArxivID(entry.url || entry.eprint || ''),
      pdf_url: entry.url || null,
      citations: 0,
      source: 'bibtex_import'
    });
  }

  return papers;
}
```

**使用场景：**
- 用户说"我有一个 bib 文件" → 读取文件，导入文献
- 作为搜索的补充：先搜索新文献，再与已有 bib 合并去重
- 搜索失败时的最终降级：使用用户提供的已有文献

---

## 与旧 skill 的映射

| 旧调用 | 新调用 |
|--------|--------|
| `nature-academic-search` workflow `multi-source-search` | 直接使用本引擎的搜索策略 |
| `nature-academic-search` 的去重逻辑 | 本引擎的 `dedupByDOI` + `dedupByTitleAuthor` |
| `nature-academic-search` 的排序逻辑 | 本引擎的 `rankPapers` |
