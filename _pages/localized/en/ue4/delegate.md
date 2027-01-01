---
layout: single
lang: en
locale: en-US
title: "UE4 delegates: singlecast, multicast and Blueprint events"
excerpt: "Use native and dynamic delegate macros, correct binding lifetimes and expose dynamic multicast events to Blueprint."
description: "Use native and dynamic delegate macros, correct binding lifetimes and expose dynamic multicast events to Blueprint."
permalink: /en/ue4/delegate/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-20
last_modified_at: 2027-01-01
---

## What are delegates?
Unreal Engine delegates allow one part of the program to invoke a bound callable without tightly coupling to its implementation. They are useful for event notifications in C++ and Blueprint.

- Singlecast delegates hold one callable. Binding another replaces it.
- Multicast delegates hold several callables and broadcast to subscribers. They do not guarantee subscriber order and do not return a value.
- Dynamic delegates use Unreal's reflection system, enabling Blueprint interaction and serialization in supported forms. They can be singlecast or multicast.

Related [Unity delegate article](/unity%20code/unity-delegate/), [C# delegate](/c%20sharp/delegate/), [C++ delegate](/cpp/delegate/), and [Epic delegate docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/delegates-and-lambda-functions-in-unreal-engine).

## 1. Native singlecast
Declaration at file scope or appropriate class scope:

~~~cpp
DECLARE_DELEGATE(FMyDelegate);
DECLARE_DELEGATE_OneParam(FMyDelegateWithParam, int32);
DECLARE_DELEGATE_TwoParams(FMyDelegateWithTwoParams, int32, FString);
~~~

Declare delegates as native members of AMyActor, without BlueprintAssignable:

~~~cpp
FMyDelegate OnMyEvent;
FMyDelegateWithParam OnValue;
FMyDelegateWithTwoParams OnPair;
void MyFunction();
void MyFunctionWithParam(int32 Value);
void MyFunctionWithTwoParams(int32 Value, FString Text);
~~~

Bind and invoke them in member functions:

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

These bindings remain valid for the members instead of a short-lived local object. BindUObject supports native UObject members without requiring UFUNCTION. BindUFunction is name/reflection-based and requires a reflected UFUNCTION. BindLambda can be used instead, but carefully manage captured objects. For a singlecast delegate, binding a lambda after a member function replaces the preceding binding.

## 2. Native multicast
~~~cpp
DECLARE_MULTICAST_DELEGATE(FMyMulticastDelegate);

// Actor members:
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

Clear removes all registrations, Remove(handle) removes one. Broadcasting an empty multicast is valid. Do not rely on listener order.

## 3. Dynamic multicast for Blueprint
~~~cpp
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FMyDynamicDelegate);

// Inside reflected Actor class:
UPROPERTY(BlueprintAssignable, Category="Events")
FMyDynamicDelegate OnMyDynamicEvent;

UFUNCTION()
void HandleMyDynamicEvent();
~~~

~~~cpp
// In a suitable initialization function:
OnMyDynamicEvent.AddDynamic(this, &AMyActor::HandleMyDynamicEvent);

// When the event occurs:
OnMyDynamicEvent.Broadcast();

// When unsubscribing:
OnMyDynamicEvent.RemoveDynamic(this, &AMyActor::HandleMyDynamicEvent);
~~~

Blueprint can bind an event to the BlueprintAssignable property. The handler signature must exactly match the delegate's parameters. Dynamic binding requires UFUNCTION for the reflected handler. Native singlecast and multicast types should not be declared BlueprintAssignable.

## Lifetime and troubleshooting
Singlecast execution needs a valid binding (IsBound or ExecuteIfBound for void functions). UObject-aware delegates can recognize invalid object references, but this does not make arbitrary lambda captures safe or eliminate the need to unsubscribe. Use delegate handles, weak UObject captures when needed, and lifecycle cleanup. Investigate duplicate registrations and mismatched signatures before changing the event architecture.
