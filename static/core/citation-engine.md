# Citation Engine — 引文生成引擎

## Overview

自包含的引文生成引擎。从论文元数据生成 BibTeX 和 RIS 格式的引文条目，
用于导出到文献管理软件（Zotero, EndNote, Mendeley 等）。

### 调用方式

```bash
# 使用 Python 脚本（推荐）
python scripts/generate_citations.py --input search-results.json --output references/

# 仅生成 BibTeX
python scripts/generate_citations.py --input search-results.json --output references/ --format bibtex
```

脚本自动处理：
- BibTeX 格式生成（含 DOI、arXiv ID、URL）
- RIS 格式生成（含摘要截断）
- 特殊字符转义
- 输出到 library.bib 和 library.ris

---

## BibTeX 生成

### 格式模板

```bibtex
@article{P001,
  author    = {Author1, First and Author2, Second},
  title     = {Paper Title Here},
  journal   = {Journal or Conference Name},
  year      = {2024},
  volume    = {12},
  number    = {3},
  pages     = {100--120},
  doi       = {10.1234/example.2024},
  publisher = {Publisher Name}
}
```

### 生成规则

```javascript
function generateBibTeX(paper) {
  const entryType = paper.venue?.includes('Conference') ? 'inproceedings' : 'article';
  const key = paper.id || generateKey(paper);

  const fields = [];
  fields.push(`  author    = {${formatAuthorsBibTeX(paper.authors)}}`);
  fields.push(`  title     = {${escapeBibTeX(paper.title)}}`);
  fields.push(`  year      = {${paper.year}}`);

  if (paper.venue) fields.push(`  journal   = {${escapeBibTeX(paper.venue)}}`);
  if (paper.doi) fields.push(`  doi       = {${paper.doi}}`);
  if (paper.volume) fields.push(`  volume    = {${paper.volume}}`);
  if (paper.number) fields.push(`  number    = {${paper.number}}`);
  if (paper.pages) fields.push(`  pages     = {${paper.pages}}`);

  return `@${entryType}{${key},\n${fields.join(',\n')}\n}`;
}

function formatAuthorsBibTeX(authors) {
  return authors.map(a => {
    const parts = a.split(' ');
    if (parts.length >= 2) {
      return `${parts.slice(-1)[0]}, ${parts.slice(0, -1).join(' ')}`;
    }
    return a;
  }).join(' and ');
}

function escapeBibTeX(str) {
  return str.replace(/[{}&%#_\\^~]/g, c => `\\${c}`);
}
```

### 特殊情况处理

| 场景 | 处理 |
|------|------|
| arXiv 预印本 | `entryType = 'misc'`，添加 `howpublished = {arXiv preprint arXiv:XXXX.XXXXX}` |
| 会议论文 | `entryType = 'inproceedings'`，添加 `booktitle` 字段 |
| 无作者 | 使用 `author = {Unknown}` |
| 无 DOI | 省略 doi 字段 |

---

## RIS 生成

### 格式模板

```
TY  - JOUR
AU  - Author1, First
AU  - Author2, Second
TI  - Paper Title Here
JO  - Journal or Conference Name
PY  - 2024
VL  - 12
IS  - 3
SP  - 100
EP  - 120
DO  - 10.1234/example.2024
ER  -
```

### 生成规则

```javascript
function generateRIS(paper) {
  const lines = [];
  const risType = paper.venue?.includes('Conference') ? 'CPAPER' : 'JOUR';

  lines.push(`TY  - ${risType}`);

  // 作者（每个作者一行）
  for (const author of paper.authors) {
    const parts = author.split(' ');
    if (parts.length >= 2) {
      lines.push(`AU  - ${parts.slice(-1)[0]}, ${parts.slice(0, -1).join(' ')}`);
    } else {
      lines.push(`AU  - ${author}`);
    }
  }

  lines.push(`TI  - ${paper.title}`);
  if (paper.venue) lines.push(`JO  - ${paper.venue}`);
  lines.push(`PY  - ${paper.year}`);
  if (paper.volume) lines.push(`VL  - ${paper.volume}`);
  if (paper.number) lines.push(`IS  - ${paper.number}`);
  if (paper.pages) {
    const [sp, ep] = paper.pages.split(/[-–]/);
    lines.push(`SP  - ${sp}`);
    if (ep) lines.push(`EP  - ${ep}`);
  }
  if (paper.doi) lines.push(`DO  - ${paper.doi}`);
  if (paper.abstract) lines.push(`AB  - ${paper.abstract}`);
  if (paper.pdf_url) lines.push(`UR  - ${paper.pdf_url}`);

  lines.push('ER  - ');
  lines.push('');

  return lines.join('\n');
}
```

### RIS 类型映射

| 论文类型 | RIS Type |
|----------|----------|
| 期刊论文 | `JOUR` |
| 会议论文 | `CPAPER` |
| 预印本 | `UNPB` |
| 书籍 | `BOOK` |
| 论文章节 | `CHAP` |

---

## 从 DOI 自动补全元数据

当仅有 DOI 时，可通过 CrossRef API 补全元数据：

```javascript
async function fetchMetadataFromDOI(doi) {
  const url = `https://api.crossref.org/works/${doi}`;
  const response = await fetch(url);
  const data = await response.json();
  const work = data.message;

  return {
    title: work.title?.[0] || '',
    authors: work.author?.map(a => `${a.given} ${a.family}`) || [],
    year: work.published?.['date-parts']?.[0]?.[0] || null,
    venue: work['container-title']?.[0] || '',
    volume: work.volume || null,
    number: work.issue || null,
    pages: work.page || null,
    doi: work.DOI,
    publisher: work.publisher || null
  };
}
```

---

## 输出文件

### library.bib

所有论文的 BibTeX 条目合并为一个文件：

```javascript
function generateBibFile(papers) {
  return papers
    .filter(p => p.doi || p.arxiv_id)  // 仅包含有标识符的论文
    .map(p => generateBibTeX(p))
    .join('\n\n');
}
```

### library.ris

所有论文的 RIS 条目合并为一个文件：

```javascript
function generateRISFile(papers) {
  return papers
    .filter(p => p.doi || p.arxiv_id)
    .map(p => generateRIS(p))
    .join('\n');
}
```

---

## 错误处理

| 场景 | 处理 |
|------|------|
| CrossRef API 超时 | 使用已有元数据生成，跳过补全 |
| 无 DOI 且无 arXiv ID | 跳过该论文（无法生成可靠的引文） |
| 作者名格式异常 | 原样输出，不进行格式转换 |
| 特殊字符未转义 | 使用 escapeBibTeX/escapeRIS 处理 |
