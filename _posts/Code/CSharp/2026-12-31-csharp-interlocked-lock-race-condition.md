---
title: "[C#] Interlocked와 lock: 공유 카운터의 경쟁 상태를 제거하는 방법"
excerpt: "읽기-수정-쓰기의 원자성, Interlocked.Increment, lock의 복합 불변식 보호 및 경쟁 상태 테스트를 살펴봅니다."
categories:
  - C Sharp
tags:
  - C#
  - Concurrency
  - Interlocked
  - Lock
  - Race Condition
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2026-12-31
permalink: /c-sharp/csharp-interlocked-lock-race-condition/
---

## counter++가 한 번의 연산처럼 보이지만 안전하지 않은 이유

두 작업이 공유 변수 counter를 동시에 증가시키는 경우 counter++는 원래 값 읽기, 1을 더하기, 쓰기를 포함한다. 두 작업이 같은 원래 값을 읽은 뒤 각각 같은 결과를 쓰면 증가 한 번이 사라질 수 있다.

```csharp
int counter = 0;
Parallel.For(0, 100_000, _ => counter++);
Console.WriteLine(counter);
```

위 예제는 실행 환경에 따라 예상보다 작은 값을 출력할 수 있지만, 항상 실패하는 테스트는 아니다. 우연히 올바른 결과가 나왔다고 경쟁 상태가 없는 것은 아니다.

## 1. 단순 증가: Interlocked

```csharp
int counter = 0;
Parallel.For(0, 100_000, _ => Interlocked.Increment(ref counter));
if (counter != 100_000)
    throw new Exception("Counter mismatch");
```

Interlocked.Increment는 공유 변수의 증가 연산을 원자적으로 실행한다. 카운터, 플래그 및 일부 compare-and-swap 패턴처럼 작은 원자 연산에 적합하다.

하지만 여러 필드를 하나씩 Interlocked로 바꿔도 전체 업무 불변식이 원자적으로 보호되지는 않는다.

## 2. 여러 항목의 일관성을 보호하는 lock

예를 들어 재고가 충분할 때만 수량을 감소시키고 판매 수량을 증가시켜야 한다. 단순 if 검사를 실행한 이후 다른 작업이 재고를 바꿀 수 있으므로 검사와 변경을 함께 보호한다.

```csharp
public sealed class Inventory
{
    private readonly object gate = new();
    private int remaining = 100;
    private int sold = 0;

    public bool TrySell(int count)
    {
        if (count <= 0) throw new ArgumentOutOfRangeException(nameof(count));

        lock (gate)
        {
            if (remaining < count) return false;
            remaining -= count;
            sold += count;
            return true;
        }
    }

    public (int Remaining, int Sold) Snapshot()
    {
        lock (gate)
            return (remaining, sold);
    }
}
```

```csharp
var inventory = new Inventory();
Parallel.For(0, 200, _ => inventory.TrySell(1));
var (remaining, sold) = inventory.Snapshot();
if (remaining != 0 || sold != 100)
    throw new Exception("Inventory invariant violated");
```

공유 상태에 대한 읽기도 같은 보호 규칙을 사용해야 두 필드를 같은 시점의 일관된 값으로 얻을 수 있다. 내부 전용 잠금 객체를 사용하므로 외부 코드가 모르고 같은 객체를 잠그는 위험도 줄인다.

## 3. volatile이 답이 아닌 이유

volatile은 특정 메모리 순서와 읽기·쓰기 의미를 제공하지만 counter++라는 복합 연산을 원자적으로 바꾸지는 않는다. 원자성, 가시성, 여러 상태의 불변식 보호는 서로 구분해야 한다.

| 요구사항 | 선택 예시 |
| --- | --- |
| 독립 카운터 증가 | Interlocked.Increment |
| 여러 필드의 함께 변경 | lock |
| 비동기 작업의 접근 제한 | SemaphoreSlim.WaitAsync |
| 안전한 독립 컬렉션 연산 | ConcurrentDictionary 등 |

비동기 작업에 긴 동기 lock을 사용하면 스레드를 기다리게 하거나 구조를 복잡하게 만들 수 있다. C# lock 블록 안에서는 await를 사용할 수 없으므로 필요한 경우 비동기 동기화 도구와 정확한 해제 절차를 고려한다.

## 4. 성능은 어떻게 비교할까?

1. 동일한 초기값과 총 연산 수를 고정한다.
2. 단일 스레드 및 여러 병렬도에서 Interlocked와 lock을 각각 측정한다.
3. 처리량과 지연뿐 아니라 최종 값 및 업무 불변식이 유지되는지 검사한다.
4. 경쟁 상태 테스트를 반복하되 결과가 항상 성공한다고 코드 안전성을 증명한 것으로 판단하지 않는다.

## 참고 자료

- [Microsoft Learn: Interlocked](https://learn.microsoft.com/en-us/dotnet/api/system.threading.interlocked)
- [Microsoft Learn: lock statement](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/statements/lock)
- [Microsoft Learn: volatile](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/keywords/volatile)
