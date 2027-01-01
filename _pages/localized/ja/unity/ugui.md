---
layout: single
lang: ja
locale: ja-JP
title: "Unity uGUI入門：Canvas・RectTransform・レイアウト・描画順"
excerpt: "Canvas、Canvas Scaler、アンカー、ピボット、階層を理解し、画面・ワールド空間UIを作成します。"
description: "Canvas、Canvas Scaler、アンカー、ピボット、階層を理解し、画面・ワールド空間UIを作成します。"
permalink: /ja/unity/ugui/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-06-20
last_modified_at: 2027-01-01
---

## uGUIとは

Unity UI（uGUI）はGameObjectベースで2D HUDや3D空間のUIを作るシステムです。Editorで変更結果を表示し、Layout Groupなどで配置を調整し、C#とイベントを接続できます。独自コンポーネントで機能を拡張することも可能です。

* RectTransform：親との関係で位置・サイズ・回転を制御します。
* Image：Spriteを表示。TextまたはTextMeshPro：文字を表示します。
* Button：EventSystem経由でクリックを処理します。
* Slider、Scrollbar：値を調整するUIです。ScrollbarはScrollRectと組み合わせることが一般的です。

## CanvasとRectTransform

Hierarchyの右クリックからUI > Canvasを作成できます。Canvasが存在しないシーンでUI要素を作ると自動作成されます。uGUI要素は適切なCanvas階層内に置きます。

![CanvasのInspector例](https://github.com/user-attachments/assets/69613d04-19df-4d4c-85c6-765a79e5196b)

通常のTransformとは異なり、RectTransformは矩形を定義します。

* **Anchor**：親矩形内の基準位置。Stretch設定で親の拡縮に追従できます。
* **Anchored Position**：アンカーの基準点から見たPivotの位置。
* **Pivot**：回転・拡縮の基準となる矩形内の正規化座標。変更すると変形結果にも影響します。

例えば右上にスコア表示を置くなら、画面中央からの固定ピクセル座標ではなく右上アンカーと対応するPivotを使うと解像度変更に強くなります。

## CanvasのRender Mode

![CanvasのRender Mode選択画面](https://github.com/user-attachments/assets/9e69eeb5-17e1-4537-b990-4dba8f01f7d3)

| Mode | 動作 |
|---|---|
| Screen Space - Overlay | 描画カメラなしでシーンの上にUIを表示し、画面サイズに追従 |
| Screen Space - Camera | 指定カメラとPlane Distanceに基づき、カメラ設定や遠近法の影響を受ける |
| World Space | 矩形サイズとTransformを3D空間で設定し、シーン内オブジェクトとして表示 |

HUDはOverlay、カメラ演出や構成に合わせる場合はCamera、ワールド内標識や吹き出しにはWorld Spaceが適しています。

## Canvas Scaler

![Canvas ScalerのInspector](https://github.com/user-attachments/assets/4478eaa3-8d0a-476b-a9b4-20a05fc4b3e3)

Canvas Scalerは配下のUI要素のサイズやピクセル密度を制御します。

* Constant Pixel Size：画面解像度に関係なく一定のピクセルサイズ。
* Scale With Screen Size：基準解像度から画面サイズに合わせて拡縮。Match Width or Heightを用途に合わせます。
* Constant Physical Size：DPI情報に基づき物理的な大きさを揃えます。DPI不明時は代替値を使います。

拡縮に加えてLayout GroupやAnchorも必要です。縦長、横長、超横長のGame Viewで検証します。

## UIの描画順

![UI階層と描画順を示す例](https://github.com/user-attachments/assets/615f4773-c3f1-4ca7-b745-456cd876c4e7)

同じCanvasでは一般的に後ろのSiblingが先に描画された要素の上に表示されます。ネストしたCanvasやSorting設定では異なる場合があります。Hierarchyのドラッグ、またはSetAsFirstSibling、SetAsLastSibling、SetSiblingIndexで順序を変更できます。

```csharp
using UnityEngine;
using UnityEngine.UI;

public class PanelOrder : MonoBehaviour
{
    [SerializeField] RectTransform panel;
    public void BringToFront() => panel.SetAsLastSibling();
    public void SendToBack() => panel.SetAsFirstSibling();
}
```

操作可能にするには適切なEventSystem、Input Module、Graphic Raycasterを設定します。ボタンが見えても反応しない場合、他のGraphicがRaycastを妨げていないか確認しましょう。

## 検証

対象解像度で表示、文字のはみ出し、セーフエリア、操作を確認します。負荷が大きい場合、無条件にCanvasを分割する前にProfilerでCanvasの再構築負荷を調べます。
