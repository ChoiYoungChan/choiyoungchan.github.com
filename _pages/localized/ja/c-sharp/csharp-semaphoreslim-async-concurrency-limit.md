---
layout: single
lang: ja
locale: ja-JP
title: "C# SemaphoreSlimで非同期処理の同時実行数を制限する"
excerpt: "WaitAsyncとfinallyによる同時リクエスト数の制限、キャンセル処理、レート制限との違いを解説します."
description: "WaitAsyncとfinallyによる同時リクエスト数の制限、キャンセル処理、レート制限との違いを解説します."
permalink: /ja/c-sharp/csharp-semaphoreslim-async-concurrency-limit/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 11:00:18 +0900
last_modified_at: 2027-01-01 11:00:18 +0900
---

## 数百のリクエストを一度に実行したら？

Task.WhenAllはタスクの完了を待ちますが、サーバーが処理する接続数を制限するわけではありません。SemaphoreSlimは同時に実行される処理数を制限します。

## 1. 同時実行数を制限する例

```csharp
using System;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

using var gate = new SemaphoreSlim(2, 2);
using var cts = new CancellationTokenSource();

async Task<int> WorkAsync(int n, CancellationToken token)
{
    await gate.WaitAsync(token);
    try
    {
        await Task.Delay(100, token);
        return n * n;
    }
    finally { gate.Release(); }
}

var results = await Task.WhenAll(
    Enumerable.Range(1, 4).Select(n => WorkAsync(n, cts.Token)));
Console.WriteLine(string.Join(", ", results));
```

各処理はWaitAsyncが成功してからtryブロックに入ります。待機中にキャンセルされた場合は取得していない枠をReleaseしません。この例は最大2件の同時実行で4件を処理し、Task.WhenAllで1、4、9、16を返します。

## 2. finallyが必要な理由

処理中に例外が発生しても枠を返す必要があります。返さなければ後続タスクが待ち続ける可能性があります。一方、WaitAsyncをtry内に置いて無条件にfinallyでReleaseすると、取得していない枠まで返す危険があります。

## 3. 同時実行数と秒間リクエスト数は別

同時に最大2リクエストでも、1秒に2リクエストとは限りません。10msで処理が終わるなら、1秒間に多数実行できます。APIの秒間上限には時間に基づく制限器を別途使用します。

大量のTaskを一度に作成すると待機タスクがメモリを使用するため、Channelやワーカープールを検討します。すべての処理が終わってからSemaphoreSlimをDisposeします。

## 参考資料

- [Microsoft Learn: SemaphoreSlim.WaitAsync](https://learn.microsoft.com/ja-jp/dotnet/api/system.threading.semaphoreslim.waitasync)
- [C# Channelとバックプレッシャー（韓国語）](/c-sharp/csharp-bounded-channel-backpressure/)
