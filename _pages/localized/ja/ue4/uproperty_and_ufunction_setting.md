---
layout: single
lang: ja
locale: ja-JP
title: "UE4 UPROPERTYとUFUNCTION：Blueprint公開とレプリケーション"
excerpt: "Editorでのプロパティ操作、Blueprint呼び出し、シリアライズ、ネットワーク同期に適した指定子。"
description: "Editorでのプロパティ操作、Blueprint呼び出し、シリアライズ、ネットワーク同期に適した指定子。"
permalink: /ja/ue4/uproperty_and_ufunction_setting/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-10-23
last_modified_at: 2027-01-01
---

## リフレクションマクロの役割
UPROPERTYとUFUNCTIONはC++宣言をUnrealのリフレクションシステムへ登録するマクロです。指定子に応じてEditor表示、Blueprint連携、シリアライズ、オブジェクト参照追跡、ネットワーク同期を扱えます。UPROPERTYだけで自動的に編集可能・Blueprintアクセス可能になるわけではありません。

## UPROPERTYの主な指定子
| 指定子 | 意味 |
| --- | --- |
| EditAnywhere | クラス既定値・インスタンスのプロパティ画面で編集 |
| EditDefaultsOnly | 既定値のみプロパティ画面で編集 |
| BlueprintReadOnly | Blueprintから読み込み可、直接の書き込み不可 |
| BlueprintReadWrite | Blueprintから読み書き可 |
| VisibleAnywhere | 既定値・インスタンスに表示、画面で編集不可 |
| Category | プロパティのグループ化 |
| meta=(DisplayName="Custom Name") | 表示名を指定 |
| Replicated | レプリケーション対象（追加設定が必要） |
| Transient | 通常のプロパティ保存・ロード対象外 |

Editor側の表示・編集設定とBlueprint側の読み書き設定は独立しています。EditDefaultsOnlyは実行時のC++変更を禁じるものではありません。BlueprintCallableはUFUNCTION用で、UPROPERTYの指定子ではありません。

~~~cpp
UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Player",
          meta=(DisplayName="Player Name"))
FString PlayerName;
~~~

Editorで編集でき、Blueprintでは読み込みは可能ですが一般的なSetterによる書き込みはできません。

## UFUNCTIONの主な指定子
| 指定子 | 意味 |
| --- | --- |
| BlueprintCallable | Blueprintから呼び出し可能 |
| BlueprintPure | 実行ピンなしのノード。副作用を持たせない |
| Server | 有効なネットワーク条件でのサーバーRPC |
| Client | 所有クライアントへのRPC |
| Reliable / Unreliable | RPCの配送特性 |
| WithValidation | 対応するRPCの検証フック（バージョン依存） |
| Category, meta | 分類とメタデータ |

Reliableを指定しても非レプリケーション対象の任意オブジェクトで呼び出せるわけではありません。所有関係・同期状態・方向に依存します。高頻度のReliable RPCは避けます。BlueprintPureはBlueprint評価上の契約であり、実装に副作用がないことを静的に保証しません。

~~~cpp
UFUNCTION(BlueprintCallable, Category="Game")
void StartGame();
~~~

リフレクション対象のUCLASS内で宣言し、対応するC++実装を作成します。BlueprintCallableはBlueprintから呼べるという意味です。Blueprint側で実装する動作にはBlueprintImplementableEventやBlueprintNativeEventも検討します。

## レプリケーションと確認
レプリケーションを有効にしたActorではReplicatedを宣言し、GetLifetimeReplicatedPropsでDOREPLIFETIMEを登録します。必要に応じNet/UnrealNetwork.hをincludeします。クライアントで値の更新を受けて処理を実行したい場合はReplicatedUsingとOnRep関数を検討します。

バージョンに対応する[公式プロパティ指定子資料](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-uproperties)も確認します。Editorのインスタンス・既定値、Blueprintアクセス、ネットワーク対象はサーバーとクライアントを分けて検証します。
