---
layout: single
lang: ja
locale: ja-JP
title: "UnityでVR・AR・XRを構築する：プラグイン設定と実機ビルド"
excerpt: "XR Plugin Management・OpenXR・AR Foundation・入力設定とオブジェクト配置例を説明します。"
description: "XR Plugin Management・OpenXR・AR Foundation・入力設定とオブジェクト配置例を説明します。"
permalink: /ja/unity/vrarxr/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-12-12
last_modified_at: 2027-01-01
---

## VR・AR・MR

XR（Extended Reality）はVR（仮想現実）、AR（拡張現実）、MR（複合現実）を含む概念です。VRは仮想環境への没入、ARは現実空間への仮想要素の重ね合わせ、MRは現実と仮想要素の相互作用を重視します。

![XR体験の比較図](https://github.com/user-attachments/assets/fa4cf017-884b-4420-81bc-d7aaa9e4b659)

出典：元記事の記載に基づきInteraction Design Foundation。

## 開発環境の設定

対象ヘッドセットやスマートフォンが対応するUnity版とXRパッケージを選びます。元の手順はUnity 2021以降を対象としていました。Window > Package ManagerからXR Plugin Managementを導入します。対象に合わせ、Oculus XR PluginまたはOpenXR、AndroidではARCore XR Plugin、iOSではARKit XR Pluginを導入します。

![XR Plugin Managementの設定](https://github.com/user-attachments/assets/d7fc52ba-1806-49f2-b72b-d2c5a41a3cfe)

出典：[Unity XR Plugin Management資料（2022.3）](https://docs.unity3d.com/kr/2022.3/Manual/xr-plugin-management.html)

## VRの設定

1. Edit > Project Settings > XR Plugin Managementで対象プラットフォームのProviderを有効化します。
2. インタラクション用にXR Interaction Toolkitを導入し、対応するXR Origin（旧版ではXR Rig）を追加します。
3. Controller、Input Actions、Input Systemを設定します。OpenXRでは実機に対応するInteraction Profileを選択します。

Quest系のスタンドアロン端末ならAndroidを選択し、対応Providerと必要な開発用アクセスを設定してビルド・インストールします。PC VRは通常異なるプラットフォーム構成です。追跡と入力を実機で確認します。

## ARの設定

AR Foundationと対象Providerを導入し、XR Plugin Managementで有効化します。AR SessionとAR Cameraを備えたXR Originを追加します。ARPlaneManager、ARRaycastManager、必要に応じてARAnchorManagerを利用してコンテンツを配置します。

![AR Foundationのセットアップ例](https://github.com/user-attachments/assets/9a44328f-681d-4708-a8fd-e1bd554f3402)

出典：[Unity LearnのAR Foundation設定](https://learn.unity.com/tutorial/setting-up-ar-foundation#)

AndroidではARCoreを有効にし、適切なカメラ権限設定でビルドします。iOSではARKitとCamera Usage Descriptionを設定します。AR機能は端末・OSの対応状況に依存します。

## VRでオブジェクトを配置する例

```csharp
using UnityEngine;
using UnityEngine.XR;

public class VRObjectSpawner : MonoBehaviour
{
    [SerializeField] GameObject prefab;
    [SerializeField] XRNode hand = XRNode.RightHand;
    bool previous;

    void Update()
    {
        InputDevice device = InputDevices.GetDeviceAtXRNode(hand);
        bool pressed = device.TryGetFeatureValue(CommonUsages.triggerButton,
                                                 out bool value) && value;
        if (pressed && !previous && prefab != null)
            Instantiate(prefab, transform.position + transform.forward * 2,
                        Quaternion.identity);
        previous = pressed;
    }
}
```

Unity XRのInput Device APIを使った例で、XR Interaction ToolkitのActionベース入力とは別の方法です。押した瞬間だけ生成し、トリガーを押し続ける間に毎フレーム生成される問題を防ぎます。

## ARでオブジェクトを配置する例

```csharp
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR.ARFoundation;
using UnityEngine.XR.ARSubsystems;

[RequireComponent(typeof(ARRaycastManager))]
public class ARObjectSpawner : MonoBehaviour
{
    [SerializeField] GameObject prefab;
    ARRaycastManager raycastManager;
    readonly List<ARRaycastHit> hits = new List<ARRaycastHit>();

    void Awake() => raycastManager = GetComponent<ARRaycastManager>();
    void Update()
    {
        if (Input.touchCount == 0 || Input.GetTouch(0).phase != TouchPhase.Began
            || prefab == null) return;

        if (raycastManager.Raycast(Input.GetTouch(0).position, hits,
                                   TrackableType.PlaneWithinPolygon))
            Instantiate(prefab, hits[0].pose.position, hits[0].pose.rotation);
    }
}
```

旧Inputのタッチイベントと正常なAR Session、検出済み平面を前提とします。新Input Systemのみを使う場合は対応Input Actionsに置き換えます。実環境に対して安定して固定したい場合は、導入済みAR Foundation版に合う方法でAR Anchorを追加します。操作のたびに無制限にオブジェクトが増えないようにも注意します。

## 実機検証

トラッキング起動、コントローラー操作、権限拒否、非対応端末、Pause/Resumeを確認します。VRではヘッドセット上のフレームレート、描画解像度、遅延を測ります。ARでは実際の照明下で平面検出、配置方向、トラッキング安定性を確認します。
