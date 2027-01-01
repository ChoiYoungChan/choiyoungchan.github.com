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
last_modified_at: 2027-01-02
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

## 4. 불균등 가중치가 만드는 오류를 수치로 확인하기

![2+2+1 샘플을 전체 5개 기준으로 누적하는 과정](/assets/images/editorial/grad-accum.svg)

샘플별 손실이 1, 2, 3, 4, 10이라고 가정합니다. 첫 두 microbatch 평균은 1.5, 3.5, 마지막 microbatch 평균은 10입니다. 평균의 단순 평균은 5이지만 전체 샘플의 정확한 평균은 4입니다.

```python
batches = [[1.,2.],[3.,4.],[10.]]
n = sum(map(len,batches))
means = [sum(b)/len(b) for b in batches]
wrong = sum(means)/len(means)
correct = sum(len(b)*m for b,m in zip(batches,means))/n
assert wrong == 5 and correct == 4
print(wrong, correct)
```

같은 가중치를 gradient에 적용해야 합니다. 전체 유효 토큰 수가 미리 알려진 경우 각 microbatch의 loss sum을 전체 토큰 수로 나누어 역전파합니다. 모를 경우 누적된 gradient를 optimizer step 이전에 올바른 분모로 정규화하는 설계를 검토합니다. class weight나 ignore_index가 있으면 분모는 단순한 배치 길이와 다를 수 있습니다.

혼합 정밀도에서는 scaler를 사용하는 경우 누적이 끝난 뒤 unscale과 clipping, optimizer step을 수행합니다. DDP에서 rank별 유효 토큰 수가 불균등할 때는 전역 분모와 gradient averaging의 관계를 확인해야 합니다. 각 설정이 실제로 같은 학습 objective를 계산하는지는 작은 결정론적 모델의 gradient 비교 테스트로 검증할 수 있습니다.

[Top](#){: .btn .btn--primary }{: .align-right}
