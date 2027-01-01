---
layout: single
lang: ja
locale: ja-JP
title: "C# Task.WhenAllの例外処理：並列処理の失敗をすべて把握する"
excerpt: "AggregateExceptionを確認し、キャンセルと失敗を区別して部分成功を活用します。"
description: "AggregateExceptionを確認し、キャンセルと失敗を区別して部分成功を活用します。"
permalink: /ja/c-sharp/csharp-task-whenall-exceptions/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 00:35:12 +0900
last_modified_at: 2027-01-01
---

## 並列処理の失敗が一つに見える理由
Task.WhenAllは渡されたすべてのタスクの完了を待ちます。1件でもfaultedなら戻り値もfaultedになり、失敗したタスクの例外を保持します。awaitで伝播した一つの例外だけを記録すると他の原因が失われます。

## 1. すべての失敗を調べる
```csharp
using System;
using System.Threading.Tasks;

static async Task<int> FailAsync(string message)
{
    await Task.Delay(10);
    throw new InvalidOperationException(message);
}

var tasks = new[]
{
    FailAsync("item A failed"),
    FailAsync("item B failed"),
    Task.FromResult(7)
};

var combined = Task.WhenAll(tasks);

try
{
    int[] results = await combined;
    Console.WriteLine(string.Join(", ", results));
}
catch (Exception ex)
{
    Console.WriteLine($"await exception: {ex.Message}");
    if (combined.Exception is AggregateException all)
    {
        foreach (var error in all.Flatten().InnerExceptions)
            Console.WriteLine(error.Message);
    }
}
```
awaitは一つの例外を伝播しますが、combined.Exceptionには失敗タスクの例外が集約されます。どの例外が先に伝播するかを業務契約にしないでください。

## 2. 部分成功に意味がある場合
独立した業務項目なら、すべての成功結果を破棄する代わりに個別タスクの状態を確認するか、想定される失敗を明示的な結果型に変換します。
```csharp
record JobResult(string Id, bool Success, string? Error);

static async Task<JobResult> TryJob(string id, Func<Task> job)
{
    try
    {
        await job();
        return new JobResult(id, true, null);
    }
    catch (HttpRequestException ex)
    {
        return new JobResult(id, false, ex.Message);
    }
}
```
この例は想定されるHTTPエラーだけを処理しています。すべての例外を成功に変換すると障害が隠れ、再試行の根拠も失われます。キャンセルと失敗は呼び出し契約に沿って区別し、ジョブIDとエラーを関連付けます。ログに機密データを含めないことも重要です。

## 3. 成功・失敗・キャンセルの区別
全件成功の場合は入力タスクの順序で結果配列が返り、完了順序とは一致しないことがあります。faultedが一件でもあればWhenAllもfaultedです。失敗がなく少なくとも一件がキャンセルなら戻り値もキャンセルになります。

一件が失敗してもWhenAllは他のタスクを自動キャンセルしません。早期中断が必要なら共有トークンを利用して明示的に要求し、後処理まで待ちます。

## 4. 実際の結果を検証する
全成功3件、成功1件・失敗2件、失敗なしでキャンセルを含むケースをテストします。全失敗の記録、部分成功の回収、再実行時に重複決済や重複保存がないことを確認します。処理時間や成功率だけでなく、失敗した業務単位を特定できるかを確認してください。

## 参考資料

- [Microsoft Learn: Task.WhenAll](https://learn.microsoft.com/en-us/dotnet/api/system.threading.tasks.task.whenall)
- [Microsoft Learn: Exception handling (TPL)](https://learn.microsoft.com/en-us/dotnet/standard/parallel-programming/exception-handling-task-parallel-library)
