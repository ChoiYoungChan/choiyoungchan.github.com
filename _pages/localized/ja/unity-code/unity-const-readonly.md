---
layout: single
lang: ja
locale: ja-JP
title: "Unityで使うC#のconstとreadonly：コンパイル時定数と初期化後の読み取り専用値"
excerpt: "代入規則、参照先の可変性、バージョン管理上の注意、Unity Inspectorの制約を理解します。"
description: "代入規則、参照先の可変性、バージョン管理上の注意、Unity Inspectorの制約を理解します。"
permalink: /ja/unity-code/unity-const-readonly/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-02-15
last_modified_at: 2027-01-01
---

## 共通点と異なる保証

C#のconstとreadonlyはいずれも再代入を制限しますが、値の決まる時期と利用できる形が異なります。

| 項目 | const | readonlyフィールド |
|---|---|---|
| 値 | コンパイル時の定数式 | コンストラクタの実行時入力にも依存可能 |
| 代入 | 宣言時に指定 | 宣言時または対応するコンストラクタ |
| スコープ | 暗黙でstatic（staticを追加しない） | インスタンスまたはstatic readonly |
| 型 | 数値、char、bool、enum、string、null参照定数など対応する定数型 | 対応する実行時型のフィールド |
| Unity Serialization | 対象外 | 対象外 |

## const：コンパイル時定数

定数式は利用側アセンブリのコンパイル時に埋め込まれることがあります。共有DLLのpublic constを変更した場合、利用側を再コンパイルしないと新しい値を参照しない場合があります。constが必ずStack上の領域を使用するという意味ではなく、格納形式はコンパイルや実行時表現に依存します。

## readonly：初期化後の再代入を制限する

readonlyフィールドはフィールド初期化子、または属する型のコンストラクタ（static readonlyならstaticコンストラクタ）で代入できます。StartやUpdateから再代入することはできません。readonly参照の場合、初期化後に別オブジェクトへ変更できませんが、参照先の可変な状態は変更可能です。

```csharp
using System.Collections.Generic;
using UnityEngine;

public class MotionConfig
{
    public const float PI = 3.14159f;
    public readonly float Speed;

    public MotionConfig(float speed)
    {
        Speed = speed;   // Constructor assignment is allowed.
    }
}

public class Example : MonoBehaviour
{
    [SerializeField] private float configuredSpeed = 5f;
    private readonly List<int> values = new List<int>();
    private MotionConfig config;

    void Awake()
    {
        config = new MotionConfig(configuredSpeed);
        values.Add(10);  // Readonly reference, mutable List contents.
        Debug.Log(config.Speed);
        // config.Speed = 10f;  // Compile-time error.
        // values = new List<int>();  // Compile-time error.
    }
}
```

通常のC#クラスMotionConfigがコンストラクタで実行時の値を受け取り、readonlyなSpeedを公開します。MonoBehaviour側はAwakeでInspector設定可能な値からMotionConfigを作ります。AwakeやStartでreadonlyフィールドへ直接代入したり、Unityオブジェクトを使った独自コンストラクタ初期化を行ったりしないようにします。

## 用途に応じて選ぶ

安定したコンパイル時の定数はconst、構築時に決まる値はreadonly、Inspectorで変更する設計データはprivateのSerializeFieldを使います。コレクション自体を不変にしたい場合は参照をreadonlyにするだけでなく、不変のデータ表現や読み取り専用Viewを選びます。
