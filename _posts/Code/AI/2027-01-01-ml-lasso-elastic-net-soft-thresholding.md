---
title: "[AI/ML] Lasso와 Elastic Net: Soft Thresholding으로 이해하는 희소 회귀"
excerpt: "L1·L2 정규화의 목적함수, 직교 설계에서 Lasso 해와 상관 특성 문제를 실험으로 분석합니다."
categories:
  - AI
tags:
  - Machine Learning
  - Lasso
  - Elastic Net
  - Regularization
  - Sparse Regression
toc: true
toc_sticky: true
date: 2027-01-01 00:50:57 +0900
last_modified_at: 2027-01-02 02:45:00 +0900
permalink: /ai/ml-lasso-elastic-net-soft-thresholding/
---

## 어떤 변수의 계수를 정확히 0으로 만들 수 있을까?

회귀 모델에서 입력 특성이 많을수록 불필요한 변수와 표본 잡음에 과적합할 가능성이 있다. Ridge(L2)는 계수의 크기를 연속적으로 줄이는 데 효과적이지만 일반적으로 계수를 정확히 0으로 만들지는 않는다. Lasso(L1)는 목적함수에 절댓값 벌점을 포함하여 희소한 해를 만들 수 있다.

## 1. 직교 설계에서의 Lasso 해

평균을 제거한 X와 y에 대해 다음 최적화 문제를 고려한다.

```text
min_w  (1/(2n)) ||y - Xw||₂² + λ Σ_j |w_j|
```

XᵀX/n = I인 직교 정규화 조건에서는 각 좌표를 독립적으로 계산할 수 있다. z_j = X_jᵀy/n이라 하면 상수항을 제외한 좌표별 목표는 (w_j-z_j)²/2+λ|w_j|이다.

```text
w_j = sign(z_j) · max(|z_j| - λ, 0)
```

이는 soft thresholding 연산이다. |z_j| ≤ λ이면 계수가 정확히 0이 된다. 일반적으로 X의 열이 직교하지 않을 때는 좌표 하강법 등으로 잔차를 갱신하면서 최적화를 수행한다.

## 2. Elastic Net 목적함수

L1과 L2를 결합하면 다음 형태가 된다.

```text
min_w  (1/(2n)) ||y-Xw||₂²
       + α ρ ||w||₁ + (α(1-ρ)/2)||w||₂²
```

ρ=1은 Lasso, 0<ρ<1은 Elastic Net 혼합에 해당한다. 서로 강하게 상관된 특성이 있을 때 Lasso는 표본 변화에 따라 선택되는 변수의 종류가 바뀔 수 있다. L2 항은 계수의 불안정성을 줄이는 효과가 있을 수 있다.

## 3. 상관된 데이터 실험

```python
import numpy as np
from sklearn.linear_model import Lasso, ElasticNet
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

rng = np.random.default_rng(1)
z = rng.normal(size=400)
X = np.column_stack([
    z + rng.normal(0, .03, len(z)),
    z + rng.normal(0, .03, len(z)),
    rng.normal(size=len(z))
])
y = 3*z + rng.normal(0, .5, len(z))

Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.25, random_state=7)
for reg in [Lasso(alpha=.1), ElasticNet(alpha=.1, l1_ratio=.5)]:
    model = make_pipeline(StandardScaler(), reg)
    model.fit(Xtr, ytr)
    pred = model.predict(Xte)
    print(type(reg).__name__, reg.coef_, mean_squared_error(yte, pred))
```

값은 설정에 따라 달라진다. 두 상관 특성에 계수가 어떻게 분배되는지와 검증 오차를 함께 비교한다. 표준화는 penalty가 변수의 단위에 지나치게 좌우되는 문제를 완화하는 데 중요하다. 의미상 물리 단위에 기반한 다른 벌점을 사용해야 하는 상황도 별도로 고려한다.

## 4. 검증 설계

α 및 ρ는 validation 또는 교차 검증으로 선택하고 테스트셋은 최종 평가에만 남긴다. 학습 표본을 bootstrap으로 여러 번 바꾼 뒤 계수가 0이 아닌 변수의 선택 빈도를 기록하면 안정성을 판단하는 데 도움이 된다.

희소 계수는 인과관계의 증명을 뜻하지 않는다. 상관된 변수 중 하나가 0으로 선택되었다고 실제로 의미가 없다고 결론 내려서는 안 된다.



![Soft thresholding — z = −2 → −1.3 — |z| ≤ 0.7 → 0 — z = 2 → 1.3](/assets/images/editorial/ml-lasso-elastic-net-soft-thresholding-deep-dive.svg)

*Soft thresholding 개념도 (설명용).* 

## 5. Soft thresholding을 미분으로 유도하기

좌표 목적함수 f(w)=½(w−z)²+λ|w|에서 w>0이면 도함수가 w−z+λ이고, w<0이면 w−z−λ이다. w=0에서는 서브그래디언트가 [−z−λ, −z+λ]이므로 |z|≤λ이면 0이 최적이다. 예를 들어 z=2.0, λ=0.7이면 1.3; z=−0.5이면 0; z=−2.0이면 −1.3이다. Elastic Net의 직교 설계에서도 L1 임계화 후 L2 항에 의해 추가 축소된다.

~~~python
import numpy as np
from sklearn.linear_model import Lasso, ElasticNet
X = np.array([[1.,1.],[1.,-1.],[-1.,1.],[-1.,-1.]])
y = X @ np.array([2., -.5])
alpha = .7
def soft(z, l):
    return np.sign(z)*np.maximum(np.abs(z)-l, 0.)
z = X.T @ y / len(y)
l = Lasso(alpha=alpha, fit_intercept=False, tol=1e-12).fit(X,y)
assert np.allclose(l.coef_, soft(z,alpha))
rho=.5
e = ElasticNet(alpha=alpha,l1_ratio=rho,
               fit_intercept=False,tol=1e-12).fit(X,y)
assert np.allclose(e.coef_, soft(z,alpha*rho)/(1+alpha*(1-rho)))
print(l.coef_, e.coef_)
~~~

Lasso는 [1.3, 0]이고 Elastic Net은 약 [1.2222, −0.1111]이다. 두 해의 차이는 λ/α가 의미하는 벌점 구성이 다르기 때문이다. 상관된 설계에서는 각 좌표의 잔차를 다른 좌표와 함께 갱신해야 하므로 단순 공식만으로 전체 해를 얻을 수 없다.

## 6. 실전 데이터 누수와 변수 안정성

제품 불량 예측에서 두 센서가 같은 온도 현상을 측정하면 Lasso가 어느 센서를 선택할지는 표본에 따라 달라질 수 있다. StandardScaler와 회귀 모델을 Pipeline 안에 두고 교차검증의 각 fold에서 학습한다. 사전에 전체 데이터를 scaling하면 검증 데이터 통계가 학습에 포함된다. 예측 성능과 선택 변수 빈도를 각각 기록하고, 해석은 별도 실험과 업무 지식으로 검증한다.

## 참고 자료

- [Tibshirani, Regression Shrinkage and Selection via the Lasso (1996)](https://doi.org/10.1111/j.2517-6161.1996.tb02080.x)
- [Zou and Hastie, Regularization and variable selection via the elastic net (2005)](https://doi.org/10.1111/j.1467-9868.2005.00503.x)
- [scikit-learn ElasticNet](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.ElasticNet.html)
