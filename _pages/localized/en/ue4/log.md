---
layout: single
lang: en
locale: en-US
title: "UE4 logging: UE_LOG, custom categories and Blueprint Print String"
excerpt: "Compare compile-time log categories, verbosity and screen debugging with corrected C++ and Blueprint examples."
description: "Compare compile-time log categories, verbosity and screen debugging with corrected C++ and Blueprint examples."
permalink: /en/ue4/log/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-13
last_modified_at: 2027-01-01
---

## Overview
Logging is fundamental to debugging. In Unity, a developer can use Debug.Log, Debug.LogWarning and Debug.LogError:

~~~csharp
Debug.Log("Message");
Debug.LogWarning("Warning");
Debug.LogError("Error");
~~~

Unreal Engine 4 uses UE_LOG for categorized logging. It can show results in Output Log, and screen debugging and Blueprint Print String are also available.

~~~cpp
UE_LOG(LogCategory, Verbosity, Format, ...);
~~~

## C++ output
The predefined LogTemp category is useful for temporary debugging. In an Actor member function:

~~~cpp
UE_LOG(LogTemp, Warning, TEXT("This is a warning message. Value: %d"), 123);
UE_LOG(LogTemp, Error, TEXT("An error occurred! Location: %s"),
       *GetActorLocation().ToString());
UE_LOG(LogTemp, Display, TEXT("Actor name: %s"), *GetName());
~~~

FVector::ToString and GetName return FString. Use the unary * operator to supply the TCHAR pointer expected by %s. Match placeholders to argument types.

## Custom category
~~~cpp
// Header (.h)
DECLARE_LOG_CATEGORY_EXTERN(LogMyCategory, Log, All);

// Source (.cpp)
DEFINE_LOG_CATEGORY(LogMyCategory);

// Usage
UE_LOG(LogMyCategory, Log, TEXT("Custom category message"));
~~~

Give subsystems distinct categories so Output Log can filter relevant messages. Severity and category compile/runtime settings control what appears. Avoid using Fatal for ordinary debugging, since it ends execution.

## On-screen debug messages
Include Engine/Engine.h where needed. The key -1 adds a new message; a fixed key such as 1 updates a message rather than continuously adding new rows. The second argument is duration in seconds, the third color, the fourth text.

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

For one-off output:
~~~cpp
if (GEngine) {
    GEngine->AddOnScreenDebugMessage(
        -1, 5.f, FColor::Yellow, TEXT("Hello from C++!"));
}
~~~

Do not add a new line every frame with key -1 in production; that can flood the viewport and logs.

An advanced alternative is GLog, for example if (GLog) GLog->Logf(TEXT("Message"));. UE_LOG is normally preferable because category and verbosity are explicit.

## Blueprint Print String
In Event Graph create a Print String node and connect it to an event such as Tick for a demonstration (use BeginPlay or a specific event for less noise).

![Blueprint Event Tick connected to Print String](https://github.com/user-attachments/assets/6f9aaa86-6699-40ce-8875-6a5d08cbb947)

![Expanded Print String settings](https://github.com/user-attachments/assets/c6bb49d1-c58d-475f-be9c-35ec34090b50)

The Development Only indication identifies debug-oriented functionality. Expand advanced pins when necessary:
- In String: message text.
- Print to Screen: show in the viewport.
- Print to Log: write to the output.
- Text Color: visual color.
- Duration: seconds the message remains visible.

For release builds, use purposeful categorized logs rather than relying on development-only screen output. Do not place credentials or other confidential data in logs.
