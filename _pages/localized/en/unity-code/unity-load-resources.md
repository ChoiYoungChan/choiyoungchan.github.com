---
layout: single
lang: en
locale: en-US
title: "Unity asset loading: Resources, AssetBundles and Addressables"
excerpt: "Compare synchronous and asynchronous loading, prefabs, asset lifetimes and JSON/XML/text parsing in Unity."
description: "Compare synchronous and asynchronous loading, prefabs, asset lifetimes and JSON/XML/text parsing in Unity."
permalink: /en/unity-code/unity-load-resources/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-03-13
last_modified_at: 2027-01-01
---

## 1. Resources folder
Unity's Resources.Load API loads assets from folders named Resources. Create one in the Project view if absent. Paths are relative to a Resources folder and omit the extension; they are not absolute filesystem paths. When asset folders move, update the identifiers or keep them in constants.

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

The generic type must match the imported asset. For Sprite, set the texture import type appropriately. Check for null when an optional asset is missing.

Resources assets and their included dependencies are packaged in builds even if a scene does not reference them directly. A large Resources set increases build size and can increase startup work; not every asset is automatically resident in memory. Keep the folder limited to genuinely dynamic or small resources. Ordinary serialized prefab and audio references often need no Resources folder.

## 2. AssetBundles
A bundle is separately built packaged asset data, optionally downloaded and loaded when needed. Assign/build bundles for the intended target platform, manage dependencies and versions, and avoid loading unused bundles.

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

Unload(false) releases bundle data but retains already loaded asset instances; Unload(true) can destroy loaded objects even while referenced. Choose based on ownership and reuse, and check memory with the Profiler. For remote bundles use Unity's asynchronous network loading facilities rather than synchronously downloading on the main thread.

## 3. Addressables
Install the Addressables package, mark the Texture2D addressable and set its address to MyTexture (or the configured address). The system provides catalog, dependency and local/remote group management. It uses bundles under the hood when configured that way.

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

This component retains its load handle while alive and releases it on destruction. Never release immediately after starting a load if downstream consumers need the asset. If instantiating with Addressables.InstantiateAsync, pair ownership with Addressables.ReleaseInstance. Check failed operations before using Result.

## 4. Asynchronous Resources loading
Synchronous loading of large assets can stall the main thread. Resources.LoadAsync can distribute the operation over time, but completion or integration may still incur main-thread work. In a coroutine (include System.Collections):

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

A completed callback and checking request.asset is another option. Do not access the asset before the operation finishes.

## 5. Instantiate prefab instances
After asset loading, Object.Instantiate creates a GameObject instance from the prefab. The first example checks for null before cloning. Instantiation is generally synchronous: for large batches spread work across frames or use pooling. Destroy a temporary instance when it is no longer needed. This is different from releasing the underlying asset.

## 6. Read text, JSON and XML
TextAsset exposes text and byte payloads. Choose parsing based on format, check missing assets, handle malformed input, and validate required fields after parsing. XmlDocument can prohibit DTD processing. JsonUtility supports Unity-serializable classes and fields, with limitations such as top-level arrays requiring a wrapper.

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

Heavy pure-data processing can use appropriate background execution if it does not call Unity object APIs; integrate results on the main thread. Profile loading and parse times rather than assuming asynchronous APIs eliminate every stall.

## Choosing a method
| Mechanism | Common use |
| --- | --- |
| Serialized reference | Known scene or prefab dependencies |
| Resources | Small built-in dynamic assets |
| AssetBundle | Explicit custom packaging and lifecycle |
| Addressables | Managed catalog, dependencies and local/remote delivery |
| TextAsset | Imported structured or plain-text data |

- [Resources.Load](https://docs.unity3d.com/ScriptReference/Resources.Load.html)
- [AssetBundle](https://docs.unity3d.com/ScriptReference/AssetBundle.html)
- [Addressables documentation](https://docs.unity3d.com/Packages/com.unity.addressables@latest)
