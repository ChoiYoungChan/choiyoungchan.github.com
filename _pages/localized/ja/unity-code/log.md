---
layout: single
lang: ja
locale: ja-JP
title: "UnityのDebug Log：通常・警告・エラー・書式付きログと例外"
excerpt: "Log・LogWarning・LogError・書式付きログ・例外ログを使い、実行時の状態を調査します。"
description: "Log・LogWarning・LogError・書式付きログ・例外ログを使い、実行時の状態を調査します。"
permalink: /ja/unity-code/log/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-13
last_modified_at: 2027-01-01
---

## 基本的なログレベル

Unity開発で実行時の状態を確認するためにログは重要です。Consoleのフィルターで通常メッセージ、警告、エラーを切り替えられます。状況に合ったレベルを選択します。

```csharp
Debug.Log("Log");
Debug.LogWarning("LogWarning");
Debug.LogError("LogError");
```

![Unity Consoleの三種類のログ](https://user-images.githubusercontent.com/40765022/207308766-3d2964c3-1109-4436-b346-6b0da5abac2b.png)

通常ログは有用なイベント、警告は回復可能な想定外の状態、エラーは処理失敗や必須条件の不成立を示します。LogErrorを呼ぶだけで例外がスローされるわけではありません。

## 書式付きログ

少数の値なら文字列連結でも構いませんが、Composite Formattingや文字列補間はメッセージを読みやすくします。LogFormatの番号は引数に対応し、F1などの書式は小数点以下一桁などの表示方法を指定します。

```csharp
int itemCount = 10;
float hp = 150f;
string characterName = "Unity";

Debug.Log("Clear Count: " + 40 + " / " + 100);
Debug.LogFormat("item_count: {0}, hp: {1:F1}, name: {2}", itemCount, hp, characterName);
Debug.LogWarningFormat("item_count: {0}, hp: {1}, name: {2}", itemCount, hp, characterName);
Debug.LogErrorFormat("item_count: {0}, hp: {1}, name: {2}", itemCount, hp, characterName);
Debug.Log($"Count: {itemCount}, HP: {hp:F1}");
```

![書式付きの通常ログ・警告・エラー](https://user-images.githubusercontent.com/40765022/207308778-ebd5d0d3-95b2-4f99-980e-75f4f6c8a56e.png)

対応するオーバーロードではDebug.Log("message", this)などUnityオブジェクトのContextを渡すと発生元を特定しやすくなります。

## Exceptionのログ

```csharp
try
{
    // Attempt an operation that may throw.
    int value = int.Parse(input);
}
catch (System.FormatException exception)
{
    Debug.LogException(exception, this);
}
```

Debug.LogExceptionは例外とスタックトレースをContextとともに記録します。例外ハンドラーでは適切な復旧や失敗通知も必要であり、ログだけで原因が修正されるわけではありません。この例は整数変換失敗という特定の例外を処理します。

## 実用上の注意

有用なIDと値を含める一方、パスワード、トークン、個人情報は出力しないようにします。通常動作で毎フレームUpdateや巨大なループ内にログを書くと、文字列生成、Console描画、ファイル出力が性能に影響することがあります。詳しい調査にはBreakpointやProfilerを利用します。通常イベント、警告、例外を発生させてフィルターとスタックトレースを確認しましょう。
