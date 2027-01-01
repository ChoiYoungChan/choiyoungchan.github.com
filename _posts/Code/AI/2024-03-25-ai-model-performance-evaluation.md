---
title: "[AI] AI 모델 성능 평가와 단계별 간략 설명"
excerpt: AI Model Performance Evaluation

categories:
  - AI
tags:
  - [AI, Model, Performance Evaluation]

toc: true
toc_sticky: true
 
date: 2024-03-25
last_modified_at: 2027-01-02
---

## 평가의 목표를 먼저 정의합니다

모델 평가란 주어진 데이터의 정확도를 한 번 계산하는 일이 아니라 배포 시 해결할 의사결정 문제와 오류 비용을 정의하고, 학습에 사용하지 않은 데이터에서 성능을 측정하는 과정입니다. 분류, 회귀, 생성 모델은 서로 다른 지표가 필요합니다.

![훈련·검증·최종 테스트의 데이터 분리](/assets/images/editorial/ai-model-evaluation.svg)

## 이진 분류 혼동 행렬

예를 들어 부적합품 검출 모델이 양성을 불량품으로 정의했을 때 가상의 결과가 아래와 같다고 합시다.

|  | 예측 양성 | 예측 음성 |
|---|---:|---:|
| 실제 양성 | TP=18 | FN=2 |
| 실제 음성 | FP=12 | TN=968 |

정확도=(TP+TN)/N=98.6%, Precision=TP/(TP+FP)=60%, Recall=TP/(TP+FN)=90%, F1=2PR/(P+R)=72%입니다. 불량이 20개뿐이므로 모든 제품을 정상으로 예측해도 정확도가 98%입니다. 정확도만으로는 모델의 효과를 평가하기 어렵습니다.

~~~python
def metrics(tp, fp, fn, tn):
    n = tp+fp+fn+tn
    precision = tp/(tp+fp) if tp+fp else 0.0
    recall = tp/(tp+fn) if tp+fn else 0.0
    f1 = 2*precision*recall/(precision+recall) if precision+recall else 0.0
    return (tp+tn)/n, precision, recall, f1

a,p,r,f = metrics(18,12,2,968)
assert abs(a-.986)<1e-9
assert abs(p-.6)<1e-9
assert abs(r-.9)<1e-9
assert abs(f-.72)<1e-9
~~~

분모가 0인 지표는 정의되지 않을 수 있으므로 사용하는 평가 라이브러리의 zero-division 처리 기준도 함께 기록합니다.

## 임계값과 평가 설계

ROC는 임계값별 TPR과 FPR의 관계, PR 곡선은 Precision과 Recall을 나타냅니다. 양성이 드물 때 PR-AUC 및 실제 양성 비율을 함께 보세요. 위 예시에서는 오류 비용이 큰 불량 누락(FN)을 줄이는 목적과 검사 인력의 오탐 비용(FP)을 함께 고려해 검증 데이터에서 임계값을 결정합니다. 테스트 데이터로 최적 임계값을 찾으면 최종 성능 추정이 낙관적으로 왜곡될 수 있습니다.

회귀에는 MAE, MSE, RMSE를 비교합니다. 손실 함수가 cross-entropy라고 해서 배포 목적의 정확도나 calibration까지 충분하다고 볼 수 없습니다. 생성 모델에서는 사실 정확도, 근거 일치, 실패 유형, 자동 지표와 사람 평가를 결합합니다.

## 데이터 누출과 외부 검증

무작위 분리 이전에 사용자, 제품 로트, 시간 단위의 의존 관계를 확인합니다. 같은 제품의 반복 사진이 학습과 테스트에 동시에 있으면 실제 새 제품에 대한 성능을 과대평가합니다. 따라서 그룹 분리 또는 시간 기반 분리 등이 필요할 수 있습니다. 전처리와 스케일러도 훈련 집합에서만 적합하고 검증 집합에 변환을 적용합니다.

최종 보고에는 표본 수, 대상 집단, 지표와 불확실성, 데이터 버전, 임계값, 추론 지연, 실패 사례를 기록합니다. 운영 데이터의 분포가 달라지면 다시 평가하고, 테스트 오류를 찾아 수정한 뒤 동일 테스트를 최종 독립 검증으로 계속 소비하지 않습니다.

[Top](#){: .btn .btn--primary }{: .align-right}
