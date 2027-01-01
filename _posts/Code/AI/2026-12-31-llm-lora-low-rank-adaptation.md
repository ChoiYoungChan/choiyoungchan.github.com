---
title: "[AI/LLM] LoRA의 저랭크 적응: 파라미터 수와 학습 메모리 절감 원리"
excerpt: "LoRA의 ΔW=BA 표현, rank와 scale, 가중치 동결, 병합 검증을 PyTorch Linear 예제로 설명합니다."
categories:
  - AI
tags:
  - LLM
  - LoRA
  - Fine Tuning
  - Low Rank
  - PyTorch
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 03:40:00 +0900
permalink: /ai/llm-lora-low-rank-adaptation/
---

## 모델 전체를 다시 학습하지 않고 적응시키는 접근

대규모 사전학습 모델의 파라미터를 전부 업데이트하면 기울기와 옵티마이저 상태에 많은 메모리가 필요하다. LoRA(Low-Rank Adaptation)는 일부 선형층의 원본 가중치를 동결한 채 작은 저랭크 행렬을 학습하는 방법이다.

가중치 W∈R^(out×in)인 선형층에서 업데이트를 다음과 같이 표현한다.

```text
ΔW = (α/r) B A
A ∈ R^(r×in)
B ∈ R^(out×r)
y = W x + ΔW x
```

r이 in과 out보다 충분히 작으면 업데이트의 학습 파라미터 수는 r(in+out)개이다. 예를 들어 in=out=4096, r=8이면 전체 가중치 16,777,216개 대신 65,536개의 어댑터 파라미터를 학습한다(선형층 하나의 가중치 기준 약 0.39%). 실제 모델에서는 LoRA 적용 층 선택 및 기타 학습 파라미터도 포함해야 한다.

## 1. 최소 Linear LoRA 구현

```python
import torch
from torch import nn
import torch.nn.functional as F

class LoRALinear(nn.Module):
    def __init__(self, base: nn.Linear, rank: int, alpha: float):
        super().__init__()
        if rank <= 0:
            raise ValueError("rank must be positive")
        self.base = base
        self.base.requires_grad_(False)
        self.scale = alpha / rank
        self.A = nn.Parameter(
            base.weight.new_empty(rank, base.in_features)
        )
        self.B = nn.Parameter(
            base.weight.new_zeros(base.out_features, rank)
        )
        nn.init.normal_(self.A, std=0.02)

    def forward(self, x):
        return self.base(x) + self.scale * F.linear(F.linear(x, self.A), self.B)

    def merged_weight(self):
        return self.base.weight + self.scale * (self.B @ self.A)

torch.manual_seed(42)
base = nn.Linear(16, 8)
model = LoRALinear(base, rank=4, alpha=4.0)
x = torch.randn(3, 16)
assert torch.allclose(model(x), base(x))

model(x).square().mean().backward()
assert base.weight.grad is None
assert model.B.grad is not None
with torch.no_grad():
    model.B.normal_(std=0.01)
    merged = F.linear(x, model.merged_weight(), base.bias)
    assert torch.allclose(model(x), merged, atol=1e-6)
```

B를 0으로 초기화했으므로 초기에는 원본 모델 출력과 동일하다. 첫 역전파에서 A의 기울기가 0일 수 있는 이유는 A의 경로에 0인 B가 곱해지기 때문이다. B가 갱신된 이후에는 A도 학습할 수 있다.

## 2. 메모리 절감이 의미하는 것

동결된 파라미터에는 해당 파라미터 자체의 gradient와 optimizer state가 필요하지 않다. 그러나 원본 모델 가중치는 추론 및 훈련 순전파를 위해 여전히 저장되어야 하며, 활성값과 어댑터의 기울기도 필요하다. 0.39% 파라미터를 학습한다고 전체 GPU 메모리도 0.39%가 되는 것은 아니다.

QLoRA는 양자화 표현으로 사전학습 가중치를 저장하면서 LoRA를 적용하는 관련 방식이다. 양자화 정밀도, 커널 지원, 활성값 메모리, 수치 오차가 별도 고려 대상이다.

## 3. 학습 실험의 설계

rank 4, 8, 16과 대상 모듈 조합을 바꾸어 검증 성능, 학습 메모리 최고점, 파일 크기 및 추론 속도를 비교한다. adapter의 학습률과 alpha도 함께 기록한다. 목표 데이터의 성능만 평가하지 않고 원래 모형의 중요한 기능이 얼마나 유지되는지도 검증한다.

병합 시에는 원본 모델 버전, 어댑터 구성과 dtype이 일치해야 한다. 작은 출력 차이는 부동소수점 반올림에서 발생할 수 있고 양자화 모델에서는 병합·재양자화 방식에 따라 결과가 달라질 수 있다.


![동결한 큰 행렬 대신 두 작은 어댑터 행렬을 학습한다.](/assets/images/editorial/ai-llm-lora-low-rank-adaptation-deep-dive.svg)

*동결한 큰 행렬 대신 두 작은 어댑터 행렬을 학습한다.*

## 4. 행렬 크기와 학습 메모리의 구체적인 계산

FP16 가중치 16,777,216개는 32MiB, rank=8 어댑터 65,536개는 128KiB이다. Adam의 FP32 1차/2차 모멘트를 따로 저장한다고 가정하면 전체 파라미터에는 128MiB, 어댑터에만 적용하면 512KiB가 필요하다. 이는 해당 선형층의 예시이며 실제 학습 전체에는 활성값, 기울기, master weight, 통신 버퍼가 포함된다.

PyTorch가 없는 환경에서도 NumPy로 병합의 수학적 의미를 검증할 수 있다.

~~~python
import numpy as np
rng = np.random.default_rng(9)
W = rng.normal(size=(8,16))
A = rng.normal(size=(4,16))
B = rng.normal(size=(8,4))
x = rng.normal(size=(16,3))
scale = 2/4
separate = W @ x + scale*B @ (A @ x)
merged = (W + scale*(B @ A)) @ x
np.testing.assert_allclose(separate, merged, atol=1e-10)
assert A.size+B.size == 96
~~~

rank를 키우면 표현 가능한 업데이트 범위가 넓어지지만 과적합, 메모리, 학습시간이 증가할 수 있다. 모든 projection에 적용하는 것과 일부 attention projection에 적용하는 것을 동일 토큰 예산에서 비교한다. 모델 병합 전후의 logits 차이, 생성 결과의 성능, base 모델 해시와 adapter configuration을 기록해야 재현 가능하다. 어댑터 가중치만으로 독립 실행되는 모델이 만들어지는 것은 아니다.

## 참고 자료

- [Hu et al., LoRA: Low-Rank Adaptation of Large Language Models (2021)](https://arxiv.org/abs/2106.09685)
- [Dettmers et al., QLoRA (2023)](https://arxiv.org/abs/2305.14314)
- [PyTorch Linear](https://docs.pytorch.org/docs/stable/generated/torch.nn.Linear.html)