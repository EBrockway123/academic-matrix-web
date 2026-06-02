# Download Engine — PDF 下载引擎

## Overview

自包含的批量 PDF 下载引擎。通过多种来源尝试获取论文 PDF，支持并发下载、
进度跟踪、自动重试和验证。

### 调用方式

```bash
# 使用 Python 脚本（推荐）
python scripts/download_pdfs.py --input search-results.json --output references/ --max-concurrent 5 --verbose
```

脚本自动处理：
- arXiv → 直接 PDF URL → CrossRef DOI → Unpaywall 回退链
- PDF 验证（magic bytes、大小检查）
- 并发下载（默认 5 线程）
- 进度跟踪（download-state.json）
- 跳过已下载文件

---

## 下载源回退链

按优先级依次尝试，直到成功：

```
1. arXiv PDF      — 直接 URL: https://arxiv.org/pdf/{arxiv_id}.pdf
2. CrossRef       — 从 DOI 解析 full-text link
3. Unpaywall      — https://api.unpaywall.org/v2/{doi}?email=...
4. Semantic Scholar — 从 paper ID 获取 openAccessPdf 字段
5. 通用回退       — 构造 publisher landing page URL（仅作最后手段）
```

---

## 并发下载策略

```javascript
const MAX_CONCURRENT = 5;
const MAX_RETRIES = 2;
const TIMEOUT_MS = 30000;  // 30秒超时

async function batchDownload(papers, outputDir) {
  const queue = [...papers];
  const results = { success: [], failed: [] };
  const active = new Set();

  while (queue.length > 0 || active.size > 0) {
    while (active.size < MAX_CONCURRENT && queue.length > 0) {
      const paper = queue.shift();
      const task = downloadOne(paper, outputDir)
        .then(path => { results.success.push({ id: paper.id, path }); })
        .catch(err => { results.failed.push({ id: paper.id, error: err.message }); })
        .finally(() => active.delete(task));
      active.add(task);
    }
    if (active.size > 0) await Promise.race(active);
  }

  return results;
}
```

---

## 单篇下载流程

```javascript
async function downloadOne(paper, outputDir) {
  const sources = buildSourceChain(paper);

  for (const source of sources) {
    for (let retry = 0; retry <= MAX_RETRIES; retry++) {
      try {
        const response = await fetchWithTimeout(source.url, TIMEOUT_MS);
        if (!response.ok) continue;

        const buffer = await response.arrayBuffer();
        const path = `${outputDir}/${paper.id}.pdf`;

        // 验证 PDF
        if (!validatePDF(buffer)) continue;

        await writeFile(path, buffer);
        return path;
      } catch (err) {
        if (retry === MAX_RETRIES) continue;  // 尝试下一个源
        await sleep(Math.pow(2, retry) * 1000);  // 指数退避
      }
    }
  }

  throw new Error(`All sources failed for ${paper.id}`);
}
```

### 源链构建

```javascript
function buildSourceChain(paper) {
  const sources = [];

  // 1. arXiv（最可靠）
  if (paper.arxiv_id) {
    sources.push({
      name: 'arxiv',
      url: `https://arxiv.org/pdf/${paper.arxiv_id}.pdf`
    });
  }

  // 2. CrossRef（通过 DOI 解析）
  if (paper.doi) {
    sources.push({
      name: 'crossref',
      url: `https://api.crossref.org/works/${paper.doi}`
      // 从 response.link 中提取 PDF URL
    });
  }

  // 3. Unpaywall（开放获取）
  if (paper.doi) {
    sources.push({
      name: 'unpaywall',
      url: `https://api.unpaywall.org/v2/${paper.doi}?email=user@example.com`
      // 从 response.best_oa_location.url_for_pdf 获取
    });
  }

  // 4. Semantic Scholar
  if (paper.s2_id) {
    sources.push({
      name: 'semantic_scholar',
      url: `https://api.semanticscholar.org/graph/v1/paper/${paper.s2_id}?fields=openAccessPdf`
    });
  }

  // 5. 直接 PDF URL（如果搜索结果已提供）
  if (paper.pdf_url) {
    sources.push({
      name: 'direct',
      url: paper.pdf_url
    });
  }

  return sources;
}
```

---

## PDF 验证

```javascript
function validatePDF(buffer) {
  // 1. Magic bytes 检查
  const header = new Uint8Array(buffer.slice(0, 5));
  const isPDF = header[0] === 0x25 &&  // %
                header[1] === 0x50 &&  // P
                header[2] === 0x44 &&  // D
                header[3] === 0x46 &&  // F
                header[4] === 0x2D;    // -
  if (!isPDF) return false;

  // 2. 文件大小检查
  if (buffer.byteLength < 10240) return false;  // < 10KB 可能是错误页面

  // 3. 上限检查
  if (buffer.byteLength > 52428800) return false;  // > 50MB 异常

  return true;
}
```

---

## 进度跟踪

```json
// download-state.json
{
  "started_at": "2026-06-02T10:00:00Z",
  "total": 30,
  "completed": 25,
  "failed": 5,
  "papers": {
    "P001": { "status": "success", "path": "references/P001.pdf", "source": "arxiv" },
    "P002": { "status": "failed", "error": "All sources failed", "attempts": 5 }
  }
}
```

---

## 错误处理

| 场景 | 处理 |
|------|------|
| 单篇所有源失败 | 记录失败，继续下一篇 |
| 网络超时 | 指数退避重试（max 2 次） |
| PDF 验证失败 | 尝试下一个源 |
| 所有下载失败 | 降级为元数据模式（仅使用搜索结果的摘要） |
| 并发连接过多 | 限制为 MAX_CONCURRENT = 5 |
| 速率限制 (429) | 等待 Retry-After 头指定的时间 |

---

## 降级策略

当下载全部失败时：

1. 使用搜索结果中的 `abstract` 作为论文内容
2. 标记所有论文的 `confidence: "low"`
3. 继续执行后续的矩阵和图谱构建
4. 在最终报告中注明"基于元数据生成，未经全文验证"
