---
title: "[AI/ML] 불균형 데이터 분류: Accuracy가 높은데 이상 탐지를 실패하는 이유"
excerpt: "클래스 불균형, Precision-Recall 곡선, Average Precision, 임계값 선택과 가중 손실의 차이를 분석합니다."
categories:
  - AI
tags:
  - Machine Learning
  - Class Imbalance
  - Precision Recall
  - Average Precision
  - Classification
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 04:10:00 +0900
permalink: /ai/ml-class-imbalance-precision-recall/
---

## 정확도 99%가 좋은 모델이 아닐 수 있다

정상 부품 990개와 불량 부품 10개가 있는 데이터셋에서 모든 샘플을 정상으로 분류하면 accuracy는 99%다. 하지만 불량을 하나도 검출하지 못한다. 불균형 분류에서는 잘 맞힌 전체 비율보다 어떤 오류가 발생하는지 확인해야 한다.

양성(검출 대상)에 대한 지표는 다음과 같다.

```text
Precision = TP / (TP + FP)
Recall    = TP / (TP + FN)
F1        = 2 × Precision × Recall / (Precision + Recall)
```

False Positive와 False Negative의 업무 비용이 다르면 F1만으로 최적 모델을 결정할 수 없다.

## 1. PR 곡선과 Average Precision

임계값을 변경하면서 positive로 분류하는 범위가 바뀌므로 precision과 recall도 달라진다. Precision-Recall 곡선은 양성 클래스에 초점을 맞춘다. Average Precision(AP)은 recall 증가량으로 해당 구간의 precision을 가중하여 합친 값이다. 일반적인 사다리꼴 적분 방식의 PR-AUC와 수치가 항상 같지는 않다.

```python
import numpy as np
from sklearn.metrics import (
    accuracy_score, average_precision_score,
    precision_score, recall_score, confusion_matrix
)

y = np.array([0] * 990 + [1] * 10)
# 모든 샘플에 동일 점수: 순위 정보 없음
scores = np.full(len(y), 0.01)
pred = scores >= 0.5

assert np.isclose(accuracy_score(y, pred), 0.99)
assert recall_score(y, pred, zero_division=0) == 0
assert np.isclose(average_precision_score(y, scores), 0.01)
print(confusion_matrix(y, pred))
```

무작위 순위의 기준 AP는 대략 양성 비율에 해당한다. 예제의 동점 점수에서는 AP=0.01이다. 다른 집단의 양성 비율이 다르면 AP나 precision 자체도 달라지므로 모델 비교 시 같은 평가 집단을 사용한다.

## 2. 학습 시 가중 손실과 샘플링

이진 cross entropy의 클래스 가중 형태는 다음과 같다.

```text
L = -w₁ y log(p) - w₀ (1-y) log(1-p)
```

양성에 더 높은 가중치를 주면 최적화 과정에서 양성 오류가 상대적으로 중요해진다. 그렇다고 원래 분포에 대한 확률 보정이 자동으로 유지되는 것은 아니다. Oversampling, undersampling도 훈련 데이터 분포를 바꾸므로 실제 운영 분포에서 평가하고 필요한 경우 확률 보정을 별도로 수행한다.

## 3. 임계값을 비용에 맞추는 실험

```python
from sklearn.metrics import confusion_matrix

def threshold_cost(y, scores, threshold, fp_cost, fn_cost):
    pred = scores >= threshold
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return fp * fp_cost + fn * fn_cost

# 임계값 선택은 검증셋에서만 수행
y_val = np.array([0, 0, 1, 0, 1, 1])
s_val = np.array([.1, .3, .4, .5, .6, .8])
thresholds = np.unique(np.r_[0.0, s_val, 1.0])
best = min(thresholds,
           key=lambda t: threshold_cost(y_val, s_val, t, 1, 5))
print(best)
```

위 예시는 False Negative 비용을 5, False Positive 비용을 1로 둔 가상의 모델이다. 실제 비용은 제품과 업무 절차에 근거해야 한다. 비용이 선형이고 확률 p가 정확하게 보정되었다면 양성으로 예측할 기준은 p ≥ C_FP/(C_FP+C_FN)에서 유도할 수 있다.

## 4. 검증할 때

훈련, 임계값 선택, 최종 테스트 데이터를 분리하고 불균형 비율을 기록한다. Oversampling은 훈련 split에만 적용한다. 반복 샘플이 검증셋에도 들어가면 일반화 성능을 과대평가한다. 모델 비교 보고서에는 양성 수, confusion matrix, AP, precision-recall 곡선, 업무 임계값에서의 오차를 함께 제공한다.


![확률 순위와 운영 분류 임계값을 구분하여 평가한다.](/assets/images/editorial/ai-ml-class-imbalance-precision-recall-deep-dive.svg)

*확률 순위와 운영 분류 임계값을 구분하여 평가한다.*

## 5. 동일한 점수에서 임계값을 바꾸면 무엇이 달라지는가?

10개 불량 중 8개 검출, 정상 990개 중 40개를 오탐했다고 가정한다. Recall은 80%, precision은 8/48=16.7%이며 사람은 48건을 확인해야 한다. 임계값을 낮춰 recall 100%, FP 120건이면 검토량은 130건으로 증가한다. 업무 비용에 따라 선택은 달라진다.

~~~python
from sklearn.metrics import precision_score, recall_score
import numpy as np
y=np.array([1]*10+[0]*990)
pred1=np.array([1]*8+[0]*2+[1]*40+[0]*950)
pred2=np.array([1]*10+[1]*120+[0]*870)
assert np.isclose(precision_score(y,pred1),8/48)
assert np.isclose(recall_score(y,pred1),.8)
assert recall_score(y,pred2)==1
for fn_cost in [10,100]:
    costs=[40+2*fn_cost,120]
    print(fn_cost,costs)
~~~

FP 1단위, FN 10단위이면 첫 모델의 비용이 60이고 두 번째는 120이다. FN 100단위이면 각각 240과 120으로 순위가 뒤집힌다. 이는 비용 추정치에 대한 민감도 분석이며 실제 작업 비용이나 오류 위험이 선형이라는 보장은 없다. 검증 데이터에서 최소 recall, 최대 일일 검토량 등을 추가 제약으로 정하고 독립 테스트 데이터에서 최종 지표를 계산한다. test prevalence가 운영과 다르면 precision은 운영에서 달라질 수 있다.

## 참고 자료

- [scikit-learn: Precision-Recall](https://scikit-learn.org/stable/auto_examples/model_selection/plot_precision_recall.html)
- [scikit-learn: average_precision_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html)
- [Davis and Goadrich, The Relationship Between Precision-Recall and ROC Curves (2006)](https://doi.org/10.1145/1143844.1143874)