---
layout: single
lang: ja
locale: ja-JP
title: "UnityのNullReferenceException：主な原因・調査・再発防止"
excerpt: "初期化・シーン移行・コールバック・Unityコンポーネントのnull参照をC#の具体例で調べます。"
description: "初期化・シーン移行・コールバック・Unityコンポーネントのnull参照をC#の具体例で調べます。"
permalink: /ja/unity-error-respond/nullreferenceexception-error/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-02-17
last_modified_at: 2027-01-01
---

## NullReferenceExceptionとは

nullの参照を通じてインスタンスメンバーにアクセスすると発生します。主な原因は初期化漏れ、予期しないnull戻り値、シーン変更後の無効な参照、コンポーネント検索の失敗です。すべての変数にnullチェックを増やすより、スタックトレースに表示される実際の失敗箇所から調べましょう。

## 初期化漏れ

C#では代入されていないローカル変数の利用はコンパイルエラーになります。実行時のnull参照を再現したい場合は、明示的にnullを代入するとわかりやすくなります。

```csharp
MyClass myObject = null;
myObject.MyMethod(); // NullReferenceException

// 通常のC#クラスならインスタンスを生成する
MyClass initialized = new MyClass();
initialized.MyMethod();
```

ただしUnityのMonoBehaviourコンポーネントはnewで作らず、AddComponent、GetComponent、Instantiate、Inspectorのシリアライズ済み参照などで取得します。

## null戻り値と検索失敗

```csharp
string FindName(int id)
{
    return id == 1 ? "Alice" : null;
}

string name = FindName(123);
if (name != null)
{
    Debug.Log(name.Length);
}
```

FindやGetComponentも同様です。ただし必須依存関係であれば黙って処理をスキップするのではなく、何が不足しているか明示します。

```csharp
[RequireComponent(typeof(Rigidbody))]
public class Movement : MonoBehaviour
{
    private Rigidbody rb;

    void Awake()
    {
        if (!TryGetComponent(out rb))
        {
            Debug.LogError("Missing Rigidbody", this);
            enabled = false;
        }
    }
}
```

## イベント、コールバック、ライフサイクル

イベントを配信するオブジェクトの方が購読者より長く生存する場合があります。シーン移行後も購読が残ると、破棄済みのUnityオブジェクトや依存関係を使うコールバックが実行されることがあります。

```csharp
void OnEnable() => publisher.Changed += Refresh;
void OnDisable() => publisher.Changed -= Refresh;
```

上記は購読期間中にpublisherが有効である前提です。配信元が変わるなら、実際に購読したインスタンスを保持して解除します。UnityEngine.Objectは破棄されたオブジェクトのnull判定が特殊なので、Unityの等値比較を使う点にも注意します。

リフレクションではGetMethodやGetFieldが存在しないメンバーに対してnullを返すことがあります。取得したメタデータと対象インスタンスを確認してから実行します。

## 発生しやすい場面

* シーン移行：前のシーンのオブジェクト参照が無効になる。
* Instantiate直後：他コンポーネントが参照する時点で初期化が終わっていない。
* Singleton：Instanceが未作成、または破棄された。異なるAwake間の実行順に依存しない。
* コールバック：UIイベント、非同期処理の継続、他スクリプトが古い依存関係を利用する。

## 調査と再発防止

1. スタックトレースから実際に例外が発生した行を特定します。
2. ブレークポイントを設置し、式の各部分を確認します。a.b.cであればaやbがnullかもしれません。
3. 実際のシーンとPrefabのInspector参照・オーバーライドを確認します。
4. nullが許容される値なのか、本来成立すべき条件を破っているのか判断します。
5. 参照不足、初期化順、シーン破棄などの再現テストを追加し、コードレビューとデバッガーで検証します。

必須参照をnullチェックで隠すと、機能停止が見えなくなることがあります。所有関係や初期化を先に直しましょう。
