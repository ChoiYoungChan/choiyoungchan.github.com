---
title: "[AI] 임베딩 검색에서 코사인 유사도와 내적(Dot Product)의 차이"
excerpt: "벡터 검색에 사용되는 코사인 유사도와 내적의 차이를 설명하고 Python으로 검색 순위가 달라지는 이유를 알아봅니다."
categories:
  - AI
tags:
  - "Embedding"
  - "Cosine Similarity"
  - "Dot Product"
  - "Vector Search"
  - "Python"
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 03:15:00 +0900
permalink: /ai/embedding-cosine-vs-dot-product/
---

## 같은 검색 데이터인데 순위가 달라지는 이유는 무엇일까요?

문서 검색, 추천 시스템, RAG 등에서는 텍스트와 이미지 같은 데이터를 벡터 형태의 숫자로 표현한 뒤 벡터 간 유사도를 계산합니다. 이러한 벡터 표현을 임베딩(Embedding)이라고 합니다. 동일한 임베딩 데이터를 사용해도 계산 방식에 따라 검색 순위가 달라질 수 있습니다.

## 내적과 코사인 유사도

벡터 A와 B의 내적은 같은 위치의 원소를 곱한 후 모두 더한 값입니다.

```text
A · B = a1 × b1 + a2 × b2
cos(A, B) = (A · B) / (||A|| × ||B||)
```

내적은 벡터의 방향뿐만 아니라 크기의 영향도 받습니다. 코사인 유사도는 내적을 두 벡터의 길이로 나누어 방향의 유사성을 평가합니다.

같은 방향이면 코사인 유사도는 1, 서로 직각이라면 0, 완전히 반대 방향이라면 -1입니다. 단, 크기가 0인 벡터는 분모가 0이 되므로 별도로 처리해야 합니다.

## Python을 이용한 예제

다음 벡터는 실제 모델의 출력이 아닌 차이를 설명하기 위한 가상 데이터입니다.

```python
from math import sqrt

def dot(a, b):
    if len(a) != len(b):
        raise ValueError("Vector dimensions must match")
    return sum(x * y for x, y in zip(a, b))

def norm(a):
    return sqrt(dot(a, a))

def cosine(a, b):
    length = norm(a) * norm(b)
    if length == 0:
        raise ValueError("Zero vector is not supported")
    return dot(a, b) / length

query = [1, 0]
documents = {
    "문서 A": [1, 0],
    "문서 B": [3, 4],
    "문서 C": [0, 2]
}

for name, vector in documents.items():
    print(name, f"dot={dot(query, vector):.2f}",
          f"cosine={cosine(query, vector):.2f}")
```

예상 결과:

```text
문서 A dot=1.00 cosine=1.00
문서 B dot=3.00 cosine=0.60
문서 C dot=0.00 cosine=0.00
```

내적에서는 B가 우선합니다. 하지만 코사인 유사도에서는 A가 더 유사합니다. 질의 벡터와 문서 A는 정확히 같은 방향입니다.

| 비교 방식 | 1위 | 2위 | 3위 |
| --- | --- | --- | --- |
| Dot Product | 문서 B | 문서 A | 문서 C |
| Cosine Similarity | 문서 A | 문서 B | 문서 C |

## 정규화하면 두 방식이 같아지는 이유

벡터를 L2 정규화하여 길이를 1로 만들면 코사인 유사도의 분모가 1이 됩니다. 위 코드에 다음을 추가합니다.

```python
def normalize(vector):
    length = norm(vector)
    if length == 0:
        raise ValueError("Zero vector is not supported")
    return [x / length for x in vector]

print(dot(normalize([1, 0]), normalize([3, 4])))
```

결과는 `0.6`입니다. 입력 벡터가 모두 정규화되어 있다면 동일한 두 벡터에 대한 내적은 코사인 유사도와 같습니다.

## 실제 임베딩 검색을 구현할 때 주의할 점

첫 번째로 모델 공식 문서에서 권장하는 거리 또는 유사도 계산 방식을 확인합니다. 벡터 크기 자체가 모델이 학습한 중요한 정보일 수 있으므로 모든 모델에 무조건 정규화를 적용해서는 안 됩니다.

두 번째로 질의와 문서 벡터에 동일한 모델 및 정규화 방식을 사용합니다. 모델을 바꾸면 기존 인덱스를 다시 구축해야 할 수 있습니다.

마지막으로 다른 모델의 점수를 직접 비교하거나 특정 점수 이상이면 반드시 의미가 같다고 간주하지 않습니다. 실제 질문과 정답 문서를 이용한 검색 품질 평가가 필요합니다.



![벡터 유사도 — (1,0) · (3,4)=3 — cosine=0.6 — L2 정규화 후 순위 일치](/assets/images/editorial/embedding-cosine-vs-dot-product-deep-dive.svg)

*벡터 유사도 개념도 (설명용).*

## 검색 순위를 직접 측정하기

정규화 벡터 u,v라면 ||u−v||²=2−2u·v이다. 따라서 단위 벡터끼리 계산할 때 cosine 내림차순, 내적 내림차순, 유클리드 거리 오름차순은 같은 순위를 만든다. 다음은 float64 NumPy로 실험한다.

~~~python
import numpy as np
q=np.array([1.,0.])
docs=np.array([[1.,0.],[3.,4.],[0.,2.]])
def unit(v):
    n=np.linalg.norm(v,axis=-1,keepdims=True)
    if not np.isfinite(n).all() or np.any(n==0):
        raise ValueError("invalid vector norm")
    return v/n
v=unit(docs); u=unit(q)
similarity=v@u
dist2=((v-u)**2).sum(1)
assert np.allclose(dist2,2-2*similarity)
assert np.array_equal(np.argsort(-similarity),np.argsort(dist2))
assert list(np.argsort(-docs@q))==[1,0,2]
assert list(np.argsort(-similarity))==[0,1,2]
~~~

동점은 index 또는 외부 문서 ID 등 명시적인 정책이 필요하다. 근사 최근접(ANN) 인덱스에서 양자화나 근사 탐색을 적용하면 이론상 동일한 거리여도 실제 순위가 달라질 수 있다.

## 실전 RAG 평가 기준

질의 100개에 정답 문서를 라벨링하고 각 거리 함수별 top-k 결과를 같은 조건에서 비교한다. 정답이 둘 이상인 경우 Recall@k는 회수한 정답 문서 수를 전체 정답 수로 나눈다. MRR은 첫 정답 순위의 역수를 평균한다. 유사도 0.8 같은 고정 값은 모델마다 분포가 달라 일괄 사용하기 어렵다. 인덱스 거리 방식과 정규화 정책을 모델 버전과 함께 기록하고 재색인 전후에 같은 평가셋으로 확인한다.

## 참고 자료

- [scikit-learn: cosine_similarity](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html)
- [업무 AI 정답 데이터셋 평가](/ai/llm-extraction-golden-dataset-evaluation/)
