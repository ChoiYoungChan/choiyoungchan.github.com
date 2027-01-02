---
title: "[AI 심화] Split Conformal Prediction: 유한 표본에서 예측 구간의 커버리지를 보장하는 방법"
excerpt: "교환가능성, 비적합도 점수의 순위, 보정 표본의 분위수 보정 및 분포 이동에서의 한계를 Python 실험으로 분석합니다."
description: "교환가능성, 비적합도 점수의 순위, 보정 표본의 분위수 보정 및 분포 이동에서의 한계를 Python 실험으로 분석합니다."
permalink: /ai/ml-split-conformal-prediction-finite-sample-coverage/
categories:
  - AI
tags:
  - "Conformal Prediction"
  - "Uncertainty Quantification"
  - "Regression"
  - "Exchangeability"
  - "Machine Learning"
  - "Python"
toc: true
toc_sticky: true
toc_label: "목차"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## 문제: 점 추정의 정확도와 불확실성은 다르다
배송 소요 시간 모델이 MAE 1시간을 기록했다고 하자. 이 정보만으로 개별 요청에 대해 90% 예측 구간을 제공할 수는 없다. 평균 오차가 작은 모델도 특정 환경에서 큰 오차를 낼 수 있다. 신경망이 출력한 분산 또한 그 자체로 빈도론적 커버리지를 보장하지 않는다. Conformal Prediction은 모델이 얼마나 복잡한지와 별개로, 별도의 보정 데이터에서 관측한 오차 순위를 이용해 집합을 구성하는 통계적 프레임워크다.

## 1. 교환가능성과 순위의 논리
훈련 표본으로 고정된 회귀 함수 f를 만들고, 별도의 보정 표본 n개에서 비적합도 점수 s_i = |y_i - f(x_i)|를 계산한다. 새로운 표본의 점수 s_(n+1)까지 합친 n+1개의 점수가 교환가능하다면, 동점이 없는 경우 새 점수의 순위는 1부터 n+1까지 균일하다. 동점이 있을 때에는 이 방법이 보수적일 수 있다.

목표 오차율을 α라 두면 k = ceil((n+1)(1-α))번째 보정 점수를 q로 선택한다. k > n이면 q = ∞를 사용한다. 새 입력 x에 대한 예측 집합은 [f(x)-q, f(x)+q]이다. 이렇게 하면 독립적인 학습 데이터 조건하에서 주변적(marginal) 커버리지 P(Y_new ∈ C(X_new)) ≥ 1-α를 얻는다. 이 보장은 모든 x에 대한 조건부 커버리지나 임의의 분포 이동에 대한 보장이 아니다.

예를 들어 n=19, α=0.1이면 k=18이며, 보정 오차 중 18번째 값을 사용한다. 단순히 n×0.9로 계산하거나 보간 분위수를 쓰면 작은 표본에서 순위 논리가 깨질 수 있다. 모델 학습 데이터와 보정 데이터의 분리도 필수다. 잔차를 최소화하도록 이미 학습한 표본을 보정에 재사용하면 순위 가정이 성립하지 않을 수 있다.

## 2. 실험: 교환가능성 가정을 깨면 무슨 일이 일어나는가
아래 예에서는 f를 이미 고정된 모형으로 두고, 보정과 테스트를 독립적으로 생성한다. 정상 데이터는 표준편차 1인 정규 잡음을 갖지만 이동 데이터에는 평균 오차 2를 더한다. 수치 예제는 통계 가정을 확인하기 위한 합성 데이터이며 특정 서비스 성능을 의미하지 않는다.

정상 데이터의 경험적 커버리지는 목표에 가까워야 하지만, 이동 데이터의 오차가 2만큼 커진 경우 같은 q를 써도 커버리지가 떨어진다. 이는 α를 바꾸면 해결되는 단순 튜닝 문제가 아니다. 실제 운영에서는 입력 분포 변화와 타임스탬프를 기록하고 최신 라벨로 재보정해야 한다.


![(AI 심화) Split Conformal Prediction: 유한 표본에서 예측 구간의 커버리지를 보장하는 방법](/assets/images/ai-advanced/20270102/ml-split-conformal-prediction-finite-sample-coverage.svg)

### 재현 가능한 Python 실험

```python
from math import ceil, inf
from random import Random

rng = Random(42)
def f(x):
    return 2 * x + 1

def sample(n, shift=0):
    result = []
    for _ in range(n):
        x = rng.uniform(-2, 2)
        y = f(x) + rng.gauss(0, 1) + shift
        result.append((x, y))
    return result

def calibrate(cal, alpha=0.1):
    n = len(cal)
    scores = sorted(abs(y-f(x)) for x,y in cal)
    k = ceil((n+1)*(1-alpha))
    return scores[k-1] if k <= n else inf

def coverage(test, q):
    return sum(abs(y-f(x)) <= q for x,y in test)/len(test)

q = calibrate(sample(500))
normal = coverage(sample(10000), q)
shifted = coverage(sample(10000, shift=2), q)
print(f"q={q:.3f}, width={2*q:.3f}")
print(f"same distribution={normal:.3f}, shift={shifted:.3f}")
assert 0.84 < normal < 0.96
assert shifted < normal
```

실행 결과 (Python 표준 라이브러리, 고정 난수 시드):

```text
q=1.684, width=3.367
same distribution=0.907, shift=0.382
```

## 3. 커버리지보다 중요한 실제 설계 선택
상수 폭 구간은 이분산 데이터에서 비효율적일 수 있다. 입력별 예상 스케일 σ(x)를 독립 학습 데이터로 추정하고 s_i = |y_i-f(x_i)|/max(σ(x_i),δ)로 정규화하면, 예측 구간의 폭을 입력별로 달리할 수 있다. 단, 예측 시 모든 점수 변환 규칙이 보정 때와 동일해야 한다.

검증 보고서에는 전체 커버리지, 평균 구간 폭, 그룹별 커버리지, 보정 표본 크기, 시간에 따른 분포 변화를 함께 적는다. 그룹 표본이 적으면 커버리지 추정 자체의 오차도 표시해야 한다. 커버리지에만 집중하여 구간을 과도하게 넓히는 모델은 실무에서 무용지물이 될 수 있다.

## 4. 강건한 적용을 위한 한계와 확인 항목
- 시계열에서는 순서가 있는 관측이 일반적으로 교환가능하지 않으므로 단순 무작위 분할의 보장을 그대로 주장하지 않는다.
- 테스트 라벨이 공개되기 전에 보정 및 평가 프로토콜을 고정한다.
- 훈련·보정·평가의 데이터 출처와 시간을 따로 추적하고, 분포가 변하면 구간 폭과 커버리지를 함께 재검토한다.

Conformal Prediction은 불확실성을 완전히 제거하는 방법이 아니라, 가정을 명시한 확률적 성능 목표를 제공하는 방법이다. 정확한 수학적 보장과 실제 배포 환경의 가정이 일치하는지 확인하는 것이 핵심이다.

## 참고 논문

- [Angelopoulos & Bates, A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification (2021)](https://arxiv.org/abs/2107.07511)
