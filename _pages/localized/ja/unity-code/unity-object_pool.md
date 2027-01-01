---
layout: single
lang: ja
locale: ja-JP
title: "UnityのObject Pool：Queueによる自作とUnityEngine.Pool"
excerpt: "GameObjectの生成・破棄を繰り返さず再利用し、状態初期化と二重返却を管理します。"
description: "GameObjectの生成・破棄を繰り返さず再利用し、状態初期化と二重返却を管理します。"
permalink: /ja/unity-code/unity-object_pool/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-08-13
last_modified_at: 2027-01-01
---

## Object Poolを使う理由

GameObjectを高頻度で生成・破棄すると、CPU初期化、管理・非管理メモリ割り当て、フレーム時間のスパイクが発生する場合があります。Object Poolではオブジェクトを再利用できる状態で保持し、貸し出して不要になったら返却します。メモリリークが自動的に解消するわけではなく、割り当ての反復そのものがリークという意味でもありません。Pool自体がメモリを保持するため容量設計が重要です。

繰り返し使う視覚効果、シーンマーカー、寿命の短いオブジェクトなどで利用します。実測で有効ならロード中に事前生成します。

## 1. Queueで自作する

生成→非アクティブ保持→貸出→初期化・有効化→使用→非アクティブ化・返却という流れです。全て貸出中ならPrefabから追加生成します。次の例は利用可能Queueに加えて貸出中の集合を管理します。

```csharp
using System.Collections.Generic;
using UnityEngine;

public class MarkerQueuePool : MonoBehaviour
{
    [SerializeField] GameObject prefab;
    [SerializeField] int initialCount = 10;
    readonly Queue<GameObject> available = new Queue<GameObject>();
    readonly HashSet<GameObject> rented = new HashSet<GameObject>();

    void Awake()
    {
        for (int i = 0; i < initialCount; i++)
            available.Enqueue(CreateObject());
    }
    GameObject CreateObject()
    {
        var item = Instantiate(prefab, transform);
        item.SetActive(false);
        return item;
    }
    public GameObject GetObject(Vector3 position)
    {
        var item = available.Count > 0 ? available.Dequeue() : CreateObject();
        rented.Add(item);
        item.transform.SetParent(null);
        item.transform.position = position;
        item.SetActive(true);
        return item;
    }
    public void ReturnObject(GameObject item)
    {
        if (item == null || !rented.Remove(item)) return;
        item.SetActive(false);
        item.transform.SetParent(transform);
        available.Enqueue(item);
    }
}
```

MarkerQueuePoolを追加しPrefabと初期数を設定します。GetObjectはQueueが空の場合のみ追加生成し、ReturnObjectは二重返却や他Pool由来のオブジェクトを拒否します。実際の運用では保持容量を制限し、Poolやシーン終了時に貸出中オブジェクトも整理します。

## 2. Unity公式のObjectPool

対応するUnity版ではUnityEngine.PoolのIObjectPool<T>、ObjectPool<T>を使用できます。生成、取得、返却、破棄のコールバックを指定します。defaultCapacityは内部コレクションの初期容量であり、その数のオブジェクトを自動生成することではありません。maxSizeは保持する非アクティブオブジェクト数の上限で、同時に有効にできる総数を直接制限しません。

```csharp
using UnityEngine;
using UnityEngine.Pool;

public class MarkerSpawner : MonoBehaviour
{
    [SerializeField] Marker markerPrefab;
    IObjectPool<Marker> pool;

    void Awake()
    {
        pool = new ObjectPool<Marker>(
            CreateMarker, OnGet, OnRelease, OnDestroyItem,
            collectionCheck: true, defaultCapacity: 10, maxSize: 20);
    }
    Marker CreateMarker()
    {
        var item = Instantiate(markerPrefab);
        item.gameObject.SetActive(false);
        item.SetPool(pool);
        return item;
    }
    void OnGet(Marker item)
    {
        item.transform.position = transform.position;
        item.Prepare();
        item.gameObject.SetActive(true);
    }
    void OnRelease(Marker item) => item.gameObject.SetActive(false);
    void OnDestroyItem(Marker item) => Destroy(item.gameObject);
    void Update()
    {
        if (Input.GetKeyDown(KeyCode.Space)) pool.Get();
    }
    void OnDestroy() => pool?.Clear();
}
```

貸し出されたオブジェクトは返却先を保持します。カメラ条件によって意図しないタイミングで発生し得るOnBecameInvisibleではなく、ここでは寿命が明確な表示マーカーを例にします。

```csharp
using UnityEngine;
using UnityEngine.Pool;

public class Marker : MonoBehaviour
{
    [SerializeField] Vector3 speed = Vector3.up;
    [SerializeField] float lifetime = 2f;
    IObjectPool<Marker> pool;
    float timeLeft;
    bool rented;

    public void SetPool(IObjectPool<Marker> owner) => pool = owner;
    public void Prepare() { timeLeft = lifetime; rented = true; }
    void Update()
    {
        transform.position += speed * Time.deltaTime;
        timeLeft -= Time.deltaTime;
        if (timeLeft <= 0f) Return();
    }
    void Return()
    {
        if (!rented) return;
        rented = false;
        pool?.Release(this);
    }
}
```

テスト入力は旧Input ManagerのSpaceキーです。新Input Systemのみを使う場合は対応する入力Actionからpool.Get()を呼びます。

## 再利用時に状態を初期化

有効化前に位置、速度、Animation、タイマー、演出状態、一時的購読など必要な状態をリセットします。返却時は非アクティブ化し次回へ持ち越すべきでない状態を解除します。二重返却を防ぎ、Pool終了後に破棄済みPoolへ返却されないよう所有関係と終了処理を管理します。

## 検証

Spaceを繰り返し押してオブジェクト数と返却を観察し、ProfilerでInstantiate/Destroy、GC割り当て、フレーム時間のピークを比較します。保持最大数を超える場合やシーン終了時も試します。初期数・最大数は実際の負荷から決定しましょう。
