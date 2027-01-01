---
layout: single
lang: en
locale: en-US
title: "Cosine similarity vs dot product in embedding search: why rankings differ"
excerpt: "Understand the influence of vector magnitude on dot product and cosine similarity with runnable Python examples."
description: "Understand the influence of vector magnitude on dot product and cosine similarity with runnable Python examples."
permalink: /en/ai/embedding-cosine-vs-dot-product/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Why do the same embeddings produce different search rankings?

Search engines, recommendation systems and RAG represent text and images as numerical vectors called embeddings. Similarity metrics applied to the same vectors can rank documents differently.

## Dot product and cosine similarity

```text
A · B = a1 × b1 + a2 × b2
cos(A, B) = (A · B) / (||A|| × ||B||)
```

Dot product depends on both magnitude and direction. Cosine similarity divides dot product by the lengths of the vectors, measuring their directional alignment. Parallel vectors have cosine 1, perpendicular vectors 0, opposite vectors -1. A zero vector gives an undefined denominator and must be handled separately.

## Python example

These synthetic vectors illustrate the difference rather than representing a real model's embeddings.

```python
from math import sqrt

def dot(a, b):
    if len(a) != len(b):
        raise ValueError("Vector dimensions must match")
    return sum(x * y for x, y in zip(a, b))

def norm(a):
    return sqrt(dot(a, a))

def cosine(a, b):
    length = norm(a) * norm(b)
    if length == 0:
        raise ValueError("Zero vector is not supported")
    return dot(a, b) / length

query = [1, 0]
documents = {
    "Document A": [1, 0],
    "Document B": [3, 4],
    "Document C": [0, 2]
}

for name, vector in documents.items():
    print(name, f"dot={dot(query, vector):.2f}",
          f"cosine={cosine(query, vector):.2f}")
```

Expected:

```text
Document A dot=1.00 cosine=1.00
Document B dot=3.00 cosine=0.60
Document C dot=0.00 cosine=0.00
```

Dot product ranks document B first; cosine ranks A first, since it points in exactly the same direction as the query.

| Metric | First | Second | Third |
| --- | --- | --- | --- |
| Dot product | B | A | C |
| Cosine similarity | A | B | C |

## Why normalized vectors give equal scores

L2 normalization sets each vector length to one, so cosine's denominator equals one. Add:

```python
def normalize(vector):
    length = norm(vector)
    if length == 0:
        raise ValueError("Zero vector is not supported")
    return [x / length for x in vector]

print(dot(normalize([1, 0]), normalize([3, 4])))
```

The result is 0.6. For two normalized vectors dot product equals cosine similarity. Consequently squared Euclidean distance equals 2-2cosine for unit vectors and gives equivalent rankings when sorted ascending. Floating-point differences may still occur.

## Implementation considerations

Check the embedding model's recommended distance or similarity metric. Vector magnitude may encode learned information, so normalizing every model indiscriminately can reduce quality. Use matching models, preprocessing and normalization for query and document vectors. Changing an embedding model may require rebuilding the index.

Do not directly compare scores from different embedding models or assume a universal threshold guarantees semantic equivalence. Evaluate retrieval against real labeled queries using Recall@k, MRR and other relevant metrics. Treat similarity scores as rankings, not calibrated correctness probabilities.

## References
- [scikit-learn: cosine_similarity](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html)
- [Golden datasets for evaluating business AI](/ai/llm-extraction-golden-dataset-evaluation/)
