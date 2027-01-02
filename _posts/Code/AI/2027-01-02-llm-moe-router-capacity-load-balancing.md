---
title: "[AI 심화] Mixture of Experts: Top-1 라우팅, 전문가 용량과 부하 균형 손실"
excerpt: "희소 활성화 모델의 라우터와 전문가 FFN, 용량 초과 및 Switch Transformer 보조 손실을 구현해 분석합니다."
description: "희소 활성화 모델의 라우터와 전문가 FFN, 용량 초과 및 Switch Transformer 보조 손실을 구현해 분석합니다."
permalink: /ai/llm-moe-router-capacity-load-balancing/
categories:
  - AI
tags:
  - "MoE"
  - "Switch Transformer"
  - "Routing"
  - "Sparse Models"
  - "Language Models"
  - "Deep Learning"
toc: true
toc_sticky: true
toc_label: "목차"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## 문제: 파라미터를 늘리면서 토큰별 계산량을 줄일 수 있을까?
밀집 Transformer의 FFN은 모든 토큰에 같은 가중치를 적용한다. MoE(Mixture of Experts)는 여러 FFN을 두고 각 토큰에 일부 전문가만 활성화한다. 예를 들어 4개 전문가 중 1개만 사용하면 전체 파라미터 수는 증가하지만 토큰별로 실행하는 FFN은 하나다. 반대로 모든 전문가의 저장 메모리, 라우터 비용, 분산 통신 비용이 사라지는 것은 아니다.

## 1. Top-1 라우팅 수식
토큰 표현 x∈R^d와 전문가 N개에 대해 라우터 로짓 z=W_r x를 계산하고 p=softmax(z)를 얻는다. Switch 방식에서 선택된 전문가 e=argmax_i p_i에 대해 출력은 p_e E_e(x)로 나타낼 수 있다. 일반 MoE는 Top-k 선택과 결합 가중치 재정규화 방식이 다양하다. argmax 자체는 미분할 수 없으므로 선택된 전문가의 게이트와 추가적인 손실을 통해 라우터를 학습한다.

FFN 한 개가 δ개의 가중치를 가진다면 전체 전문가 파라미터는 Nδ이지만 Top-1의 활성 FFN 파라미터는 토큰마다 δ이다. 그러나 배치 전체에서 어떤 전문가가 쓰이고 장치 간에 어떤 데이터를 교환하는지에 따라 실제 시간은 달라진다. 파라미터 수와 FLOPs, VRAM, 통신 시간은 별도로 비교해야 한다.

## 2. 용량 제한과 보조 손실
배치 토큰 수 T, 전문가 수 N, capacity factor c에 대해 전문가당 용량 C=ceil(cT/N)를 사용하는 간단한 모델을 생각하자. 특정 전문가에 C보다 많은 토큰이 가면 초과분을 버리거나 우회시키거나 추가 처리해야 한다. 세부 방식은 구현에 따라 다르며 출력 품질에 영향을 준다.

Switch Transformer의 부하 균형 보조 손실은 L_aux=αNΣ_i f_iP_i 형태다. f_i는 전문가 i로 선택된 토큰의 비율, P_i는 라우터 확률의 배치 평균이다. f는 실제 선택 빈도이고 P는 연속 확률이므로 둘을 구분하는 것이 중요하다. 균등한 선택 빈도·확률에서는 손실의 스케일을 뺀 NΣ_i f_iP_i가 1이다. 이를 통해 모든 토큰이 한 전문가로 집중되는 상황을 완화하려 한다.

## 3. 실험: 붕괴 라우팅과 균등 라우팅
16개 토큰, 4개 전문가, capacity factor 1인 배치를 생성한다. 모든 로짓이 [4,0,0,0]인 경우에는 선택이 첫 전문가로 몰려 용량 4를 제외한 12개가 초과된다. 균형 입력에서는 각 전문가가 4개씩 받아 초과가 없다. 출력되는 balance 값도 붕괴의 경우 약 3.792, 균등할 때 1이다. 이는 선별 및 용량 계산의 교육용 구현이며 실제 학습이 해당 패턴으로 수렴한다는 보장은 아니다.


![(AI 심화) Mixture of Experts: Top-1 라우팅, 전문가 용량과 부하 균형 손실](/assets/images/ai-advanced/20270102/llm-moe-router-capacity-load-balancing.svg)

### 재현 가능한 Python 실험

```python
from math import exp, ceil

def softmax(xs):
    shifted = [x-max(xs) for x in xs]
    values = [exp(x) for x in shifted]
    return [v/sum(values) for v in values]

def evaluate(logits, factor=1.0):
    T,N = len(logits), len(logits[0])
    cap = ceil(factor*T/N)
    probs = [softmax(x) for x in logits]
    assignments = [max(range(N), key=lambda j: p[j]) for p in probs]
    counts = [assignments.count(j) for j in range(N)]
    fraction = [c/T for c in counts]
    mean_p = [sum(p[j] for p in probs)/T for j in range(N)]
    balance = N*sum(f*p for f,p in zip(fraction,mean_p))
    overflow = sum(max(0,c-cap) for c in counts)
    print("counts",counts,"capacity",cap,
          "overflow",overflow,"balance",round(balance,3))
    return overflow

collapsed = [[4,0,0,0]]*16
balanced = [[4 if i%4 == j else 0 for j in range(4)]
            for i in range(16)]
assert evaluate(collapsed) == 12
assert evaluate(balanced) == 0
```

실행 결과 (Python 표준 라이브러리, 고정 난수 시드):

```text
counts [16, 0, 0, 0] capacity 4 overflow 12 balance 3.792
counts [4, 4, 4, 4] capacity 4 overflow 0 balance 1.0
```

## 4. 시스템과 학습의 실제 병목
분산 장치에 전문가를 배치하면 각 토큰을 담당 장치로 보내고 결과를 원래 위치로 모으는 all-to-all 통신이 필요하다. 한 전문가의 처리 시간이 길면 다른 장치가 대기하는 straggler 현상이 생긴다. Mean latency만이 아니라 p95/p99, 전문가별 토큰 수 분산, 초과 토큰 비율, 통신 바이트, 장치 메모리를 기록해야 한다.

부하 균형 계수를 과도하게 높여도 의미 있는 전문가 전문화가 약해질 수 있다. 언어·도메인·길이별로 라우팅 분포를 점검하되, 각 전문가가 꼭 같은 데이터를 맡아야 한다는 가정을 피한다. 예측 품질과 시스템 성능을 동시에 확인한 후 Top-k, 용량 계수, 보조 손실 가중치를 결정해야 한다.

## 참고 논문

- [Fedus, Zoph & Shazeer, Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity (2022)](https://jmlr.org/papers/v23/21-0998.html)
