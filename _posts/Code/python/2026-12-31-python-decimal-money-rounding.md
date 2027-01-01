---
title: "[Python] Decimal을 이용한 정확한 금액 계산과 반올림 정책"
excerpt: "float 표현 오차, Decimal 문자열 생성, quantize와 반올림 규칙 및 금액 계산 단위 테스트를 실습합니다."
categories:
  - python
tags:
  - Python
  - Decimal
  - Precision
  - Accounting
  - Testing
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 02:45:00 +0900
permalink: /python/python-decimal-money-rounding/
---

## 0.1 + 0.2가 예상한 값과 일치하지 않는 경우

이진 부동소수점은 많은 십진 소수를 정확히 표현하지 못한다. 실수 연산에서 발생하는 작은 오차는 센서 데이터나 과학 계산에서는 적절한 허용오차로 처리할 수 있지만, 금액 계산에는 명시적인 단위와 반올림 정책이 필요하다.

```python
print(0.1 + 0.2)  # 일반적인 Python float 결과: 0.30000000000000004
from decimal import Decimal

assert Decimal("0.1") + Decimal("0.2") == Decimal("0.3")
```

Decimal은 십진 표현을 다루는 자료형이다. Decimal(0.1)은 이미 이진 부동소수점으로 근사된 값을 변환하므로 Decimal("0.1")과 같지 않을 수 있다. 외부 데이터의 금액은 문자열이나 최소 화폐 단위 정수에서 변환한다.

## 1. 반올림 규칙을 명시한다

```python
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN

cent = Decimal("0.01")
x = Decimal("2.345")
assert x.quantize(cent, rounding=ROUND_HALF_UP) == Decimal("2.35")
assert x.quantize(cent, rounding=ROUND_HALF_EVEN) == Decimal("2.34")
```

ROUND_HALF_UP은 정확히 중간일 때 0에서 멀어지는 방향으로 반올림한다. ROUND_HALF_EVEN은 마지막 자릿수가 짝수가 되도록 처리한다. 실제 업무에는 거래 조건과 관할 세금 계산 규칙 등에 맞는 방식을 적용한다.

## 2. 단가와 수량을 결합할 때

가상의 가격 계산 예제에서 상품 단가와 개수를 곱하고 최종 금액을 소수 두 자리로 처리한다.

```python
from decimal import Decimal, ROUND_HALF_UP

def line_total(price: str, quantity: int) -> Decimal:
    amount = Decimal(price)
    if not amount.is_finite() or amount < 0:
        raise ValueError("invalid amount")
    if type(quantity) is not int or quantity < 0:
        raise ValueError("invalid quantity")
    return (amount * quantity).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

assert line_total("12.345", 2) == Decimal("24.69")
assert line_total("0.005", 1) == Decimal("0.01")
```

상품별 반올림 금액을 더하는 것과 전체 미반올림 금액을 더한 뒤 한 번 반올림하는 것은 결과가 달라질 수 있다. 0.005가 2개일 때 개별 반올림의 합은 0.02, 전체 반올림은 0.01이다. 어느 계산 순서가 옳은지는 업무 요구사항으로 정해야 한다.

Decimal도 연산 context의 유효 숫자 precision에 따라 반올림이 발생할 수 있다. 임의의 긴 값과 모든 나눗셈이 항상 정확하다고 단정하지 않는다.

## 3. JSON 경계에서 확인하기

```python
import json
from decimal import Decimal

obj = json.loads('{"price": 12.345}', parse_float=Decimal)
assert obj["price"] == Decimal("12.345")
```

외부 API가 통화 최소 단위 정수 또는 금액 문자열을 명시한다면 그 계약을 사용하는 편이 좋다. 통화에 따라 소수 두 자리라는 가정이 성립하지 않을 수 있다.

## 4. 테스트 목록

- 가격 0, 최소 허용 값, 수량 0, 최댓값 및 잘못된 입력.
- 반올림 정확한 중간값, 음수 환불을 지원한다면 음수 반올림.
- 할인·세금·운송비의 적용 순서.
- 항목 합과 주문 합이 합의된 회계 정책에 맞는지.
- 저장 및 다시 읽은 데이터의 통화와 금액이 동일한지.

금액 로직에서 Decimal은 표현과 연산 문제를 다루는 도구다. 어떤 단위로 얼마를 청구하며 언제 반올림하는지는 별도의 도메인 규칙으로 문서화한다.



![금액과 반올림 — 0.06 × 8.25% — 항목별 $0.00 — 주문 합계 $0.01](/assets/images/editorial/python-decimal-money-rounding-deep-dive.svg)

*금액과 반올림 개념도 (설명용).* 

## 5. 통화 반올림과 합계 불일치 재현

세금율 8.25%를 가정한 예제로, 소액 상품 2개의 항목별 세금과 총액 세금이 다른 상황을 계산한다. 이율과 반올림 방법은 설명용이며 실제 세금 산정 규칙과는 다를 수 있다.

~~~python
from decimal import Decimal, ROUND_HALF_UP, localcontext
CENT = Decimal("0.01")
def money(value):
    return value.quantize(CENT, rounding=ROUND_HALF_UP)

with localcontext() as ctx:
    ctx.prec = 28
    prices = [Decimal("0.06"), Decimal("0.06")]
    rate = Decimal("0.0825")
    line_tax = sum(money(p*rate) for p in prices)
    order_tax = money(sum(prices)*rate)
    assert line_tax == Decimal("0.00")
    assert order_tax == Decimal("0.01")
    assert money(Decimal("-2.345")) == Decimal("-2.35")
    print(line_tax, order_tax)
~~~

세금 정책이 주문 단위 반올림을 요구한다면 항목별 표시와 총액 사이 차액을 합의된 규칙으로 특정 항목에 배분해야 한다. 세금 신고·환불까지 원래 계산 기준을 유지하도록 거래 시점의 정책 버전과 통화 코드를 저장한다.

## 6. 저장 형식과 경계값

결제 API가 USD 금액을 cent 단위 정수로 요청할 때 Decimal("12.34")는 1234로 변환할 수 있다. 다만 2.345를 임의로 234 또는 235로 바꾸는 대신 제품 정책을 먼저 적용한다. 무한대·NaN은 금액으로 거부하고, 화폐가 서로 다른 수치는 환율과 기준시각 없이 더하지 않는다. 통화별 소수 자릿수와 DB numeric 정밀도를 명시하고, 저장·재조회·환불 시 합계가 일관되는지 확인한다.

## 참고 자료

- [Python decimal 공식 문서](https://docs.python.org/3/library/decimal.html)
- [Python JSON: parse_float](https://docs.python.org/3/library/json.html)
