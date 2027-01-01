---
title: "[AI] RAG 검색 정확도를 높이는 문서 분할(Chunking)과 출처 관리 방법"
excerpt: "RAG의 기본 구조부터 문서 분할, 검색 결과의 출처 식별, 인용 검증까지 Python 예제로 설명합니다."
categories:
  - AI
tags:
  - "RAG"
  - "LLM"
  - "Chunking"
  - "Python"
  - "검색 증강 생성"
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /ai/rag-chunking-source-attribution/
---

## 문서를 AI에게 제공했는데 정확한 답변이 나오지 않는다면?

사내 업무 규정이나 제품 매뉴얼을 AI에게 제공한다고 해서 언제나 올바른 정보를 찾아 답변하는 것은 아닙니다. 문서 전체를 무작정 입력하면 질문과 무관한 정보가 많아지고, 필요한 문장을 찾아내기도 어려워집니다.

이를 해결하는 대표적인 접근법이 RAG(Retrieval-Augmented Generation, 검색 증강 생성)입니다. RAG는 모델이 답변을 생성하기 전에 외부 자료에서 질문과 관련된 정보를 검색하여 답변의 근거로 활용하는 구조입니다.

## RAG의 처리 과정

```text
원본 문서 → 문서 분할 → 검색용 인덱스
사용자 질문 → 관련 문서 검색 → 검색 결과를 모델에 제공
→ 근거가 포함된 답변 생성
```

예를 들어 제품 반품 정책에서 기간과 예외 조건을 따로 분리하면, 검색 결과에는 반품 기간만 나오고 예외 조건은 누락될 수 있습니다.

## 문서를 나누는 세 가지 방법

| 방법 | 장점 | 주의사항 |
| --- | --- | --- |
| 고정 길이 분할 | 구현이 간단함 | 문장이나 의미 단위를 자를 수 있음 |
| 문단·제목 기반 분할 | 문맥을 비교적 잘 보존함 | 문단별 길이가 불균일함 |
| 의미 단위 분할 | 내용 관계를 고려할 수 있음 | 추가 분석 비용이 발생할 수 있음 |

고정 길이 분할을 사용한다면 앞뒤 일부 문장을 겹쳐 저장하는 Overlap 방식을 고려할 수 있습니다. 다만 중복이 증가하기 때문에 동일한 검색 결과가 여러 번 선택되지 않도록 처리해야 합니다.

## Python으로 간단한 문서 검색 구조 만들기

다음 예제는 외부 AI API나 벡터 데이터베이스 없이 RAG의 검색 원리를 보여 줍니다. 회사 정책은 모두 가상 데이터입니다.

```python
import re

documents = [
    {"id": "policy-01", "section": "반품 정책",
     "text": "반품 신청 기간은 배송 완료 후 14일입니다."},
    {"id": "policy-02", "section": "반품 예외",
     "text": "개봉한 소모품은 반품할 수 없습니다."},
    {"id": "policy-03", "section": "배송 안내",
     "text": "배송 기간은 영업일 기준으로 3일입니다."}
]

def words(text):
    return set(re.findall(r"\w+", text.lower()))

def retrieve(query, limit=2):
    query_words = words(query)
    ranked = []
    for doc in documents:
        score = len(query_words & words(doc["text"]))
        if score:
            ranked.append((score, doc))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [doc for _, doc in ranked[:limit]]

for doc in retrieve("반품 기간은 어떻게 되나요?"):
    print(doc["id"], doc["section"], doc["text"])
```

예상 결과:

```text
policy-01 반품 정책 반품 신청 기간은 배송 완료 후 14일입니다.
policy-03 배송 안내 배송 기간은 영업일 기준으로 3일입니다.
```

첫 문서는 정답이지만, 배송 기간은 공통 단어 "기간은" 때문에 검색됩니다. 실제 서비스라면 형태소 분석, BM25, 임베딩 유사도 검색 또는 결합 검색을 검토하고, 조건과 예외가 함께 검색되도록 문서 구조를 설계해야 합니다. 점수 임계값만 높이면 예외 조항까지 놓칠 수 있습니다.

## 출처를 답변과 함께 관리하기

실제 문서를 인덱싱할 때는 다음과 같은 메타데이터를 함께 저장하는 것이 좋습니다.

```json
{
  "document_id": "policy-2026",
  "chunk_id": "policy-2026-03",
  "section": "반품 조건",
  "version": "2026-12-01",
  "page": 3
}
```

이 정보를 원문과 함께 생성 모델에 전달하면 답변의 근거를 추적하기 쉽습니다. 모델이 출력한 출처 표시만으로 사실성이 검증되는 것은 아닙니다. 해당 ID가 실제 검색 결과에 존재하는지, 인용한 문장이 해당 출처와 일치하는지 별도로 확인해야 합니다.

## RAG 시스템 검증 체크리스트

- 검색 결과에 질문의 답을 담은 문서가 포함되는가?
- 조건과 예외 조항이 분리되어 누락되지는 않는가?
- 삭제되거나 오래된 정책이 검색되지 않는가?
- 답변의 출처가 검색 결과에 실제 존재하는가?
- 근거가 없을 때 확인되지 않은 내용을 생성하지 않는가?

RAG는 문서를 검색해 제공하는 것에서 시작합니다. 문서 분할과 출처 식별을 제대로 설계하면 생성 단계의 오류도 보다 효율적으로 확인할 수 있습니다.


## Parent section 확장과 출처 유효성 검증

![Parent section 확장과 출처 유효성 검증](/assets/images/editorial/ai-rag-chunking-source-attribution-deep-dive.svg)

정책 본문과 예외를 따로 chunk로 만들더라도 같은 section_id와 문서 버전을 유지하여 검색된 chunk의 상위 절을 확장할 수 있습니다. 아래는 가상 최신 정책 2개, 배송 정보, 과거 개정본을 구분하는 예제입니다.

~~~python
docs={"p1":("2027-01","refund","Return within 14 days."),
      "p2":("2027-01","refund","Opened consumables excluded."),
      "p3":("2027-01","delivery","Delivery takes 3 days."),
      "old":("2026-01","refund","Return within 30 days.")}
def expand(seed,version):
    current=docs[seed]
    assert current[0]==version
    return {k:v[2] for k,v in docs.items() if v[:2]==current[:2]}
evidence=expand("p1","2027-01")
assert set(evidence)=={"p1","p2"}
def verify(citations,evidence):
    return all(k in evidence and quote in evidence[k] and bool(quote.strip()) for k,quote in citations)
assert verify([("p1","14 days"),("p2","Opened consumables")],evidence)
assert not verify([("old","30 days")],evidence)
assert not verify([("p1","30 days")],evidence)
gold={"p1","p2"}
print("recall before",len(gold&{"p1","p3"})/len(gold),"after",len(gold&evidence.keys())/len(gold))
~~~

초기 p1/p3 검색은 정답 근거 recall 50%, 같은 절의 최신 버전 p1/p2로 확장하면 100%입니다. 이는 가상 사례이지 실제 RAG 성능 보장은 아닙니다. 인용 ID가 검색 결과에 있고 인용 문자열이 원문에 존재하는지 확인하되, 실제 주장과 인용이 의미상 일치하는지는 별도 검토가 필요합니다. 과거 개정은 삭제하지 않더라도 현재 질문의 시점에 맞는 유효 버전 필터를 적용합니다. 토큰 budget 안에서 중복 chunk를 제거하고, 수치·단위·예외 조항을 보존합니다. 평가 데이터는 정상 정책, 예외 질문, 자료에 없는 질문, 유효기간 변경을 포함하고 Recall@k·근거 일치율·정답률·평균 비용을 별도 측정합니다.

## 참고 자료

- [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks, Lewis et al., 2020](https://arxiv.org/abs/2005.11401)
- [임베딩 검색에서 코사인 유사도와 내적의 차이](/ai/embedding-cosine-vs-dot-product/)

[Top](#){: .btn .btn--primary }{: .align-right}
