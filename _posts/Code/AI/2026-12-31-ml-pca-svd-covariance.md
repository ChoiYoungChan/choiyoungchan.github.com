---
title: "[AI/ML] PCA의 수학적 원리: 공분산 고유벡터와 SVD 기반 차원 축소"
excerpt: "분산을 최대화하는 주성분을 Rayleigh quotient로 유도하고 NumPy SVD로 차원 축소 및 재구성 오차를 확인합니다."
categories:
  - AI
tags:
  - Machine Learning
  - PCA
  - SVD
  - Linear Algebra
  - Dimensionality Reduction
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 03:15:00 +0900
permalink: /ai/ml-pca-svd-covariance/
---

## 많은 변수가 있다고 모델의 정보량이 반드시 늘어나는 것은 아니다

센서 100개의 측정값 중 여러 변수가 같은 물리적 현상을 반영한다면 상관관계가 높을 수 있다. PCA(Principal Component Analysis)는 변수의 선형 결합을 이용해 데이터의 분산이 큰 저차원 부분 공간을 찾는다.

PCA는 비지도 방법이므로 label의 예측에 중요한 방향을 반드시 유지하는 것은 아니다. 분산이 작은 방향에 특정 이상 신호가 존재하면 차원 축소 과정에서 정보가 사라질 수도 있다.

## 1. 최대 분산 방향의 유도

평균을 뺀 데이터 행렬 X의 shape을 n×d, 공분산 C = XᵀX/(n-1)라고 두자. 단위 벡터 w로 투영한 z=Xw의 분산은 wᵀCw이다.

```text
maximize   wᵀ C w
subject to wᵀ w = 1

L(w, λ) = wᵀ C w - λ(wᵀw - 1)
∇L = 2Cw - 2λw = 0
Cw = λw
```

따라서 가장 큰 고유값에 해당하는 고유벡터가 첫 번째 주성분 방향이다. 이전 주성분과 직교한다는 조건을 추가하면 다음 주성분 방향도 얻을 수 있다.

## 2. SVD로 공분산 구성 없이 계산

X=UΣVᵀ라면 C=VΣ²Vᵀ/(n-1)이다. 따라서 V의 열벡터가 주성분 방향이고 분산은 singular value의 제곱을 n-1로 나눈 값이다. 공분산 행렬을 직접 만들지 않는 SVD 방식은 수치 안정성 측면에서 유용할 수 있다.

```python
import numpy as np

rng = np.random.default_rng(42)
a = rng.normal(size=1000)
b = 2 * a + 0.1 * rng.normal(size=1000)
X = np.column_stack([a, b])

mean = X.mean(axis=0)
centered = X - mean
U, s, Vt = np.linalg.svd(centered, full_matrices=False)

k = 1
W = Vt[:k].T
Z = centered @ W
reconstructed = Z @ W.T + mean
variance = s ** 2 / (len(X) - 1)
ratio = variance[:k].sum() / variance.sum()

sse = ((X - reconstructed) ** 2).sum()
assert np.allclose(sse, (s[k:] ** 2).sum())
print("explained variance ratio:", ratio)
print("reconstruction SSE:", sse)
```

저차원 투영을 원래 공간으로 복원한 SSE는 버린 특이값 제곱의 합과 일치한다. 위 검증은 해당 중심화 데이터의 직교 PCA 재구성에 대한 것이다.

## 3. 표준화와 데이터 누출

단위가 다른 센서를 비교하는 상황에서는 분산 크기의 차이가 물리적 단위에서 비롯될 수 있다. 이 경우 StandardScaler를 PCA 앞에 적용하는 한 가지 방법이 있다. 반대로 원래 단위에서 분산의 차이가 중요한 경우에는 표준화가 해석을 바꿀 수 있다.

훈련/검증 분할을 한 뒤 훈련 데이터에서만 평균, 스케일, 주성분을 계산한다. 검증 데이터에서 독립적으로 PCA를 다시 수행하면 서로 다른 좌표계를 비교하게 된다. scikit-learn Pipeline을 이용하면 교차 검증 fold별로 적절히 적합시킬 수 있다.

## 4. 차원 수 선택 실험

k=1, 2, …를 바꾸며 설명 분산 비율, 재구성 오차, 실제 하위 업무의 성능을 각각 측정한다. 목적이 분류라면 validation 분류 성능도 기준에 포함한다. 이상 탐지라면 정상 데이터에서 학습한 PCA 재구성 오차가 이상 샘플과 구분되는지 검증할 수 있지만 이 또한 실제 이상 데이터로 실험해야 한다.

고유벡터의 부호는 임의적이고 고유값이 같은 부분 공간에서는 기저가 유일하지 않을 수 있다. 구현 비교 시 주성분 벡터가 문자 그대로 같아야 한다고 단정하지 않는다.



![PCA 투영 — 분산이 큰 방향 — 작은 결함 축 제거 — 검증 목적 성능 확인](/assets/images/editorial/ml-pca-svd-covariance-deep-dive.svg)

*PCA 투영 개념도 (설명용).*

## 5. 설명 분산 비율이 높은데 업무 신호를 잃는 사례

온도 변화가 큰 첫 센서와 작은 결함 신호를 담은 두 번째 센서를 가정하자. 첫 차원만 남기는 PCA는 데이터 분산 대부분을 설명하지만 결함 정보를 버릴 수 있다.

~~~python
import numpy as np
X=np.array([[-10.,-.1],[-10.,.1],[10.,-.1],[10.,.1]])
label=(X[:,1]>0).astype(int)
mean=X.mean(0)
_,s,Vt=np.linalg.svd(X-mean,full_matrices=False)
z=(X-mean)@Vt[:1].T
ratio=s[0]**2/(s**2).sum()
assert ratio>.999
assert z[0,0]==z[1,0] and label[0]!=label[1]
assert z[2,0]==z[3,0] and label[2]!=label[3]
print(ratio)
~~~

설명 분산 비율은 약 99.99%이지만 첫 센서 방향의 투영값만으로는 각 쌍의 이상 여부를 구분할 수 없다. 분류 모델의 성능, 재구성 오차, 이상 탐지 민감도를 실제 목적에 맞춰 함께 검증해야 한다.

## 6. 공분산 직접 분해와 SVD 비교

~~~python
import numpy as np
X=np.array([[1.,3.],[2.,5.],[4.,9.]])
Y=X-X.mean(0)
C=Y.T@Y/(len(X)-1)
vals,vecs=np.linalg.eigh(C)
_,s,Vt=np.linalg.svd(Y,full_matrices=False)
assert np.allclose(vals[::-1],s**2/(len(X)-1))
assert np.allclose(abs(vecs[:,-1]@Vt[0]),1.)
~~~

근접한 고유값의 경우 고유벡터 하나를 비교하는 것보다 부분 공간 projection 행렬을 비교하는 편이 낫다. d가 크면 공분산 d×d를 직접 만들 때 메모리 비용이 커져 SVD나 randomized SVD를 검토한다. 매우 큰 희소 데이터는 중심화가 희소성을 없앨 수 있으므로 TruncatedSVD 등 모델의 목적과 전처리에 맞는 대안을 선택한다.

## 참고 자료

- [NumPy linalg.svd 공식 문서](https://numpy.org/doc/stable/reference/generated/numpy.linalg.svd.html)
- [scikit-learn PCA](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html)
- [Pearson, On lines and planes of closest fit (1901)](https://doi.org/10.1080/14786440109462720)
