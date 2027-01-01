---
title: "[AI/ML] 확률 보정과 ECE: 모델의 90% 확신은 실제로 얼마나 정확할까?"
excerpt: "분류 확률의 calibration, reliability diagram, ECE와 Brier score를 정의하고 재현 가능한 NumPy 계산을 실습합니다."
categories:
  - AI
tags:
  - Machine Learning
  - Calibration
  - ECE
  - Brier Score
  - Classification
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 04:40:00 +0900
permalink: /ai/ml-probability-calibration-ece-brier/
---

## 정확도와 예측 확률은 다른 정보다

분류 모델이 양성일 확률을 90%로 예측한 샘플 중 실제로 60%만 양성이라면 모델은 지나치게 확신한다. 분류 정확도가 높더라도 확률의 크기가 실제 위험도와 맞지 않을 수 있다. 품질 검사, 이상 감지, 의사결정 우선순위화에서 보정(calibration)을 별도로 평가해야 하는 이유다.

이진 분류에서 예측 확률 p̂가 잘 보정되어 있다는 이상적인 조건은 P(Y=1 | p̂=p)=p이다. 데이터가 유한하므로 개별 확률값의 조건부 빈도를 정확히 추정할 수는 없다. 보통 구간별 평균 예측 확률과 양성 빈도를 비교한다.

## 1. ECE(Expected Calibration Error)

확률 구간을 B₁,…,B_M으로 나누고 다음을 계산한다.

```text
ECE = Σ_m (|B_m| / n) × |mean(p̂ in B_m) - mean(y in B_m)|
```

다음 구현은 이진 양성 확률의 구간별 오차를 계산한다. 다중 분류 top-label confidence ECE와는 정의가 다를 수 있다.

```python
import numpy as np

def calibration_stats(y, p, bins=10):
    y = np.asarray(y, dtype=float)
    p = np.asarray(p, dtype=float)
    if y.ndim != 1 or y.shape != p.shape or y.size == 0:
        raise ValueError("matching nonempty 1D arrays required")
    if not np.isin(y, [0, 1]).all() or not np.isfinite(p).all():
        raise ValueError("binary labels and finite probabilities required")
    if np.any((p < 0) | (p > 1)) or bins <= 0:
        raise ValueError("invalid probabilities or bins")

    index = np.minimum((p * bins).astype(int), bins - 1)
    ece = 0.0
    rows = []
    for b in range(bins):
        mask = index == b
        if not mask.any():
            continue
        mean_p, freq = p[mask].mean(), y[mask].mean()
        count = int(mask.sum())
        ece += count / len(y) * abs(mean_p - freq)
        rows.append((count, mean_p, freq))

    brier = np.mean((p - y) ** 2)
    return ece, brier, rows

y = [1, 0, 1, 0]
p = [0.9, 0.9, 0.2, 0.2]
ece, brier, rows = calibration_stats(y, p)
assert np.isclose(ece, 0.35)
assert np.isclose(brier, 0.375)
```

여기서 0.9 구간의 실제 양성 비율은 0.5, 0.2 구간도 0.5다. 두 구간의 오차는 각각 0.4와 0.3이며 같은 가중치로 평균하면 ECE는 0.35가 된다.

## 2. Brier score와 reliability diagram

Brier score는 평균 제곱 확률 오차 E[(p̂-y)²]이며 작을수록 좋다. 단순 ECE와 달리 샘플별 확률 예측의 품질에 반응한다. Reliability diagram의 x축에는 구간 평균 확률, y축에는 관측 양성률을 배치한다. 대각선에 가까우면 해당 구간에서 보정이 양호하다.

빈도가 낮은 구간의 평균은 불안정할 수 있다. ECE 숫자 하나만 비교하지 말고 구간별 샘플 수, 신뢰구간 및 Brier score도 기록해야 한다.

## 3. 보정 방법

- Platt scaling: 모델 점수에서 로지스틱 회귀로 확률을 다시 추정한다.
- Isotonic regression: 단조 증가하는 비모수적 변환을 학습한다. 작은 보정 데이터에서 과적합할 수 있다.
- Temperature scaling: softmax 로짓을 양의 스칼라 T로 나눈 뒤 확률을 계산한다.

보정기는 훈련 데이터의 예측이 아니라 별도 calibration 데이터나 적절한 교차 검증 예측으로 학습한다. 최종 평가는 보정 학습에도 사용하지 않은 독립 테스트 집합으로 수행한다. 데이터 분포가 변경되면 보정도 달라질 수 있다.

## 4. 모델 비교 실험

모델 A와 모델 B의 ROC-AUC, 정확도, ECE, Brier score를 같은 테스트 데이터에서 측정한다. 서로 다른 양성 비율의 테스트셋을 단순 비교하지 않는다. 보정 전후 ROC-AUC와 확률 지표를 함께 보고, 실제 업무 임계값에서의 정밀도·재현율도 확인한다. 의료 등의 고위험 용도에는 연구 실험만으로 배포 적합성을 판단하지 않는다.


![보정 곡선은 확률과 실제 양성 빈도 간 차이를 나타낸다.](/assets/images/editorial/ai-ml-probability-calibration-ece-brier-deep-dive.svg)

*보정 곡선은 확률과 실제 양성 빈도 간 차이를 나타낸다.*

## 5. 구간 개수에 따른 ECE 해석

ECE는 binning에 민감하다. 같은 데이터에서 한 구간 평균이 우연히 오차를 상쇄하면 보정이 좋아 보일 수 있다.

~~~python
for bins in [1,2,5,10,20]:
    e,b,rows=calibration_stats([1,0,1,0],[.9,.9,.2,.2],bins)
    print(bins,round(e,3),round(b,3))
assert np.isclose(calibration_stats([1,0,1,0],[.9,.9,.2,.2],1)[0],.05)
assert np.isclose(calibration_stats([1,0,1,0],[.9,.9,.2,.2],10)[0],.35)
~~~

bin 하나일 때 ECE는 0.05로 작지만 실제 두 영역의 오차를 제대로 반영하지 않는다. Brier는 두 경우 모두 0.375로 유지된다. 최종 비교에서는 동일 bin 설정을 유지하고 표본이 적은 구간에 Wilson interval이나 bootstrap 불확실성을 제시한다. equal-width 대신 quantile binning을 사용하면 구간별 표본 수를 비슷하게 할 수 있으나 동점 점수가 다수인 경우 경계가 중복될 수 있다.

Temperature scaling은 다중 클래스 logits의 argmax 순서를 유지하지만 확률 자체는 바뀐다. 확률로 자동 승인 임계값을 결정하는 시스템에서는 보정 전후 동일 임계값이 같은 업무량을 만든다고 가정하면 안 된다. 검증 세트에서 임계값을 다시 선택하고 독립 테스트에서 비용을 평가한다.

## 참고 자료

- [scikit-learn: Probability calibration](https://scikit-learn.org/stable/modules/calibration.html)
- [Guo et al., On Calibration of Modern Neural Networks (2017)](https://proceedings.mlr.press/v70/guo17a.html)