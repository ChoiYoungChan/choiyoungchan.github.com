---
title: "[AI/ML] 과적합과 Bias-Variance 분해: 회귀 모델의 일반화 오차 분석"
excerpt: "제곱 오차의 편향·분산·불가약 오차 분해를 유도하고 다항 회귀와 Ridge 정규화를 반복 실험합니다."
categories:
  - AI
tags:
  - Machine Learning
  - Overfitting
  - Bias Variance
  - Regularization
  - Regression
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /ai/ml-bias-variance-overfitting/
---

## 훈련 오차가 0에 가까운데 테스트 성능이 낮은 이유

모델의 표현력이 충분히 높으면 훈련 데이터에 존재하는 신호뿐 아니라 우연한 잡음까지 학습할 수 있다. 예를 들어 샘플 20개에 고차 다항식을 맞추면 훈련 RMSE는 매우 낮지만 다른 표본에서 오차가 크게 증가할 수 있다.

과적합을 정량적으로 이해하려면 학습 알고리즘의 출력 자체가 훈련 데이터에 따라 달라지는 확률변수라는 점을 고려해야 한다.

## 1. 기대 제곱 오차 분해

회귀 문제에서 관측값은 y = f(x) + ε, E[ε|x]=0, Var(ε|x)=σ²라고 가정한다. 독립적인 훈련 집합 D에서 학습한 모델을 f̂_D(x), 그 기대를 m(x)=E_D[f̂_D(x)]라고 두자.

고정된 새 입력 x에서 새로운 관측값 y와 예측의 기대 제곱 오차는 다음과 같다.

```text
E_D,ε[(y - f̂_D(x))²]
 = E[(f(x) - m(x) + m(x) - f̂_D(x) + ε)²]
 = (f(x) - m(x))²
   + E_D[(f̂_D(x) - m(x))²]
   + σ²
 = bias² + variance + irreducible noise
```

교차항이 사라지는 이유는 m(x)의 정의로 E_D[m-f̂_D]=0이고 새로운 ε가 훈련 집합과 독립이며 평균 0이기 때문이다. 오차의 종류가 제곱 오차가 아니거나 평가 데이터와 훈련 데이터가 독립적이지 않은 경우에는 이 형태를 그대로 적용할 수 없다.

## 2. 반복 표본으로 분해 수치 추정

다음 실험에서는 실제 함수 f를 알고 있으므로 편향과 분산을 근사할 수 있다. 훈련 입력은 [-1,1]에서 무작위 생성하고 고정된 평가 그리드에서 모델의 예측들을 비교한다.

```python
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.linear_model import Ridge

rng = np.random.default_rng(42)
grid = np.linspace(-1, 1, 200).reshape(-1, 1)
truth = np.sin(3 * grid[:, 0])
sigma = 0.15

# 모든 모델이 동일한 훈련 표본 묶음을 사용
datasets = []
for _ in range(100):
    x = rng.uniform(-1, 1, size=(20, 1))
    y = np.sin(3 * x[:, 0]) + rng.normal(0, sigma, size=20)
    datasets.append((x, y))

for degree, alpha in [(2, 1e-3), (12, 1e-8), (12, 1.0)]:
    predictions = []
    train_mse = []
    for x, y in datasets:
        model = make_pipeline(
            PolynomialFeatures(degree, include_bias=False),
            StandardScaler(),
            Ridge(alpha=alpha)
        )
        model.fit(x, y)
        predictions.append(model.predict(grid))
        train_mse.append(np.mean((model.predict(x) - y)**2))

    p = np.asarray(predictions)
    bias2 = np.mean((p.mean(axis=0) - truth)**2)
    variance = np.mean(p.var(axis=0))
    expected_mse = bias2 + variance + sigma**2
    print(degree, alpha, np.mean(train_mse), bias2, variance, expected_mse)
```

출력 수치는 설치된 라이브러리와 수치 연산 환경에 따라 달라질 수 있다. 관찰할 핵심은 2차 모델의 구조적 편향, 정규화가 약한 고차 모델의 높은 표본 민감성, Ridge가 그 민감성을 어떻게 낮추는지이다. 특정 데이터에서 복잡도 증가가 항상 분산만 증가시킨다는 보편 법칙은 아니다.

## 3. Ridge가 해결하는 문제

Ridge는 잔차 제곱합에 λ‖w‖²의 벌점을 더한다. 특성 행렬 X의 특이값이 작은 방향은 잡음에 민감할 수 있는데, 정규화는 계수 크기를 억제하며 그런 방향의 불안정성을 줄인다. 대신 편향이 증가할 수 있으므로 λ의 선택은 검증 데이터에 근거해야 한다.

실제 모델의 최적 λ를 고르려면 학습과 검증 데이터를 분리해야 한다. 위 코드의 Pipeline은 특성 변환과 정규화를 개별 학습 집합 내부에서 적합시켜 전처리 누출을 방지한다.

## 4. 실제 데이터로 검증할 때 주의할 점

실제 데이터의 f(x)는 알려져 있지 않으므로 위처럼 bias²를 직접 측정할 수 없다. 일반화 성능은 별도 테스트 집합, 반복 교차 검증 및 신뢰 구간을 사용해 추정한다. 시간 순서 데이터를 무작위로 섞거나 동일 환자의 기록을 훈련·시험 양쪽에 놓으면 성능을 과대평가할 수 있다.

- 그룹 데이터: GroupKFold 등 그룹 단위 분할.
- 시간 데이터: 과거 학습 및 미래 평가.
- 하이퍼파라미터 반복 선택: 독립 최종 테스트 또는 nested CV.
- 데이터가 작으면 평균 점수뿐 아니라 분할 간 편차도 기록.


## 분해식의 수치 검산과 독립 잡음

![분해식의 수치 검산과 독립 잡음](/assets/images/editorial/ai-ml-bias-variance-overfitting-deep-dive.svg)

훈련 표본별 예측을 행으로, 평가 입력을 열로 두면 평균 예측과 분산을 계산할 수 있습니다. 평가 데이터 생성만 분리하여 제곱 손실 분해가 성립하는지 확인합니다. 아래는 회귀 학습 자체가 아니라 가상의 추정기 예측 분포입니다.

~~~python
import numpy as np
rng=np.random.default_rng(7)
x=np.linspace(-1,1,100)
f=np.sin(3*x)
# synthetic prediction samples at fixed x; the estimator has varying intercept errors
errors=rng.normal(0,.4,(500,1))
p=f[None,:]+.2+errors
bias2=np.mean((p.mean(0)-f)**2)
variance=np.mean(p.var(0))
mse=np.mean((p-f)**2)
assert np.isclose(mse,bias2+variance)
print(bias2,variance,mse)
noise=rng.normal(0,.15,(500,100))
observed=np.mean((p-(f+noise))**2)
assert abs(observed-(mse+.15**2))<.01
print("noisy test MSE",observed,"theoretical estimate",mse+.15**2)
~~~

무잡음 정답에 대한 평균 제곱 오차는 경험적 bias²+variance와 수치적으로 같습니다. 독립 잡음을 추가하면 기대 오차에 0.15²이 더해집니다. 유한 반복 및 표본 때문에 observed와 기대값은 완전히 같지는 않습니다. 실제 100회 Ridge 실험 결과(이 환경에서 측정)는 다음과 같습니다.

| degree / alpha | train MSE | bias² | variance | 기대 test MSE |
|---|---:|---:|---:|---:|
| 2 / 0.001 | 0.1460 | 0.1708 | 0.0694 | 0.2627 |
| 12 / 1e-8 | 0.0084 | 466.98 | 56470.15 | 56937.15 |
| 12 / 1 | 0.0450 | 0.0651 | 0.4794 | 0.5669 |

고차 약한 정규화 모델에서 훈련 오차는 낮지만 표본 외 예측 분산이 매우 크며, Ridge가 이를 줄였어도 이 실험의 2차 모델보다 기대 오차는 큽니다. 기존 Ridge 실험에서 regularization은 표준화된 특성 공간의 계수에 벌점을 주므로 원래 다항식 계수와 크기를 직접 비교하면 안 됩니다. 실제 학습곡선은 훈련 데이터 수에 따라 train/test MSE를 함께 그려 데이터 추가가 분산을 줄이는지 확인하고, λ는 검증 점수로 선택한 뒤 독립 테스트를 마지막 1회 사용합니다. 구조가 다른 모델은 편향·분산 거동도 달라질 수 있습니다.

## 참고 자료

- [scikit-learn: Bias-variance decomposition 예제](https://scikit-learn.org/stable/auto_examples/ensemble/plot_bias_variance.html)
- [scikit-learn: Ridge 회귀](https://scikit-learn.org/stable/modules/linear_model.html#ridge-regression-and-classification)
- [scikit-learn: 데이터 누출 등 common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html)

[Top](#){: .btn .btn--primary }{: .align-right}
