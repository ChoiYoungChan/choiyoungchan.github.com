---
title: "[C#] record와 class의 값 비교 및 with 식: 불변 데이터 모델의 함정"
excerpt: "C# record의 값 기반 동등성, with 복사의 얕은 복사 특성, 가변 리스트와 불변 모델 설계를 실습합니다."
categories:
  - C Sharp
tags:
  - C#
  - Record
  - Value Equality
  - Immutability
  - NET
toc: true
toc_sticky: true
date: 2027-01-01 01:40:09 +0900
last_modified_at: 2027-01-02 02:45:00 +0900
permalink: /c-sharp/csharp-record-equality-with-shallow-copy/
---

## 같은 값을 가진 두 객체를 비교할 때

C#의 일반 class는 별도 동등성 구현이 없으면 참조 동일성에 기반하여 비교한다. 데이터 전달 객체처럼 내부 값이 동일한지를 비교하는 경우 record를 고려할 수 있다. C# record class는 기본적인 값 기반 동등성 및 with 식을 지원한다.

```csharp
var a = new Product("P-1", 100m);
var b = new Product("P-1", 100m);

if (a != b) throw new Exception("Expected value equality");
if (ReferenceEquals(a, b))
    throw new Exception("Distinct instances expected");

var discounted = a with { Price = 90m };
if (a.Price != 100m || discounted.Price != 90m)
    throw new Exception("Unexpected price");

public record Product(string Sku, decimal Price);
```

이 예는 위치 기반 record로 init 전용 속성을 생성하고 변경된 값을 새로운 객체로 표현한다. record에 명시적으로 set 가능한 속성을 추가할 수도 있으므로 record 자체가 모든 변경을 막는 것은 아니다.

## 1. with 식의 얕은 복사

```csharp
// 최상위 코드에서 실행
var original = new Basket("B-1", new List<string> { "A" });
var copy = original with { Id = "B-2" };

copy.Items.Add("B");
if (original.Items.Count != 2)
    throw new Exception("Expected shared list reference");

public record Basket(string Id, List<string> Items);
```

with 식의 기본 복사는 참조 타입의 필드가 가리키는 객체를 모두 새로 만드는 깊은 복사가 아니다. 값이 바뀌지 않아야 한다면 불변 컬렉션을 사용하거나 변경되는 컬렉션을 명시적으로 복제할 필요가 있다.

또한 List<T>처럼 기본적으로 참조 동일성을 비교하는 멤버는 다른 인스턴스에 같은 원소가 들어 있어도 record의 멤버 비교에 의해 서로 다르게 평가될 수 있다. 리스트 전체의 내용 동등성이 필요한 경우 별도의 비교 정책을 구현한다.

## 2. Dictionary와 Set의 key

record를 Dictionary의 key로 사용하는 경우 값 기반 해시 코드와 동등성에 관여하는 멤버의 변경에 주의한다. key를 삽입한 뒤 해시값이 달라지면 조회가 실패할 수 있다. 식별자는 가능한 한 불변 값으로 모델링한다.

```csharp
public readonly record struct ProductKey(string SellerId, string Sku);
```

이런 값 객체는 불변 문자열 식별자의 조합으로 사용할 수 있다. 다만 값 타입의 기본값이 유효한 식별자를 나타내지 않을 수 있으므로 외부 입력 경계에서 빈 문자열 등을 확인한다.

## 3. 선택 기준

- 데이터 스냅샷과 값 객체: record 고려.
- 정체성과 생명 주기가 중요한 엔터티: class와 도메인 ID 기반 계약.
- 작고 불변인 값 타입: readonly record struct 고려.
- 여러 항목의 복합 내용 비교: 멤버의 실제 Equals 계약 확인.

record의 편의 기능을 사용하더라도 비즈니스 불변식, 데이터베이스 동등성 및 직렬화 스키마가 자동으로 정의되는 것은 아니다.

## 4. 테스트

같은 필드값의 객체, 가변 참조가 포함된 객체, with 적용 후 원본 불변 여부, Dictionary에서 새로 구성한 동일 key로 조회되는지 등을 검증한다. 위 예제들은 각 타입 선언과 실행 코드를 분리하여 테스트 프로젝트 또는 적절한 메서드에 배치한다.



![record 복사 — Basket A — with + immutable — Basket A+B](/assets/images/editorial/csharp-record-equality-with-shallow-copy-deep-dive.svg)

*record 복사 개념도 (설명용).* 

## 5. 불변 모델과 내용 동등성은 별개의 문제다

장바구니를 주문 기록으로 저장할 때 Items가 공유되면 주문 후 추가한 항목이 기존 스냅샷에도 반영되는 버그가 생긴다. C#의 immutable collection을 사용하면 새 요소를 추가할 때 기존 컬렉션을 변경하지 않는다. 단 ImmutableArray 자체의 Equals는 일반적인 SequenceEqual과 다르다. 내용 비교가 필요하면 명시적으로 수행한다.

~~~csharp
using System;
using System.Collections.Immutable;
using System.Linq;

var before = new Basket("B-1", ImmutableArray.Create("A"));
var after = before with { Items = before.Items.Add("B") };
if (before.Items.Length != 1 || after.Items.Length != 2)
    throw new InvalidOperationException("shared mutation");
var separatelyCreated = ImmutableArray.Create("A", "B");
if (!after.Items.SequenceEqual(separatelyCreated))
    throw new InvalidOperationException("content mismatch");

public record Basket(string Id, ImmutableArray<string> Items);
~~~

.NET 8 콘솔 프로젝트에서 최상위 실행문 뒤에 record 선언을 두며, System.Collections.Immutable 어셈블리를 사용할 수 있어야 한다. 기대 결과는 예외 없이 종료하는 것이다.

## 6. 값 객체와 엔터티의 비교 정책

| 상황 | 동등성 기준 |
| --- | --- |
| 주문 상태 스냅샷 | 모든 의미 있는 값 |
| 주문 엔터티 | 주문 ID, 상태와 독립 |
| 상품 조회 key | 판매자 ID와 SKU |
| 컬렉션 스냅샷 | 순서 의미가 있다면 SequenceEqual |

금액과 통화를 포함한 값 객체는 두 값 모두 동등성에 포함되어야 한다. Dictionary에 넣는 key는 가변 속성을 제외하거나 변경 자체를 금지한다. record에서 생성되는 hash와 Equals를 오버라이드한다면 같은 값의 해시가 같아야 한다는 계약도 테스트한다.

## 참고 자료

- [Microsoft Learn: Records (C#)](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/types/records)
- [Microsoft Learn: with expression](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/operators/with-expression)
