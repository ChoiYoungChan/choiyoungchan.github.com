---
layout: single
lang: ja
locale: ja-JP
title: "Unity Image.SetNativeSizeで画像サイズを自動調整する"
excerpt: "InspectorやC#からSprite本来のサイズを設定し、Pixels Per Unit・レイアウトとの関係を理解します。"
description: "InspectorやC#からSprite本来のサイズを設定し、Pixels Per Unit・レイアウトとの関係を理解します。"
permalink: /ja/unity/set_native_size/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-11
last_modified_at: 2027-01-01
---

## Set Native Sizeとは

uGUIのImageは割り当てられたSpriteと異なるRectTransformサイズを持てるため、画像が引き伸ばされたり、アセットごとに手動調整が必要になったりします。Set Native SizeはSpriteの寸法とPixels Per Unitの変換に基づきUI矩形を調整します。実際の画面ピクセルはCanvas Scalerと表示解像度にも影響されます。

## Inspectorで使う

ImageコンポーネントのSource ImageにSpriteを割り当てます。

![InspectorでSpriteを設定する](https://user-images.githubusercontent.com/40765022/206886182-273403ab-7ede-40e4-a6a9-b68aca3574db.png)

Preserve Aspectの下などに表示されるSet Native Sizeをクリックします。

![Set Native Sizeボタン](https://user-images.githubusercontent.com/40765022/206886184-acfebbed-c42e-4281-b53b-87f886239b0a.png)

RectTransformがSprite本来のサイズに調整されます。

![ネイティブサイズへ調整した結果](https://user-images.githubusercontent.com/40765022/206886186-ba7f8c16-1edc-4b48-a22b-e6dd377d60ad.png)

## C#で設定する

```csharp
using UnityEngine;
using UnityEngine.UI;

public class NativeSizeSample : MonoBehaviour
{
    [SerializeField] Image image;
    public void ApplySprite(Sprite sprite)
    {
        image.sprite = sprite;
        if (sprite != null) image.SetNativeSize();
    }
    void Start()
    {
        if (image.sprite != null) image.SetNativeSize();
    }
}
```

新しいSpriteを設定した後にSetNativeSizeを呼び出し、毎フレームのUpdateでは実行しないようにします。Layout GroupやContent Size Fitter配下の場合はレイアウト側が再度サイズを制御することがあるため、その条件を確認します。

## 用途の違い

* Set Native Size：矩形そのものを変更する。
* Preserve Aspect：現在の矩形内で画像の縦横比を保持する。
* Layout Group、Layout Element、Canvas Scaler：別の階層でレスポンシブな配置や拡縮を制御する。

例えばアイコンを横一列に並べるなら、ばらばらのSpriteサイズに合わせるより、共通サイズの矩形内で縦横比を保持する方が適切な場合があります。異なる解像度とPixels Per UnitのSpriteで確認します。
