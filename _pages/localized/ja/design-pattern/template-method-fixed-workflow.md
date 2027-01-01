---
layout: single
lang: ja
locale: ja-JP
title: "Template Method：共通処理の順序を維持し細部だけを変更する"
excerpt: "共通アルゴリズム構造と拡張点、Strategyとの違い、例外時の検証をC#で解説する。"
description: "共通アルゴリズム構造と拡張点、Strategyとの違い、例外時の検証をC#で解説する。"
permalink: /ja/design-pattern/template-method-fixed-workflow/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 00:16:01 +0900
last_modified_at: 2027-01-01 13:33:25 +0900
---

## 機能ごとに共通処理を繰り返し書く必要があるなら？

CSVとJSONの報告書は出力形式が異なっても、入力確認、コンテンツ生成、結果保存の順序は同じ場合がある。実装ごとに全手順を書くと必須工程が抜けることがある。共通の処理順序を基底クラスに置き、細部だけをサブクラスで実装するのがTemplate Methodパターンである。

## 1. C#の例

```csharp
using System.Text.Json;

public abstract class ReportExporter
{
    // 非virtualメソッドであり、通常のoverride対象ではない。
    public string Export(IReadOnlyList<int> values)
    {
        if (values.Count == 0)
            throw new ArgumentException("No data");

        var result = Render(values);
        if (string.IsNullOrWhiteSpace(result))
            throw new InvalidOperationException("Empty export");

        return result;
    }

    protected abstract string Render(IReadOnlyList<int> values);
}

public sealed class CsvExporter : ReportExporter
{
    protected override string Render(IReadOnlyList<int> values)
        => "value\n" + string.Join("\n", values);
}

public sealed class JsonExporter : ReportExporter
{
    protected override string Render(IReadOnlyList<int> values)
        => JsonSerializer.Serialize(values);
}
```

```csharp
ReportExporter csv = new CsvExporter();
ReportExporter json = new JsonExporter();
var data = new[] { 10, 20 };

if (csv.Export(data) != "value\n10\n20")
    throw new Exception("CSV mismatch");
if (json.Export(data) != "[10,20]")
    throw new Exception("JSON mismatch");
```

基底クラスはExportの共通検証と返却の順序を管理する。サブクラスはRenderという拡張点だけを担当する。実際のCSVが任意の文字列や複数列を含む場合はエスケープやエンコーディングを確認し、検証済みのCSVライブラリを検討する。

## 2. Strategyとの違い

Template Methodは継承でアルゴリズムの構造を共有し一部の処理を再定義する。Strategyは別オブジェクトまたは関数としてアルゴリズムを渡して実行する。共通工程が多く、生成後の変更が不要ならTemplate Methodが候補となる。実行中に戦略を組み合わせ、切り替えるならStrategyや関数合成が適する場合がある。

## 3. 継承構造を過度に複雑にしない

サブクラスが基底クラスのフィールドを直接変更したりメソッドの呼び出し順を暗黙的に知る必要があると結合度が高くなる。必要な入力を引数で渡し拡張点の出力契約を文書化する。オプションのhookが増えたり順序が実装ごとに異なったりする場合は、明示的な協力オブジェクトのパイプラインを検討する。

## 4. 実際のテスト

- 空の入力が全ての実装で一貫して拒否されるか。
- 出力が空文字列なら共通検証が作動するか。
- 正常時の出力形式が契約に合致するか。
- レンダリング中の例外で後続の保存や状態更新が誤って進まないか。

継承による共通化は重複コードを取り除く手段である。検証、エラー処理、保存の実際の順序が全実装で同じであるという前提を確認する。

## 参考資料

- [Microsoft Learn: Abstract and sealed classes](https://learn.microsoft.com/en-us/dotnet/csharp/programming-guide/classes-and-structs/abstract-and-sealed-classes-and-class-members)
- [Microsoft Learn: Polymorphism](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/object-oriented/polymorphism)
