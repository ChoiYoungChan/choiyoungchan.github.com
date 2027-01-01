---
title: "[AI/DL] Gradient Accumulation: 크기가 다른 Microbatch의 손실 정규화"
excerpt: "Gradient accumulation에서 불균등 microbatch의 정확한 평균 손실과 optimizer step 시점을 비교합니다."
categories:
  - "AI"
tags:
  - "Deep Learning"
  - "PyTorch"
  - "Gradient Accumulation"
  - "Training"
toc: true
toc_sticky: true
date: 2027-01-01 11:32:34 +0900
last_modified_at: 2027-01-01 11:32:34 +0900
permalink: /ai/dl-gradient-accumulation-uneven-microbatches/
---

## 메모리 한계 때문에 배치를 나누면 같은 학습이 될까?

Gradient accumulation은 여러 작은 배치에서 계산한 gradient를 누적한 뒤 optimizer를 한 번 업데이트한다. 동일한 파라미터에서 샘플별 손실 평균의 gradient를 계산한다는 조건이 필요하다.

## 1. 크기가 다른 배치의 평균

크기 n_i인 microbatch의 평균 손실 L_i를 사용하면 전체 손실은 Σ(n_i·L_i)/Σn_i이다. 배치 크기가 2, 2, 1이라면 각각 2/5, 2/5, 1/5의 가중치를 부여해야 한다. 단순히 세 평균의 평균을 구하면 마지막 샘플에 과도한 가중치가 생긴다.

## 2. PyTorch 재현

```python
import torch
import torch.nn.functional as F

torch.manual_seed(7)
model = torch.nn.Linear(3, 2)
x = torch.randn(5, 3)
y = torch.tensor([0, 1, 0, 0, 1])

def grad_full():
    model.zero_grad()
    F.cross_entropy(model(x), y).backward()
    return [p.grad.clone() for p in model.parameters()]

def grad_accum():
    model.zero_grad()
    for xb, yb in zip(x.split(2), y.split(2)):
        loss_sum = F.cross_entropy(model(xb), yb, reduction="sum")
        (loss_sum / len(y)).backward()
    return [p.grad.clone() for p in model.parameters()]

assert all(torch.allclose(a, b, atol=1e-6)
           for a, b in zip(grad_full(), grad_accum()))
```

선형 모델 및 cross entropy의 무가중 평균을 사용하여 전체 5개 샘플과 2+2+1개의 누적 결과가 일치하는지 비교한다.

## 3. 실제 학습에서의 주의점

optimizer.zero_grad는 누적 시작 전에 한 번, optimizer.step은 전체 누적 후 한 번 호출한다. gradient clipping도 전체 누적 gradient에 적용한다. 토큰 마스킹이 있는 언어 모델은 샘플 수가 아니라 유효 토큰 수를 분모로 계산하는 목표인지 확인한다.

BatchNorm의 batch statistics, dropout, 랜덤 연산, floating-point 반올림 때문에 모든 모델에서 정확히 같은 학습 경로가 보장되지는 않는다. 분산 학습에서 프로세스별 유효 샘플 수가 다르다면 gradient 평균 규약도 고려해야 한다.

## 참고

- [PyTorch autograd](https://docs.pytorch.org/docs/stable/autograd.html)
- [PyTorch CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)

