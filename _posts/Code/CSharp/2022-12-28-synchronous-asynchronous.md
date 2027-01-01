---
title:  "[C#] C#에서 동기 비동기(Synchronous and Asynchronous)사용법과 설명 완벽 정리 (C# 예시 코드 포함)"
excerpt: synchronous and asynchronous in C#

categories:
  - C Sharp
tags:
  - [C#, synchronous, asynchronous, 비동기, 동기]

toc: true
toc_sticky: true
 
date: 2022-12-28
last_modified_at: 2027-01-02
---

## 동기와 비동기는 작업 완료를 기다리는 방식의 차이

동기 호출은 호출 결과가 반환될 때까지 현재 실행 흐름이 기다립니다. 비동기는 완료되지 않은 작업의 결과를 Task 등으로 표현하고 기다리는 동안 호출 스레드가 다른 일을 할 수 있도록 구성합니다. 비동기가 곧 여러 스레드의 병렬 실행이라는 뜻은 아닙니다. 타이머나 I/O의 대기 시간에 스레드를 점유하지 않는 방식도 대표적입니다.

![동기 대기와 비동기 Task 대기 흐름 비교](/assets/images/editorial/csharp-async-await.svg)

## async와 await

async는 메서드 내에서 await를 사용하고 비동기 상태 기계를 작성할 수 있게 하는 키워드입니다. await는 Task가 아직 완료되지 않았다면 현재 메서드의 실행을 중단하고 완료 후 후속 처리를 이어갑니다. Task를 await하지 않는다고 그 호출이 동기 대기가 되는 것은 아닙니다.

~~~csharp
using System;
using System.Threading;
using System.Threading.Tasks;

static class Program
{
    static async Task<int> LoadAsync(CancellationToken ct)
    {
        await Task.Delay(100,ct);
        return 42;
    }

    static async Task Main()
    {
        Task<int> pending=LoadAsync(CancellationToken.None);
        Console.WriteLine("Started");
        int answer=await pending;
        Console.WriteLine(answer);
    }
}
~~~

C# 7.1 이상의 콘솔 프로젝트에서 Started와 42가 순서대로 출력됩니다. Main을 async Task로 만들어 프로그램이 Task 완료 이전에 종료되지 않도록 합니다. Task.Delay는 작업의 대기를 모사할 뿐 자체로 스레드 풀을 100ms 동안 차지하지 않습니다.

## 동시 작업과 순차 작업

~~~csharp
using System;
using System.Threading.Tasks;

static class Program
{
    static async Task<int> FetchAsync(int n) {
        await Task.Delay(50);
        return n;
    }
    static async Task Main() {
        var first=FetchAsync(1);
        var second=FetchAsync(2);
        int[] values=await Task.WhenAll(first,second);
        Console.WriteLine(string.Join(",",values)); // 1,2
    }
}
~~~

두 작업이 독립적이면 같이 시작한 뒤 Task.WhenAll로 기다릴 수 있습니다. 반면 첫 결과가 있어야 다음 요청을 만들 수 있다면 순서대로 await합니다. 실행 시간이나 완료 순서를 타이머 숫자만으로 단정하지 않습니다.

## 오류와 취소

- async Task / Task<T>를 반환하면 호출자가 예외, 결과 및 완료 상태를 await할 수 있습니다.
- async void는 일반 메서드가 아닌 이벤트 핸들러처럼 반환 타입이 정해진 경우에만 고려합니다.
- UI에서 .Result 또는 .Wait()로 강제 대기하면 응답성을 해치거나 교착을 만들 수 있습니다.
- 취소 토큰과 필요한 시간 제한을 하위 작업에 전달합니다.
- CPU 계산의 병렬화와 I/O 비동기화를 구분합니다.

[C++ 비동기 개념](/cpp/synchronous-asynchronous/) · [Microsoft Learn: Asynchronous programming](https://learn.microsoft.com/dotnet/csharp/asynchronous-programming/)

[Top](#){: .btn .btn--primary }{: .align-right}
