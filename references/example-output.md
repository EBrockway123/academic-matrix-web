# Example Output

## Worked Example: 5×5 Method-Dataset Correlation Matrix

This document shows what the final HTML output looks like for a small 5×5 matrix
of detection methods across datasets.

### Input Data (Simplified)

```json
{
  "meta": {
    "title": "语音伪造检测方法-数据集关联矩阵",
    "subtitle": "Multi-task Voice Forgery Detection — Reference Analysis",
    "generated_at": "2026-05-31T14:30:00Z",
    "paper_count": 5,
    "sources": ["CrossRef", "PubMed", "arXiv"]
  },
  "papers": [
    {
      "id": "P001",
      "title": "WavLM-based Multi-task Anti-spoofing with Attack Classification",
      "authors": ["Zhang W.", "Li X.", "Chen Y."],
      "venue": "ICASSP",
      "year": 2024,
      "abstract_short": "We propose a multi-task framework using WavLM as shared encoder for joint spoofing detection and attack type classification...",
      "eer": 0.83,
      "accuracy": 99.1,
      "methods": ["WavLM"],
      "datasets": ["ASVspoof2019", "ASVspoof2021"],
      "attack_types": ["binary", "TTS", "VC", "A07", "A08", "A09"],
      "correlation_score": 0.95
    },
    {
      "id": "P002",
      "title": "ECAPA-TDNN with Gradient Surgery for Spoofing Detection",
      "authors": ["Wang H.", "Liu M."],
      "venue": "Interspeech",
      "year": 2023,
      "abstract_short": "We apply gradient surgery techniques to ECAPA-TDNN for multi-task audio deepfake detection...",
      "eer": 1.20,
      "accuracy": 98.5,
      "methods": ["ECAPA-TDNN"],
      "datasets": ["ASVspoof2019", "WaveFake"],
      "attack_types": ["binary", "TTS", "VC"],
      "correlation_score": 0.82
    },
    {
      "id": "P003",
      "title": "AASIST2: Improved Graph Attention for Audio Anti-spoofing",
      "authors": ["Jung J.", "Heo H."],
      "venue": "IEEE S&P",
      "year": 2024,
      "abstract_short": "We extend AASIST with hierarchical graph attention and multi-scale temporal modeling...",
      "eer": 0.75,
      "accuracy": 99.3,
      "methods": ["AASIST"],
      "datasets": ["ASVspoof2019", "ASVspoof2021", "MLAAD"],
      "attack_types": ["binary"],
      "correlation_score": 0.78
    },
    {
      "id": "P004",
      "title": "wav2vec 2.0 Contrastive Pre-training for Deepfake Audio",
      "authors": ["Kim S.", "Park J."],
      "venue": "NeurIPS",
      "year": 2023,
      "abstract_short": "We leverage wav2vec 2.0 with contrastive learning for robust audio deepfake detection...",
      "eer": 1.05,
      "accuracy": 98.8,
      "methods": ["wav2vec2"],
      "datasets": ["ASVspoof2019", "CodecFake"],
      "attack_types": ["binary", "TTS"],
      "correlation_score": 0.75
    },
    {
      "id": "P005",
      "title": "Multi-lingual Anti-spoofing with Curriculum Learning",
      "authors": ["Li Q.", "Zhao R."],
      "venue": "ASRU",
      "year": 2024,
      "abstract_short": "We propose curriculum learning for multi-lingual audio anti-spoofing across diverse datasets...",
      "eer": 1.50,
      "accuracy": 97.9,
      "methods": ["WavLM", "ECAPA-TDNN"],
      "datasets": ["ASVspoof2019", "MLAAD", "WaveFake", "CFAD"],
      "attack_types": ["binary", "TTS", "VC"],
      "correlation_score": 0.88
    }
  ],
  "methods": ["WavLM", "wav2vec2", "ECAPA-TDNN", "AASIST"],
  "datasets": ["ASVspoof2019", "ASVspoof2021", "WaveFake", "MLAAD", "CodecFake", "CFAD"],
  "attack_types": ["binary", "TTS", "VC"],
  "matrices": {
    "paper_method": {
      "rows": ["P001", "P002", "P003", "P004", "P005"],
      "cols": ["WavLM", "wav2vec2", "ECAPA-TDNN", "AASIST"],
      "values": [
        [1, 0, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1],
        [0, 1, 0, 0],
        [1, 0, 1, 0]
      ]
    },
    "paper_dataset": {
      "rows": ["P001", "P002", "P003", "P004", "P005"],
      "cols": ["ASVspoof2019", "ASVspoof2021", "WaveFake", "MLAAD", "CodecFake", "CFAD"],
      "values": [
        [1, 1, 0, 0, 0, 0],
        [1, 0, 1, 0, 0, 0],
        [1, 1, 0, 1, 0, 0],
        [1, 0, 0, 0, 1, 0],
        [1, 0, 1, 1, 0, 1]
      ]
    },
    "paper_similarity": {
      "rows": ["P001", "P002", "P003", "P004", "P005"],
      "cols": ["P001", "P002", "P003", "P004", "P005"],
      "values": [
        [1.0, 0.33, 0.33, 0.33, 0.50],
        [0.33, 1.0, 0.20, 0.20, 0.40],
        [0.33, 0.20, 1.0, 0.20, 0.40],
        [0.33, 0.20, 0.20, 1.0, 0.20],
        [0.50, 0.40, 0.40, 0.20, 1.0]
      ]
    }
  }
}
```

### Expected Visual Output

The rendered page should look approximately like this (ASCII mockup):

```
┌──────────────────────────────────────────────────────────────────────┐
│                                                                      │
│   ████ 语音伪造检测方法-数据集关联矩阵 ████                          │
│   Multi-task Voice Forgery Detection — Reference Analysis            │
│   [5 papers] [4 methods] [6 datasets] [2026-05-31]                  │
│                                                                      │
├──────────────────────────────────────────────────────────────────────┤
│  [全部] [按方法] [按数据集] [按攻击类型]     [🔍 搜索论文...]       │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│   论文-方法关联矩阵                                                    │
│   0 (none) ████████████████████████████ 1 (max)                      │
│                                                                      │
│           WavLM  wav2vec2  ECAPA-TDNN  AASIST                       │
│   P001    ██░░   ░░░░      ░░░░        ░░░░                         │
│   P002    ░░░░   ░░░░      ██░░        ░░░░                         │
│   P003    ░░░░   ░░░░      ░░░░        ██░░                         │
│   P004    ░░░░   ██░░      ░░░░        ░░░░                         │
│   P005    ██░░   ░░░░      ██░░        ░░░░                         │
│                                                                      │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│   论文列表 (5)                          排序: [年份 ▼]              │
│                                                                      │
│   ┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐    │
│   │ P001             │ │ P002             │ │ P003             │    │
│   │ WavLM-based...   │ │ ECAPA-TDNN...    │ │ AASIST2...       │    │
│   │ ICASSP 2024      │ │ Interspeech 2023 │ │ IEEE S&P 2024    │    │
│   │ EER: 0.83%       │ │ EER: 1.20%       │ │ EER: 0.75%       │    │
│   │ [WavLM] [ASV..]  │ │ [ECAPA] [Wave..] │ │ [AASIST] [MLA..] │    │
│   │ 关联度: 0.95     │ │ 关联度: 0.82     │ │ 关联度: 0.78     │    │
│   └──────────────────┘ └──────────────────┘ └──────────────────┘    │
│                                                                      │
│   ┌──────────────────┐ ┌──────────────────┐                         │
│   │ P004             │ │ P005             │                         │
│   │ wav2vec 2.0...   │ │ Multi-lingual... │                         │
│   │ NeurIPS 2023     │ │ ASRU 2024        │                         │
│   │ EER: 1.05%       │ │ EER: 1.50%       │                         │
│   │ [wav2vec2] [Co..]│ │ [WavLM] [ECAPA..]│                         │
│   │ 关联度: 0.75     │ │ 关联度: 0.88     │                         │
│   └──────────────────┘ └──────────────────┘                         │
│                                                                      │
├──────────────────────────────────────────────────────────────────────┤
│   Generated by ref-matrix-agent | Sources: CrossRef, PubMed, arXiv  │
│   2026-05-31T14:30:00Z                                              │
└──────────────────────────────────────────────────────────────────────┘
```
