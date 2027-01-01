---
layout: single
lang: en
locale: en-US
title: "UE4 UPROPERTY and UFUNCTION specifiers: Blueprint and replication"
excerpt: "Choose Unreal reflection specifiers for editor properties, Blueprint calls, serialization and network replication."
description: "Choose Unreal reflection specifiers for editor properties, Blueprint calls, serialization and network replication."
permalink: /en/ue4/uproperty_and_ufunction_setting/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-10-23
last_modified_at: 2027-01-01
---

## Why reflection macros matter
UPROPERTY and UFUNCTION register native declarations for Unreal's reflection system. This supports editor exposure, Blueprint integration, serialization, object reference tracking, and networking depending on the chosen specifiers. A property is not automatically editable or Blueprint-accessible simply because it uses UPROPERTY.

## Common UPROPERTY specifiers
| Specifier | Meaning |
| --- | --- |
| EditAnywhere | Editable in class defaults and instances in property windows |
| EditDefaultsOnly | Editable in defaults, not instance property windows |
| BlueprintReadOnly | Blueprint scripts may read, but not set directly |
| BlueprintReadWrite | Blueprint scripts may read and set |
| VisibleAnywhere | Shown in default and instance property windows but not editable there |
| Category | Groups properties |
| meta=(DisplayName="Custom Name") | Custom editor/Blueprint display label |
| Replicated | Declares a property for replication; additional setup is needed |
| Transient | Not saved/loaded through normal property serialization |

The edit/visible settings and Blueprint read/write settings are independent. EditDefaultsOnly does not make a property immutable in C++ at runtime. BlueprintCallable applies to UFUNCTION, not UPROPERTY. 

~~~cpp
UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Player",
          meta=(DisplayName="Player Name"))
FString PlayerName;
~~~

This property can be edited in the editor, and read but not written by a standard Blueprint setter.

## Common UFUNCTION specifiers
| Specifier | Meaning |
| --- | --- |
| BlueprintCallable | Callable from Blueprint |
| BlueprintPure | Exposed as a pure node without execution pins; avoid side effects |
| Server | Server RPC under valid networking conditions |
| Client | RPC for an owning client |
| Reliable / Unreliable | RPC delivery semantics |
| WithValidation | Validation hook for supported RPC declarations (UE version-dependent) |
| Category, meta | Organization and metadata |

Reliable RPCs do not mean an arbitrary function can run on a non-replicated object; ownership, replication state and direction still matter. Avoid high-frequency Reliable RPCs. A BlueprintPure marker is a contract for Blueprint evaluation, not a static guarantee that the implementation has no effects.

~~~cpp
UFUNCTION(BlueprintCallable, Category="Game")
void StartGame();
~~~

Declare inside the reflected UCLASS with a matching C++ implementation. BlueprintCallable means Blueprint can call it, not that the Blueprint must implement it. For Blueprint-implemented behavior, consider BlueprintImplementableEvent or BlueprintNativeEvent.

## Replication example and checks
For a replicated actor, declare a property with Replicated, enable actor replication, and register it in GetLifetimeReplicatedProps with DOREPLIFETIME. Include Net/UnrealNetwork.h where needed. To notify a client on replicated value changes, consider ReplicatedUsing and an OnRep function.

Check the engine version's [property and function specifier documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-uproperties). Test editor instance/default behavior, Blueprint access, and, for network fields, server and clients separately.
