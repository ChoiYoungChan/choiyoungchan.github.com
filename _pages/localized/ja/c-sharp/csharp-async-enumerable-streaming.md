---
layout: single
lang: ja
locale: ja-JP
title: "C# IAsyncEnumerableで大規模データをストリーミングする：キャンセルとリソース解放"
excerpt: "非同期ページを順に読み出し、キャンセルとリソース解放を適切に扱う方法。"
description: "非同期ページを順に読み出し、キャンセルとリソース解放を適切に扱う方法。"
permalink: /ja/c-sharp/csharp-async-enumerable-streaming/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## 全ページの到着まで処理を待つ必要はあるか
外部APIが取引履歴を100件ずつ返すとします。全件をListに集めると、最初の結果が遅れ、メモリ使用量も増加します。`IAsyncEnumerable<T>`なら非同期データソースから項目を一つずつ受け取れます。

## 1. 非同期ページの読み込み
次の.NET 8コンソール例では予測可能なページ取得を模擬します。
```csharp
using System.Runtime.CompilerServices;

static async IAsyncEnumerable<int> ReadPages(
    [EnumeratorCancellation] CancellationToken token = default)
{
    for (int page = 0; page < 3; page++)
    {
        await Task.Delay(50, token);
        var start = page * 4;
        for (int i = 0; i < 4; i++)
        {
            token.ThrowIfCancellationRequested();
            yield return start + i;
        }
    }
}

using var cts = new CancellationTokenSource();
int count = 0, sum = 0;
await foreach (var number in ReadPages(cts.Token))
{
    count++;
    sum += number;
    if (count == 5) break;
}
if (sum != 10) throw new Exception("Unexpected sum");
```
yield returnで処理を利用側に戻し、次の項目が要求されたときに実行を再開します。内部でawaitを利用できるため、ネットワーク応答を同期的に待機する必要はありません。最初のページから4件、次のページから1件を読み込み、合計は0+1+2+3+4=10になります。

## 2. キャンセルと終了処理
CancellationTokenをI/O処理へ渡し、長い反復処理ではキャンセルを確認します。EnumeratorCancellationは列挙時のトークンをイテレータ内に正しく伝えるための属性です。呼び出し元から得たストリームには必要に応じてWithCancellation(token)を使用します。

await foreachが完了、break、例外で終了すると、コンパイラによってDisposeAsyncが呼ばれます。ファイルや接続を保持する場合はawait usingやtry/finallyでリソースの寿命を明確にしてください。ループの中断と、別に開始したバックグラウンド処理のキャンセルは同じではありません。

## 3. メモリとスループット
`Task<List<T>>`は通常、一覧全体を構築してから返します。全件を蓄積しない実装なら、イテレータの保持メモリを現在のバッチ中心に制限できます。例ではページを順次取得するため、応答が遅いと処理量が制限されます。測定結果に基づいて容量制限付きChannelや小さな先読みバッファを導入し、無制限な並列取得は避けます。

## 4. 運用検証
最初の項目までの時間と全体時間を別々に測定し、欠落・重複がないことを確認します。キャンセル時のリソース解放、ページ境界での再試行とチェックポイントも検証してください。再列挙でAPIを再度呼ぶ可能性があるため、必要なら明示的なキャッシュかカーソルを保存します。初回取得前とバッチ途中でのキャンセルを試し、保存したカーソルからの再試行で重複処理しないことも確認します。

## 参考資料

- [Microsoft Learn: Async streams](https://learn.microsoft.com/en-us/dotnet/csharp/asynchronous-programming/generate-consume-asynchronous-stream)
- [Microsoft Learn: IAsyncEnumerable<T>](https://learn.microsoft.com/en-us/dotnet/api/system.collections.generic.iasyncenumerable-1)
