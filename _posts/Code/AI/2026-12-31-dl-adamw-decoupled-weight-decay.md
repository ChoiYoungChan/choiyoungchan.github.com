---
title: "[AI/DL] AdamW의 Decoupled Weight Decay와 L2 정규화가 다른 이유"
excerpt: "SGD에서의 L2 등가성, Adam의 적응형 스케일과 AdamW의 분리된 가중치 감쇠를 수식과 PyTorch로 비교합니다."
categories:
  - AI
tags:
  - Deep Learning
  - AdamW
  - Optimization
  - Weight Decay
  - Regularization
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 03:15:00 +0900
permalink: /ai/dl-adamw-decoupled-weight-decay/
---

## Adam과 AdamW는 왜 별도의 최적화 알고리즘인가?

과적합을 줄이기 위해 가중치 크기를 제어하는 방법 가운데 L2 정규화와 weight decay가 있다. 단순 SGD에서는 적절히 정의하면 둘이 같은 업데이트를 만들 수 있지만, 적응형 옵티마이저에서는 같은 방식이 아니다.

## 1. SGD에서의 등가성

목적함수 J(w)=L(w)+(λ/2)‖w‖²를 사용하면 기울기는 ∇L(w)+λw이다. 기본 SGD의 업데이트:

```text
w_(t+1) = w_t - η(∇L(w_t)+λw_t)
        = (1-ηλ)w_t - η∇L(w_t)
```

따라서 학습률 η와 감쇠 계수 λ를 동일 계약으로 정의한 plain SGD에서는 L2 penalty와 multiplicative weight decay가 같은 형태가 된다.

## 2. Adam에서는 왜 달라질까?

Adam은 기울기의 1차, 2차 모멘트 추정치를 사용한다.

```text
g_t = ∇L(w_t)
m_t = β1 m_(t-1) + (1-β1)g_t
v_t = β2 v_(t-1) + (1-β2)g_t²
update = m̂_t / (√v̂_t + ε)
```

L2 penalty를 기울기에 넣으면 λw_t도 m과 v에 포함된다. 파라미터에 따라 분모의 크기가 다르기 때문에 가중치 감소량도 동일한 비율로 표현되지 않는다.

AdamW는 gradient step과 가중치 감쇠를 분리한다. 개념적으로:

```text
w_(t+1) = (1-ηλ)w_t - η·update(g_t)
```

이렇게 하면 정규화 항이 적응형 모멘트 추정에 직접 섞이지 않는다. 최종 학습 결과의 우수성을 모든 데이터셋에서 보장하는 것은 아니다.

## 3. PyTorch 실험 구조

```python
import torch
from torch import nn

torch.manual_seed(7)
x = torch.randn(64, 10)
y = 0.4 * x[:, :1] + 0.1 * torch.randn(64, 1)
initial = nn.Linear(10, 1).state_dict()

for method in ["L2", "AdamW"]:
    model = nn.Linear(10, 1)
    model.load_state_dict(initial)

    if method == "L2":
        opt = torch.optim.Adam(model.parameters(), lr=1e-2)
    else:
        opt = torch.optim.AdamW(model.parameters(), lr=1e-2,
                               weight_decay=0.1)

    for _ in range(100):
        opt.zero_grad(set_to_none=True)
        loss = nn.functional.mse_loss(model(x), y)
        if method == "L2":
            # 공정한 비교를 위해 이 예제에서는 bias까지 포함한다.
            loss = loss + 0.05 * sum(p.square().sum()
                                     for p in model.parameters())
        loss.backward()
        opt.step()

    print(method, model.weight.detach().norm().item())
```

L2 penalty의 계수 0.05는 위 수식의 λ/2이며 λ=0.1에 해당한다. 실험에서는 같은 초기값과 데이터를 사용하여 업데이트의 차이를 관찰한다. 실제 비교 시 validation data와 여러 seed를 추가한다.

## 4. 학습 설정에서 구분할 것

일부 모델은 bias와 normalization parameter에는 weight decay를 적용하지 않는 별도 parameter group을 사용한다. 이것은 모든 모델의 보편적인 규칙이 아니며 해당 모델과 데이터에 맞춰 검증해야 한다.

학습률 스케줄에 의해 η가 감소하면 위 감쇠량 ηλ의 크기도 달라진다. 따라서 동일한 weight_decay 값만으로 다른 학습률 설정과 학습 단계 수를 공정하게 비교할 수 없다.

기울기 clipping을 적용하는 경우에는 objective에 L2를 포함했는지, 별도 decay를 적용하는지에 따라 clipping의 대상과 효과도 달라질 수 있다. 설정과 코드의 실제 연산 순서를 확인한다.



![Adam과 AdamW — w=2 · grad=.1 — L2: grad=.3 → 1.990 — AdamW: 별도 감쇠 → 1.988](/assets/images/editorial/dl-adamw-decoupled-weight-decay-deep-dive.svg)

*Adam과 AdamW 개념도 (설명용).*

## 5. 첫 스텝에서 모멘트에 들어가는 값의 차이

초기 w=2, g=0.1, λ=0.1, η=0.01인 스칼라를 생각하자. 편향 보정이 적용된 첫 스텝에서는 m̂=g, v̂=g²이다. L2가 기울기에 더해지면 g'=0.3이 되며 방향 정규화로 인해 업데이트는 약 0.01이다. AdamW는 원래 g로 0.01을 갱신하고 별도 감쇠 0.002를 적용한다.

~~~python
import math
def first_adam(w,g,lr,decay,decoupled,eps=1e-8):
    grad=g if decoupled else g+decay*w
    update=grad/(math.sqrt(grad*grad)+eps)
    return w*(1-lr*decay)-lr*update if decoupled else w-lr*update
a=first_adam(2.,.1,.01,.1,False)
b=first_adam(2.,.1,.01,.1,True)
assert abs(a-1.99)<1e-7
assert abs(b-1.988)<1e-7
assert first_adam(2.,.1,.01,0,False)==first_adam(2.,.1,.01,0,True)
print(a,b)
~~~

이 예는 스칼라 첫 업데이트의 수식 확인이며 실제 PyTorch 학습 결과가 아니다. 모멘트가 누적되면 차이는 이전 기울기의 이력까지 영향을 받는다.

## 6. 총 감쇠량과 실험 계획

데이터 기울기가 0이고 모멘트도 0이면 T 스텝 뒤 w_T=w_0∏(1−η_t λ)이다. η=.001, λ=.1, T=1000에서 약 90.48%가 남는다. 학습 스텝 2배와 학습률 스케줄 변화는 같은 λ여도 다른 총 감쇠 효과를 만든다.

~~~python
import math
factor=math.prod(1-.001*.1 for _ in range(1000))
assert .904 < factor < .906
print(factor)
~~~

실제 실험에서는 training loss와 validation loss, weight norm, seed별 분산을 함께 제시한다. gradient clipping 이후 optimizer가 decay를 적용하도록 구성한 경우와 objective penalty를 포함한 경우를 구분해야 한다. 파라미터 그룹 선택 또한 비교 조건에 포함한다.

## 참고 자료

- [Loshchilov and Hutter, Decoupled Weight Decay Regularization (ICLR 2019)](https://arxiv.org/abs/1711.05101)
- [Kingma and Ba, Adam: A Method for Stochastic Optimization](https://arxiv.org/abs/1412.6980)
- [PyTorch AdamW](https://docs.pytorch.org/docs/stable/generated/torch.optim.AdamW.html)
