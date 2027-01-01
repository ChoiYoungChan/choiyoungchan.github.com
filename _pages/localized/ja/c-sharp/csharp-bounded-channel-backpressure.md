---
layout: single
lang: ja
locale: ja-JP
title: "C# Channelによる容量制限付き非同期キューとバックプレッシャー"
excerpt: "容量制限付きChannelで生産者と消費者を分離し、キャンセルと終了を制御します。"
description: "容量制限付きChannelで生産者と消費者を分離し、キャンセルと終了を制御します。"
permalink: /ja/c-sharp/csharp-bounded-channel-backpressure/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## 処理速度を上回るリクエストが到着する場合
ファイル変換の要求が毎秒20件、処理能力が毎秒8件なら、無制限キューは毎秒約12件増加します。メモリ追加は枯渇を遅らせるだけです。バックプレッシャーは容量に達したとき、生成側を待機させるか要求を拒否し、流入を制御します。.NETの`Channel<T>`はスレッドセーフな非同期キューです。

## 1. 容量制限付きChannelの実装
次の.NET 8例では2つの消費者が並行実行し、待機キューの容量を5件に制限します。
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
        // ファイル変換または外部API呼び出しを模擬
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
WriteAsyncは満杯時に空きができるまで非同期で待機します。TryCompleteで追加項目がないことを通知すると、消費者は残りの項目を処理して正常終了できます。待機中は最大5件で、処理中の2件は別です。

## 2. 満杯時のポリシー
| モード | 動作 | 用途 |
| --- | --- | --- |
| Wait | 空きを待つ | 欠落を許容しないファイル処理 |
| DropOldest | 最古の待機項目を破棄 | 最新状態のみ必要なUI |
| DropNewest | 最新の待機項目を破棄 | 特定のリアルタイムイベント |
| DropWrite | 新規項目を破棄 | 一部消失を許容する計測 |

決済やメール送信に安易に破棄モードを使ってはいけません。メモリキューはプロセス終了に耐えないため、再起動後も必要な処理には永続ストレージと冪等性キーを用います。

## 3. 例外とキャンセル
ファイルやAPIの処理は失敗する可能性があります。失敗項目を記録して回数制限付きで再試行するか、致命的なワーカー停止時にはパイプライン全体をキャンセルします。全消費者が停止した場合にもWriteAsyncがキャンセルで解除されるようにします。完了順は入力順と異なる可能性があるため、順序が必要なら単一ワーカーまたは連番での並べ替えを採用します。

## 4. 実測による評価
容量を5から100に変更して最大待機数を測ります。消費者の遅延を500msに増やし、StopwatchでWriteAsyncの待機時間を測定します。処理途中のキャンセル、意図的な1件の失敗も試します。キュー容量は処理能力でなく待機仕事量の上限です。ワーカー数はCPU、API制限、DB接続枠を考慮し、待機数、投入待ち時間、失敗数、完了数を別々に観測します。

## 参考資料

- [Microsoft Learn: System.Threading.Channels](https://learn.microsoft.com/en-us/dotnet/core/extensions/channels)
- [Microsoft Learn: Cancellation in managed threads](https://learn.microsoft.com/en-us/dotnet/standard/threading/cancellation-in-managed-threads)
