---
layout: single
lang: ja
locale: ja-JP
title: "Specificationパターン：複雑な業務条件を合成しテストする"
excerpt: "小さなC#の条件をAND・OR・NOTで合成し、クエリ変換や競合にも注意します。"
description: "小さなC#の条件をAND・OR・NOTで合成し、クエリ変換や競合にも注意します。"
permalink: /ja/design-pattern/specification-pattern-business-rules/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:45:00 +0900
---

## 複雑な条件を複数の画面に繰り返し書かない方法

購入要求を処理する際、金額、在庫、地域、顧客契約などを確認します。検索画面と注文処理が条件を別々に実装すると、一方だけ基準が更新されることがあります。

Specificationパターンは小さな業務条件を表現し、組み合わせます。名前付きのオブジェクトや関数で条件を定義すると再利用と単体テストが容易になります。

## 1. C#の実装例

```csharp
public sealed record StockItem(string Sku, int Stock, decimal Price);

public sealed class Spec<T>
{
    private readonly Func<T, bool> predicate;
    public Spec(Func<T, bool> predicate) => this.predicate = predicate;

    public bool IsSatisfiedBy(T value) => predicate(value);
    public Spec<T> And(Spec<T> other) =>
        new(value => IsSatisfiedBy(value) && other.IsSatisfiedBy(value));

    public Spec<T> Or(Spec<T> other) =>
        new(value => IsSatisfiedBy(value) || other.IsSatisfiedBy(value));

    public Spec<T> Not() => new(value => !IsSatisfiedBy(value));
}
```

```csharp
var inStock = new Spec<StockItem>(x => x.Stock > 0);
var affordable = new Spec<StockItem>(x => x.Price <= 100m);
var eligible = inStock.And(affordable);

var items = new[]
{
    new StockItem("A", 3, 90m),
    new StockItem("B", 0, 50m),
    new StockItem("C", 1, 120m)
};

var selected = items.Where(eligible.IsSatisfiedBy).ToArray();
if (selected.Length != 1 || selected[0].Sku != "A")
    throw new Exception("rule violated");
```

個々の条件も組み合わせもテストできます。純粋な述語であるため、条件評価のたびに外部HTTP呼び出しやDBクエリを繰り返さずに済みます。

## 2. 個別ルールと複合ポリシー

複合条件を組み立てるメソッドには名前を付けます。例えばWholesaleEligible(minimumStock, maximumPrice)はポリシーのパラメータから在庫と価格の述語を生成し合成します。ルール変更時は全利用箇所と境界値を確認します。

Func<T,bool>はIEnumerableのメモリ内フィルタに適しますが、EF CoreのSQLに自動変換されるとは限りません。DBで評価するならExpression<Func<T,bool>>を使った設計と実際のプロバイダーの変換対応を確認します。大量のデータを無条件にメモリへ読み込まないようにします。

## 3. 他のパターンとの責務の違い

| パターン | 責務 |
|---|---|
| Specification | 対象がポリシーを満たすか判断 |
| Strategy | 同じ目的に対し異なる処理アルゴリズムを選択 |
| State | 内部状態に応じて振る舞いを変更 |
| Chain of Responsibility | 要求を処理できる担当を連結 |

条件がfalseになった理由が重要なこともあります。booleanのみでなく、ルールIDや状況を検証結果として表す設計も選べます。単純なフィルタには過剰な抽象化となるため、条件の複雑さと再利用頻度に応じて判断します。

## 4. テストすべき項目

- 価格が上限と等しい場合。
- 在庫がゼロまたは負の場合。
- AND・OR・NOTの組み合わせと短絡評価。
- 同じポリシーを適用した検索結果と業務処理結果の一致。

検索時に満たした条件が実行時にも維持される保証はありません。在庫割り当てなどの競合する操作では別途トランザクションや同時実行制御が必要です。

### 実践的な改善

各述語を個別に検証してから合成をテストします。式を用いる場合は生成SQLも確認し、実際のDBプロバイダーで検証します。メモリ内テストだけではSQL変換の正しさは保証できません。拒否理由を説明する必要がある場合は診断情報を返す設計も有効です。

## 参考資料

- [Martin Fowler and Eric Evans: Specifications](https://martinfowler.com/apsupp/spec.pdf)
- [Microsoft Learn: EF Core client and server evaluation](https://learn.microsoft.com/en-us/ef/core/querying/client-eval)
