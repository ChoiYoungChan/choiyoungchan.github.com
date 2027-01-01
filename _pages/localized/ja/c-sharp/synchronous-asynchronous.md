---
layout: single
lang: ja
locale: ja-JP
title: "C#の同期処理と非同期処理：async/awaitの実践"
excerpt: "非同期I/O、Taskの完了、同期ブロック、コンソールアプリの寿命を整理します。"
description: "非同期I/O、Taskの完了、同期ブロック、コンソールアプリの寿命を整理します。"
permalink: /ja/c-sharp/synchronous-asynchronous/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-28
last_modified_at: 2027-01-01
---

## 同期処理と非同期処理
同期は現在の処理が完了してから次へ進みます。非同期では結果待ちの前に別の処理を進められます。非同期と並列は同じではありません。非同期I/Oは2つのCPU処理を同時実行せずとも待機中にスレッドを解放できます。大容量動画・ファイル、SDK初期化、通信、依存順が明確な処理で非同期の契約が役立ちます。

## 1. asyncとawait
asyncは対応するメソッドでawaitを使えるようにし、awaitは処理の完了を観測して必要に応じて中断・再開します。結果なしはTask、型付き結果は`Task<T>`を返します。async voidはUIイベントハンドラ等を除き避けます。呼び出し側がTaskとして待機・例外観測できないためです。

## 2. 実行可能なコンソール例
```csharp
using System;
using System.Threading;
using System.Threading.Tasks;

Console.WriteLine("Start asynchronous example");
Task pending = WorkAsync();
Console.WriteLine("Main can continue");
await pending; // keep program alive until completion
Console.WriteLine("All async work completed");

Console.WriteLine("Start synchronous example");
Thread.Sleep(1000);
Console.WriteLine("Main resumed after blocking");

static async Task WorkAsync()
{
    await Task.Delay(1000);
    Console.WriteLine("End WorkAsync");
}

static async Task<int> GetValueAsync()
{
    await Task.Delay(1000);
    return 1;
}
```
非同期部分はEnd WorkAsyncより先にMain can continueを表示します。pendingをawaitすることでコンソールが途中終了しません。同期版のSleepは現在のスレッドをブロックします。awaitなしのTask.Delay(1000)はタイマーを表すタスクを即座に返すだけで、待機しません。

## 3. 安定した運用
後続処理が結果に依存するならawaitを使用します。独立処理はTask.WhenAll、長時間処理はキャンセルトークンを伝搬します。非同期I/O APIがあるならTask.Runで不要に包みません。UIで.Resultや.Wait()によりブロックすると同期コンテキスト次第でデッドロックする場合があります。C++では[promiseとfuture](https://choiyoungchan.github.io/cpp/synchronous-asynchronous/)が関連します。

## 4. 検証
出力順を確認し、WorkAsyncで意図的に例外を発生させ呼び出し元が受け取れることを確認します。経過時間とUI応答性を分けて測定します。
