---
title: "[AI] AI가 작성한 코드를 검증하는 방법: Git diff와 단위 테스트 실전 가이드"
excerpt: "AI 코딩 도구의 완료 메시지 대신 Git diff, 변경 범위, 실패 재현 테스트와 실제 실행 결과로 코드의 품질을 검증하는 방법을 정리합니다."
categories:
  - AI
tags:
  - AI
  - Git
  - Code Review
  - Python
  - Unit Test
  - AI 코딩
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
---

## AI가 코드를 수정했다고 해서 문제가 해결된 것은 아니다

AI 코딩 도구를 이용하면 수십 줄의 코드를 몇 초 만에 작성할 수 있습니다. 문제는 기존 프로젝트의 일부 기능을 수정해 달라고 요청했을 때, 요청하지 않은 파일까지 변경하거나 정상적으로 작동하던 기능에 새로운 오류를 만들 수도 있다는 점입니다.

예를 들어 재고 관리 프로그램에서 상품 수량이 음수로 입력되는 버그를 수정한다고 가정해 봅시다. AI가 입력값 검사 코드를 추가했더라도, 재고가 정확히 0이 되는 정상적인 거래까지 차단한다면 또 다른 버그가 생긴 것입니다.

**AI 코딩 결과를 검증하는 핵심은 변경 범위 확인 → 실패 재현 → 정상·경계값 테스트 → 실제 실행 확인입니다.** 도구의 완료 메시지나 변경된 코드의 줄 수만으로 판단하지 않습니다.

## 1. 작업 전 변경 범위를 기록하기

먼저 프로젝트의 현재 상태를 확인합니다.

```bash
git status --short
git rev-parse --short HEAD
```

첫 번째 명령은 새로 추가되거나 수정된 파일 등을 짧게 표시합니다. 두 번째 명령은 현재 커밋의 식별자를 출력합니다. 이미 내가 수정 중인 파일이 있다면 그 상태를 따로 기록해 두고, AI에게 해당 파일을 덮어쓰지 않도록 요청합니다.

AI에게 전달하는 작업 지시도 구체적으로 작성하는 것이 좋습니다.

```text
목표: 주문 수량이 0 이하이면 요청을 거절한다.
수정 범위: inventory.py와 관련 단위 테스트.
유지해야 할 동작: 재고와 주문 수량이 같으면 정상 처리한다.
검증: 음수, 0, 정상 수량, 재고 초과를 각각 테스트한다.
```

이렇게 하면 AI가 만든 변경을 기능 요구사항과 비교할 수 있습니다. 변경할 대상과 유지해야 할 동작을 명시하는 것이 핵심입니다.

## 2. Git diff로 실제로 수정된 파일 확인하기

AI 작업 후에는 다음 명령들을 사용합니다.

| 명령어 | 확인하는 것 |
| --- | --- |
| `git status --short` | 수정, 추가, 삭제 및 미추적 파일 |
| `git diff --stat` | 스테이징하지 않은 변경의 크기와 파일 목록 |
| `git diff -- inventory.py` | 해당 파일의 구체적인 변경 |
| `git diff --cached` | 커밋에 포함될 스테이징된 변경 |
| `git diff --check` | 스테이징하지 않은 변경의 공백 오류 검사 |

`git diff`만 실행하면 미추적 파일이나 이미 스테이징된 변경을 놓칠 수 있습니다. 따라서 `git status`와 `git diff --cached`를 함께 확인해야 합니다.

또한 `git diff --check`는 코드의 비즈니스 로직이나 보안 취약점까지 검사하는 명령은 아닙니다. 코드의 정확성을 확인하려면 별도의 테스트가 필요합니다.

## 3. 실패를 먼저 재현하고 수정하기 (Python 예제)

다음은 재고 차감 기능의 단순한 예제입니다. 재고를 입력받고, 판매할 수량만큼 차감한 결과를 반환합니다.

**수정 전: inventory.py**

```python
def reserve_stock(available: int, quantity: int) -> int:
    if quantity > available:
        raise ValueError("Insufficient stock")
    return available - quantity
```

이 코드는 재고가 부족할 때 오류를 반환하지만, 음수 주문은 막지 못합니다.

```python
print(reserve_stock(10, -3))  # 13
```

상품을 판매하려는데 재고가 10개에서 13개로 늘어납니다. 실제 문제를 재현했으므로 이제 수정 결과를 비교할 수 있습니다.

**수정 후: inventory.py**

```python
def reserve_stock(available: int, quantity: int) -> int:
    if available < 0:
        raise ValueError("Invalid stock")
    if quantity <= 0:
        raise ValueError("Invalid quantity")
    if quantity > available:
        raise ValueError("Insufficient stock")
    return available - quantity
```

이 예제에서는 호출자가 정수를 전달한다는 전제입니다. 웹 API처럼 외부 입력을 받는 프로그램이라면, API 경계에서도 데이터 타입과 입력 형식을 검사해야 합니다.

## 4. 정상값, 경계값, 오류값을 모두 테스트하기

정상 입력 하나만 성공한다면 테스트 범위가 너무 좁습니다. 특히 AI에게 버그 수정을 맡길 때는 **수정해야 할 경우와 계속 작동해야 할 경우**를 함께 검증합니다.

**test_inventory.py**

```python
import unittest
from inventory import reserve_stock


class ReserveStockTests(unittest.TestCase):
    def test_normal_order(self):
        self.assertEqual(reserve_stock(10, 3), 7)

    def test_exact_stock(self):
        self.assertEqual(reserve_stock(10, 10), 0)

    def test_invalid_quantity(self):
        for quantity in (0, -3):
            with self.subTest(quantity=quantity):
                with self.assertRaises(ValueError):
                    reserve_stock(10, quantity)

    def test_insufficient_stock(self):
        with self.assertRaises(ValueError):
            reserve_stock(2, 3)

    def test_invalid_stock(self):
        with self.assertRaises(ValueError):
            reserve_stock(-1, 1)


if __name__ == "__main__":
    unittest.main()
```

동일한 폴더에 두 파일을 저장한 뒤 터미널에서 실행합니다.

```bash
python -m unittest -v test_inventory
```

수정 후 예상 결과는 5개의 테스트가 모두 통과하는 것입니다.

| 입력 (재고, 주문량) | 기대 결과 |
| --- | --- |
| (10, 3) | 7 |
| (10, 10) | 0 |
| (10, 0) | ValueError |
| (10, -3) | ValueError |
| (2, 3) | ValueError |
| (-1, 1) | ValueError |

수정 전 코드에서는 잘못된 주문량과 음수 재고에 대한 테스트 중 일부가 실패합니다. 수정 전에는 실패하고 수정 후에는 성공하는 테스트를 남겨두면 향후 동일한 오류가 발생했을 때 자동으로 감지할 수 있습니다.

실제 재고가 DB에 저장되고 여러 사용자가 동시에 주문하는 서비스라면 이 단위 테스트만으로 충분하지 않습니다. 동시 주문에 따른 재고 차감, 트랜잭션, 중복 요청도 해당 서비스의 실제 저장소와 연결해서 검증해야 합니다.

## 5. 테스트 통과와 실제 동작은 구분해야 한다

단위 테스트(Unit Test)는 개별 함수가 기대한 결과를 반환하는지 확인합니다. 통합 테스트(Integration Test)는 API, DB 등 서로 연결된 구성 요소가 함께 올바르게 동작하는지 확인합니다. 종단 간 테스트(E2E Test)는 사용자가 실제로 이용하는 화면이나 진입점에서 최종 결과까지 검증합니다.

예를 들어 재고 차감 함수가 테스트를 통과하더라도 화면의 주문 버튼이 오래된 API를 호출하거나, 배포 환경이 이전 코드 버전을 사용하고 있다면 고객은 여전히 문제를 겪게 됩니다.

따라서 변경 사항을 커밋하기 전에 다음을 확인합니다.

- [ ] 의도한 파일만 변경되었는가?
- [ ] 기존 버그를 재현하는 테스트가 있는가?
- [ ] 정상적인 입력과 경계값이 여전히 통과하는가?
- [ ] 실제 프로그램의 진입점에서 결과가 표시되는가?
- [ ] 비밀키, 개인 데이터, 임시 파일이 커밋에 포함되지 않는가?

커밋할 범위가 확정되면, 필요한 파일만 스테이징합니다.

```bash
git add inventory.py test_inventory.py
git diff --cached --stat
git diff --cached --check
git commit -m "Fix stock reservation quantity validation"
```

Git이 익숙하지 않다면 [GitHub Desktop 사용 방법 정리](/git/github-desktop/)도 함께 참고할 수 있습니다.

## 핵심 정리

AI로 개발 속도를 높일수록 코드 검증의 중요성은 더 커집니다. 특히 작은 변경을 요청했는데 전체 기능을 리팩터링하거나, 테스트를 통과시키기 위해 기존 요구사항을 바꾸는 경우를 경계해야 합니다.

가장 효율적인 방법은 문제를 먼저 재현하고, 필요한 부분만 수정하며, 실제 입력과 결과를 비교해 검증하는 것입니다. 테스트의 개수보다도 어떤 정상 동작과 실패 조건을 검증했는지가 중요합니다.



## 6. 단위 테스트가 발견하지 못하는 재고 경쟁 조건

기존 reserve_stock의 단위 테스트에서 정상·경계·오류가 통과해도 실제 DB에서 재고 읽기와 쓰기를 분리하면 두 요청이 같은 수량을 보고 동시에 판매할 수 있다. SQL의 조건부 UPDATE로 검사와 차감을 같은 문장에 묶어본다. 아래 예제는 임시 파일 DB를 사용하고 두 연결에서 각각 주문 7개를 요청한다.

![AI 코드 검수: 동시 작업에서 변경 원자성](/assets/images/editorial/ai-ai-coding-git-diff-test-deep-dive.svg)

*업무 요구사항 → SQLite 원자적 UPDATE → 경계·중복 요청*

~~~python
import sqlite3
from tempfile import TemporaryDirectory
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def reserve(path,qty):
    if type(qty) is not int or qty<=0:raise ValueError("invalid qty")
    db=sqlite3.connect(path, timeout=5)
    try:
        with db:
            cur=db.execute("UPDATE inventory SET qty=qty-? WHERE id=1 AND qty>=?",(qty,qty))
            return cur.rowcount==1
    finally:db.close()
with TemporaryDirectory() as d:
    path=Path(d)/"stock.db"
    db=sqlite3.connect(path)
    db.execute("CREATE TABLE inventory(id INTEGER PRIMARY KEY,qty INTEGER CHECK(qty>=0))")
    db.execute("INSERT INTO inventory VALUES(1,10)");db.commit();db.close()
    with ThreadPoolExecutor(2) as pool:
        result=list(pool.map(lambda _:reserve(path,7),range(2)))
    assert sum(result)==1
    db=sqlite3.connect(path)
    assert db.execute("SELECT qty FROM inventory").fetchone()[0]==3
    db.close()
    print("one success, one rejection, stock=3")
~~~

두 연결 중 하나만 성공해야 한다. 실제 주문에서는 재고 차감과 주문 레코드 삽입을 하나의 트랜잭션으로 묶고 요청 ID의 유일 제약과 중복 요청 처리도 확인한다. 테스트를 실제 프로덕션 DB에서 실행하지 말고 격리된 테스트 환경을 사용한다. 테스트 결과, 변경 커밋 해시, 실제 배포 버전 및 동작 증거를 연결해서 기록하면 완료 메시지와 운영 사이의 불일치를 추적하기 쉽다.

### 참고 자료

- [Git 공식 문서: git status](https://git-scm.com/docs/git-status)
- [Git 공식 문서: git diff](https://git-scm.com/docs/git-diff)
- [Python 공식 문서: unittest](https://docs.python.org/3/library/unittest.html)