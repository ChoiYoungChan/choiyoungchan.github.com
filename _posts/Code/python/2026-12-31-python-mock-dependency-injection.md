---
title: "[Python] unittest.mock과 의존성 주입으로 외부 API 없이 단위 테스트하기"
excerpt: "Mock과 의존성 주입을 사용해 서버 연결 없이 정상 응답, 실패 응답, 외부 함수 호출을 검증하는 실전 Python 예제입니다."
categories:
  - python
tags:
  - Python
  - unittest.mock
  - Unit Test
  - Dependency Injection
  - 테스트
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /python/python-mock-dependency-injection/
---

## 테스트를 실행할 때마다 외부 API에 연결해야 할까?

배송비, 환율, 결제 상태를 조회하는 기능을 개발하다 보면 테스트 결과가 서버의 상태나 네트워크 상황에 따라 달라집니다. 실제로 확인하고 싶은 것은 외부 서버 자체가 아니라 프로그램이 조회 결과를 올바르게 처리하는지 여부일 수 있습니다. 이때 외부 호출을 가짜 객체로 교체하는 `Mock`이 유용합니다. 함수 외부에서 필요한 객체를 전달하는 설계 방식인 **의존성 주입(Dependency Injection)**과 결합하면 실제 서버 없이도 실패 상황을 재현할 수 있습니다.

## 1. 독립적으로 검증할 함수를 만들기

다음 함수는 주문 금액에 배송비를 더합니다. 배송비 제공 객체의 `quote()` 메서드에 우편번호를 전달한다고 가정합니다. 입력 검증과 결과 계산을 실제 API 구현에서 분리합니다.

`order.py`:

```python
def total_price(subtotal: int, postal_code: str, shipping) -> int:
    if subtotal < 0:
        raise ValueError("Invalid subtotal")
    if not postal_code:
        raise ValueError("Postal code required")

    fee = shipping.quote(postal_code)
    if type(fee) is not int or fee < 0:
        raise ValueError("Invalid shipping fee")
    return subtotal + fee
```

함수가 내부에서 API 클라이언트를 직접 만들지 않고 호출자가 `shipping` 객체를 넘깁니다. 실제 프로그램에서는 실제 배송비 서비스 객체를 주입하고 테스트에서는 Mock을 주입할 수 있습니다. 예제는 모든 금액이 원화 정수라는 계약을 사용합니다.

## 2. Mock의 반환값과 호출 기록 활용하기

`test_order.py`:

```python
import unittest
from unittest.mock import Mock
from order import total_price


class OrderTest(unittest.TestCase):
    def test_shipping_quote(self):
        shipping = Mock(spec_set=["quote"])
        shipping.quote.return_value = 3000
        self.assertEqual(total_price(12000, "12345", shipping), 15000)
        shipping.quote.assert_called_once_with("12345")

    def test_invalid_subtotal(self):
        shipping = Mock(spec_set=["quote"])
        with self.assertRaises(ValueError):
            total_price(-1, "12345", shipping)
        shipping.quote.assert_not_called()

    def test_external_timeout(self):
        shipping = Mock(spec_set=["quote"])
        shipping.quote.side_effect = TimeoutError("API timeout")
        with self.assertRaises(TimeoutError):
            total_price(12000, "12345", shipping)

    def test_invalid_fee(self):
        shipping = Mock(spec_set=["quote"])
        shipping.quote.return_value = -100
        with self.assertRaises(ValueError):
            total_price(12000, "12345", shipping)


if __name__ == "__main__":
    unittest.main()
```

두 파일을 동일한 디렉터리에 저장하고 실행합니다.

```bash
python -m unittest -v test_order
```

예상 결과는 4개 테스트 통과(`OK`)이며 네트워크 연결은 필요하지 않습니다. 첫 번째 테스트는 금액뿐 아니라 정확한 우편번호를 전달했는지도 검증합니다. 잘못된 주문 금액에서는 외부 호출이 아예 발생하지 않아야 한다는 요구사항도 테스트했습니다. `side_effect`로 타임아웃을 재현하면 실제 서버 장애를 기다리지 않아도 예외 처리 동작을 검증할 수 있습니다.

## 3. 실무에서 자주 사용하는 Mock 옵션

| 옵션 또는 메서드 | 역할 |
| --- | --- |
| return_value | 지정한 결과 반환 |
| side_effect | 예외 발생 또는 함수 등으로 호출 결과 제어 |
| spec_set | 허용된 속성과 메서드 범위 제한 |
| assert_called_once_with | 정확한 인자로 한 번 호출됐는지 확인 |
| assert_not_called | 호출되지 않았는지 확인 |

`patch()`로 이미 사용 중인 외부 함수를 교체할 수도 있습니다. 다만 실제로 이름을 조회하는 모듈 위치를 교체해야 하고, 내부 구현 세부사항을 과도하게 Mock하면 정상적인 리팩터링에도 테스트가 깨질 수 있습니다. 가능한 경우 의존성을 명시적으로 전달하고 결과와 중요한 외부 호출만 검증하는 것이 유지보수하기 쉽습니다.

## 핵심 정리

Mock 기반 단위 테스트는 외부 API의 가용성을 증명하지 않습니다. 업무 로직의 정상값과 실패값, 호출 조건을 빠르게 검증하는 것이 목적입니다. 실제 API 형식과 인증, 연결 시간 등은 별도의 통합 테스트에서 확인해야 합니다.


## 재시도 정책과 autospec으로 API 계약 검증

![재시도 정책과 autospec으로 API 계약 검증](/assets/images/editorial/python-python-mock-dependency-injection-deep-dive.svg)

spec_set은 존재하지 않는 속성을 제한하지만 메서드 인자 서명을 검증하려면 create_autospec이 유리합니다. 조회 API의 타임아웃을 한 번만 재시도하는 함수를 작성하고 대기 함수도 주입합니다.

~~~python
import unittest
from unittest.mock import create_autospec,call
class Shipping:
    def quote(self, postal_code): raise NotImplementedError
def quote_with_retry(client,postal,wait):
    for attempt in range(2):
        try: return client.quote(postal)
        except TimeoutError:
            if attempt: raise
            wait(.1)
class Tests(unittest.TestCase):
    def test_retry(self):
        c=create_autospec(Shipping,instance=True,spec_set=True)
        c.quote.side_effect=[TimeoutError(),3000]
        waits=[]
        self.assertEqual(quote_with_retry(c,"12345",waits.append),3000)
        self.assertEqual(c.quote.call_args_list,[call("12345"),call("12345")])
        self.assertEqual(waits,[.1])
    def test_signature(self):
        c=create_autospec(Shipping,instance=True,spec_set=True)
        with self.assertRaises(TypeError):c.quote()
    def test_retry_exhausted(self):
        c=create_autospec(Shipping,instance=True,spec_set=True)
        c.quote.side_effect=TimeoutError()
        with self.assertRaises(TimeoutError):quote_with_retry(c,"12345",lambda _:None)
        self.assertEqual(c.quote.call_count,2)
if __name__=="__main__":unittest.main()
~~~

테스트 3건은 성공 복구, 잘못된 호출 서명, 재시도 소진을 검증합니다. 실제 sleep이 없어 빠르고 재현 가능합니다. Mock이 항상 주어진 값을 반환하도록 설정하면 API가 스키마를 바꿔도 테스트는 통과할 수 있습니다. 계약 테스트는 실제 응답에서 민감한 정보를 제거한 fixture 또는 테스트 서버로 별도 수행합니다. 실제 예약·결제·쓰기 API에는 중복 처리를 방지하는 멱등 키 없이는 같은 재시도 전략을 사용하면 안 됩니다. assert_called_once_with를 모든 내부 호출에 적용하기보다 사업상 중요한 호출 횟수와 인자를 검사합니다.

### 참고 자료

- [Python 공식 문서: unittest.mock](https://docs.python.org/3/library/unittest.mock.html)
- [Python 공식 문서: unittest](https://docs.python.org/3/library/unittest.html)
- [Git diff와 단위 테스트 실전 가이드](/ai/ai-coding-git-diff-test/)

[Top](#){: .btn .btn--primary }{: .align-right}
