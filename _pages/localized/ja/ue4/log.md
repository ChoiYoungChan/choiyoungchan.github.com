---
layout: single
lang: ja
locale: ja-JP
title: "UE4のログ出力：UE_LOG、独自カテゴリ、Blueprint Print String"
excerpt: "カテゴリ、Verbosity、画面デバッグ出力をC++とBlueprintの例で比較します。"
description: "カテゴリ、Verbosity、画面デバッグ出力をC++とBlueprintの例で比較します。"
permalink: /ja/ue4/log/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-13
last_modified_at: 2027-01-01
---

## 概要
ログはデバッグの基本です。UnityではDebug.Log、Debug.LogWarning、Debug.LogErrorを利用できます。

~~~csharp
Debug.Log("メッセージ");
Debug.LogWarning("警告");
Debug.LogError("エラー");
~~~

Unreal Engine 4ではUE_LOGでカテゴリ別に出力します。Output Logのほか、画面上のデバッグ表示やBlueprintのPrint Stringも利用できます。

~~~cpp
UE_LOG(LogCategory, Verbosity, Format, ...);
~~~

## C++での出力
既定のLogTempカテゴリは一時的なデバッグに便利です。Actorのメンバー関数内で次のように使います。

~~~cpp
UE_LOG(LogTemp, Warning, TEXT("This is a warning message. Value: %d"), 123);
UE_LOG(LogTemp, Error, TEXT("An error occurred! Location: %s"),
       *GetActorLocation().ToString());
UE_LOG(LogTemp, Display, TEXT("Actor name: %s"), *GetName());
~~~

FVector::ToStringやGetNameはFStringを返します。%sが要求するTCHARポインタを得るために単項*演算子を利用します。書式指定子と引数型を合わせる必要があります。

## 独自カテゴリ
~~~cpp
// ヘッダー (.h)
DECLARE_LOG_CATEGORY_EXTERN(LogMyCategory, Log, All);

// ソース (.cpp)
DEFINE_LOG_CATEGORY(LogMyCategory);

// 使用
UE_LOG(LogMyCategory, Log, TEXT("Custom category message"));
~~~

機能ごとのカテゴリを設定するとOutput Logで絞り込めます。Verbosityの設定やビルド条件によって出力される範囲が変わります。Fatalは実行を終了させるため、一般的なデバッグには用いません。

## 画面上のデバッグメッセージ
必要に応じてEngine/Engine.hをincludeします。キー-1は新規メッセージを追加し、1など固定キーは同じ表示を更新します。第2引数は表示秒数、第3引数は色、第4引数は内容です。

~~~cpp
void AMyActor::Tick(float DeltaTime)
{
    Super::Tick(DeltaTime);
    if (GEngine) {
        GEngine->AddOnScreenDebugMessage(
            1, 1.0f, FColor::Red, TEXT("Updated on-screen message"));
    }
}
~~~

一度だけ表示する例です。

~~~cpp
if (GEngine) {
    GEngine->AddOnScreenDebugMessage(
        -1, 5.f, FColor::Yellow, TEXT("Hello from C++!"));
}
~~~

実運用で毎フレームキー-1を利用すると画面やログが埋まるため注意します。

高度な方法としてGLogもあり、例えばif (GLog) GLog->Logf(TEXT("Message"));とできます。ただしカテゴリとVerbosityが明確なUE_LOGを通常は推奨します。

## BlueprintのPrint String
Event GraphにPrint Stringノードを作成し、確認用にEvent Tickなどへ接続します（通常はBeginPlayや個別イベントの方が出力過多を避けられます）。

![Event TickとPrint Stringを接続したBlueprint](https://github.com/user-attachments/assets/6f9aaa86-6699-40ce-8875-6a5d08cbb947)

![Print Stringの詳細設定を展開した画面](https://github.com/user-attachments/assets/c6bb49d1-c58d-475f-be9c-35ec34090b50)

Development Onlyはデバッグ向けの機能であることを示します。必要に応じて詳細ピンを展開します。
- In String：出力する文字列
- Print to Screen：ビューポートへの表示
- Print to Log：ログへの出力
- Text Color：文字色
- Duration：表示秒数

リリースビルドでは開発専用の画面表示に依存せず、目的別カテゴリのログを使い、認証情報や機密内容を出力しないようにします。
