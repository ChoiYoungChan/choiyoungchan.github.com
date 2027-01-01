---
layout: single
lang: ja
locale: ja-JP
title: "C# Nullable Reference Types：null状態分析とAPI契約"
excerpt: "Nullable宣言、NotNullWhen、境界での検証によってnull参照を防ぎます。"
description: "Nullable宣言、NotNullWhen、境界での検証によってnull参照を防ぎます。"
permalink: /ja/c-sharp/csharp-nullable-reference-types-flow/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 10:11:01 +0900
last_modified_at: 2027-01-01
---

## nullチェックを増やすだけでは十分ではない
APIが文字列を返さない場合もありますが、すべての呼び出し側が暗黙の契約を覚えているとは限りません。Nullable Reference Typesは型宣言でnull許容の意図を表明し、コンパイラが警告で追跡します。実行時にnullを禁止する別オブジェクトになるわけではありません。

## 1. 戻り値の契約を明示する
```csharp
#nullable enable
using System;
using System.Collections.Generic;
using System.Diagnostics.CodeAnalysis;

static class Program
{
    static bool TryGetName(Dictionary<int, string> data,
        int id, [NotNullWhen(true)] out string? name)
    {
        if (data.TryGetValue(id, out var value) &&
            !string.IsNullOrWhiteSpace(value))
        {
            name = value;
            return true;
        }
        name = null;
        return false;
    }

    static void Main()
    {
        var users = new Dictionary<int,string> { [1] = "Ada" };
        Console.WriteLine(TryGetName(users, 1, out var name)
            ? name.Length : 0);
        Console.WriteLine(TryGetName(users, 2, out var other)
            ? other.Length : 0);
    }
}
```
.NETコンソールプロジェクトで実行すると3、0の順に表示されます。NotNullWhen(true)はtrueを返した際のout値がnullでないとコンパイラに約束します。この契約を実装が守らなければ実行時エラーは残ります。

## 2. ?, ??, ! の比較
| 表現 | 意味 |
|---|---|
| string? | null許容の意図 |
| value?.Length | 値がnullならnull |
| value ?? "既定値" | nullのときだけ既定値 |
| value! | コンパイラ警告を抑制し、実行時確認は追加しない |

警告すべてに!を付けると分析の意味が失われます。JSON、DB、レガシーAPIなど実際の値が入る境界で検証し、内部モデルは可能な限りnon-nullに保ちます。

## 3. 既存プロジェクトへの導入
プロジェクトでNullableを有効にし、警告抑制の前にDTOとサービスの戻り値契約を見直します。正常な不在（ユーザーなし）とエラー（必須設定なし）を区別し、どちらも空文字に変換して障害を隠さないようにします。既存の問題を段階的に解決してからnullable警告をエラー化すれば、移行時のビルド停止を避けられます。

## 4. 境界ケースの検証
存在しないID、空白文字列、正しい名前をテストします。必須フィールドを欠くデシリアライズ入力はメンバ参照前に拒否することを確認します。コンパイラ分析は実行時検証と単体テストを補完するもので、置き換えるものではありません。

## 参考資料

- [Microsoft Learn: Nullable reference types](https://learn.microsoft.com/ja-jp/dotnet/csharp/language-reference/builtin-types/nullable-reference-types)
