---
layout: single
lang: ja
locale: ja-JP
title: "C# Interlockedとlock：共有状態の競合を防ぐ"
excerpt: "原子的な操作と在庫の不変条件、一貫したスナップショットを保護する方法。"
description: "原子的な操作と在庫の不変条件、一貫したスナップショットを保護する方法。"
permalink: /ja/c-sharp/csharp-interlocked-lock-race-condition/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## counter++が安全でない理由
counter++は元の値の読み込み、加算、書き込みを含みます。同時に2つの処理が同じ値を読み込むと、片方の加算が失われる可能性があります。
```csharp
int counter = 0;
Parallel.For(0, 100_000, _ => counter++);
Console.WriteLine(counter);
```
結果が期待値より小さくなる場合がありますが、偶然一致したからといって競合が存在しないとは限りません。

## 1. Interlockedによる原子的な増加
```csharp
int counter = 0;
Parallel.For(0, 100_000, _ => Interlocked.Increment(ref counter));
if (counter != 100_000)
    throw new Exception("Counter mismatch");
```
Interlocked.Incrementは共有変数の増加を原子的に実行します。カウンタやフラグ、一部のcompare-and-swapに適しています。ただし複数フィールドの不変条件を単独では保護できません。

## 2. lockによる複合不変条件の保護
在庫が足りる場合のみ残数を減らし、販売数を同時に増加させます。条件判定と2つの変更を一つのクリティカルセクションにまとめます。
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
読み込みも同じ同期ルールで保護し、一貫した時点の2値を取得します。ロックオブジェクトをprivateにすることで、外部から意図せず同じオブジェクトがロックされるのを防ぎます。最終的にremaining+sold=100を維持し、remainingは負になってはいけません。

## 3. volatileだけでは不十分
volatileは一定の可視性・順序付けを提供しますが、読み込み・変更・書き込みを単一の原子的操作には変えません。
| 要件 | 選択例 |
| --- | --- |
| 独立したカウンタ | Interlocked.Increment |
| 複数フィールドの一括更新 | lock |
| 非同期のアクセス制限 | SemaphoreSlim.WaitAsync |
| スレッドセーフなコレクション操作 | ConcurrentDictionary |

長時間の同期ロックは避けます。C#のlock内ではawaitできないため、必要なら非同期同期化と確実な解除を設計します。並行コレクションでも複数操作の組み合わせは自動的に原子的にはなりません。

## 4. ベンチマークと検証
初期値と操作回数を固定し、単一スレッドと並列環境で処理量・遅延を測ります。最終値と業務不変条件を検査して複数の競合状態で繰り返してください。ただしストレステスト成功だけで安全性が証明されるわけではありません。0や負の数量、在庫を超える同時販売もテストに含めます。

## 参考資料

- [Microsoft Learn: Interlocked](https://learn.microsoft.com/en-us/dotnet/api/system.threading.interlocked)
- [Microsoft Learn: lock statement](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/statements/lock)
- [Microsoft Learn: volatile](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/keywords/volatile)
