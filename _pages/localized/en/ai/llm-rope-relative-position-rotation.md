---
layout: single
lang: en
locale: en-US
title: "Rotary position embeddings (RoPE): relative attention and context extrapolation"
excerpt: "Derive RoPE's relative-position property from 2D rotations and experiment with phase, invariance and extrapolation limits."
description: "Derive RoPE's relative-position property from 2D rotations and experiment with phase, invariance and extrapolation limits."
permalink: /en/ai/llm-rope-relative-position-rotation/
author_profile: true
sidebar_main: true
tags:
  - "RoPE"
  - "Transformer"
  - "Attention"
  - "Positional Embedding"
  - "LLM"
  - "Deep Learning"
toc: true
toc_sticky: true
toc_label: "On this page"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## Why does a Transformer need position information?
Self-attention on position-free token representations is permutation-equivariant. A causal mask blocks future positions, but does not directly encode the distance between tokens. Rotary position embedding (RoPE) rotates pairs of dimensions in queries and keys according to their positions. The key insight is that relative position enters their dot product without adding a positional vector to each token.

## 1. Deriving the relative position property
Let a 2D rotation R(φ) have rows (cosφ, −sinφ) and (sinφ, cosφ). It is orthogonal, so R(φ)^T=R(−φ), and R(a)R(b)=R(a+b).

Rotate query q at position m and key k at position n with the same angular frequency ω. Their score becomes (R(mω)q)^T(R(nω)k)=q^TR((n−m)ω)k. It is the relative offset n−m, rather than two absolute positions, that couples to the vector directions. Rotation also preserves each vector's L2 norm.

For even head dimension d, define a frequency ω_i=θ^(−2i/d) for each pair i=0,...,d/2−1 and form a block-diagonal rotation. A commonly used base is θ=10000, but configurations differ. The total score sums pairwise dot products at different relative phases; scaling by √d, masking and softmax follow.

## 2. Experiment: absolute shifts versus relative offsets
The example below pairs adjacent dimensions. Positions (m,n)=(2,5), (102,105) and (10002,10005) share offset 3. For the fixed query and key, the rotated dot product agrees with the relative-rotation expression. As we vary the offset, the score oscillates instead of monotonically declining because frequencies mix. RoPE alone does not ensure that nearby tokens receive higher attention.


![Rotary position embeddings (RoPE): relative attention and context extrapolation](/assets/images/ai-advanced/20270102/llm-rope-relative-position-rotation.svg)

### Reproducible Python experiment

```python
from math import cos, sin, isclose

def rotate(x, pos, base=10000.0):
    d = len(x)
    assert d % 2 == 0
    out = []
    for i in range(0,d,2):
        angle = pos * base**(-i/d)
        a,b = x[i:i+2]
        c,s = cos(angle),sin(angle)
        out.extend([a*c-b*s, a*s+b*c])
    return out

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

q = [1.0, 0.5, -0.2, 0.7]
k = [0.4, -0.1, 0.9, 0.3]
for m,n in [(2,5),(102,105),(10002,10005)]:
    lhs = dot(rotate(q,m), rotate(k,n))
    rhs = dot(q,rotate(k,n-m))
    print(m,n,round(lhs,6),round(rhs,6))
    assert isclose(lhs,rhs,abs_tol=1e-9)
assert isclose(dot(q,q),dot(rotate(q,123),rotate(q,123)))
for offset in [1,32,512,4096]:
    print("offset",offset,"score",round(dot(q,rotate(k,offset)),4))
```

Execution result (Python standard library, fixed RNG seed):

```text
2 5 -0.253478 -0.253478
102 105 -0.253478 -0.253478
10002 10005 -0.253478 -0.253478
offset 1 score 0.4784
offset 32 score 0.7029
offset 512 score -0.9466
offset 4096 score -0.0089
```

## 3. Why long-context extrapolation is a separate problem
The relative-position identity remains mathematically valid at large positions. Learned queries and keys, however, adapt to phase patterns encountered within the training context. Very large offsets introduce combinations outside that range. Position interpolation and frequency adjustment intended to extend context need validation for the particular model and training method.

Evaluating next-token loss on long documents alone is insufficient. Test retrieval from middle and late positions, queries at varied offsets, latency and KV-cache footprint. Positional encoding does not remove the computational complexity of attention.

## 4. Implementation pitfalls
- Adjacent-pair and half-split layouts differ; the implementation must match the model's trained weight convention.
- Resetting position IDs to zero during autoregressive decoding misaligns new queries with cached keys. Continue the correct positions.
- Padding, causal masks and position IDs are separate concerns. A rotation does not block future tokens.
- Compare per-token attention logits against the reference model in addition to isolated rotation tests to catch indexing and precision errors.

RoPE uses the group properties of rotations to express relative position directly inside the query-key score.

## Primary reference

- [Su et al., RoFormer: Enhanced Transformer with Rotary Position Embedding (2021)](https://arxiv.org/abs/2104.09864)
