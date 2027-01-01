---
title: "[AI/DL] Contrastive Learning과 InfoNCE 손실: 양성·음성 쌍으로 표현 학습하기"
excerpt: "정규화 임베딩, temperature, in-batch negative 및 InfoNCE의 cross entropy 구현을 PyTorch 예제로 분석합니다."
categories:
  - AI
tags:
  - Deep Learning
  - Contrastive Learning
  - InfoNCE
  - Embedding
  - PyTorch
toc: true
toc_sticky: true
date: 2027-01-01 01:25:07 +0900
last_modified_at: 2027-01-02 02:45:00 +0900
permalink: /ai/dl-contrastive-learning-infonce/
---

## 같은 의미의 데이터는 가깝고 다른 데이터는 멀게 만드는 표현

검색, 이미지·텍스트 연결, 자가지도 학습에서는 입력을 의미 있는 임베딩 공간에 매핑하는 모델을 사용한다. Contrastive learning은 관련된 입력 쌍의 유사도를 높이고 관련성이 적은 쌍과의 구분 능력을 학습하는 접근이다.

예를 들어 동일한 이미지의 두 가지 적절한 augmentation을 양성 쌍으로 보고, 배치 안의 다른 이미지 표현을 음성 후보로 사용할 수 있다. 실제 의미가 같은 별도 입력을 음성으로 분류하지 않도록 주의해야 한다.

## 1. InfoNCE의 한 방향 목적함수

배치 크기 N, anchor 표현 u_i와 대응하는 positive 표현 v_i가 있다고 하자. 둘 다 L2 정규화되어 내적이 cosine similarity와 일치한다.

```text
s_ij = (u_iᵀ v_j) / τ
L_i = -log(exp(s_ii) / Σ_j exp(s_ij))
L = (1/N) Σ_i L_i
```

이 식은 i번째 행의 정답이 i번째 열인 N개 클래스의 cross entropy로 해석할 수 있다. τ(temperature)는 작은 유사도 차이를 얼마나 강하게 강조할지 결정한다.

## 2. PyTorch 구현

```python
import torch
import torch.nn.functional as F

def symmetric_infonce(a, b, temperature=0.1):
    if a.ndim != 2 or a.shape != b.shape or a.shape[0] < 2:
        raise ValueError("matching embedding batches, N >= 2 required")
    if temperature <= 0:
        raise ValueError("positive temperature required")

    u = F.normalize(a, dim=-1)
    v = F.normalize(b, dim=-1)
    logits = u @ v.T / temperature
    labels = torch.arange(len(a), device=a.device)
    return 0.5 * (F.cross_entropy(logits, labels)
                + F.cross_entropy(logits.T, labels))

a = torch.eye(4, requires_grad=True)
b = torch.eye(4)
aligned = symmetric_infonce(a, b)
shuffled = symmetric_infonce(a, b.roll(1, 0))
assert aligned < shuffled
aligned.backward()
assert a.grad is not None
```

정방향뿐 아니라 역방향도 같은 양성 대응을 학습하도록 두 손실을 평균했다. 실제 학습에서는 두 방향이 동일하게 적합한지 데이터의 관계를 확인한다. 0벡터는 정상적으로 정의된 cosine 방향이 없으므로 임베딩 노름이나 encoder의 출력도 검증한다.

## 3. 배치 크기와 음성 후보

logits 행렬의 크기는 N×N이고 연산량은 임베딩 차원 d에 대해 대략 O(N²d)이다. 배치가 커지면 음성 후보가 많아지는 장점이 있지만 계산량과 메모리 요구도 증가한다.

한 사용자에게 여러 개의 관련 문서가 있는 검색 데이터에서 무조건 대각선 하나만 positive로 처리하면 다른 관련 문서가 false negative로 학습될 수 있다. 다중 양성 objective, 그룹 단위 샘플링 또는 사전 검증된 negative 구성을 고려한다.

## 4. 평가 방법

학습 loss 감소뿐 아니라 분리된 query/document 테스트셋에서 Recall@k, MRR, nDCG 등 업무에 맞는 검색 지표를 측정한다. Train/test에 같은 원본의 augmentation이 섞이지 않도록 그룹 단위 분할한다.

temperature, batch size, negative 선정 방식과 embedding 차원을 각각 바꾸어 실험한다. 검색 정확도와 인덱스 저장 공간, 추론 비용도 함께 검토한다.



![InfoNCE — anchor u₁ — positive v₁ / negatives — softmax · loss](/assets/images/editorial/dl-contrastive-learning-infonce-deep-dive.svg)

*InfoNCE 개념도 (설명용).* 

## 5. temperature와 양성 순서의 효과를 직접 계산한다

정규화된 4개의 단위벡터가 정확히 대응한다면 대각선 유사도는 1, 나머지는 0이다. 한 방향 손실은 log(1+3 exp(−1/τ))이고, 정답이 순열로 완전히 어긋나면 log(exp(1/τ)+3)이다. 넘침을 방지하려면 log-sum-exp를 사용한다.

~~~python
import math
def loss(row, target, tau):
    logits=[v/tau for v in row]
    m=max(logits)
    return m+math.log(sum(math.exp(x-m) for x in logits))-logits[target]
for tau in (1.,.1,.01):
    aligned=loss([1.,0.,0.,0.],0,tau)
    wrong=loss([1.,0.,0.,0.],1,tau)
    assert aligned < wrong
    assert abs((wrong-aligned)-1/tau) < 1e-9
    print(tau, round(aligned,6), round(wrong,6))
~~~

τ=1에서 약 0.7437 대 1.7437, τ=0.1에서 약 0.000136 대 10.000136이다. temperature가 작아진다고 항상 검색 성능이 좋아지는 것은 아니다. label이 틀렸거나 false negative가 존재하면 잘못된 대응을 강하게 밀어내게 된다. loss의 single-row gradient는 확률 p_j와 정답 표시 y_j의 차이이며 유사도에 대한 미분에는 1/τ가 곱해진다.

## 6. 다중 양성 및 대규모 배치의 검증

검색 쿼리마다 정답 문서가 여럿이면 여러 positive에 확률 질량을 할당하는 목표를 검토한다. 같은 원본 이미지를 분할해 train/test에 동시에 넣으면 일반화 성능이 과대평가된다. 학습과 평가 분리를 원본 ID 기준으로 유지한다. N=4096의 float32 logits 단일 행렬은 64MiB이며 역전파 저장 공간은 더 필요하다. 메모리가 부족하면 gradient accumulation이 음성 후보 집합을 확대하는 것과 동일하지 않다는 점도 고려한다.

## 참고 자료

- [van den Oord et al., Representation Learning with Contrastive Predictive Coding (2018)](https://arxiv.org/abs/1807.03748)
- [Chen et al., A Simple Framework for Contrastive Learning of Visual Representations (2020)](https://proceedings.mlr.press/v119/chen20j.html)
- [PyTorch CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)
