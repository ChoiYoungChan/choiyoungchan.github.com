---
layout: single
lang: ja
locale: ja-JP
title: "C# CancellationTokenの使い方：非同期処理のキャンセルとタイムアウト"
excerpt: "CancellationTokenSourceと協調的キャンセル、連結トークンによる時間制限を解説します。"
description: "CancellationTokenSourceと協調的キャンセル、連結トークンによる時間制限を解説します。"
permalink: /ja/c-sharp/csharp-cancellation-token/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## 非同期処理を中断するには
ダウンロード中に画面を閉じたりキャンセルボタンを押したりしても、バックグラウンド処理が続くことがあります。スレッドの強制終了は不完全な状態を残します。.NETは処理側がキャンセル要求を受け取って中断する協調的キャンセルを提供します。

## 1. SourceとTokenの違い
| 要素 | 役割 |
| --- | --- |
| CancellationTokenSource | トークン発行とキャンセル要求 |
| CancellationToken | シグナルの伝達と確認 |
| Cancel() | キャンセル要求 |
| CancelAfter() | 指定時間後の要求 |
| ThrowIfCancellationRequested() | キャンセル済みなら例外 |

Cancelはすべての処理を強制終了するものではありません。キャンセル可能なAPIにトークンを渡し、処理の境界で確認します。

## 2. 650msでキャンセルする
.NETコンソールアプリケーションのProgram.csに次のコードを書きます。
```csharp
using System;
using System.Threading;
using System.Threading.Tasks;

using var cts = new CancellationTokenSource();
cts.CancelAfter(TimeSpan.FromMilliseconds(650));

try
{
    await ProcessAsync(cts.Token);
    Console.WriteLine("完了");
}
catch (OperationCanceledException) when (cts.IsCancellationRequested)
{
    Console.WriteLine("キャンセル");
}

static async Task ProcessAsync(CancellationToken token)
{
    for (int step = 1; step <= 5; step++)
    {
        token.ThrowIfCancellationRequested();
        await Task.Delay(200, token);
        Console.WriteLine($"{step}段階 完了");
    }
}
```
```bash
dotnet new console -n CancelExample
cd CancelExample
# Program.csに例を保存してから
dotnet run
```
通常は200ms間隔で1～3段階が完了してキャンセルされます。実際の出力はスケジューリングに依存します。Task.Delay(200, token)は待機中も要求を反映します。トークンを渡さなければ次の確認箇所まで待つ必要があります。

## 3. HTTPリクエストへの時間制限
呼び出し元のHttpClientを再利用し、ユーザーのキャンセルに5秒の期限を追加します。
```csharp
using System;
using System.Net.Http;
using System.Threading;
using System.Threading.Tasks;

static async Task<string> DownloadAsync(
    HttpClient client, string url, CancellationToken userToken)
{
    using var timeout = CancellationTokenSource
        .CreateLinkedTokenSource(userToken);
    timeout.CancelAfter(TimeSpan.FromSeconds(5));

    return await client.GetStringAsync(url, timeout.Token);
}
```
どちらかの要求で連結トークンがキャンセルされます。UIで区別する必要がある場合は元のユーザートークンの状態を別に確認します。連結Sourceもusingで解放します。

## 4. よくある誤りと検証
各非同期層にトークンを渡します。キャンセルと処理エラー、要求と終了完了を区別してください。すでに完了した注文・決済・ファイル変更が自動的に元に戻るわけではなく、必要ならトランザクションや補償処理を設計します。最初からキャンセル済みの場合、待機中のキャンセル、期限前の正常完了をテストし、対象シグナルが実際に発生したときのみキャンセル例外を通常の終了として扱います。

## 参考資料

- [Microsoft Learn: Cancellation in managed threads](https://learn.microsoft.com/en-us/dotnet/standard/threading/cancellation-in-managed-threads)
- [Microsoft Learn: Task.Delay](https://learn.microsoft.com/en-us/dotnet/api/system.threading.tasks.task.delay)
