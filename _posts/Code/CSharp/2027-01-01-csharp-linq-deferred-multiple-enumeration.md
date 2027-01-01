---
title: "[C#] LINQ 지연 실행과 Multiple Enumeration: 조회가 반복되는 비용을 피하는 방법"
excerpt: "IEnumerable의 지연 실행과 ToList materialization, 변경 가능한 원본 및 여러 열거 문제를 비교합니다."
categories:
  - C Sharp
tags:
  - C#
  - LINQ
  - IEnumerable
  - Deferred Execution
  - Performance
toc: true
toc_sticky: true
date: 2027-01-01 00:02:41 +0900
last_modified_at: 2027-01-02
permalink: /c-sharp/csharp-linq-deferred-multiple-enumeration/
---

## LINQ 쿼리를 선언했다고 데이터가 이미 계산된 것은 아니다

IEnumerable 기반 LINQ의 Where나 Select는 일반적으로 지연 실행을 사용한다. 쿼리 객체를 만들더라도 실제로 열거할 때 조건과 변환을 실행하는 방식이다. 이는 필요한 데이터만 소비할 수 있다는 장점이 있지만, 같은 쿼리를 여러 번 열거하면 비용이 반복되거나 결과가 바뀔 수 있다.

```csharp
var source = new List<int> { 1, 2, 3 };
var query = source.Where(x => x >= 2);
source.Add(4);

Console.WriteLine(string.Join(", ", query)); // 2, 3, 4
```

query 선언시점의 원본이 아니라 열거 시점의 원본을 사용한다. 해당 구현에서 데이터가 변경될 수 있는 상황이라면 이러한 동작을 명시적으로 고려한다.

## 1. 반복 실행의 원인

```csharp
int calls = 0;
var filtered = Enumerable.Range(1, 5).Where(x =>
{
    calls++;
    return x % 2 == 0;
});

int count = filtered.Count();
int sum = filtered.Sum();

if (count != 2 || sum != 6 || calls != 10)
    throw new Exception("Unexpected enumeration");
```

Count와 Sum은 이 예제의 Where predicate를 각각 실행한다. 변환 내부에서 외부 API를 호출하거나 로그를 저장한다면 반복 실행은 성능뿐 아니라 부작용도 발생시킬 수 있다.

## 2. 한 번 평가 후 재사용

```csharp
var snapshot = Enumerable.Range(1, 5)
    .Where(x => x % 2 == 0)
    .ToList();

int count = snapshot.Count;
int sum = snapshot.Sum();
```

ToList는 쿼리를 열거해 결과를 보관한다. 여러 번 조회해야 하고 입력이 작다면 합리적이다. 반대로 수백만 개 전체를 스냅샷으로 저장하는 것은 메모리 문제를 만들 수 있다. 첫 열거에서 여러 집계를 함께 계산할 수 있다면 보조 리스트 없이 처리할 수도 있다.

## 3. IQueryable과 IEnumerable을 구분

Entity Framework 등의 IQueryable<T>는 쿼리 표현식을 데이터베이스 실행으로 번역할 수 있다. 여기서 CountAsync와 ToListAsync를 따로 호출하면 각각의 DB 요청이 발생할 수 있다. 실제 생성된 SQL 및 실행 로그를 확인하고 서버에서 필요한 필터와 집계를 수행한다.

ToList를 너무 일찍 호출하면 서버에서 처리할 수 있는 필터가 메모리 쪽으로 이동할 수 있다. 지연 실행 문제를 해결하기 위해 무조건 모든 데이터를 가져오지 않는다. 해당 provider가 지원하는 표현식과 연산을 확인한다.

## 4. 테스트와 성능 평가

- 쿼리 생성 후 원본을 변경하고 어떤 값이 보이는지 검사한다.
- predicate 실행 횟수를 계측하여 열거 시점과 횟수를 확인한다.
- 실제 DB 환경에서 SQL 수, 반환 행 수 및 처리 시간을 기록한다.
- 데이터가 너무 큰 경우 streaming 또는 페이지 조회를 비교한다.

IEnumerable의 데이터 소스는 여러 번 반복할 수 있는 배열일 수도 있고 한 번 소비되는 외부 자원일 수도 있다. 소비 계약을 문서화하면 불필요한 반복과 결과 일관성 문제를 줄일 수 있다.

## 5. 여러 집계를 하나의 순회에서 처리하기

![지연 쿼리의 반복 열거와 한 번의 집계 흐름 비교](/assets/images/editorial/csharp-linq-enumeration.svg)

데이터의 행 수와 합계가 필요하지만 해당 행을 나중에 저장할 필요가 없다면 한 번 열거하면서 필요한 숫자를 함께 계산할 수 있습니다.

~~~csharp
using System;
using System.Collections.Generic;
using System.Linq;

public static class Program {
    public static void Main() {
        int calls = 0;
        IEnumerable<int> query = Enumerable.Range(1, 10)
            .Where(x => { calls++; return x % 2 == 0; });
        int count = 0, sum = 0;
        foreach (int x in query) { count++; sum += x; }
        if (count != 5 || sum != 30 || calls != 10)
            throw new Exception("incorrect aggregation");
        Console.WriteLine($"{count}, {sum}, {calls}");
    }
}
~~~

.NET 콘솔 프로젝트에서 기대 출력은 5, 30, 10입니다. Count() 및 Sum()을 각각 호출하지 않아 predicate는 10번만 실행됩니다. 별도의 snapshot 리스트도 만들지 않습니다.

## 6. 쿼리 실행 중 원본이 바뀌는 경우

List 같은 컬렉션의 열거 도중 구조를 변경하면 InvalidOperationException이 발생할 수 있습니다. 쿼리의 선언 후 변경과 실제 열거 중 변경을 구분합니다. ToList를 호출한 경우 결과에 담긴 객체가 참조형이면 그 객체의 내부값까지 복제되는 깊은 복사는 아닙니다. DTO 또는 값을 복사한 스냅샷이 필요한지 결정합니다.

데이터베이스에서 여러 집계를 구한다면 IQueryable로 집계식이 번역되는지 실행 로그를 확인합니다. 무조건 메모리에서 집계하는 것보다 서버가 전달할 필요가 없는 행을 줄이는 설계가 효과적일 수 있으며, 데이터 일관성이 요구되면 트랜잭션 계약을 명확히 합니다.

## 참고 자료

- [Microsoft Learn: Introduction to LINQ queries](https://learn.microsoft.com/en-us/dotnet/csharp/linq/get-started/introduction-to-linq-queries)
- [Microsoft Learn: CA1851 Possible multiple enumerations](https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/quality-rules/ca1851)

[Top](#){: .btn .btn--primary }{: .align-right}
