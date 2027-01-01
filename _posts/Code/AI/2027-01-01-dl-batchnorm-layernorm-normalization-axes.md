---
title: "[AI/DL] BatchNorm과 LayerNorm의 차이: 정규화 축과 훈련·추론 동작 분석"
excerpt: "Batch Normalization, Layer Normalization의 통계 계산 축과 train/eval 차이를 PyTorch 텐서 예제로 확인합니다."
categories:
  - AI
tags:
  - Deep Learning
  - Batch Normalization
  - Layer Normalization
  - Transformer
  - PyTorch
toc: true
toc_sticky: true
date: 2027-01-01 00:18:52 +0900
last_modified_at: 2027-01-02 03:15:00 +0900
permalink: /ai/dl-batchnorm-layernorm-normalization-axes/
---

## 같은 정규화라도 어떤 축을 기준으로 계산하는가?

신경망의 중간 활성값을 정규화하면 최적화 과정에 도움이 될 수 있다. Batch Normalization과 Layer Normalization은 평균과 분산을 사용하지만 통계를 계산하는 축과 학습·추론 동작이 다르다.

입력 X가 (N,D)의 행렬이고 N은 배치 크기, D는 특성 수라고 하자.

```text
BatchNorm: μ_d = (1/N) Σ_n X_nd
           σ²_d = (1/N) Σ_n (X_nd - μ_d)²

LayerNorm: μ_n = (1/D) Σ_d X_nd
           σ²_n = (1/D) Σ_d (X_nd - μ_n)²

normalize: y = γ · (x - μ) / √(σ² + ε) + β
```

BatchNorm은 각 특성에 대해 배치 통계를 계산하고, LayerNorm은 각 샘플의 지정된 마지막 차원에 대해 통계를 계산한다. CNN의 BatchNorm2d는 채널별로 N,H,W 축을 사용한다.

## 1. PyTorch 실험

```python
import torch
from torch import nn

x = torch.tensor([[1., 2., 3.],
                  [10., 20., 30.],
                  [3., 6., 9.]])

bn = nn.BatchNorm1d(3, affine=False)
ln = nn.LayerNorm(3, elementwise_affine=False)
bn.train()

y_bn = bn(x)
y_ln = ln(x)

assert torch.allclose(y_bn.mean(dim=0), torch.zeros(3), atol=1e-6)
assert torch.allclose(y_ln.mean(dim=1), torch.zeros(3), atol=1e-6)
print(y_bn)
print(y_ln)
```

affine을 비활성화하면 학습 가능한 γ와 β가 적용되지 않아 정규화 자체를 관찰하기 쉽다. ε에 의해 정규화 결과의 분산은 정확히 1과 미세하게 다를 수 있으며, 분산이 0인 특성이나 샘플에도 ε가 영향을 준다.

## 2. 배치 구성의 영향

```python
x2 = x.clone()
x2[1] += 1000

assert not torch.allclose(bn(x)[0], bn(x2)[0])
assert torch.allclose(ln(x)[0], ln(x2)[0])
```

학습 모드 BatchNorm은 동일 샘플도 함께 들어온 다른 샘플에 따라 출력이 달라질 수 있다. 반면 위 LayerNorm은 각 샘플의 통계를 독립적으로 계산한다.

BatchNorm의 일반적인 구성에서는 학습 중 running statistics를 갱신하고 eval 모드에서는 stored statistics를 사용한다. track_running_stats=False와 같은 설정은 동작을 바꿀 수 있다. LayerNorm은 일반적으로 train과 eval에서 같은 축의 통계를 사용한다.

## 3. Transformer에서 LayerNorm이 적합한 이유

LLM의 은닉 표현이 (batch, sequence, hidden)이라면 nn.LayerNorm(hidden)은 각 토큰의 hidden 차원을 정규화한다. 다른 토큰이나 배치의 데이터가 통계에 직접 섞이지 않는다. 배치 크기 1이나 길이가 다른 시퀀스를 다루는 모델에 적용하기 편하다.

RMSNorm처럼 평균을 제거하지 않고 제곱평균 제곱근으로 스케일을 조정하는 관련 방법도 있다. LayerNorm을 무조건 RMSNorm으로 바꿔도 사전학습 모델의 동일한 기능이 보장되는 것은 아니다.

## 4. 실험 설계

배치 크기 2, 16, 128에서 학습 손실 분포와 validation loss를 비교한다. BatchNorm에서는 마지막 불완전 배치와 분산 학습 장치별 통계 수집 방식도 고려한다. 추론 평가에서는 model.eval() 호출 여부를 확인한다.

정규화 레이어를 바꿀 때 파라미터 초기화, learning rate, residual 연결 위치와 동시에 변경하지 않고 가능한 한 하나씩 비교하는 것이 좋다.



![정규화 축 — BatchNorm: 각 열 — LayerNorm: 각 행 — 배치 변경 영향 비교](/assets/images/editorial/dl-batchnorm-layernorm-normalization-axes-deep-dive.svg)

*정규화 축 개념도 (설명용).*

## 5. 축 선택의 결과를 NumPy로 직접 확인한다

다른 샘플 하나를 변경했을 때 첫 샘플의 BatchNorm 결과는 바뀌지만 LayerNorm 결과는 변하지 않는 것을 수식 수준에서 확인한다.

~~~python
import numpy as np
x=np.array([[1.,2.,3.],[10.,20.,30.],[3.,6.,9.]])
def normalize(a,axis,eps=1e-5):
    return (a-a.mean(axis=axis,keepdims=True))/np.sqrt(
        a.var(axis=axis,keepdims=True)+eps)
x2=x.copy()
x2[1]+=1000
assert np.allclose(normalize(x,0).mean(0),0)
assert np.allclose(normalize(x,1).mean(1),0)
assert not np.allclose(normalize(x,0)[0],normalize(x2,0)[0])
assert np.allclose(normalize(x,1)[0],normalize(x2,1)[0])
print(np.round(normalize(x,1)[0],4))
~~~

첫 행 LayerNorm 결과는 약 [-1.2247, 0, 1.2247]이다. PyTorch BatchNorm은 학습 forward에서 사용하는 분산과 running variance의 갱신에 사용하는 추정량을 구분한다. 여기에서는 running 통계나 affine 파라미터를 구현하지 않고 배치별 forward 식만 검증하였다.

## 6. 실제 추론에서 발생할 수 있는 문제

카메라 검사 모델에서 학습 배치 32개와 추론 배치 1개를 사용하는 경우 eval() 호출을 빠뜨리면 BatchNorm 통계가 달라지거나 특정 shape에서 입력 오류가 발생할 수 있다. 모델 eval 모드와 gradient 비활성화는 서로 다른 개념으로 둘을 모두 적절히 설정한다. 분산 학습 시 장치별 배치가 작으면 SyncBatchNorm을 검토하지만 통신 비용이 증가할 수 있다. LayerNorm은 토큰 hidden 축을 정규화하므로 배치 구성에 덜 민감하지만 residual 위치, 모델 크기와 학습률까지 고려해 성능을 측정한다.

## 참고 자료

- [Ioffe and Szegedy, Batch Normalization (2015)](https://proceedings.mlr.press/v37/ioffe15.html)
- [Ba et al., Layer Normalization (2016)](https://arxiv.org/abs/1607.06450)
- [PyTorch BatchNorm1d](https://docs.pytorch.org/docs/stable/generated/torch.nn.BatchNorm1d.html)
- [PyTorch LayerNorm](https://docs.pytorch.org/docs/stable/generated/torch.nn.LayerNorm.html)
