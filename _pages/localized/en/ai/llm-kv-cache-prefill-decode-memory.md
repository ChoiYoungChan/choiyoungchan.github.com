---
layout: single
lang: en
locale: en-US
title: "KV cache memory estimation: inference costs in prefill and decode"
excerpt: "Calculate key/value cache memory, compare GQA head counts and design inference benchmarks."
description: "Calculate key/value cache memory, compare GQA head counts and design inference benchmarks."
permalink: /en/ai/llm-kv-cache-prefill-decode-memory/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 01:01:13 +0900
last_modified_at: 2027-01-01 12:30:20 +0900
---

## Why does GPU memory grow as generated tokens accumulate?

Autoregressive language models generate a new token from previous tokens. Reprocessing the whole sequence would repeatedly compute attention keys and values for earlier tokens. KV caching retains each layer's keys and values and reuses them for new positions.

During prefill, multiple prompt positions can be processed in parallel; during decode, each new token depends on previous tokens.

## 1. Estimate cache memory

For L layers, batch B, cached sequence S, H_kv key/value heads, head dimension D and b bytes per element:

```text
M = 2 × L × B × S × H_kv × D × b bytes
```

The factor of two accounts for both K and V. In grouped-query attention (GQA), the query head count differs from the KV head count, so use the actual KV head count.

```python
def kv_cache_gib(layers, batch, seq, kv_heads, head_dim, bytes_per):
    return (2 * layers * batch * seq * kv_heads
            * head_dim * bytes_per) / 1024**3

# Example: 32 layers, FP16 cache, 4096 tokens
print(kv_cache_gib(32, 1, 4096, 8, 128, 2))
# 0.5 GiB
print(kv_cache_gib(32, 1, 4096, 32, 128, 2))
# 2.0 GiB
```

Even with the same number of query heads, KV head count substantially affects cache size. Actual memory also includes model weights, temporary computation buffers, alignment, cache metadata and GPU allocator overhead.

## 2. Compare computation

For basic attention, prefill computes token pairs over length S, so attention cost per head scales roughly as O(S²D). A single new query compares with S cached keys, so decode attention per head is O(SD). Reusing K and V also avoids recomputing earlier projections. Total FLOPs depend on feed-forward layers, projections and architecture.

Caching does not make decode independent of sequence length: attention and memory bandwidth to read cached data may still grow.

## 3. A practical benchmark

- Fix model, dtype and GPU environment.
- Measure time to first token (TTFT), decode tokens/s and peak memory at prompt lengths 512, 2048 and 4096.
- Compare a batch of one with multiple concurrent requests.
- Keep generation length constant and warm up every condition.

For repeated prompts, test whether prefix caching can reuse initial computation. Shared caches across users also need access control and data isolation.

## 4. Caveats

Cache quantization, sliding-window attention and paged caching address different costs. Changes to token retention or precision can affect model quality and require evaluation.

Distinguish GiB from GB. Consider context limits, simultaneous requests and generation length together; compare estimates with memory measurements from the actual inference server.

## References

- [Vaswani et al., Attention Is All You Need (2017)](https://arxiv.org/abs/1706.03762)
- [Ainslie et al., GQA: Training Generalized Multi-Query Transformer Models (2023)](https://arxiv.org/abs/2305.13245)
- [Kwon et al., Efficient Memory Management for LLM Serving with PagedAttention (2023)](https://arxiv.org/abs/2309.06180)
