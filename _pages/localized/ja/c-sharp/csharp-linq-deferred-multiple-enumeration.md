---
layout: single
lang: ja
locale: ja-JP
title: "C# LINQの遅延実行と多重列挙：重複コストを避ける"
excerpt: "列挙の実行時点、具体化、DBクエリの重複を理解します。"
description: "列挙の実行時点、具体化、DBクエリの重複を理解します。"
permalink: /ja/c-sharp/csharp-linq-deferred-multiple-enumeration/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 00:02:41 +0900
last_modified_at: 2027-01-01
---

## LINQの宣言は評価の完了ではない
IEnumerableのWhereやSelectは一般に遅延実行です。列挙される際に条件判定や変換が行われます。
```csharp
var source = new List<int> { 1, 2, 3 };
var query = source.Where(x => x >= 2);
source.Add(4);

Console.WriteLine(string.Join(", ", query)); // 2, 3, 4
```
宣言時ではなく列挙時の原本が使用されます。可変なデータを扱うときは重要な違いです。

## 1. 繰り返し評価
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
CountとSumはそれぞれpredicateを評価します。5要素を2回訪問して10回呼び出されます。外部API呼び出しやログ保存など副作用も繰り返される可能性があるため、クエリ関数の副作用は避けます。

## 2. 具体化して再利用する
```csharp
var snapshot = Enumerable.Range(1, 5)
    .Where(x => x % 2 == 0)
    .ToList();

int count = snapshot.Count;
int sum = snapshot.Sum();
```
ToListは列挙して結果を保持します。小規模で複数回参照する入力には合理的ですが、数百万件を保持するとメモリ問題につながります。複数集計を1回で計算できるなら補助リストは不要です。また、リストのスナップショットは浅いコピーであり、参照先の可変オブジェクトは変更され得ます。

## 3. IQueryableとIEnumerable
Entity Frameworkなどの`IQueryable<T>`は式ツリーをDB処理に変換できます。CountAsyncとToListAsyncを別々に呼ぶと別々のSQL要求が発生する場合があります。生成SQL、要求件数、返却行数を確認し、対応可能な条件と集計はサーバーで処理します。

早すぎるToListは本来サーバー側で処理できるフィルタをメモリ側へ移します。多重列挙を避けるために全データを取得するのではなく、プロバイダが対応する式を確認します。

## 4. 検証
クエリ作成後に原本を変更して結果を検査し、predicateの実行回数を計測します。実DBではSQL数、返却行数、処理時間を記録し、大量データではストリーミングやページ取得を比較します。IEnumerableは再列挙可能な配列とは限らず、一度だけ読める外部データ源でもあります。その消費契約を文書化し、重複I/Oや不整合を防ぎます。

## 参考資料

- [Microsoft Learn: Introduction to LINQ queries](https://learn.microsoft.com/en-us/dotnet/csharp/linq/get-started/introduction-to-linq-queries)
- [Microsoft Learn: CA1851 Possible multiple enumerations](https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/quality-rules/ca1851)
