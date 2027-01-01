---
title: "[AI/DL] 기울기 폭주와 Gradient Clipping: 역전파의 노름을 제어하는 원리"
excerpt: "연쇄법칙과 야코비안의 연산자 노름으로 기울기 폭주를 분석하고 PyTorch의 clip_grad_norm_ 적용과 진단을 실습합니다."
categories:
  - AI
tags:
  - Deep Learning
  - Gradient Clipping
  - Backpropagation
  - PyTorch
  - Optimization
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 04:40:00 +0900
permalink: /ai/dl-gradient-clipping-exploding-gradients/
---

## 손실이 갑자기 NaN이 되거나 급증하는 이유

깊은 신경망 또는 긴 시퀀스 모델을 학습할 때 손실이 안정적으로 감소하다가 한 배치에서 갑자기 급증하는 경우가 있다. 데이터 오류나 수치적 불안정성도 원인이 될 수 있지만, 큰 기울기로 인한 과도한 파라미터 갱신이 대표적인 원인 중 하나다.

Gradient clipping은 기울기의 크기를 제한하는 방법이다. 학습률 조절과 함께 사용되지만, 모델 구조나 데이터 오류를 자동으로 해결하지는 않는다.

## 1. 역전파의 기울기 크기

층별 순전파를 h_t = F_t(h_{t-1})라 하고 J_t = ∂F_t/∂h_{t-1}를 야코비안이라고 하자. 손실 L을 초기 활성에 대해 미분한 열벡터는 다음 형태로 나타낼 수 있다.

```text
∇h0 L = J1ᵀ J2ᵀ ... JTᵀ ∇hT L

||∇h0 L||₂ ≤ (∏t ||Jt||₂) · ||∇hT L||₂
```

여기서 행렬 노름은 spectral norm이다. 곱이 커질 여지가 있을 때 일부 방향 성분의 기울기가 급증할 수 있다. 반대로 연속 야코비안의 노름이 1보다 작은 경우에는 기울기 소실이 발생할 수 있다. 이 상한만으로 실제 크기가 반드시 그렇게 된다고 결론 내릴 수는 없다. 각 행렬의 특이벡터 방향과 비선형 함수의 입력 상태가 영향을 준다.

## 2. Global norm clipping

파라미터들의 기울기를 하나의 벡터 g로 연결했다고 생각해 보자. 임계값 c > 0일 때 이상적인 clipping은 다음과 같다.

```text
g' = g · min(1, c / ||g||₂)  (||g||₂ > 0)
g' = 0                       (g = 0)
```

크기가 임계값을 넘을 때만 같은 비율을 곱한다. 따라서 전체 방향은 보존하면서 L2 노름을 c 이하로 줄인다. 이 값은 plain SGD에서 업데이트 노름을 학습률 η와 c의 곱 이하로 제한하지만, Adam처럼 모멘텀이나 적응형 스케일을 쓰는 옵티마이저의 최종 파라미터 변화량까지 동일하게 제한하지는 않는다.

## 3. PyTorch 학습 예제

```python
import torch
from torch import nn

torch.manual_seed(42)
model = nn.Sequential(nn.Linear(8, 64), nn.Tanh(), nn.Linear(64, 1))
opt = torch.optim.AdamW(model.parameters(), lr=1e-3)

for step in range(20):
    x = torch.randn(32, 8)
    target = 3 * x[:, :1] + 0.1 * torch.randn(32, 1)
    opt.zero_grad(set_to_none=True)
    loss = nn.functional.mse_loss(model(x), target)
    loss.backward()

    before = nn.utils.clip_grad_norm_(
        model.parameters(), max_norm=1.0, error_if_nonfinite=True
    )
    opt.step()
    print(step, float(loss.detach()), float(before))
```

반환값 before는 clipping 이전 전체 기울기 노름이다. 값을 로깅하면 임계값이 지나치게 작거나 큰지 판단하는 데 도움을 준다. 자동 혼합 정밀도와 GradScaler를 사용할 때는 gradient를 unscale한 뒤 clipping을 적용해야 한다. Gradient accumulation에서는 통상 누적이 끝나고 실제 optimizer step 직전에 적용한다.

## 4. 실험을 설계하는 방법

동일한 초기 가중치, 배치 순서, 옵티마이저와 학습률을 고정한 비교 실험을 진행한다.

| 비교군 | 변경 요소 |
| --- | --- |
| A | clipping 없음 |
| B | max_norm = 1.0 |
| C | max_norm = 5.0 |

학습 손실뿐 아니라 validation loss, 기울기 노름 분포, clipping 적용 비율, 비정상 값 발생 횟수를 비교한다. 모든 단계에서 clipping이 일어나면 임계값, 데이터 스케일 또는 학습률을 재검토할 필요가 있다. 모형이 실제로 NaN을 생성하는 경우 입력, 정규화, log/exp 연산, 정밀도 설정도 점검한다.

Clipping은 기울기 소실을 해결하지 않으며 일반화 오차가 낮아지는 것도 보장하지 않는다. 정확한 진단 없이 임계값 하나로 모든 학습 문제를 덮어서는 안 된다.


![전체 기울기 노름만 줄이고 방향은 유지한다.](/assets/images/editorial/ai-dl-gradient-clipping-exploding-gradients-deep-dive.svg)

*전체 기울기 노름만 줄이고 방향은 유지한다.*

## 5. 순수 NumPy 예제로 global norm과 value clipping 비교

gradient vector가 [3,4]라면 L2 norm은 5다. 임계값 2에서 global norm clipping은 벡터를 0.4배 한다. elementwise value clipping은 각 좌표를 [-2,2]에 제한하며 방향이 달라질 수 있다.

~~~python
import numpy as np
g=np.array([3.,4.])
def clip(g,c):
    norm=np.linalg.norm(g)
    if not np.isfinite(norm) or c<=0:
        raise ValueError("invalid gradient")
    return g*min(1,c/norm) if norm else g.copy()
out=clip(g,2)
np.testing.assert_allclose(out,[1.2,1.6])
assert np.isclose(np.linalg.norm(out),2)
assert np.isclose(np.linalg.norm(np.clip(g,-2,2)),np.sqrt(8))
assert np.all(clip(np.zeros(2),2)==0)
~~~

global norm은 레이어별 clipping과 다르다. 레이어별로 각각 2까지 허용하면 L개 레이어를 연결한 전체 노름은 최대 2√L까지 가능하다. AMP 학습에서 scale된 기울기에 clipping을 먼저 적용하면 실제 unscaled gradient가 과도하게 작아질 수 있다. 분산 학습에서는 집계 방식과 모델 shard를 고려하여 프레임워크가 지원하는 전역 norm 계산을 사용한다.

학습률이 0.01인 plain SGD에서 c=2라면 업데이트 norm 상한은 0.02다(별도 weight decay나 momentum 제외). 실제 optimizer는 이러한 단순 보장을 제공하지 않을 수 있다. clipping 비율을 수집해서 1000 step 중 850 step이 제한되면 임계값만 완화하지 말고 loss scale, 학습률, gradient accumulation 및 데이터 이상치를 함께 점검한다.

## 참고 자료

- [Pascanu et al., On the difficulty of training Recurrent Neural Networks (ICML 2013)](https://proceedings.mlr.press/v28/pascanu13.html)
- [PyTorch: clip_grad_norm_](https://docs.pytorch.org/docs/stable/generated/torch.nn.utils.clip_grad_norm_.html)
- [PyTorch: Automatic Mixed Precision examples](https://docs.pytorch.org/docs/stable/notes/amp_examples.html)