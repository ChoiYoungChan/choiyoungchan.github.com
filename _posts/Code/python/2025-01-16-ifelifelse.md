---
title: "[Python] 파이썬 조건문 if, elif, else 완벽 가이드: 프로그램 흐름 제어의 핵심, 초보자도 쉽게 이해하는 방법"
excerpt: if, elif, else

categories:
  - python
tags:
  - [Python, if, elif, else, 조건문, 파이썬]

toc: true
toc_sticky: true
 
date: 2024-09-07
last_modified_at: 2027-01-02
---

## 조건문은 프로그램의 분기점입니다

파이썬의 if, elif, else는 조건을 위에서 아래로 검사하고 처음 참이 된 블록 하나를 실행합니다. 모든 조건이 거짓이면 else가 실행됩니다. else는 선택 사항입니다. 독립된 if 여러 개는 각 조건을 모두 검사한다는 점이 다릅니다.

![조건식의 평가와 분기](/assets/images/editorial/python-if-elif-else.svg)

## 1. 조건을 선택하는 순서

~~~python
def grade(score):
    if not 0 <= score <= 100:
        raise ValueError("score must be between 0 and 100")
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    else:
        return "F"

assert grade(90) == "A"
assert grade(80) == "B"
assert grade(79) == "C"
assert grade(0) == "F"
~~~

경계값 90은 A에 포함되고 89는 B입니다. 만약 score >= 60을 첫 조건에 배치한다면 90도 D가 됩니다. 넓은 조건이 좁은 조건보다 먼저 실행되지 않도록 순서를 점검합니다.

## 2. if 두 개와 elif의 차이

~~~python
n = 12
labels = []
if n % 2 == 0:
    labels.append("even")
if n % 3 == 0:
    labels.append("multiple of 3")
assert labels == ["even", "multiple of 3"]
~~~

두 속성을 모두 확인해야 하므로 독립 if가 맞습니다. 서로 배타적인 상태(등급, 배송 요금 구간)는 elif를 사용합니다. and와 or는 단락 평가를 하므로 오른쪽 표현식이 평가되지 않을 수 있습니다.

## 3. 실무에서 만나는 입력 검증

~~~python
def shipping_fee(text):
    try:
        amount = int(text)
    except ValueError:
        return "금액 형식 오류"
    if amount < 0:
        return "음수 금액 오류"
    elif amount >= 50000:
        return 0
    else:
        return 3000

assert shipping_fee("50000") == 0
assert shipping_fee("49999") == 3000
assert shipping_fee("abc") == "금액 형식 오류"
assert shipping_fee("-1") == "음수 금액 오류"
~~~

정수 변환과 사업 규칙을 구분하여 예외를 처리합니다. 예제는 가상의 배송 정책이며 실제 결제 시스템은 통화·세금·할인·주문 상태를 확인해야 합니다.

## 4. Truthiness와 None

Python 조건은 bool 타입만 허용하지 않습니다. 빈 문자열, 빈 컨테이너, 숫자 0, None은 거짓으로 평가될 수 있습니다. 예를 들어 주문 수량 0이 의미 있는 값이라면 if not quantity만으로 누락을 판단하지 않고 quantity is None인지 구분합니다. 비교 연산 ==과 할당 =을 혼동하지 않으며 들여쓰기는 동일한 규칙으로 유지합니다.

[Python 공식 튜토리얼: 제어 흐름 도구](https://docs.python.org/3/tutorial/controlflow.html)

[Top](#){: .btn .btn--primary }{: .align-right}
