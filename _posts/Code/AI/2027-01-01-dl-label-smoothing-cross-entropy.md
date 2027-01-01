---
title: "[AI/DL] Label Smoothing: 과도한 확신과 Cross Entropy의 변화"
excerpt: "분류 모델의 정답 분포 평활화, 수식과 PyTorch 검증, 정확도 및 calibration 평가를 설명합니다."
categories:
  - "AI"
tags:
  - "Deep Learning"
  - "Label Smoothing"
  - "Cross Entropy"
  - "Calibration"
toc: true
toc_sticky: true
date: 2027-01-01 10:11:01 +0900
last_modified_at: 2027-01-01 10:11:01 +0900
permalink: /ai/dl-label-smoothing-cross-entropy/
---

## 정답 확률을 무조건 1로 높이는 것이 좋은가?

분류 모델의 one-hot 목표는 정답 클래스에 확률 1을 부여한다. 훈련 데이터가 유한하거나 라벨에 잡음이 있을 때 모델이 정답을 지나치게 확신하는 현상이 나타날 수 있다. Label smoothing은 정답 분포를 완만하게 바꾸는 정규화 기법이다.

## 1. 수식과 gradient

클래스 수 C, 정답 y, 평활화 계수 ε라 할 때 균등 분포를 혼합하는 방식은 다음과 같다.

```text
q_k = (1-ε) · 1[k=y] + ε/C
L = -Σ q_k log p_k
∂L/∂z_k = p_k - q_k
```

C=4, ε=0.1이면 정답 확률은 0.925이고 나머지 세 클래스는 각각 0.025이다. 이 방식에서 정답 이외의 클래스에 0이 아닌 목표 확률을 주므로 극단적인 logit 차이를 요구하지 않는다.

## 2. PyTorch 반복 가능 예제

```python
import torch
import torch.nn.functional as F

z = torch.tensor([[3., 0., -1., -2.]])
y = torch.tensor([0])
eps = 0.1
q = F.one_hot(y, num_classes=4).float() * (1-eps) + eps/4
manual = -(q * z.log_softmax(dim=-1)).sum(dim=-1).mean()
builtin = F.cross_entropy(z, y, label_smoothing=eps)
assert torch.allclose(manual, builtin)
print(q.tolist())
print(float(builtin))
```

예상 q는 약 [0.925, 0.025, 0.025, 0.025]이며 두 손실이 일치한다. 모델의 출력은 logits로 전달해야 한다. softmax된 확률을 다시 cross_entropy에 넣으면 의도와 다른 결과가 된다.

## 3. 실험 설계

동일한 seed 집합, 데이터 분할 및 학습 스텝에서 ε=0, 0.05, 0.1을 비교한다. validation accuracy, NLL, Brier score, ECE를 기록하고 테스트 집합은 최종 비교에만 한 번 사용한다. Label smoothing의 효과는 평가 분포와 클래스 불균형에 따라 달라질 수 있다. 정확도나 calibration이 항상 좋아지는 것은 아니다.

teacher의 클래스 간 관계를 보존해야 하는 지식 증류에서는 smoothing이 정보 손실을 유발할 수 있으므로 teacher/student 정책을 별도로 비교한다.

## 참고

- [PyTorch CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)
- [확률 calibration과 ECE](/ai/ml-probability-calibration-ece-brier/)
