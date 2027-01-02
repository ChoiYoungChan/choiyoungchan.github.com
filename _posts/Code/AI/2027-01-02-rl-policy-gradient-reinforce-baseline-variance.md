---
title: "[AI 심화] Policy Gradient와 REINFORCE: Score Function, Baseline과 분산 감소"
excerpt: "정책 기울기의 likelihood-ratio 유도, baseline 불편성, 최적 상수 baseline과 강화학습 학습 안정성을 수치적으로 확인합니다."
description: "정책 기울기의 likelihood-ratio 유도, baseline 불편성, 최적 상수 baseline과 강화학습 학습 안정성을 수치적으로 확인합니다."
permalink: /ai/rl-policy-gradient-reinforce-baseline-variance/
categories:
  - AI
tags:
  - "REINFORCE"
  - "Policy Gradient"
  - "Reinforcement Learning"
  - "Variance Reduction"
  - "Baseline"
  - "Python"
toc: true
toc_sticky: true
toc_label: "목차"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## 문제: 보상의 미분이 불가능한 상황에서 정책은 어떻게 학습되는가
강화학습의 환경은 보통 미분할 수 없다. 예를 들어 서버 요청을 캐시에서 응답할지 원본으로 전송할지 선택한 결과의 지연 시간은 환경에서 관측되지만 행동 선택 규칙에 직접 미분 가능한 함수로 주어지지 않는다. Policy Gradient는 파라미터화된 확률 정책의 샘플링 분포를 미분하는 방식으로 기대 보상을 최적화한다.

## 1. Likelihood-ratio 기울기의 유도
확률 정책을 π_θ(a|s), 에피소드 τ의 분포를 p_θ(τ), 할인된 반환값을 R(τ)라 하자. J(θ)=E_{τ~pθ}[R(τ)]이다. 환경 전이 확률과 보상 함수가 θ에 직접 의존하지 않고 미분과 기댓값의 교환이 정당하다면 ∇J=E[R(τ)∇log p_θ(τ)]이다.

초기 상태 및 환경 전이 확률 항의 기울기는 0이므로 ∇log p_θ(τ)=Σ_t∇log π_θ(a_t|s_t)로 나타난다. 이를 Monte Carlo로 추정하는 REINFORCE는 전체 반환값을 log-policy의 기울기와 곱한다. 행동 t 이전의 보상은 그 행동을 바꿔도 영향을 받지 않기 때문에 reward-to-go를 사용할 수 있다. 에피소드 시작 기준 할인 목적함수에서 G_t=Σ_{k≥t}γ^(k−t)r_k를 쓰는 경우 해당 항에는 γ^t가 추가된다. 할인 정의를 바꾸면 그에 맞추어 기울기 식도 점검해야 한다.

## 2. 행동 독립적인 Baseline은 기댓값을 바꾸지 않는다
어떤 상태 s에서 행동에 독립인 b(s)를 빼도 E_{a~π}[b(s)∇logπ(a|s)] = b(s)∇Σ_aπ(a|s)=0이다. 그러므로 (G_t−b(s_t))∇logπ의 추정값은 적절한 조건에서 불편성을 유지한다. b(s)=V^π(s)를 쓰면 Advantage 형태가 되고 학습의 분산을 낮출 수 있다.

다만 상수 baseline 중 분산을 최소화하는 값은 반드시 평균 반환값과 같지는 않다. 한 차원 score g=∂logπ/∂θ를 가정하면 최적 b*=E[g²R]/E[g²]이다. E[g]=0이므로 E[g²(R−b)²]에 대해 b로 미분하면 위 결과가 얻어진다. 다차원인 경우 trace 기준으로 g² 대신 ||g||²를 쓰는 해석이 가능하다.

## 3. 실험: 베르누이 정책의 정확한 비교
두 행동의 보상이 각각 1과 3이며 π(a=1)=0.25인 정책을 고정한다. 로짓 θ의 score는 a−p, 기울기의 참값은 p(1−p)(3−1)=0.375다. Baseline 0에서 정확한 분산은 1.171875, 평균 보상 1.5를 사용하면 0.1875, 최적 상수 2.5를 쓰면 0이다. 실제 확률적 환경이나 다단계 정책에서 분산 0을 일반적으로 얻을 수 있다는 뜻은 아니다. 예시는 같은 기대 기울기라도 baseline 선택에 따라 크게 다른 잡음이 나타남을 보여준다.


![(AI 심화) Policy Gradient와 REINFORCE: Score Function, Baseline과 분산 감소](/assets/images/ai-advanced/20270102/rl-policy-gradient-reinforce-baseline-variance.svg)

### 재현 가능한 Python 실험

```python
from random import Random
from statistics import mean, pvariance

p = 0.25
# Bernoulli policy: sigmoid(theta)=p
r0,r1 = 1.0,3.0
rng = Random(2027)
actions = [int(rng.random()<p) for _ in range(50000)]
truth = p*(1-p)*(r1-r0)
value = (1-p)*r0+p*r1
optimal = p*r0+(1-p)*r1

def estimate(b):
    vals = [(a-p)*((r1 if a else r0)-b)
            for a in actions]
    print("baseline",b,"mean",round(mean(vals),4),
          "variance",round(pvariance(vals),4))
    assert abs(mean(vals)-truth)<0.025
    return pvariance(vals)

v0 = estimate(0.0)
v1 = estimate(value)
v2 = estimate(optimal)
assert v2 < v1 < v0
print("analytic gradient",truth)
```

실행 결과 (Python 표준 라이브러리, 고정 난수 시드):

```text
baseline 0.0 mean 0.3855 variance 1.1848
baseline 1.5 mean 0.3792 variance 0.1896
baseline 2.5 mean 0.375 variance 0.0
analytic gradient 0.375
```

## 4. 실제 학습 코드에서 피해야 할 오류
- Baseline이 현재 행동이나 그 반환을 직접 참조하여 계산될 경우 불편성이 깨질 수 있다. 적절히 분리한 추정기를 사용한다.
- PyTorch 등에서 actor 손실을 −logπ·advantage로 정의할 경우 advantage 경로를 분리하지 않으면 정책의 score-function 항 외의 기울기가 섞일 수 있다.
- 단일 에피소드의 보상 곡선만 보지 말고 동일 평가 정책으로 여러 씨드의 기대 보상, 추정 분산과 신뢰 범위를 함께 측정한다.
- 오래된 정책 데이터로 현재 정책을 평가할 경우 likelihood-ratio 변화와 off-policy bias를 처리해야 한다. 단순 REINFORCE 식을 그대로 재사용하지 않는다.

정책 기울기의 유도, 불편성, 분산 감소를 구분하면 actor-critic과 advantage estimation 같은 후속 기법도 정확하게 이해할 수 있다.

## 참고 논문

- [Williams, Simple statistical gradient-following algorithms for connectionist reinforcement learning (1992)](https://doi.org/10.1007/BF00992696)
