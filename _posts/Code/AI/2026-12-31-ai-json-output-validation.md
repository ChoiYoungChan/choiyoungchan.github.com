---
title: "[AI] LLM의 JSON 응답을 검증하는 방법: Python으로 구조화된 출력 처리하기"
excerpt: "AI가 반환한 JSON을 저장하기 전에 문법, 필수 필드, 자료형, 값의 범위를 검증하는 Python 실습입니다."
categories:
  - "AI"
tags:
  - "AI"
  - "LLM"
  - "JSON"
  - "Python"
  - "데이터 검증"
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /ai/ai-json-output-validation/
---

## AI 응답을 데이터로 사용할 때 생기는 문제

LLM으로 문의 내용을 분류하거나 텍스트에서 필요한 정보를 추출하면 반복 업무를 줄일 수 있습니다. 그러나 프롬프트에 JSON 형식으로 답하라고 적더라도 필드가 누락되거나 자료형이 바뀔 수 있습니다. 상담 우선순위를 정수 1~5로 정했는데 "높음"이라는 문자열을 받으면 후속 프로그램이 실패할 수 있습니다.

**JSON 파싱 성공과 실제 데이터 유효성은 서로 다릅니다.** 출력 계약을 정의하고 검증한 뒤 업무 로직에 넘기는 것이 중요합니다.

## 1. 출력 계약 정의하기

| 필드 | 규칙 |
| --- | --- |
| category | billing, support, other 중 하나 |
| priority | 정수 1~5 |
| summary | 공백이 아닌 문자열, 최대 200자 |
| 추가 필드 | 허용하지 않음 |

AI API가 JSON Schema 기반 구조화 출력을 지원한다면 계약을 스키마로 전달할 수 있습니다. 그래도 업무상 의미를 검증하는 코드는 별도로 필요합니다.

## 2. Python 표준 라이브러리로 구현하기

`json.loads()`는 JSON 문자열을 Python 객체로 변환합니다. 객체 변환 성공이 위 규칙의 충족을 의미하지는 않습니다.

```python
import json

def validate_reply(raw: str) -> dict:
    if len(raw.encode("utf-8")) > 10_000:
        raise ValueError("Response too large")

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid JSON") from exc

    if not isinstance(data, dict):
        raise ValueError("Expected an object")
    if set(data) != {"category", "priority", "summary"}:
        raise ValueError("Unexpected or missing field")
    if data["category"] not in ("billing", "support", "other"):
        raise ValueError("Invalid category")

    priority = data["priority"]
    if type(priority) is not int or not 1 <= priority <= 5:
        raise ValueError("Invalid priority")

    summary = data["summary"]
    if not isinstance(summary, str):
        raise ValueError("Summary must be a string")
    if not summary.strip() or len(summary) > 200:
        raise ValueError("Invalid summary length")
    return data
```

`type(priority) is int`를 사용한 이유는 Python의 bool이 int의 하위 클래스이기 때문입니다. `isinstance(True, int)`는 True이므로 엄격한 정수 검사에서는 불리언을 제외합니다. 크기 제한도 두어 큰 문자열을 파싱하지 않도록 합니다.

## 3. 정상 입력과 오류 입력 비교하기

같은 파일 아래에 다음 코드를 붙여 실행합니다.

```python
samples = [
    '{"category":"support","priority":3,"summary":"로그인 오류"}',
    '{"category":"support","priority":"3","summary":"로그인 오류"}',
    '{"category":"billing","priority":9,"summary":"결제 문의"}',
    '{"category":"other","priority":true,"summary":"문의"}',
    '{"category":"support","priority":1}'
]

for sample in samples:
    try:
        print("OK", validate_reply(sample))
    except ValueError as exc:
        print("ERROR", exc)
```

예상 출력:

```text
OK {'category': 'support', 'priority': 3, 'summary': '로그인 오류'}
ERROR Invalid priority
ERROR Invalid priority
ERROR Invalid priority
ERROR Unexpected or missing field
```

두 번째 입력은 JSON 문법에서는 정상이나 문자열이라 계약에 맞지 않습니다. 네 번째도 JSON의 정상적인 불리언이지만 업무에서 정한 우선순위에는 적합하지 않습니다.

## 4. 오류 처리

- 문법·구조 오류: 가능한 경우 구조화 출력과 제한된 재시도를 적용합니다.
- 업무 규칙 불일치: 값을 임의 추정하지 않고 실패 상태를 기록합니다.
- 사실 검증: 형식이 맞더라도 원본 자료와 대조합니다.
- 결제, 데이터 변경: 검증되지 않은 모델 응답을 실행 명령으로 직접 해석하지 않습니다.

필드 검증은 주어진 계약만 확인하며 JSON 중복 키 등의 모든 문제를 방지하는 범용 JSON Schema 검증기는 아닙니다. 규모가 커지면 별도 스키마 검증 도구를 고려합니다.

## 핵심 정리

AI의 생성 역할과 애플리케이션의 검증·저장 역할을 분리하면 실패를 발견하고 원인을 찾기 쉬워집니다. 반복 호출만으로 오류를 덮기보다 계약과 실패 처리를 설계하는 것이 중요합니다.

- [Python 공식 문서: json](https://docs.python.org/3/library/json.html)
- [AI가 작성한 코드 검증: Git diff와 단위 테스트](/ai/ai-coding-git-diff-test/)

## 중복 키와 비표준 JSON 상수까지 거부하기

![중복 키와 비표준 JSON 상수까지 거부하기](/assets/images/editorial/ai-ai-json-output-validation-deep-dive.svg)

일반 json.loads는 중복 키가 있을 때 뒤 값을 남기고, 기본 설정에서는 NaN이나 Infinity 같은 표준 JSON이 아닌 상수도 파싱합니다. 위 validate_reply는 최종 구조를 확인하지만 중복 키 자체는 알아채지 못합니다. 아래 보강 코드는 원문에서 중복과 비표준 상수를 검출한 뒤 계약 검증기를 재사용합니다.

~~~python
def unique_pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result: raise ValueError("duplicate key: "+key)
        result[key]=value
    return result
def reject_constant(value):
    raise ValueError("non-JSON constant: "+value)
def strict_reply(raw):
    if len(raw.encode("utf-8"))>10000: raise ValueError("too large")
    try:
        data=json.loads(raw,object_pairs_hook=unique_pairs,parse_constant=reject_constant)
    except RecursionError as e:
        raise ValueError("nesting too deep") from e
    return validate_reply(json.dumps(data,ensure_ascii=False))
assert strict_reply('{"category":"billing","priority":2,"summary":"invoice"}')["priority"]==2
for raw in [
    '{"category":"billing","priority":1,"priority":5,"summary":"x"}',
    '{"category":"billing","priority":NaN,"summary":"x"}',
    '{"category":"billing","priority":true,"summary":"x"}',
    '{"category":"billing","priority":2,"summary":" "}'
]:
    try: strict_reply(raw)
    except ValueError: pass
    else: raise AssertionError(raw)
print("strict structural checks passed")
~~~

정상 1건과 오류 4건을 검사합니다. 이 방법은 예제를 간결하게 유지하기 위해 재직렬화 후 재파싱합니다. 실제 처리 경로에서는 파싱과 객체 검증을 별개 함수로 분리하여 한 번만 파싱하는 편이 효율적입니다. 바이트 제한은 HTTP 응답을 읽는 단계에서도 적용하고 깊이·시간 제한은 파서·런타임 정책으로 설계합니다. summary가 실제 문의 내용을 반영하는지는 JSON Schema만으로 검증할 수 없습니다. 샘플 원문과 근거를 대조하여 사실 오류와 계약 오류를 구분하고, 실패 횟수·수정 요청 비용·수동 검토 비율을 따로 관리합니다.


[Top](#){: .btn .btn--primary }{: .align-right}
