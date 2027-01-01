---
layout: single
lang: ja
locale: ja-JP
title: "Unityでランダム座標への生成と既存GameObjectの位置変更を行う"
excerpt: "BoxColliderで範囲を定義し、二つのUIボタンと生成済みオブジェクトのListで位置を管理します。"
description: "BoxColliderで範囲を定義し、二つのUIボタンと生成済みオブジェクトのListで位置を管理します。"
permalink: /ja/unity-code/unity-random-pos/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-04-16
last_modified_at: 2027-01-01
---

## 配置範囲を定義する

ランダム配置は装飾、ゲーム内マーカー、自動生成シーンなどで使えます。領域を指定し、座標をランダムに求め、Prefabを生成するか既存オブジェクトを移動します。

領域を表すBoxCollider、Prefab、ランダム化ボタン、初期化ボタン、個数を用意します。別の生成フラグと実際の状態が不一致にならないよう、生成済みGameObjectのListを管理します。

## ローカル座標を正しくサンプリングする

BoxColliderのsize、centerはローカル空間の値です。各軸の範囲から座標を選び、TransformPointでワールド空間へ変換すると移動・回転・スケールが反映されます。次の例ではワールドyを固定せず、Boxの上面からサンプリングします。

```csharp
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class RandomPlacement : MonoBehaviour
{
    [SerializeField] GameObject prefab;
    [SerializeField] BoxCollider area;
    [SerializeField] Button randomButton, resetButton;
    [SerializeField] int count = 10;
    readonly List<GameObject> objects = new List<GameObject>();

    void OnEnable()
    {
        randomButton.onClick.AddListener(Place);
        resetButton.onClick.AddListener(ResetObjects);
    }
    void OnDisable()
    {
        randomButton.onClick.RemoveListener(Place);
        resetButton.onClick.RemoveListener(ResetObjects);
    }
    Vector3 RandomPosition()
    {
        Vector3 half = area.size * 0.5f;
        Vector3 local = area.center +
            new Vector3(Random.Range(-half.x, half.x), half.y,
                        Random.Range(-half.z, half.z));
        return area.transform.TransformPoint(local);
    }
    void Place()
    {
        if (objects.Count == 0)
        {
            for (int i = 0; i < count; i++)
                objects.Add(Instantiate(prefab, RandomPosition(),
                                        Quaternion.identity));
        }
        else
        {
            foreach (GameObject item in objects)
                if (item != null) item.transform.position = RandomPosition();
        }
    }
    void ResetObjects()
    {
        foreach (GameObject item in objects)
            if (item != null) Destroy(item);
        objects.Clear();
    }
}
```

コンポーネントを追加して領域、Prefab、ボタンを設定します。最初のクリックで生成し、以降は位置のみ変更します。初期化ボタンで破棄してListを空にします。実行中にcountを変える場合、次の配置前にリセットするか明示的な要素数調整を実装します。

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/random_pos_005.mp4" type="video/mp4"></video>

初期化ボタンの動作例：

<video width="70%" controls preload="metadata"><source src="/assets/images/post/Unity/Unity/random_pos_006.mp4" type="video/mp4"></video>

## 配置の確認

サンプリングするのは基準点の位置であり、オブジェクトの形状全体が範囲内に収まる保証はありません。全体を収める、重なりを避ける場合はBoundsや衝突確認、有限回数の再試行を組み込みます。再現性あるテストではゲーム内で共有するRandom状態に依存せず、専用のSeedや固定テスト値を使用します。原点から離れた回転・拡縮済みの領域でも試しましょう。
