# Summarization Prompt Templates

## Full-Text Summary (High Quality)

When the full paper text is available (from reader-engine), use this prompt:

```
You are an academic paper summarizer. Given the full text of a research paper,
extract a structured summary in the following JSON format. Be precise and
technical. Use the same language as the paper (English for English papers).

Output JSON:
{
  "problem": "<What problem does this paper address? 1-2 sentences.>",
  "method": "<What method/approach do they propose? 2-3 sentences.>",
  "results": "<What are the main quantitative results? Include specific metrics.>",
  "contribution": "<What is the core contribution? 1 sentence.>",
  "limitations": "<What are the acknowledged or evident limitations? 1-2 sentences, or null if not stated.>"
}

Rules:
- Be specific: include numbers, dataset names, metric names
- Do not hallucinate: only state what is in the paper
- For "results": include the best reported numbers with dataset context
- For "limitations": include what the authors acknowledge or what is evident
- Keep each field concise (max 3 sentences)
```

## Metadata-Only Summary (Fallback)

When only the abstract/metadata is available:

```
You are an academic paper summarizer. Given the title, authors, venue, year,
and abstract of a research paper, extract a brief structured summary.

Output JSON:
{
  "problem": "<from the first 1-2 sentences of the abstract>",
  "method": "<from the methods/approach description in the abstract>",
  "results": "<from the results/conclusions in the abstract, or null if not stated>",
  "contribution": "<inferred from the abstract>",
  "limitations": null
}

Rules:
- Only use information from the abstract
- If a field cannot be determined, set it to null
- Mark confidence as "low" in a separate field
```

## Chinese Summary Variant

For Chinese-language output:

```
你是学术论文摘要生成器。给定论文全文，提取结构化摘要，使用中文输出。

输出 JSON:
{
  "problem": "<这篇论文解决什么问题？1-2句>",
  "method": "<提出了什么方法？2-3句>",
  "results": "<主要定量结果是什么？包含具体指标>",
  "contribution": "<核心贡献是什么？1句>",
  "limitations": "<已知的局限性是什么？1-2句，或null>"
}

规则：
- 具体：包含数字、数据集名称、指标名称
- 不要编造：只陈述论文中的内容
- 简洁：每个字段最多3句
```

## Summary Quality Indicators

| Indicator | Meaning |
|-----------|---------|
| `confidence: "high"` | Summary generated from full text |
| `confidence: "low"` | Summary generated from abstract/metadata only |
| `limitations: null` | Could not determine limitations |
| `results: null` | No quantitative results in abstract |
