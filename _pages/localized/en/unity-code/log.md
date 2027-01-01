---
layout: single
lang: en
locale: en-US
title: "Unity Debug logging: messages, formatted output and exception traces"
excerpt: "Use Log, LogWarning, LogError and formatted logs to diagnose runtime behavior without excessive logging."
description: "Use Log, LogWarning, LogError and formatted logs to diagnose runtime behavior without excessive logging."
permalink: /en/unity-code/log/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-13
last_modified_at: 2027-01-01
---

## Basic log levels

Unity logging is an essential debugging tool. Console filters allow you to focus on ordinary messages, warnings and errors. Choose a level that reflects the actual situation.

```csharp
Debug.Log("Log");
Debug.LogWarning("LogWarning");
Debug.LogError("LogError");
```

![The three log levels in the Unity Console](https://user-images.githubusercontent.com/40765022/207308766-3d2964c3-1109-4436-b346-6b0da5abac2b.png)

Normal logs describe useful events. Warnings indicate a recoverable unexpected condition; errors indicate an operation that failed or an invalid required state. Logging an error does not automatically throw an exception.

## Formatted messages

String concatenation works for a few values, but composite formatting and interpolation make messages easier to read. In LogFormat the indexed placeholders refer to the argument list; a format suffix such as F1 shows one fractional digit.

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

![Formatted log, warning and error output](https://user-images.githubusercontent.com/40765022/207308778-ebd5d0d3-95b2-4f99-980e-75f4f6c8a56e.png)

Pass a Unity object context where the overload supports it (e.g. Debug.Log("message", this)) to identify the originating component.

## Log an exception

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

Debug.LogException records the exception and stack trace with the component as context. The exception handler should still perform appropriate recovery or report failure; logging is not a substitute for fixing the cause. This example handles an invalid integer string specifically.

## Practical advice

Include useful IDs and values, but avoid passwords, tokens and personal data. Avoid writing a log on every Update or inside a very large loop in normal operation; string construction, Console rendering and disk output can distort performance. Use breakpoints and Profiler for detailed diagnosis. Test with an ordinary event, warning and exception to confirm the Console filters and stack traces display what you expect.
