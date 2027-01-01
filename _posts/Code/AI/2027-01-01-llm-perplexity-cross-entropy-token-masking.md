---
title: "[AI/LLM] Perplexity를 정확하게 계산하는 방법: Cross Entropy와 토큰 마스킹"
excerpt: "언어 모델의 perplexity 정의, 토큰별 음의 로그 우도, padding과 label shift를 PyTorch 코드로 설명합니다."
categories:
  - AI
tags:
  - LLM
  - Perplexity
  - Cross Entropy
  - Language Modeling
  - Evaluation
toc: true
toc_sticky: true
date: 2027-01-01 01:33:38 +0900
last_modified_at: 2027-01-02
permalink: /ai/llm-perplexity-cross-entropy-token-masking/
---

## Perplexity가 낮으면 언어 모델은 항상 더 좋은가?

Perplexity(PPL)는 언어 모델이 평가 텍스트를 얼마나 높은 확률로 예측하는지 보여준다. 자기회귀 모델링 목표의 핵심 지표이지만, 지시 수행, 사실 정확성, 도구 호출 성공률 등 모든 능력을 하나의 숫자로 나타내지는 않는다.

## 1. 음의 로그 우도와 PPL

자기회귀 모델에서 평가할 토큰 집합을 T개라고 두자.

```text
NLL_mean = -(1/T) Σ_t log pθ(x_t | x_<t)
PPL = exp(NLL_mean)
```

자연로그를 사용하면 PPL은 기하평균적으로 역확률에 해당한다. 균일한 확률로 10개 후보 중 하나를 예측하는 모델은 각 정답 확률이 0.1이므로 NLL_mean=ln 10, PPL=10이다.

모든 토큰에 대해 확률 1을 할당할 수 있다면 PPL은 1이다. 예상치 못한 토큰에 매우 작은 확률을 부여하면 NLL이 커진다.

## 2. PyTorch 계산

```python
import math
import torch
import torch.nn.functional as F

def perplexity(logits, labels):
    # logits: B x T x V
    # labels: B x T, ignore_index=-100
    prediction = logits[:, :-1, :]
    target = labels[:, 1:]
    n = int((target != -100).sum())
    if n == 0:
        raise ValueError("no evaluated tokens")

    total = F.cross_entropy(
        prediction.reshape(-1, prediction.shape[-1]),
        target.reshape(-1),
        ignore_index=-100,
        reduction="sum",
    )
    return math.exp(total.item() / n)

# 균일한 vocabulary 10개의 가상 logits
logits = torch.zeros(1, 4, 10)
labels = torch.tensor([[1, 3, 5, -100]])
assert math.isclose(perplexity(logits, labels), 10, rel_tol=1e-6)
```

이 예에서는 위치 t에서 다음 토큰 t+1을 예측하도록 수동으로 shift한다. 이 글의 검증 환경에서는 PyTorch가 설치되지 않아 위 PyTorch 코드를 직접 실행하지 않았으며, 독립적인 표준 라이브러리 참조 계산으로 균일 logits의 shift·mask 결과(PPL=10)를 검증했다. 이미 label shift를 수행하는 모델 또는 라이브러리에서는 같은 작업을 중복 적용하지 않는다. Padding을 ignore_index로 표시했더라도 실제 모델에 올바른 attention mask를 전달해야 한다.

## 3. 여러 배치의 집계

배치마다 유효 토큰 수가 다를 수 있다. 따라서 각 배치 PPL을 단순 평균하면 전체 PPL과 같지 않다. 모든 배치의 NLL 합과 유효 토큰 수를 누적한 후 마지막에 나눗셈과 exp를 수행한다.

긴 문서를 여러 조각으로 나누는 경우 문맥이 잘려 경계 토큰의 예측 난이도가 증가할 수 있다. 슬라이딩 윈도우 평가에서는 겹치는 토큰을 점수에 두 번 반영하지 않도록 mask를 구성한다. 평가 조건, context 길이, stride를 함께 기록한다.

## 4. 토크나이저와 비교 범위

다른 tokenizer를 사용하는 모델은 같은 문서도 토큰 개수와 토큰 단위가 달라진다. 따라서 PPL 수치만으로 서로 다른 tokenizer 모델을 공정하게 비교하기 어려울 수 있다. 동일한 토큰화, 데이터 및 마스킹 조건을 사용하거나 필요 시 byte 기반 정규화 같은 비교 기준을 별도로 고려한다.

실제 LLM 시스템 평가에는 PPL뿐 아니라 정답 기반 테스트, 지시 준수, 실제 작업 성공률과 오류 유형의 분석을 포함한다.

## 5. 배치 평균이 왜 틀리는지 숫자로 검증하기

![다음 토큰 예측·마스킹 및 NLL 총합의 흐름](/assets/images/editorial/llm-ppl-masked-aggregation.svg)

두 배치의 유효 토큰 수가 각각 2개와 8개이고 평균 NLL이 ln(2)와 ln(8)로 다르다고 가정합니다. 전체 NLL은 (2·ln2+8·ln8)/10이며 PPL은 exp를 취한 6.06 정도입니다. 배치 PPL의 단순 평균 (2+8)/2=5는 정확한 집계가 아닙니다.

~~~python
import math
counts=[2,8]
mean_nll=[math.log(2),math.log(8)]
ppl=math.exp(sum(n*x for n,x in zip(counts,mean_nll))/sum(counts))
assert abs(ppl-6.062866266)<1e-6
print(round(ppl,3))
~~~

모델의 logits은 일반적으로 padding 위치에서도 존재합니다. 평가에서 제외하는 label과 함께 attention mask를 올바르게 전달하고, prompt를 평가에서 제외하려는 경우 해당 prompt label을 마스킹하는 목적을 명확히 정의합니다. 모델의 학습 손실이 이미 내부에서 shift를 수행한다면 외부에서 다시 shift하면 토큰 위치가 어긋납니다.

## 6. 검증할 경계

- 유효 토큰 0개: 나누지 않고 명시적인 오류 처리.
- ORACLE에 가까운 높은 정답 logit: PPL이 1에 접근.
- 동일 vocabulary의 uniform logits: PPL이 vocabulary 크기에 대응.
- 여러 평가 배치: NLL 합과 유효 토큰 개수를 각각 합산.
- 겹치는 context window: 동일 토큰이 중복 집계되지 않게 마스킹.

원래 코드에서 math.exp에 매우 큰 값이 들어가면 Python OverflowError가 날 수 있으므로 평가 시스템에서 NLL과 무한대 표현 정책을 별도 관리합니다. 이 지표는 텍스트 예측의 척도이므로 사실 검증·툴 호출 평가와 구분합니다.

## 참고 자료

- [Hugging Face Transformers: Perplexity of fixed-length models](https://huggingface.co/docs/transformers/perplexity)
- [PyTorch CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)

[Top](#){: .btn .btn--primary }{: .align-right}
