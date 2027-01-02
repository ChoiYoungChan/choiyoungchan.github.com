---
title: "[AI 심화] RoPE 회전 위치 임베딩: 상대 위치 어텐션과 컨텍스트 외삽의 수학"
excerpt: "2차원 회전 행렬부터 RoPE의 상대 위치 성질을 유도하고, 주파수별 위상 및 장문 컨텍스트 한계를 실험합니다."
description: "2차원 회전 행렬부터 RoPE의 상대 위치 성질을 유도하고, 주파수별 위상 및 장문 컨텍스트 한계를 실험합니다."
permalink: /ai/llm-rope-relative-position-rotation/
categories:
  - AI
tags:
  - "RoPE"
  - "Transformer"
  - "Attention"
  - "Positional Embedding"
  - "LLM"
  - "Deep Learning"
toc: true
toc_sticky: true
toc_label: "목차"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## 문제: Transformer는 왜 위치 정보가 필요한가
자기 어텐션 자체는 위치가 없는 토큰 표현의 순열에 대한 등변성을 갖는다. 인과 마스크는 미래 접근을 막지만 토큰 간 거리를 직접 부호화하는 것은 아니다. RoPE(Rotary Position Embedding)는 쿼리와 키의 각 차원 쌍을 위치에 따라 회전시킨다. 가산 위치 벡터를 더하지 않고도 내적에 상대 위치 정보를 넣을 수 있다는 점이 중요하다.

## 1. 2차원 회전과 상대 거리의 유도
회전 행렬 R(φ)는 첫 행 (cosφ, −sinφ), 둘째 행 (sinφ, cosφ)로 정의한다. 직교 회전이므로 R(φ)^T=R(−φ), R(a)R(b)=R(a+b)이다.

위치 m의 쿼리 q와 n의 키 k를 동일한 회전 주파수 ω로 회전시키면 점수는 (R(mω)q)^T(R(nω)k)=q^TR((n−m)ω)k가 된다. 입력 방향에 결합되는 것은 절대 위치 두 개가 아니라 상대 오프셋 n−m이다. 이때 회전은 각 벡터의 L2 노름을 보존한다.

헤드 차원 d가 짝수인 경우 차원 쌍 i=0,...,d/2−1마다 주파수 ω_i=θ^(−2i/d)를 두고 블록 대각 회전 행렬을 구성한다. θ=10000은 자주 사용되는 기본값일 뿐 모든 구현이 같다는 뜻은 아니다. 전체 점수는 각 쌍의 상대 위상이 만든 내적의 합이며, 이후 √d에 의해 스케일되고 마스크·softmax가 적용된다.

## 2. 실험: 절대 위치 이동과 상대 오프셋의 구분
아래 실험은 인접한 두 차원으로 쌍을 만드는 구현이다. (m,n)=(2,5)와 (102,105), (10002,10005)는 동일한 상대 거리 3을 갖는다. 고정 q, k에 대한 회전 내적이 같은 값이 되고 우변과 일치함을 확인한다. 다음으로 상대 오프셋을 늘리면 내적은 일정하게 감소하지 않고 주파수 혼합 때문에 변동한다. 따라서 RoPE 하나로 가까운 토큰을 항상 더 선호한다고 해석하면 안 된다.


![(AI 심화) RoPE 회전 위치 임베딩: 상대 위치 어텐션과 컨텍스트 외삽의 수학](/assets/images/ai-advanced/20270102/llm-rope-relative-position-rotation.svg)

### 재현 가능한 Python 실험

```python
from math import cos, sin, isclose

def rotate(x, pos, base=10000.0):
    d = len(x)
    assert d % 2 == 0
    out = []
    for i in range(0,d,2):
        angle = pos * base**(-i/d)
        a,b = x[i:i+2]
        c,s = cos(angle),sin(angle)
        out.extend([a*c-b*s, a*s+b*c])
    return out

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

q = [1.0, 0.5, -0.2, 0.7]
k = [0.4, -0.1, 0.9, 0.3]
for m,n in [(2,5),(102,105),(10002,10005)]:
    lhs = dot(rotate(q,m), rotate(k,n))
    rhs = dot(q,rotate(k,n-m))
    print(m,n,round(lhs,6),round(rhs,6))
    assert isclose(lhs,rhs,abs_tol=1e-9)
assert isclose(dot(q,q),dot(rotate(q,123),rotate(q,123)))
for offset in [1,32,512,4096]:
    print("offset",offset,"score",round(dot(q,rotate(k,offset)),4))
```

실행 결과 (Python 표준 라이브러리, 고정 난수 시드):

```text
2 5 -0.253478 -0.253478
102 105 -0.253478 -0.253478
10002 10005 -0.253478 -0.253478
offset 1 score 0.4784
offset 32 score 0.7029
offset 512 score -0.9466
offset 4096 score -0.0089
```

## 3. 장문 컨텍스트 외삽은 왜 별도의 문제인가
상대 위치 성질은 수학적으로 큰 위치에서도 성립한다. 하지만 학습된 쿼리·키의 분포는 훈련 문맥 길이 안에서 경험한 위상 패턴에 적응되어 있다. 매우 큰 상대 오프셋은 학습 범위를 벗어난 위상 조합을 만들 수 있다. 길이를 늘리는 목적의 주파수 조절이나 위치 보간은 어떤 스케일이 적당한지 모델 및 훈련 방법에 따라 검증이 필요하다.

인과 모델에 긴 문서를 넣고 손실만 측정하는 것도 부족하다. 중간·끝부분의 정보 검색 정확도, 다양한 거리의 질의, 지연, KV cache 크기 등을 측정한다. Positional encoding은 어텐션의 계산 복잡도 자체를 없애지 않는다.

## 4. 실제 구현 시 주의점
- 인접 차원 쌍 구성과 앞 절반/뒤 절반 구성은 텐서 레이아웃이 다를 수 있으므로 기존 모델 가중치의 규칙과 일치해야 한다.
- autoregressive decoding에서 새 토큰의 위치를 0으로 초기화하면 캐시된 키의 회전 위치와 불일치한다. position ID를 정확하게 이어서 부여한다.
- padding, causal mask, position IDs는 구분하여 처리한다. 회전 행렬은 미래 접근을 제한하지 않는다.
- 회전만 구현한 테스트 외에 원래 모델과 토큰별 attention logits를 비교해 수치 정밀도와 위치 인덱스 오류를 검출한다.

RoPE의 핵심은 회전의 군 성질을 사용해 상대 위치를 어텐션 내적으로 전달하는 것이다.

## 참고 논문

- [Su et al., RoFormer: Enhanced Transformer with Rotary Position Embedding (2021)](https://arxiv.org/abs/2104.09864)
