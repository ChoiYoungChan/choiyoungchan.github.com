---
layout: single
lang: en
locale: en-US
title: "LLM context windows and token budgets: optimize long conversations and document inputs"
excerpt: "Distinguish token counts from context limits and prioritize relevant documents within a practical Python token budget."
description: "Distinguish token counts from context limits and prioritize relevant documents within a practical Python token budget."
permalink: /en/ai/llm-context-window-token-budget/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Why longer conversations grow model inputs

In AI workflow automation, multiple conversation turns can increase the amount of input processed. Conversation history, supporting documents, tool schemas and retrieved evidence all contribute. Effective management requires distinguishing the context window from individual tokens.

## Context windows and tokens

Tokens are the units in which models process text. A word may be one token or several; character, word and token counts are different. The context window is the amount of information that can be processed in one request, expressed in tokens. Models may impose separate input, output and reasoning-token limits. Repeatedly sending the same document can increase input processing, with actual cost depending on pricing and cache behavior.

## Budgeting context

An illustrative application budget of 6,000 tokens:

| Component | Tokens |
| --- | ---: |
| Fixed instructions | 500 |
| Current request | 300 |
| Important work history | 700 |
| Retrieved documents | 2,500 |
| Output reserve | 1,500 |
| Buffer | 500 |

The application-set budget differs from the model's actual context limit. Reserve core instructions and current request first, then allocate remaining capacity to relevant sources.

## Python selection example

Assume accurate token counts have already been computed. In production, measure them using the correct tokenizer.

```python
documents = [
    {"id": "A", "tokens": 800, "relevance": 0.95},
    {"id": "B", "tokens": 1700, "relevance": 0.90},
    {"id": "C", "tokens": 900, "relevance": 0.80},
    {"id": "D", "tokens": 400, "relevance": 0.60},
]

def select_documents(items, limit):
    selected = []
    used = 0
    for item in sorted(
        items, key=lambda x: x["relevance"], reverse=True
    ):
        if used + item["tokens"] <= limit:
            selected.append(item["id"])
            used += item["tokens"]
    return selected, used

selected, used = select_documents(documents, 2500)
print("Selected:", selected)
print("Used:", used)
```

Expected:

```text
Selected: ['A', 'B']
Used: 2500
```

The greedy algorithm prioritizes higher relevance and includes A and B, totaling the 2,500-token budget. A single long high-ranked document may prevent a superior combination, so consider smaller chunks, re-ranking, or knapsack optimization. Relevance score alone is not additive evidence quality; diversify sources when possible.

## Measure tokens

```bash
pip install tiktoken
```

```python
import tiktoken

encoding = tiktoken.get_encoding("cl100k_base")
text = "Here are today's contract review results."
print(len(encoding.encode(text)))
```

Use the encoding that matches the deployed model. Message framing and tool definitions add overhead, so the API-reported count may differ from a raw string count.

## Preserve long-running context efficiently

- Do not drop unchanged task objectives and essential constraints.
- Store completed outcomes and reference IDs rather than full logs.
- Retrieve only relevant portions of long documents at each turn.
- Summarize relevant execution results or store them externally for retrieval.
- Reserve enough space for model output.

Summaries can omit exceptions, exact numbers and conditions. Preserve access to original documents and verified results. Optimization means removing redundant inputs while retaining information needed for correctness, not minimizing tokens at all costs.

## References
- [OpenAI API: Conversation state](https://developers.openai.com/api/docs/guides/conversation-state)
- [OpenAI tiktoken](https://github.com/openai/tiktoken)
- [RAG chunking and source attribution](/ai/rag-chunking-source-attribution/)
