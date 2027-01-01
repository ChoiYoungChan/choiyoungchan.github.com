---
title: "[AI] LLM 컨텍스트 윈도우와 토큰 비용 관리: 긴 대화와 문서 입력 최적화"
excerpt: "컨텍스트 윈도우와 토큰의 차이, 긴 입력에서 발생하는 문제, 필요한 정보를 우선하여 토큰을 배분하는 Python 예제를 설명합니다."
categories:
  - AI
tags:
  - "LLM"
  - "Context Window"
  - "Token"
  - "Python"
  - "AI 최적화"
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /ai/llm-context-window-token-budget/
---

## 이전 대화를 오래 유지할수록 AI의 입력이 증가하는 이유

LLM을 활용한 업무 자동화 시스템에서 사용자와 AI가 여러 차례 대화하면 입력에 포함된 정보량도 증가할 수 있습니다. 대화 내용뿐만 아니라 참고 자료, 도구 명세, 검색 결과 등이 모두 처리할 정보에 추가되기 때문입니다.

이를 효율적으로 관리하려면 컨텍스트 윈도우(Context Window)와 토큰(Token)의 개념을 구분해야 합니다.

## 컨텍스트 윈도우와 토큰

토큰은 언어 모델이 입력을 처리하기 위한 단위입니다. 하나의 단어가 하나의 토큰인 경우도 있지만, 여러 토큰으로 분리될 수도 있습니다. 따라서 글자 수, 단어 수, 토큰 수를 동일하게 취급하면 안 됩니다.

컨텍스트 윈도우는 모델이 한 요청에서 처리할 수 있는 정보량의 한계이며 토큰 수로 표시합니다. 모델에 따라 입력, 출력 및 추론 토큰 등에 대한 제한도 별도로 적용될 수 있습니다.

같은 문서를 여러 차례 다시 전달하면 입력 처리량이 증가할 수 있습니다. 실제 비용은 선택한 모델과 제공자의 과금 및 캐시 구조에 따라 달라집니다.

## 컨텍스트 관리의 기본 원리

예를 들어 가상의 작업 예산 6,000토큰을 다음과 같이 배분합니다.

| 구분 | 예시 토큰 수 |
| --- | ---: |
| 고정 지시사항 | 500 |
| 현재 사용자 요청 | 300 |
| 핵심 작업 기록 | 700 |
| 검색 문서 | 2,500 |
| 출력 확보량 | 1,500 |
| 여유분 | 500 |

이는 모델의 실제 컨텍스트 한도와 별개로 애플리케이션에서 정한 예산입니다. 핵심 지시사항과 현재 요청을 먼저 확보하고 남은 예산에 가장 관련성이 높은 자료를 포함합니다.

## Python 토큰 예산 예제

토큰 수가 사전에 계산되어 있다고 가정합니다. 실제 애플리케이션에서는 모델에 맞는 토크나이저로 측정해야 합니다.

```python
documents = [
    {"id": "A", "tokens": 800, "relevance": 0.95},
    {"id": "B", "tokens": 1700, "relevance": 0.90},
    {"id": "C", "tokens": 900, "relevance": 0.80},
    {"id": "D", "tokens": 400, "relevance": 0.60},
]

def select_documents(items, limit):
    selected = []
    used = 0
    for item in sorted(
        items, key=lambda x: x["relevance"], reverse=True
    ):
        if used + item["tokens"] <= limit:
            selected.append(item["id"])
            used += item["tokens"]
    return selected, used

selected, used = select_documents(documents, 2500)
print("Selected:", selected)
print("Used:", used)
```

예상 결과:

```text
Selected: ['A', 'B']
Used: 2500
```

관련성이 높은 자료부터 선택했고 A와 B의 합이 2,500이므로 다른 문서는 제외됩니다. 이 방법은 단순한 탐욕적 선택(Greedy Selection)입니다. 높은 점수의 문서 하나가 너무 길어 더 적합한 조합을 놓칠 수 있으므로 문서 분할이나 재정렬을 고려합니다.

## 실제 토큰 수를 측정하는 방법

```bash
pip install tiktoken
```

```python
import tiktoken

encoding = tiktoken.get_encoding("cl100k_base")
text = "오늘 처리할 계약서 검토 결과입니다."
print(len(encoding.encode(text)))
```

지정한 인코딩을 기준으로 문자열의 토큰 수를 확인합니다. 실제 사용하는 모델에 대응하는 인코딩을 선택해야 하며, 메시지 구조와 도구 정의 등 추가 오버헤드 때문에 API에서 보고하는 입력 토큰 수와 차이가 발생할 수 있습니다.

## 긴 대화의 정보를 효율적으로 보존하기

- 변하지 않는 작업 목표와 중요한 제한사항은 삭제하지 않습니다.
- 완료된 작업은 상세 로그 대신 결과와 참조 ID를 기록합니다.
- 긴 문서를 여러 차례 그대로 보내기보다는 필요한 부분만 검색합니다.
- 작업에 필요한 실행 결과는 요약하거나 별도 저장소에 보존합니다.
- 출력에 필요한 토큰 예산을 별도로 확보합니다.

요약에만 의존하면 예외 조건이나 숫자가 누락될 수 있습니다. 원문과 실제 실행 결과에 다시 접근할 수 있는 구조가 필요합니다. 컨텍스트 최적화의 목적은 정보를 무조건 줄이는 것이 아니라 정확도에 필요한 정보를 유지하며 불필요한 반복 입력을 줄이는 것입니다.


## 토큰 예산을 제약 조건 최적화로 표현하기

![토큰 예산을 제약 조건 최적화로 표현하기](/assets/images/editorial/ai-llm-context-window-token-budget-deep-dive.svg)

문서별 관련성 점수가 독립적으로 더해진다는 가정 아래 0/1 knapsack 문제로 모델링할 수 있습니다. 4개 문서에서는 모든 조합을 비교해 탐욕 선택과 차이를 확인합니다.

~~~python
from itertools import combinations
docs=[("A",800,.95),("B",1700,.90),("C",900,.80),("D",400,.60)]
limit=2500
def choose_exact(items,limit):
    best=(0,0,[])
    for n in range(len(items)+1):
        for subset in combinations(items,n):
            length=sum(x[1] for x in subset)
            score=sum(x[2] for x in subset)
            if length<=limit and (score,-length)>(best[0],-best[1]):
                best=(score,length,[x[0] for x in subset])
    return best
score,length,ids=choose_exact(docs,limit)
assert ids==["A","C","D"] and length==2100
print(ids,length,round(score,2))
# Example rates only, not actual provider pricing
rate_in,rate_out=2,8
cost=(6000*rate_in+1000*rate_out)/1_000_000
assert cost==.02
~~~

A+B는 2,500토큰, 점수 1.85인 반면 A+C+D는 2,100토큰, 점수 2.35입니다. 다만 검색 점수의 합이 실제 답변 품질을 보장하지 않습니다. 비슷한 내용의 중복 문서를 선택하면 실제 정보량이 적으므로 다변화, 근거 커버리지, 필요한 문서 우선순위를 고려합니다. 후보가 많으면 정확 열거는 O(2^n)이므로 토큰 용량을 적절한 단위로 구간화한 DP 또는 휴리스틱을 사용합니다.

비용은 입력 토큰×입력 단가 + 출력 토큰×출력 단가에 캐시/도구 등의 별도 요금을 추가합니다. 위 코드는 백만 토큰당 가상 $2/$8을 사용한 예시로 총 $0.02이며 실제 모델 가격이 아닙니다. 요청을 압축하더라도 출력 예약량과 도구 명세, 시스템 메시지 등 모델 공급자별 제한을 확인합니다. 긴 문서에서 근거가 누락되지 않도록 골든 테스트에서 정답률·인용 정확도·비용을 함께 비교하세요.

## 참고 자료

- [OpenAI API: Conversation state](https://developers.openai.com/api/docs/guides/conversation-state)
- [OpenAI tiktoken](https://github.com/openai/tiktoken)
- [RAG 문서 분할과 출처 관리](/ai/rag-chunking-source-attribution/)

[Top](#){: .btn .btn--primary }{: .align-right}
