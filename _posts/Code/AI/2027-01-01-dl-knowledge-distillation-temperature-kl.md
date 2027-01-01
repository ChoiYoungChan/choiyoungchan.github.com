---
title: "[AI/DL] Knowledge Distillation: 온도 스케일과 KL Divergence로 작은 모델 학습하기"
excerpt: "Teacher logits, soft target, temperature² 보정 및 cross entropy 결합 손실을 PyTorch 예제로 유도합니다."
categories:
  - AI
tags:
  - Deep Learning
  - Knowledge Distillation
  - KL Divergence
  - Temperature
  - PyTorch
toc: true
toc_sticky: true
date: 2027-01-01 00:28:29 +0900
last_modified_at: 2027-01-02 03:40:00 +0900
permalink: /ai/dl-knowledge-distillation-temperature-kl/
---

## 더 큰 모델의 예측을 작은 모델에 전달하는 이유

대규모 모델의 추론 시간과 메모리 소비가 부담된다면 작은 모델을 학습하는 방법을 고려할 수 있다. Knowledge Distillation은 기존 teacher 모델의 출력 분포를 student의 학습 목표로 활용하는 기법이다.

정답 클래스 하나에 대한 one-hot label과 달리 teacher의 확률은 다른 클래스들이 입력과 얼마나 비슷한지에 대한 정보를 포함할 수 있다. 다만 teacher가 잘못된 정보를 전달할 수도 있으므로 실제 평가가 필수다.

## 1. 온도 T를 이용한 soft target

teacher의 logits를 z_t, student logits를 z_s라고 하자.

```text
p_t(i|x) = softmax(z_t / T)_i
p_s(i|x) = softmax(z_s / T)_i

L_soft = T² · KL(p_t || p_s)
L = (1-α) · CE(y, z_s) + α · L_soft
```

T가 커지면 출력 분포가 완만해진다. T² 계수는 높은 온도에서 logit에 대한 soft loss 기울기 크기가 줄어드는 효과를 보완하는 통상적인 방법이다. 온도나 혼합 계수 α는 검증 성능을 기준으로 선택한다.

KL divergence는 방향이 있는 분포 간 차이다. 여기서는 teacher 분포가 기준이며 student의 log 확률이 입력된다.

## 2. PyTorch 구현

```python
import torch
import torch.nn.functional as F

def distill_loss(student, teacher, labels, temperature=2.0, alpha=0.5):
    if temperature <= 0 or not 0 <= alpha <= 1:
        raise ValueError("invalid hyperparameters")

    T = temperature
    hard = F.cross_entropy(student, labels)
    with torch.no_grad():
        target = F.softmax(teacher / T, dim=-1)
    soft = F.kl_div(
        F.log_softmax(student / T, dim=-1),
        target,
        reduction="batchmean",
    ) * T**2
    return (1-alpha) * hard + alpha * soft

torch.manual_seed(42)
student = torch.randn(4, 3, requires_grad=True)
teacher = torch.randn(4, 3)
labels = torch.tensor([0, 1, 2, 1])
loss = distill_loss(student, teacher, labels)
loss.backward()
assert student.grad is not None
assert torch.isfinite(student.grad).all()
```

teacher의 출력은 일반적으로 학습 대상이 아니므로 gradient 계산을 차단한다. 실제 teacher 모델을 고정할 때는 eval 모드 등 출력의 일관성도 고려한다. KLDivLoss에서 batchmean은 전체 합을 배치 크기로 나누므로 수학적 KL 평균에 대응한다. 시퀀스 분류나 언어 모델에서는 padding 토큰을 제외하고 유효 위치 수에 맞게 정규화해야 할 수 있다.

## 3. 실험 조건

| 실험군 | 설정 |
| --- | --- |
| A | Student, hard label만 학습 |
| B | Teacher soft target + hard label, T=2 |
| C | Teacher soft target + hard label, T=4 |

같은 Student 구조, 데이터 분할, seed, 학습 예산을 고정한다. 정확도, 일반화 지표, 확률 보정, 추론 지연, 모델 크기를 비교한다. 학습 비용에는 Teacher의 순전파 또는 logits 저장 비용도 포함한다. 특히 작은 모델의 성능만 보지 않고 원본 모델의 중요한 능력 저하를 확인한다.

## 4. 적용 한계

Teacher와 Student의 클래스 정의가 다르면 logits를 직접 대조할 수 없다. LLM의 tokenizer와 vocabulary가 서로 다르면 동일 위치의 토큰 확률을 그대로 비교하는 것도 문제가 된다. 이때 시퀀스 차원의 출력 증류, 별도 alignment 또는 다른 학습 목표가 필요할 수 있다.

증류 자체가 성능이나 라이선스의 재사용 권리를 보장하는 것은 아니다. Teacher 및 데이터 사용 조건을 확인하고 배포할 모델을 실제 목표 환경에서 검증한다.


![정답의 hard label과 teacher의 soft distribution을 함께 학습한다.](/assets/images/editorial/ai-dl-knowledge-distillation-temperature-kl-deep-dive.svg)

*정답의 hard label과 teacher의 soft distribution을 함께 학습한다.*

## 5. 온도 변화와 기울기를 직접 관찰하기

teacher의 logits가 [5, 2, 0]이면 T=1에서 첫 클래스의 확률이 매우 높지만 T=4에서는 차선 클래스의 정보도 커진다. 다음 순수 Python 예제는 stable softmax와 KL을 계산하며 PyTorch 없이도 분포 변화와 동일 분포의 KL=0을 확인할 수 있다.

~~~python
import math
def softmax(a, t):
    z = [x/t for x in a]
    m = max(z)
    e = [math.exp(x-m) for x in z]
    return [x/sum(e) for x in e]
def kl(p,q):
    return sum(a*math.log(a/b) for a,b in zip(p,q) if a>0)
p1 = softmax([5,2,0],1)
p4 = softmax([5,2,0],4)
assert p4[0] < p1[0] and p4[1] > p1[1]
assert abs(kl(p4,p4)) < 1e-12
print([round(x,3) for x in p1], [round(x,3) for x in p4])
~~~

Student logit z_s,i에 대해 T²KL의 기울기는 T(p_s,i−p_t,i)이다. 높은 T에서는 확률 차이가 대략 1/T 크기로 작아져 T² 보정이 없으면 gradient가 약해진다. Teacher의 잘못된 예측이 많다면 KL만 최소화하는 것이 오히려 해로울 수 있다. validation 기준으로 hard-only baseline과 비교하며 α=0, 0.25, 0.5, 0.75 등과 T=1,2,4를 탐색한다. 실제 모델의 추론 지연은 같은 장치, batch size, warm-up 조건에서 측정하며 Teacher 추론 비용은 학습 비용에 포함한다.

## 참고 자료

- [Hinton et al., Distilling the Knowledge in a Neural Network (2015)](https://arxiv.org/abs/1503.02531)
- [PyTorch KLDivLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.KLDivLoss.html)
- [PyTorch cross_entropy](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.cross_entropy.html)