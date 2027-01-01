---
title: "[C#] Channel로 만드는 용량 제한 비동기 작업 큐와 백프레셔"
excerpt: ".NET의 System.Threading.Channels로 생산자와 소비자를 분리하고, 용량 제한과 취소 및 종료 처리를 구현하는 실습입니다."
categories:
  - C Sharp
tags:
  - C#
  - Channels
  - Concurrency
  - Backpressure
  - NET
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 04:40:00 +0900
permalink: /c-sharp/csharp-bounded-channel-backpressure/
---

## 요청이 처리 속도보다 빨리 들어올 때

파일 변환을 초당 20개 요청하지만 처리기는 초당 8개를 처리한다면, 무제한 큐에는 초당 12개씩 쌓인다. 메모리 크기를 늘려도 지속적인 과부하의 근본 원인은 해결되지 않는다. 큐 길이를 제한해 생산자에게 기다리거나 요청을 거절하도록 만드는 방식이 **백프레셔(backpressure)**다.

.NET의 `Channel<T>`는 스레드 안전한 비동기 큐를 제공하며, 생산자와 소비자가 서로 다른 속도로 동작할 때 제어하기 좋다.

## 1. BoundedChannel 구현

다음은 .NET 8 콘솔 프로그램이다. 두 소비자가 동시에 처리하고, 큐 용량을 5개로 제한한다.

```csharp
using System.Threading.Channels;

var channel = Channel.CreateBounded<int>(
    new BoundedChannelOptions(5)
    {
        FullMode = BoundedChannelFullMode.Wait,
        SingleWriter = true,
        SingleReader = false
    });

using var cts = new CancellationTokenSource();

async Task WorkerAsync(int workerId, CancellationToken token)
{
    await foreach (var job in channel.Reader.ReadAllAsync(token))
    {
        Console.WriteLine($"worker {workerId}: job {job}");
        // 실제로는 파일 변환이나 외부 API 요청에 해당
        await Task.Delay(100, token);
    }
}

var workers = new[]
{
    WorkerAsync(1, cts.Token),
    WorkerAsync(2, cts.Token)
};

try
{
    for (int i = 1; i <= 20; i++)
        await channel.Writer.WriteAsync(i, cts.Token);
}
finally
{
    channel.Writer.TryComplete();
}

await Task.WhenAll(workers);
```

`WriteAsync`는 큐가 가득 차면 공간이 생길 때까지 비동기로 기다린다. `TryComplete`는 더 이상 새 항목이 들어오지 않음을 표시하므로 소비자는 기존 항목을 비운 뒤 정상 종료할 수 있다. 메모리에 보관되는 대기 작업 개수는 최대 5개이며 두 소비자가 처리 중인 항목은 별도다.

## 2. 큐가 가득 찼을 때의 정책

| 모드 | 동작 | 적합한 예 |
| --- | --- | --- |
| Wait | 빈 공간을 기다림 | 파일 처리, 유실되면 안 되는 작업 |
| DropOldest | 가장 오래된 항목 삭제 | 최신 상태만 의미 있는 UI |
| DropNewest | 최근 큐 항목 삭제 | 특정 실시간 이벤트 |
| DropWrite | 새 항목 삭제 | 일부 유실 허용 가능한 계측 |

결제나 이메일 발송처럼 유실이 허용되지 않는 작업에 낙하 정책을 무심코 사용하면 안 된다. 또한 메모리 큐는 프로세스 종료를 견디지 못한다. 재시작 이후에도 필요한 작업에는 지속적 저장소와 멱등성 키가 필요하다.

## 3. 운영 코드에 필요한 예외·취소 처리

예제의 소비자는 예외 없이 동작하지만 실제 파일 읽기나 API 호출은 실패할 수 있다. 실패한 작업을 실패 목록에 기록하고 제한 횟수 내에서 재시도하거나, 워커가 치명적 예외로 종료되면 생산자까지 함께 취소해야 한다. 모든 소비자가 중단된 상태에서 생산자가 `WriteAsync`로 무한히 기다리지 않도록 서비스 단위 CancellationToken을 전달한다.

동시 처리로 완료 순서가 입력 순서와 달라질 수 있다는 점도 중요하다. 입력 순서가 필요한 경우 단일 소비자를 사용하거나 순번별 결과를 별도로 정렬해야 한다.

## 4. 실험으로 확인하기

1. 큐 용량을 5에서 100으로 변경해 최대 대기 수를 비교한다.
2. 소비자의 지연을 500ms로 늘리고 생산자의 각 WriteAsync 대기시간을 Stopwatch로 측정한다.
3. 처리 중 취소를 요청했을 때 생산자와 소비자가 모두 종료되는지 검사한다.
4. 작업 하나를 의도적으로 실패시키고 재시도 또는 실패 기록이 남는지 테스트한다.

용량은 처리량을 높이는 설정이 아니라 대기 중인 작업량을 제한하는 설정이다. 병렬도를 늘릴 때는 CPU, 외부 API 제한, 데이터베이스 연결 수처럼 실제 자원 한계도 고려한다.


![처리율 초과 시 대기 용량을 제한하고 생산자에게 압력을 전달한다.](/assets/images/editorial/csharp-csharp-bounded-channel-backpressure-deep-dive.svg)

*처리율 초과 시 대기 용량을 제한하고 생산자에게 압력을 전달한다.*

## 5. 소비자가 실패한 경우에도 생산자 종료를 보장하는 구조

Task.WhenAll을 마지막에만 호출하면 소비자가 모두 실패한 상태에서 생산자가 WriteAsync로 무한 대기할 수 있다. 치명적 오류 발생 시 동일 CancellationTokenSource를 취소하고 Task들을 모두 관찰하는 구조가 필요하다.

~~~csharp
using System.Threading.Channels;
var queue = Channel.CreateBounded<int>(2);
using var stop = new CancellationTokenSource();
async Task Consume()
{
    try
    {
        await foreach (int x in queue.Reader.ReadAllAsync(stop.Token))
        {
            if (x == 3) throw new InvalidOperationException("job failed");
            await Task.Delay(10, stop.Token);
        }
    }
    catch { stop.Cancel(); throw; }
}
async Task Produce()
{
    try
    {
        for (int i=0;i<100;i++)
            await queue.Writer.WriteAsync(i,stop.Token);
    }
    finally { queue.Writer.TryComplete(); }
}
try { await Task.WhenAll(Consume(),Produce()); }
catch (InvalidOperationException) { Console.WriteLine("consumer fault observed"); }
~~~

일반 작업 실패는 개별 처리 정책으로 기록하고 계속할 수 있지만 위 예제의 x=3 오류는 전체 서비스 중단으로 의도적으로 처리한다. 생산자 자체의 오류도 소비자 취소 또는 complete(error)로 전달하도록 실제 운영 계약을 설계한다. 초당 20개 입력에서 처리율 8개라면 5개 큐는 초기 공백 상태에서도 약 0.42초 만에 가득 찰 수 있다(유체 근사). 큐가 차면 대기시간, 거절률, 처리율을 측정하고 과부하 시 upstream을 조절한다. WriteAsync 성공은 작업이 최종 처리됐다는 영수증이 아니다.

## 참고 자료

- [Microsoft Learn: System.Threading.Channels](https://learn.microsoft.com/en-us/dotnet/core/extensions/channels)
- [Microsoft Learn: Cancellation in managed threads](https://learn.microsoft.com/en-us/dotnet/standard/threading/cancellation-in-managed-threads)