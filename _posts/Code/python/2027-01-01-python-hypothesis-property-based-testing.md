---
title: "[Python] Hypothesis로 Property-Based Testing: 입력 조합을 자동으로 검증하는 방법"
excerpt: "예제 중심 테스트와 속성 기반 테스트의 차이, Hypothesis 전략 및 반례 축소를 Python 함수로 실습합니다."
categories:
  - python
tags:
  - Python
  - Hypothesis
  - Unit Test
  - Property Based Testing
  - Quality Assurance
toc: true
toc_sticky: true
date: 2027-01-01 01:11:59 +0900
last_modified_at: 2027-01-01 01:11:59 +0900
permalink: /python/python-hypothesis-property-based-testing/
---

## 예제 몇 가지가 통과해도 모든 입력에서 정확할까?

정렬 함수, 파서, 데이터 변환 등을 테스트할 때 정상 예제 몇 개와 오류 예제를 작성하는 것은 좋은 출발점이다. 다만 입력 범위가 넓으면 개발자가 미처 상상하지 못한 경계값이 있을 수 있다.

Property-based testing은 특정 입력만 정답과 비교하기보다 함수가 지켜야 하는 속성을 정의하고 다양한 입력을 생성해 검사한다. Python의 Hypothesis는 생성 전략과 실패 반례 축소(shrinking)를 제공한다.

## 1. 정렬 결과의 속성 정의

```python
# pip install pytest hypothesis
from collections import Counter
from hypothesis import given, strategies as st

def sort_values(a):
    return sorted(a)

@given(st.lists(st.integers(), max_size=100))
def test_sort_properties(a):
    result = sort_values(a)
    assert all(x <= y for x, y in zip(result, result[1:]))
    assert Counter(result) == Counter(a)
    assert sort_values(result) == result
```

두 번째 속성은 입력의 중복 항목까지 보존하는지 확인한다. 정렬 결과가 단순 오름차순이기만 하면 입력을 모두 지우고 빈 배열을 반환하는 잘못된 함수도 통과할 수 있으므로 여러 속성의 조합이 중요하다.

## 2. 반례를 자동으로 찾기

다음 구현은 정렬하기 전에 set으로 변환하므로 입력의 중복 항목을 잃는다.

```python
def bad_sort(a):
    return sorted(set(a))

@given(st.lists(st.integers(), max_size=10))
def test_bad_sort(a):
    assert Counter(bad_sort(a)) == Counter(a)
```

예를 들어 [0, 0]은 실패하는 입력이다. Hypothesis는 실패 입력을 발견하면 일반적으로 더 작은 재현 사례로 축소하려고 시도한다. 실제로 어떤 반례부터 찾는지는 실행 설정에 따라 달라진다. 이 함수가 중복 제거가 아니라 정렬을 제공한다고 정의했기 때문에 반례가 유효하다.

## 3. 가역적 변환의 round-trip 테스트

```python
import json

@given(st.dictionaries(st.text(), st.integers(), max_size=20))
def test_json_round_trip(data):
    encoded = json.dumps(data, ensure_ascii=True)
    assert json.loads(encoded) == data
```

JSON이 기본 지원하는 문자열 키와 정수 값으로 입력을 제한했다. tuple, datetime, 사용자 정의 객체처럼 별도 인코딩 규칙이 필요한 타입을 동일 계약으로 처리한다고 가정하지 않는다.

## 4. 실행과 활용

```sh
pytest -q
```

실패가 나오면 재현된 입력으로 실제 원인을 파악하고 회귀 테스트를 유지한다. 무작위 입력 시험은 완전한 수학적 증명이 아니며, 데이터베이스와 네트워크처럼 외부 상태가 있는 테스트에서는 크기와 실행 시간을 제한하고 테스트용 자원을 사용한다.

단위 테스트의 명확한 예제, 경계값, 속성 기반 테스트를 함께 사용하면 코드가 지켜야 할 불변식을 더 폭넓게 검증할 수 있다.

## 참고 자료

- [Hypothesis 공식 문서: Quickstart](https://hypothesis.readthedocs.io/en/latest/quickstart.html)
- [Hypothesis strategies](https://hypothesis.readthedocs.io/en/latest/reference/strategies.html)
