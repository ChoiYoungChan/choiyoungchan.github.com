---
layout: single
lang: ja
locale: ja-JP
title: "UE4 Delegate：Singlecast、Multicast、Blueprintイベント"
excerpt: "ネイティブ・ダイナミックDelegateの宣言、バインド時の寿命管理、Blueprintへのイベント公開方法。"
description: "ネイティブ・ダイナミックDelegateの宣言、バインド時の寿命管理、Blueprintへのイベント公開方法。"
permalink: /ja/ue4/delegate/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-20
last_modified_at: 2027-01-01
---

## Delegateとは
Unreal EngineのDelegateは、呼び出し対象を直接固定せず、登録された関数を実行できる仕組みです。C++やBlueprintでのイベント通知に適しています。

- Singlecast：一つの呼び出し対象を保持します。再バインドすると置き換わります。
- Multicast：複数の購読者へBroadcastします。呼び出し順は保証されず、戻り値も持ちません。
- Dynamic：リフレクションを使うDelegateで、対応形式ではBlueprint連携やシリアライズが可能です。SinglecastとMulticastがあります。

関連記事：[UnityのDelegate](/unity%20code/unity-delegate/)、[C#](/c%20sharp/delegate/)、[C++](/cpp/delegate/)、[Epic公式資料](https://dev.epicgames.com/documentation/en-us/unreal-engine/delegates-and-lambda-functions-in-unreal-engine)。

## 1. ネイティブSinglecast
適切なファイルまたはクラススコープで宣言します。

~~~cpp
DECLARE_DELEGATE(FMyDelegate);
DECLARE_DELEGATE_OneParam(FMyDelegateWithParam, int32);
DECLARE_DELEGATE_TwoParams(FMyDelegateWithTwoParams, int32, FString);
~~~

AMyActorのネイティブメンバーとして宣言し、BlueprintAssignableを付けません。

~~~cpp
FMyDelegate OnMyEvent;
FMyDelegateWithParam OnValue;
FMyDelegateWithTwoParams OnPair;
void MyFunction();
void MyFunctionWithParam(int32 Value);
void MyFunctionWithTwoParams(int32 Value, FString Text);
~~~

メンバー関数内で登録・実行します。

~~~cpp
void AMyActor::BeginPlay()
{
    Super::BeginPlay();
    OnMyEvent.BindUObject(this, &AMyActor::MyFunction);
    OnValue.BindUObject(this, &AMyActor::MyFunctionWithParam);
    OnPair.BindUObject(this, &AMyActor::MyFunctionWithTwoParams);
}
void AMyActor::SomeEventOccurs()
{
    OnMyEvent.ExecuteIfBound();
    OnValue.ExecuteIfBound(10);
    OnPair.ExecuteIfBound(20, TEXT("Hello"));
}
~~~

短時間のローカル変数ではなくメンバーに保持してバインドを利用します。BindUObjectはネイティブなUObjectメンバー関数に対応し、UFUNCTIONは必須ではありません。名前・リフレクションでBindUFunctionを使う場合はUFUNCTIONが必要です。BindLambdaを使うならキャプチャ対象の寿命に注意します。Singlecastでは後から別のLambdaをバインドすると先の登録は置き換わります。

## 2. ネイティブMulticast
~~~cpp
DECLARE_MULTICAST_DELEGATE(FMyMulticastDelegate);

// Actorのメンバー
FMyMulticastDelegate OnMyMulticastEvent;
FDelegateHandle HandlerHandle;
FDelegateHandle LambdaHandle;
~~~

~~~cpp
void AMyActor::BeginPlay()
{
    Super::BeginPlay();
    HandlerHandle =
        OnMyMulticastEvent.AddUObject(this, &AMyActor::MyFunction);
    LambdaHandle = OnMyMulticastEvent.AddLambda([] {
        UE_LOG(LogTemp, Warning, TEXT("Multicast lambda called"));
    });
}
void AMyActor::SomeEventOccurs()
{
    OnMyMulticastEvent.Broadcast();
}
void AMyActor::EndPlay(const EEndPlayReason::Type Reason)
{
    OnMyMulticastEvent.Remove(HandlerHandle);
    OnMyMulticastEvent.Remove(LambdaHandle);
    Super::EndPlay(Reason);
}
~~~

Clearで全解除、Remove(handle)で個別解除できます。未登録でもBroadcastは有効です。購読者の順序に依存しない設計にします。

## 3. Blueprint用Dynamic Multicast
~~~cpp
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FMyDynamicDelegate);

// リフレクション対象のActorクラス内
UPROPERTY(BlueprintAssignable, Category="Events")
FMyDynamicDelegate OnMyDynamicEvent;

UFUNCTION()
void HandleMyDynamicEvent();
~~~

~~~cpp
// 初期化関数など
OnMyDynamicEvent.AddDynamic(this, &AMyActor::HandleMyDynamicEvent);

// イベント発生時
OnMyDynamicEvent.Broadcast();

// 購読解除
OnMyDynamicEvent.RemoveDynamic(this, &AMyActor::HandleMyDynamicEvent);
~~~

BlueprintではBlueprintAssignableプロパティへイベントをバインドできます。関数の引数型、個数、戻り値はDelegateのシグネチャに一致させます。Dynamicの反映対象ハンドラーにはUFUNCTIONが必要です。ネイティブSinglecast/MulticastをBlueprintAssignableとして宣言しないようにします。

## 寿命とトラブルシューティング
SinglecastはIsBoundを確認するか、voidならExecuteIfBoundで実行します。UObject対応のDelegateは無効な参照を検出できますが、Lambdaで任意のオブジェクトをキャプチャしても安全になるわけではなく、購読解除も不要になるわけではありません。ハンドルと弱参照、ライフサイクルに応じた解除を使い、重複登録やシグネチャ不一致を確認します。
