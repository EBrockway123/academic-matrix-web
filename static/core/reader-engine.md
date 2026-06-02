# Reader Engine — 论文阅读提取引擎

## Overview

自包含的论文内容提取引擎。从 PDF 或元数据中提取结构化信息（方法、数据集、
关键概念、性能指标），并生成结构化摘要。

---

## 提取流程

```
PDF 可用？
  ├── YES → 全文提取（confidence: "high"）
  │         1. 提取文本内容
  │         2. 识别章节结构
  │         3. 提取结构化字段
  │         4. 生成结构化摘要
  │
  └── NO  → 元数据降级（confidence: "low"）
            1. 使用搜索结果的 abstract
            2. 从标题/摘要推断字段
            3. 生成低置信度摘要
```

---

## 全文提取

### 文本提取方法

对于 PDF 文件，使用以下方法提取文本：

1. **首选：** 使用 `@anthropic-ai/claude-code` 的文件读取能力直接解析 PDF
2. **备选：** 使用 MCP 工具或命令行工具（如 `pdftotext`）提取文本

### 章节识别

大多数学术论文遵循以下结构：

```
Abstract / 摘要
1. Introduction / 引言
2. Related Work / 相关工作
3. Method / 方法 / Approach
4. Experiments / 实验
5. Results / 结果
6. Discussion / 讨论
7. Conclusion / 结论
References / 参考文献
```

**识别策略：**
- 搜索编号标题模式：`^\d+[\.\s]+[A-Z]`
- 搜索关键词标题：`Abstract`, `Introduction`, `Method`, `Experiment`, `Result`, `Conclusion`
- 中文标题：`摘要`, `引言`, `方法`, `实验`, `结果`, `结论`

### 结构化字段提取

从全文中提取以下字段：

| 字段 | 提取位置 | 提取规则 |
|------|----------|----------|
| `methods` | Method 章节 + Abstract | 命名的模型/算法/架构（如 WavLM, BEATs, LoRA） |
| `datasets` | Experiments 章节 | 命名的数据集（如 ASVspoof 2019, LibriSpeech） |
| `key_concepts` | 全文 | 核心技术概念（如 contrastive learning, domain adaptation） |
| `metrics` | Results 章节 | 评估指标及数值（如 EER: 0.83%, Accuracy: 99.2%） |
| `year` | 元数据或 Abstract | 发表年份 |
| `venue` | 元数据 | 期刊/会议名称 |

### 提取 Prompt 模板

```
从以下论文文本中提取结构化信息。仅提取论文中明确提到的内容，不要推断或编造。

输出 JSON 格式：
{
  "methods": ["模型/算法/架构名称"],
  "datasets": ["数据集名称"],
  "key_concepts": ["核心技术概念"],
  "metrics": {"指标名": "数值"},
  "year": 年份,
  "venue": "期刊/会议"
}

论文文本：
{extracted_text}
```

---

## 元数据降级提取

当 PDF 不可用时，从搜索结果的元数据中提取：

```javascript
function extractFromMetadata(paper) {
  return {
    methods: extractMethodsFromAbstract(paper.abstract),
    datasets: extractDatasetsFromAbstract(paper.abstract),
    key_concepts: extractConceptsFromTitle(paper.title),
    metrics: {},
    year: paper.year,
    venue: paper.venue,
    confidence: "low"
  };
}
```

**降级规则：**
- 仅从标题和摘要中提取
- `metrics` 通常为空（摘要中很少包含完整数值）
- `confidence` 标记为 `"low"`

---

## 结构化摘要生成

### 全文摘要（confidence: "high"）

```
基于以下论文全文内容，生成结构化摘要。使用论文的语言（中文论文用中文，英文论文用英文）。

输出 JSON：
{
  "problem": "这篇论文解决什么问题？",
  "method": "提出什么方法？核心技术是什么？",
  "results": "在哪些基准上取得什么结果？给出具体数值。",
  "contribution": "核心创新点是什么？",
  "limitations": "有什么局限性？如果没有明确提到，写 null。",
  "confidence": "high"
}

论文内容：
{full_text}
```

### 元数据摘要（confidence: "low"）

```
基于以下论文标题和摘要，生成简要结构化摘要。由于仅有元数据，请标注 confidence: "low"。

输出 JSON：
{
  "problem": "从摘要前两句推断研究问题",
  "method": "从摘要推断方法",
  "results": "从摘要推断结果（可能不完整）",
  "contribution": "推断核心贡献",
  "limitations": null,
  "confidence": "low"
}

标题：{title}
摘要：{abstract}
```

---

## 输出格式

### 提取结果（extracted.json）

```json
{
  "paper_id": "P001",
  "extracted_at": "2026-06-02T10:30:00Z",
  "extraction_source": "full_text_llm | metadata_llm",
  "methods": ["WavLM", "LoRA", "cross-attention"],
  "method_roles": {"WavLM": "use", "LoRA": "use", "BERT": "mention"},
  "datasets": ["ASVspoof 2019", "ASVspoof 2021"],
  "key_concepts": ["contrastive learning", "domain adaptation"],
  "metrics": {
    "EER": "0.83%",
    "minDCF": "0.0214"
  },
  "year": 2024,
  "venue": "IEEE/ACM TASLP",
  "summary": {
    "problem": "...",
    "method": "...",
    "results": "...",
    "contribution": "...",
    "limitations": "...",
    "confidence": "high"
  }
}
```

### Confidence vs Extraction Source

**Important:** `confidence` and `extraction_source` are independent dimensions:

| extraction_source | Meaning | Typical confidence |
|-------------------|---------|-------------------|
| `full_text_llm` | LLM extracted from full PDF text | high (but LLM may hallucinate metrics) |
| `metadata_llm` | LLM extracted from title + abstract only | low (limited information) |

`confidence` reflects the **completeness** of the extraction, not its accuracy.
Even `full_text_llm` extractions should be treated as "probably correct" rather
than "verified" — LLMs can misinterpret tables, confuse similar methods, or
hallucinate specific numbers.

### Method Roles (3-level encoding)

The `method_roles` field distinguishes how a paper relates to each method:

| Role | Meaning | Matrix value |
|------|---------|-------------|
| `use` | Paper uses this method as core approach | 2 |
| `propose` | Paper proposes this method | 2 |
| `mention` | Paper mentions in Related Work or compares as baseline | 1 |
| (absent) | No relation | 0 |

---

## 错误处理

| 场景 | 处理 |
|------|------|
| PDF 文本提取失败（扫描件） | 降级为元数据模式 |
| PDF 密码保护 | 降级为元数据模式 |
| LLM 提取返回无效 JSON | 重试一次，仍失败则使用原始摘要 |
| 提取字段为空 | 保留空数组/null，不编造内容 |
| 全文过长（> 50 页） | 仅提取前 20 页（Abstract 到 Conclusion） |

---

## 引用的参考文件

- `references/summarization-prompts.md` — 更详细的 prompt 模板（英文/中文/元数据模式）
