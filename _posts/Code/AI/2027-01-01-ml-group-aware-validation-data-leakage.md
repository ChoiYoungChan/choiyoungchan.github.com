---
title: "[AI·ML] 정확도 100%의 착시: 그룹 기반 검증으로 데이터 누수 차단하기"
excerpt: "반복 측정·사용자·장비별 데이터에서 행 단위 분할의 누수를 재현하고 GroupKFold와 독립 테스트 설계를 이해합니다."
categories:
  - "AI"
tags:
  - "Machine Learning"
  - "GroupKFold"
  - "Data Leakage"
  - "Validation"
  - "Python"
toc: true
toc_sticky: true
date: 2027-01-01 14:32:31 +0900
last_modified_at: 2027-01-02
permalink: /ai/ml-group-aware-validation-data-leakage/
---

## 정확도는 높지만 새 고객에서는 작동하지 않는 모델

동일한 장비의 진동 데이터를 1초 단위로 수집했다고 하자. 데이터 100만 행을 무작위로 섞어 80% 학습, 20% 검증으로 나누면 학습에 있었던 장비가 검증에도 등장할 가능성이 높다. 분류기가 결함의 일반적 특징 대신 장비마다 고유한 신호 특성을 외웠어도 검증 점수가 높을 수 있다.

이 문제는 과적합과 관련되지만 단순히 정규화나 Dropout을 추가한다고 해결되지 않는다. 검증 데이터가 실제 배포 상황을 대변하는지를 먼저 확인해야 한다.

## 1. 행의 독립성 가정이 틀어지는 이유

그룹 g에서 j번째 관측값을 x(g,j)라고 하자. 같은 환자, 사용자, 물리 장비, 제품 배치 또는 원본 문서에서 얻은 관측은 공유 잠재 요인 z(g)에 의해 상관될 수 있다.

~~~text
x(g,j) = f(z(g), 관측별 변화) + noise(g,j)
~~~

새 그룹에 일반화해야 한다면 검증에 들어가는 그룹은 학습 그룹과 겹치지 않아야 한다. 그렇지 않으면 검증 위험도는 이미 본 그룹에 대한 조건부 위험도에 가까워진다. 독립 행이라고 간주한 표준 오차도 과소평가될 수 있다.

그룹 누수는 정답 열을 직접 넣는 것과 다르다. 장비 일련번호를 없애더라도 이미지 배경이나 측정 기기의 보정 특성이 ID의 대리 변수가 될 수 있다.

## 2. 최소 재현 실험: 120개 행의 함정

12개 그룹에 각각 10개 관측값이 있고, 각 그룹의 이진 라벨은 고정돼 있다고 하자. 아래 조회 기반 분류기는 본 그룹의 다수 라벨을 기억하고 보지 못한 그룹에는 전체 학습 다수 라벨을 출력한다. 신호의 일반적 규칙을 학습하지 않는 의도적인 대조군이다.


~~~python
from collections import Counter

rows = [(g, g % 2) for g in range(12) for _ in range(10)]

def fit_lookup(train):
    votes = {}
    for group, label in train:
        votes.setdefault(group, Counter())[label] += 1
    known = {g: c.most_common(1)[0][0] for g, c in votes.items()}
    fallback = Counter(y for _, y in train).most_common(1)[0][0]
    return lambda g: known.get(g, fallback)

def evaluate(train, test):
    predict = fit_lookup(train)
    overlap = {g for g, _ in train} & {g for g, _ in test}
    accuracy = sum(predict(g) == y for g, y in test) / len(test)
    return len(overlap), accuracy

# Every group contributes eight train rows and two test rows.
row_train = [r for i, r in enumerate(rows) if i % 10 < 8]
row_test = [r for i, r in enumerate(rows) if i % 10 >= 8]

# Four completely unseen groups, with balanced binary labels.
group_train = [r for r in rows if r[0] < 8]
group_test = [r for r in rows if r[0] >= 8]

assert evaluate(row_train, row_test) == (12, 1.0)
assert evaluate(group_train, group_test) == (0, 0.5)
for name, train, test in [
    ("row", row_train, row_test),
    ("group", group_train, group_test),
]:
    overlap, accuracy = evaluate(train, test)
    print(f"{name}: overlap={overlap}, accuracy={accuracy:.2f}")
~~~

실행 결과는 row: overlap=12, accuracy=1.00 및 group: overlap=0, accuracy=0.50이다. 행 분할은 각 그룹마다 8개 학습 행과 2개 테스트 행을 둔다. 그룹 분할은 마지막 4개 그룹의 모든 행을 보류한다. 두 테스트의 행 수는 다르지만 핵심은 데이터 크기가 아니라 본 그룹을 평가하는지 여부다. 균형 잡힌 합성 데이터의 0.50이 일반적인 실제 데이터의 성능이라는 뜻은 아니다.

## 3. GroupKFold와 Pipeline의 역할

실제 데이터에서는 동일 그룹이 학습과 검증에 동시에 들어가지 않도록 GroupKFold를 고려한다. 최소 다섯 개 그룹이 있어야 5-fold를 구성할 수 있고, 모든 fold의 클래스 분포도 확인해야 한다.

다음은 NumPy 배열 X, y, groups가 준비된 이진 분류 예시다. X에는 추론 시점에서 확보할 수 있는 특징만 넣고 그룹 ID를 별도 배열로 둔다.

~~~python
from sklearn.model_selection import GroupKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

# X: available-at-prediction features; y: labels; groups: entity IDs
pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))
cv = GroupKFold(n_splits=5)
for train, test in cv.split(X, y, groups):
    assert not (set(groups[train]) & set(groups[test]))
scores = cross_val_score(pipe, X, y, groups=groups, cv=cv,
                         scoring="balanced_accuracy")
~~~

스케일러를 분할 전에 전체 데이터에 fit하지 않고 Pipeline 안에 넣는다. 각 fold의 학습 데이터만으로 스케일링 통계와 모델 계수를 계산해야 하기 때문이다. 라벨을 활용하는 특징 선택, 결측치 처리, target encoding, 데이터 증강 역시 같은 원칙을 따른다. 일부 fold가 한 클래스만 포함하면 지표와 모델 학습이 불안정할 수 있으므로 그룹 기반 층화 또는 split 설계를 검토한다.

## 4. 평가와 실제 사용 상황을 정렬한다

| 배포 상황 | 검증 설계 |
| --- | --- |
| 기존 장비의 다음 관측 예측 | 시간 순서 분할, 과거 정보만 사용 |
| 처음 보는 장비에 적용 | 장비 ID 그룹 분리 |
| 신규 병원 또는 공장에 적용 | 사이트 단위로 보류 |
| 여러 시점의 신규 고객 | 그룹과 시간 제약을 동시에 고려 |

시계열에서 미래의 측정 데이터를 학습에 사용해 과거를 예측하는 문제는 그룹 분할만으로 해결되지 않는다. 미래 구간과 신규 그룹을 동시에 holdout할 필요가 있다. 동일 환자의 여러 영상이나 문서의 여러 chunk는 원본 ID를 기준으로 같은 그룹에 넣는다.

## 5. 성능 결과를 신뢰하기 위한 체크리스트

- 분할 전 그룹별 표본 수와 클래스 분포, 중복 원본을 확인한다.
- 학습·검증·최종 테스트 그룹 교집합이 비어 있는지 검사한다.
- 내부 검증으로 하이퍼파라미터를 고르고, 독립 테스트는 마지막에 사용한다. 모델 선택에 반복 사용한 테스트는 더 이상 독립적인 최종 테스트가 아니다.
- 정확도 외 balanced accuracy, 클래스별 recall, 그룹별 성능을 확인한다. 관측수가 많은 그룹이 평균을 지배하는 경우 그룹 단위 macro 평균도 비교한다.
- 불확도 평가에서는 같은 그룹의 행들을 독립적인 표본으로 간주하지 않고 그룹 단위 재표집 등을 검토한다.

검증 방식이 바뀌자 점수가 낮아졌다면 모델이 갑자기 나빠진 것이 아니다. 이전 숫자가 다른 질문에 답하고 있었을 수 있다. 실제 배포의 단위를 기준으로 데이터를 나누는 것이 더 신뢰할 수 있는 개선의 출발점이다.



## 6. ID 열을 빼도 누수가 남는 경우를 재현

그룹 번호 열을 직접 넣지 않아도 공유 장비 특성이 그룹을 식별할 수 있다. 아래는 그룹별 임의 벡터 fingerprint를 관측마다 작은 잡음과 함께 제공한다. 그룹의 레이블도 무작위로 지정했으므로 새로운 그룹의 일반적인 예측 규칙은 없다. KNN으로 행 분할과 그룹 분할을 비교한다.

![그룹 ID 대리 변수의 누수](/assets/images/editorial/ai-ml-group-aware-validation-data-leakage-deep-dive.svg)

*같은 그룹 fingerprint → Row split: 기억 → Group split: 신규 평가*

~~~python
import numpy as np
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import GroupShuffleSplit,train_test_split
from sklearn.metrics import accuracy_score
rng=np.random.default_rng(42)
g=np.repeat(np.arange(50),20)
fingerprint=rng.normal(size=(50,12))
labels=rng.permutation(np.tile([0,1],25))
X=fingerprint[g]+rng.normal(scale=.01,size=(len(g),12))
y=labels[g]
idx=np.arange(len(g))
rtr,rte=train_test_split(idx,test_size=.3,random_state=42)
gtr,gte=next(GroupShuffleSplit(n_splits=1,test_size=.3,
                               random_state=42).split(X,y,g))
for name,tr,te in [("row",rtr,rte),("group",gtr,gte)]:
    model=KNeighborsClassifier(n_neighbors=1).fit(X[tr],y[tr])
    print(name,len(set(g[tr])&set(g[te])),
          round(accuracy_score(y[te],model.predict(X[te])),3))
assert not set(g[gtr])&set(g[gte])
~~~

실제 출력은 row: 겹친 그룹 50, 정확도 1.0; group: 겹친 그룹 0, 정확도 0.4였다. 이 실험의 숫자는 합성 데이터 및 seed에 따른 측정 결과이며 다른 실제 데이터에 적용할 수 없다. GroupShuffleSplit은 그룹 기준으로 나누기 때문에 표본 수 비율과 클래스 균형이 정확히 맞지 않을 수 있다. 최종 성능은 그룹별 표본 편향도 조사하고, 필요하면 StratifiedGroupKFold를 검토한다. 사용자나 장비에 대한 추론이 아니라 한 번 본 그룹만 예측한다면 행 분할이 실제 배포를 대변하는지 별도로 판단한다.

## 참고 자료

- [scikit-learn: Cross-validation for grouped data](https://scikit-learn.org/stable/modules/cross_validation.html#cross-validation-iterators-for-grouped-data)
- [GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html)
- [Common pitfalls: data leakage](https://scikit-learn.org/stable/common_pitfalls.html)