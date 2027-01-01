---
title: "[AI/LLM] Transformer의 Causal Attention Mask: 미래 토큰 누출 방지와 안정적인 Softmax"
excerpt: "Scaled dot-product attention과 인과 마스크를 수식 및 PyTorch 코드로 검증하고 훈련·추론 차이를 정리합니다."
categories:
  - AI
tags:
  - LLM
  - Transformer
  - Attention
  - Causal Mask
  - PyTorch
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 04:10:00 +0900
permalink: /ai/llm-causal-attention-mask-softmax/
---

## 훈련 시 정답을 미리 읽는 모델

자기회귀 언어 모델의 목표는 이전 토큰이 주어졌을 때 다음 토큰을 예측하는 것이다. 훈련 데이터 전체를 한 번에 모델에 전달하더라도 위치 t의 표현은 t 이후의 실제 토큰을 볼 수 없어야 한다. 그렇지 않으면 테스트할 때 사용할 수 없는 미래 정보를 학습하여 성능을 과대평가하게 된다.

입력 토큰 x₁,…,x_T에 대해 자기회귀 확률은 다음과 같이 분해된다.

```text
p(x₁,…,x_T) = ∏t p(x_t | x₁,…,x_{t-1})
```

실무에서는 위치 t의 출력으로 입력의 다음 토큰 x_{t+1}을 예측하도록 label을 이동한다. 이때 위치 t가 자신과 과거 토큰까지만 참조하도록 만드는 것이 causal mask다.

## 1. 마스크된 attention 수식

한 attention head에서 Q, K는 T × d_k, V는 T × d_v 행렬이다.

```text
S = Q Kᵀ / √d_k
M_ij = 0      (j ≤ i)
M_ij = -∞     (j > i)
A = softmax(S + M)   # 각 행에 대해
Y = A V
```

i행에서 미래 위치 j의 logit을 음의 무한대로 만들어 softmax 가중치를 0으로 만든다. 스케일링은 내적 크기가 차원 증가에 따라 커지는 문제를 완화한다.

## 2. PyTorch로 참조 구현 검증

```python
import math
import torch

def causal_attention(q, k, v):
    t, d = q.shape
    assert k.shape == q.shape and v.shape[0] == t
    scores = q @ k.T / math.sqrt(d)
    future = torch.ones(t, t, dtype=torch.bool, device=q.device).triu(1)
    scores = scores.masked_fill(future, float("-inf"))
    weights = scores.softmax(dim=-1)
    return weights @ v, weights

torch.manual_seed(7)
q, k, v = (torch.randn(5, 8) for _ in range(3))
y, w = causal_attention(q, k, v)

assert torch.allclose(w.triu(1), torch.zeros_like(w))
assert torch.allclose(w.sum(dim=-1), torch.ones(5))

# 미래 위치의 key와 value를 크게 바꿔도 앞쪽 출력은 동일해야 함
k2, v2 = k.clone(), v.clone()
k2[3:] += 100
v2[3:] -= 100
y2, _ = causal_attention(q, k2, v2)
assert torch.allclose(y[:3], y2[:3], atol=1e-6)
```

이 테스트는 한 attention 함수의 계약을 검사한다. 실제 모델에서는 입력 미래 토큰을 변형한 뒤 과거 위치 logits가 같음을 모델 전체 테스트로 확인하는 것이 좋다. dropout이 있다면 평가 모드에서 비교한다.

## 3. 수치 안정성과 완전히 마스킹된 행

Softmax를 직접 계산하는 경우 exp(logit)이 overflow될 수 있다. 각 행의 최댓값을 빼는 log-sum-exp 방식으로 안정화할 수 있으며 프레임워크의 내장 softmax를 사용하는 것이 좋다.

패딩 마스크와 causal mask를 합칠 때 어떤 행의 모든 위치가 가려지면 softmax(-∞,…,-∞)는 일반적인 수학적 정의에서 불가능하다. 완전 마스크된 행을 허용하는지, 별도 0 처리할지, 입력이 잘못 구성됐는지 구현별 계약을 확인한다. 사용하는 API마다 bool mask에서 True가 허용을 의미하는지 차단을 의미하는지 다를 수 있다.

## 4. 훈련과 추론의 비용 차이

훈련에서는 토큰 위치별 QKᵀ를 병렬로 계산할 수 있다. 단순 attention 행렬의 공간은 O(T²), 계산량은 head당 대략 O(T²d)이다. 실제 언어 모델 추론은 토큰을 한 개씩 생성하므로 이전 K와 V를 KV cache에 보관하여 재계산을 줄인다. cache 역시 시퀀스 길이와 레이어·head 수에 따라 메모리 소비가 증가한다.

PyTorch scaled_dot_product_attention은 입력 및 환경에 따라 최적화된 커널을 사용할 수 있다. 참조 구현과 출력 오차를 비교하고, 임의로 마스크의 의미를 바꾸지 않는 것이 중요하다.


![미래 위치 확률을 0으로 만들고 허용 위치의 확률을 정규화한다.](/assets/images/editorial/ai-llm-causal-attention-mask-softmax-deep-dive.svg)

*미래 위치 확률을 0으로 만들고 허용 위치의 확률을 정규화한다.*

## 5. 마스크 모양과 수치 안정성 직접 확인

다음 NumPy 참조는 Q/K가 모두 동일할 때 과거 위치가 균등한 가중치를 받는 경우와, 미래 데이터 변경의 불변성을 검사한다.

~~~python
import numpy as np
def attention(q,k,v):
    scores=q@k.T/np.sqrt(q.shape[-1])
    future=np.triu(np.ones(scores.shape,dtype=bool),1)
    scores=np.where(future,-np.inf,scores)
    weights=np.exp(scores-scores.max(axis=-1,keepdims=True))
    weights/=weights.sum(axis=-1,keepdims=True)
    return weights@v,weights
q=k=np.ones((4,2))
v=np.arange(4,dtype=float).reshape(-1,1)
y,w=attention(q,k,v)
np.testing.assert_allclose(y[:,0],[0,.5,1,1.5])
assert (w[np.triu_indices(4,1)]==0).all()
v2=v.copy();v2[3]=1e6
np.testing.assert_allclose(attention(q,k,v2)[0][:3],y[:3])
~~~

T=4096일 경우 단일 head의 T² attention score를 FP16으로 물질화하면 32MiB이다. batch 4, head 16이면 score만 약 2GiB이며 gradient와 다른 버퍼는 별도다. FlashAttention류 구현은 블록 단위로 계산하여 전체 score 행렬을 저장하지 않는 방식으로 메모리를 줄인다. KV cache가 존재하는 추론에서 query 길이와 key 길이가 다른 경우 현재 위치 offset을 고려해야 한다. 단순 정사각형 삼각 마스크를 재사용하면 과거 문맥을 잘못 차단할 수 있다.

## 참고 자료

- [Vaswani et al., Attention Is All You Need (2017)](https://arxiv.org/abs/1706.03762)
- [PyTorch scaled_dot_product_attention](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html)
- [PyTorch Softmax](https://docs.pytorch.org/docs/stable/generated/torch.nn.Softmax.html)