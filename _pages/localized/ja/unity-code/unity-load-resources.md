---
layout: single
lang: ja
locale: ja-JP
title: "Unityリソース読み込み総まとめ：Resources、AssetBundle、Addressables"
excerpt: "同期・非同期読み込み、Prefab生成、アセット寿命、JSON/XML/Text解析を比較します。"
description: "同期・非同期読み込み、Prefab生成、アセット寿命、JSON/XML/Text解析を比較します。"
permalink: /ja/unity-code/unity-load-resources/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-03-13
last_modified_at: 2027-01-01
---

## 1. Resourcesフォルダー
Resources.LoadはResourcesという名前のフォルダーからアセットを読み込みます。ない場合はProjectビューで作成します。パスはResourcesフォルダーからの相対パスで、拡張子を省略します。ファイルシステムの絶対パスではありません。配置を移動したら識別子を更新するか定数で管理します。

~~~csharp
// Assets/Resources/Prefabs/MyPrefab.prefab
GameObject prefab = Resources.Load<GameObject>("Prefabs/MyPrefab");
if (prefab != null)
    Instantiate(prefab);

// Assets/Resources/illust/stage/stage01.png (Sprite import)
string illustName = "stage01";
Sprite icon = Resources.Load<Sprite>("illust/stage/" + illustName);
Texture2D texture = Resources.Load<Texture2D>("Textures/MyTexture");
TextAsset textAsset = Resources.Load<TextAsset>("Text/MyTextFile");
Texture2D[] textures = Resources.LoadAll<Texture2D>("Textures");
~~~

ジェネリック型はインポートされた型と一致させます。SpriteはTexture Importerで適切な設定にします。任意アセットが存在しない場合のnullを処理します。

Resourcesアセットと含まれる依存物はシーンから直接参照しなくてもビルドに同梱されます。大量に格納するとビルドサイズや起動処理の負担が増えますが、すべてが自動的にメモリ常駐するわけではありません。動的に必要な小規模アセットに絞り、通常のPrefab・音声参照はシリアライズされた参照を利用できます。

## 2. AssetBundle
別途ビルドしたアセットのパッケージで、必要時に取得・読み込みできます。対象プラットフォームに対応するBundleを構築し、依存関係とバージョンを管理します。不要なBundleをロードしません。

~~~csharp
using System.IO;
using UnityEngine;

// Example method in a MonoBehaviour; local bundle built for this platform.
AssetBundle bundle = AssetBundle.LoadFromFile(
    Path.Combine(Application.persistentDataPath, "myassetbundle"));
if (bundle != null)
{
    Texture2D texture = bundle.LoadAsset<Texture2D>("MyTexture");
    // Keep or use the loaded texture as needed.
    bundle.Unload(false);
}
~~~

Unload(false)はBundle自体を解放し、読み込み済みアセットを保持します。Unload(true)は参照があっても読み込み済みオブジェクトを破棄し得ます。所有関係に応じて選び、Profilerでメモリを確認します。リモートBundleはメインスレッドで同期ダウンロードせず、対応する非同期通信を利用します。

## 3. Addressables
Addressablesパッケージを導入し、Texture2DをAddressableに設定してアドレスMyTexture（または実際の設定値）を指定します。カタログ、依存関係、ローカル・リモートグループを管理でき、構成に応じて内部でBundleを扱います。

~~~csharp
using UnityEngine;
using UnityEngine.AddressableAssets;
using UnityEngine.ResourceManagement.AsyncOperations;

public class AddressableTexture : MonoBehaviour
{
    private AsyncOperationHandle<Texture2D> handle;
    private bool requested;
    void Start()
    {
        handle = Addressables.LoadAssetAsync<Texture2D>("MyTexture");
        requested = true;
        handle.Completed += OnLoaded;
    }
    void OnLoaded(AsyncOperationHandle<Texture2D> op)
    {
        if (op.Status == AsyncOperationStatus.Succeeded)
            Debug.Log(op.Result.name);
        else Debug.LogError(op.OperationException);
    }
    void OnDestroy()
    {
        if (!requested || !handle.IsValid()) return;
        handle.Completed -= OnLoaded;
        Addressables.Release(handle);
    }
}
~~~

コンポーネントが存在する間はハンドルを維持し、破棄時に解放します。後続処理がアセットを使用するなら読み込み開始直後にReleaseしません。Addressables.InstantiateAsyncで生成したインスタンスは所有関係に従ってAddressables.ReleaseInstanceを使います。Resultにアクセスする前に成功可否を確認します。

## 4. Resourcesの非同期読み込み
大規模アセットの同期ロードはメインスレッドを止める可能性があります。Resources.LoadAsyncは読み込みを時間に分散できますが、完了時の処理はメインスレッドを消費する場合もあります。コルーチン（System.Collectionsをinclude）の例：

~~~csharp
IEnumerator LoadTexture()
{
    ResourceRequest request =
        Resources.LoadAsync<Texture2D>("Textures/MyTexture");
    yield return request;
    Texture2D texture = request.asset as Texture2D;
    if (texture == null) Debug.LogWarning("Missing texture");
}
~~~

request.completedコールバックからrequest.assetを確認する方法もあります。完了前にアクセスしません。

## 5. Prefabインスタンス生成
Object.Instantiateはアセット読み込み後にPrefabからGameObjectを生成します。最初の例はnull確認後に生成します。通常は同期処理のため、大量生成をフレームに分割するかプーリングを使います。一時的なインスタンスが不要ならDestroyします。基のアセットの解放とは別操作です。

## 6. Text、JSON、XMLの読み込み
TextAssetは文字列・バイト列を提供します。形式に適したパーサーを選び、欠落・形式不正を処理し、必須項目を検証します。XmlDocumentではDTD処理を禁止できます。JsonUtilityはUnityがシリアライズできるクラス・フィールドを対象とし、トップレベル配列などはラッパーが必要です。

~~~csharp
using System;
using System.IO;
using System.Xml;
using UnityEngine;

[Serializable]
public class MyData { public string name; public int count; }

// Inside a method:
TextAsset text = Resources.Load<TextAsset>("Text/MyTextFile");
if (text != null) Debug.Log(text.text);

TextAsset json = Resources.Load<TextAsset>("JSON/MyJsonFile");
if (json != null)
{
    try { MyData data = JsonUtility.FromJson<MyData>(json.text); }
    catch (ArgumentException e) { Debug.LogWarning(e.Message); }
}

TextAsset xml = Resources.Load<TextAsset>("XML/MyXmlFile");
if (xml != null)
{
    var doc = new XmlDocument { XmlResolver = null };
    var settings = new XmlReaderSettings { DtdProcessing = DtdProcessing.Prohibit };
    try
    {
        using (var r = XmlReader.Create(new StringReader(xml.text), settings))
            doc.Load(r);
    }
    catch (XmlException e) { Debug.LogWarning(e.Message); }
}
~~~

重い純粋データの解析はUnityオブジェクトAPIを呼ばない適切なバックグラウンド処理も検討し、結果の反映はメインスレッドで行います。非同期APIだけで停止がゼロになると思わずProfilerで読み込み・解析時間を測ります。

## 方法の選び方
| 方法 | 用途 |
| --- | --- |
| シリアライズ参照 | 既知のシーン・Prefab依存 |
| Resources | 少量の同梱動的アセット |
| AssetBundle | 独自パッケージ・寿命管理 |
| Addressables | カタログ・依存関係・配信管理 |
| TextAsset | 構造化・プレーンテキスト |

- [Resources.Load](https://docs.unity3d.com/ScriptReference/Resources.Load.html)
- [AssetBundle](https://docs.unity3d.com/ScriptReference/AssetBundle.html)
- [Addressables公式資料](https://docs.unity3d.com/Packages/com.unity.addressables@latest)
