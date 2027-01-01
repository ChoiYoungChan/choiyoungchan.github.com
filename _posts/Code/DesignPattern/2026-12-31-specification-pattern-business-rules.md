---
title: "[Design Pattern] Specification Pattern: 복잡한 업무 조건을 합성하고 테스트하는 방법"
excerpt: "여러 정책 조건을 작은 규칙으로 분리하여 AND·OR·NOT으로 합성하는 Specification 패턴을 C#으로 구현합니다."
categories:
  - Design Pattern
tags:
  - Design Pattern
  - Specification
  - C#
  - Domain Model
  - Unit Test
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 03:40:00 +0900
permalink: /design-pattern/specification-pattern-business-rules/
---

## 복잡한 if문을 여러 화면에서 반복하지 않는 방법

구매 요청을 처리할 때 금액, 재고, 지역, 고객 계약 등 여러 조건을 검사한다. 조회 화면과 실제 주문 처리기에서 조건을 따로 작성하면 한쪽의 기준만 바뀌는 오류가 생기기 쉽다.

Specification 패턴은 특정 객체가 업무 조건을 충족하는지 표현하는 작은 규칙을 만든 뒤 조합하는 방식이다. 조건 조합을 이름 있는 객체나 함수로 나타내면 재사용과 개별 테스트가 쉬워진다.

## 1. C# 예제

```csharp
public sealed record StockItem(string Sku, int Stock, decimal Price);

public sealed class Spec<T>
{
    private readonly Func<T, bool> predicate;
    public Spec(Func<T, bool> predicate) => this.predicate = predicate;

    public bool IsSatisfiedBy(T value) => predicate(value);
    public Spec<T> And(Spec<T> other) =>
        new(value => IsSatisfiedBy(value) && other.IsSatisfiedBy(value));

    public Spec<T> Or(Spec<T> other) =>
        new(value => IsSatisfiedBy(value) || other.IsSatisfiedBy(value));

    public Spec<T> Not() => new(value => !IsSatisfiedBy(value));
}
```

```csharp
var inStock = new Spec<StockItem>(x => x.Stock > 0);
var affordable = new Spec<StockItem>(x => x.Price <= 100m);
var eligible = inStock.And(affordable);

var items = new[]
{
    new StockItem("A", 3, 90m),
    new StockItem("B", 0, 50m),
    new StockItem("C", 1, 120m)
};

var selected = items.Where(eligible.IsSatisfiedBy).ToArray();
if (selected.Length != 1 || selected[0].Sku != "A")
    throw new Exception("rule violated");
```

핀포인트 조건을 테스트하고 조합을 다시 테스트할 수 있다. 예제에서는 순수한 predicate로 정의했으므로 외부 HTTP 호출이나 DB 쿼리가 조건 검사 때마다 반복되지 않는다.

## 2. 지역 규칙과 복합 정책

복합 조건을 생성하는 메서드에 이름을 붙인다. 예를 들어 `WholesaleEligible(minimumStock, maximumPrice)`는 정책 파라미터를 전달받아 inStock과 affordable을 생성하도록 구성할 수 있다. 규칙을 바꿀 때 이 함수가 사용되는 모든 경로를 확인하고 경계값 테스트를 추가한다.

단, `Func<T,bool>`는 IEnumerable의 메모리 내 필터링에는 적합하지만 EF Core의 IQueryable로 그대로 넘기면 SQL 표현으로 변환되지 않을 수 있다. 데이터베이스에서 실행할 조건은 Expression<Func<T,bool>> 기반 설계와 실제 provider 번역 지원 여부를 확인한다. 대량 데이터를 무조건 메모리로 가져오는 방식은 피한다.

## 3. 다른 패턴과 차이

| 설계 | 책임 |
| --- | --- |
| Specification | 대상이 정책을 만족하는지 판단 |
| Strategy | 동일 목적의 서로 다른 처리 알고리즘 선택 |
| State | 내부 상태에 따라 동작 변경 |
| Chain of Responsibility | 요청을 처리할 수 있는 담당자를 연결 |

조건 검사에서는 결과가 false인 이유가 중요할 수 있다. boolean만 반환하는 대신 규칙의 ID와 오류 맥락을 별도 검증 결과로 나타내는 설계를 선택할 수 있다. 단순 필터에는 불필요한 추상화가 될 수 있으므로 도메인 조건의 복잡성과 재사용 정도를 고려한다.

## 4. 테스트할 항목

- 가격이 정확히 한도와 같은 경우.
- 재고가 0인 경우와 음수인 경우.
- And/Or/Not의 논리 조합과 단락 평가.
- 같은 정책을 적용한 조회 결과와 업무 처리 결과의 일치.

조회 시점에 통과한 조건이 실행 시점에도 유지된다는 보장은 없다. 재고 할당과 같은 경쟁 상태가 있는 작업은 별도의 트랜잭션 및 동시성 제어가 필요하다.


![독립 업무 조건을 이름 있는 규칙으로 합성한다.](/assets/images/editorial/designpattern-specification-pattern-business-rules-deep-dive.svg)

*독립 업무 조건을 이름 있는 규칙으로 합성한다.*

## 5. 거절 사유를 잃지 않는 규칙 설계

고객이 주문할 수 없을 때 단순 false는 UI에서 무슨 이유로 거절됐는지 설명하기 어렵다. 조건별로 식별자를 부여하고 평가 결과를 목록으로 수집하면 고객 안내와 업무 테스트에 활용할 수 있다.

~~~csharp
var rules = new (string Id, Spec<StockItem> Rule)[]
{
    ("OUT_OF_STOCK", new(x => x.Stock > 0)),
    ("PRICE_LIMIT", new(x => x.Price <= 100m))
};
var item = new StockItem("D", 0, 130m);
var reasons = rules.Where(x => !x.Rule.IsSatisfiedBy(item))
                   .Select(x => x.Id).ToArray();
if (!reasons.SequenceEqual(new[] {"OUT_OF_STOCK", "PRICE_LIMIT"}))
    throw new Exception("reason mismatch");
~~~

이 코드는 모든 거절 이유를 모으므로 And로 연결한 조건의 단락 평가와는 다르다. 외부 API 호출이 있는 규칙을 무조건 모두 실행하면 비용 및 지연이 증가한다. 재고 가격 조회는 한 번 가져와 불변 입력 값으로 규칙 평가를 수행하고, 실제 주문을 확정할 때 조건부 UPDATE 또는 트랜잭션으로 재고를 다시 검증해야 한다.

규칙 정의와 DB 조회식의 의미가 다를 수 있으므로 EF Core를 사용한다면 실제 생성 SQL을 검증한다. Expression 트리 합성에서는 두 lambda의 parameter identity를 동일하게 교체해야 한다. Compile()을 호출하여 delegate로 변경하면 DB가 번역하지 못하는 사례가 있으므로 번역 가능성과 메모리 내 테스트를 분리한다.

## 참고 자료

- [Martin Fowler와 Eric Evans, Specifications](https://martinfowler.com/apsupp/spec.pdf)
- [Microsoft Learn: EF Core query client/server evaluation](https://learn.microsoft.com/en-us/ef/core/querying/client-eval)