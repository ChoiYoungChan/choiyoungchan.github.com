---
title: "[AI 심화] DDPM 확산 모델: 정방향 노이즈, 사후분포와 ε 예측 손실의 유도"
excerpt: "DDPM의 마르코프 과정이 닫힌 형태의 가우스 분포로 되는 이유, 역과정의 추정 및 분산 스케줄을 실험합니다."
description: "DDPM의 마르코프 과정이 닫힌 형태의 가우스 분포로 되는 이유, 역과정의 추정 및 분산 스케줄을 실험합니다."
permalink: /ai/dl-ddpm-forward-noise-posterior/
categories:
  - AI
tags:
  - "DDPM"
  - "Diffusion Models"
  - "Generative AI"
  - "ELBO"
  - "Gaussian"
  - "Deep Learning"
toc: true
toc_sticky: true
toc_label: "목차"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## 문제: 무작위 노이즈에서 이미지가 만들어지는 원리
DDPM(Denoising Diffusion Probabilistic Model)은 원본 데이터를 한 번에 생성하지 않는다. 정방향 과정에서는 데이터를 점진적으로 가우스 노이즈에 가깝게 만들고, 역방향에서는 각 단계의 조건부 분포를 신경망으로 근사한다. 생성 모델 학습을 이해하려면 신경망 구조보다 먼저 어떤 확률 변수가 주어지며 어느 분포를 추정하는지 구분해야 한다.

## 1. 정방향 과정과 닫힌 형태
분산 스케줄 β_t가 0과 1 사이에 있을 때 α_t=1−β_t, 누적 곱 ᾱ_t=∏_{s≤t} α_s로 정의한다. 한 단계에서 x_t = √α_t x_(t−1) + √β_t ε_t이며 ε_t는 독립 표준 가우스다. 독립 정규분포의 선형 결합은 정규분포이므로 평균과 분산을 재귀적으로 정리하면 q(x_t|x_0)=N(√ᾱ_t x_0,(1−ᾱ_t)I)이다.

따라서 모든 이전 상태를 계산할 필요 없이 하나의 노이즈 ε를 샘플링해 x_t=√ᾱ_t x_0+√(1−ᾱ_t)ε를 만들 수 있다. 훈련 시 임의의 t를 뽑는 이유다. ᾱ_t가 충분히 0에 가까워지면 x_T의 분포가 표준 정규분포에 가까워진다.

## 2. 역방향 사후분포와 모델 추정
x_0까지 알려져 있다면 베이즈 법칙으로 사후분포 q(x_(t−1)|x_t,x_0)를 구할 수 있다. 가우스 완전제곱을 정리하면 분산 β̃_t = β_t(1−ᾱ_(t−1))/(1−ᾱ_t), 평균 μ̃_t = [√ᾱ_(t−1)β_t x_0 + √α_t(1−ᾱ_(t−1))x_t]/(1−ᾱ_t)가 된다.

실제 생성 과정에서는 x_0를 모르기 때문에 ε_θ(x_t,t)를 신경망으로 추정한다. 이를 이용한 평균 표현은 μ_θ=(x_t−β_t ε_θ/√(1−ᾱ_t))/√α_t이다. DDPM의 변분 하한(ELBO)은 조건부 KL 발산 항으로 분해되며, 정해진 역분산에서는 평균 오차가 노이즈 예측 오차에 대응한다. 실용적인 단순화 손실 E||ε−ε_θ(x_t,t)||²는 그 가중치를 바꾼 목적함수이지 ELBO 전체와 문자 그대로 동일하지 않다.

## 3. 수치 실험: 두 방식이 같은 분포인지 확인
아래 합성 실험은 3단계의 정방향 마르코프 연쇄와 닫힌 식의 평균·분산을 비교한다. t=3에서 ᾱ=0.504이므로 이론 평균은 약 1.420, 분산은 0.496이다. 몬테카를로 값이 이론에 가까워야 한다. 또한 마지막 출력의 사후분산은 약 0.169이다. 코드가 신경망을 학습하거나 이미지를 생성하는 예제는 아니지만, 노이즈 추가 공식 자체가 일관적인지 독립적으로 검증한다.


![(AI 심화) DDPM 확산 모델: 정방향 노이즈, 사후분포와 ε 예측 손실의 유도](/assets/images/ai-advanced/20270102/dl-ddpm-forward-noise-posterior.svg)

### 재현 가능한 Python 실험

```python
from random import Random
from math import sqrt
from statistics import mean, pvariance

rng = Random(7)
beta = [0.1, 0.2, 0.3]
alpha = [1-b for b in beta]
abar = [1.0]
for a in alpha:
    abar.append(abar[-1]*a)

x0 = 2.0
T = len(beta)
iterative, direct = [], []
for _ in range(40000):
    x = x0
    for a in alpha:
        x = sqrt(a)*x + sqrt(1-a)*rng.gauss(0,1)
    iterative.append(x)
    direct.append(sqrt(abar[T])*x0 +
                  sqrt(1-abar[T])*rng.gauss(0,1))

expected_mean = sqrt(abar[T])*x0
expected_var = 1-abar[T]
print("analytic", round(expected_mean,3), round(expected_var,3))
for name, xs in [("chain", iterative),("direct",direct)]:
    print(name, round(mean(xs),3), round(pvariance(xs),3))
    assert abs(mean(xs)-expected_mean) < 0.02
    assert abs(pvariance(xs)-expected_var) < 0.02

t = T
var = beta[t-1]*(1-abar[t-1])/(1-abar[t])
print("posterior variance", round(var,3))
```

실행 결과 (Python 표준 라이브러리, 고정 난수 시드):

```text
analytic 1.42 0.496
chain 1.422 0.493
direct 1.425 0.495
posterior variance 0.169
```

## 4. 설계 선택과 실패 모드
- ᾱ_t가 너무 빨리 감소하면 중간 단계의 정보 손실이 심해지고, 너무 천천히 감소하면 마지막 상태에서 데이터 성분이 많이 남을 수 있다. 신호 대 잡음 비율 SNR_t=ᾱ_t/(1−ᾱ_t)를 시간 단계별로 검토한다.
- 학습에 사용한 timestep 인덱스, 스케줄, 모델의 예측 대상(ε, x_0, v)을 샘플러와 일치시킨다. 서로 다른 매개변수화를 그대로 바꿔 끼우면 수식은 정상처럼 보여도 결과는 망가진다.
- 수백~수천 개의 역과정 연산은 추론 비용이 된다. 단계 수를 줄일 때 동일한 씨드만 비교하지 말고 여러 씨드와 품질·속도를 함께 기록한다.

이론과 실제 코드의 연결은 q(x_t|x_0), q(x_(t−1)|x_t,x_0), p_θ(x_(t−1)|x_t)의 차이를 이해하는 데서 시작한다.

## 참고 논문

- [Ho, Jain & Abbeel, Denoising Diffusion Probabilistic Models (2020)](https://arxiv.org/abs/2006.11239)
