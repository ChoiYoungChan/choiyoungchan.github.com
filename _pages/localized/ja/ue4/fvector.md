---
layout: single
lang: ja
locale: ja-JP
title: "Unreal Engine FVector：ベクトル演算、方向と安全な正規化"
excerpt: "UE4の位置、変位、長さ、内積・外積、移動方向の正規化を理解します。"
description: "UE4の位置、変位、長さ、内積・外積、移動方向の正規化を理解します。"
permalink: /ja/ue4/fvector/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-10-13
last_modified_at: 2027-01-01
---

## FVectorとは
FVectorは空間上の三成分X、Y、Zを表します。文脈によって原点からの位置、変位、方向、速度、加速度、力を意味します。UE4では一般にfloat成分ですが、UE5のLarge World Coordinatesでは倍精度型が導入されているためエンジンバージョンごとの型を確認します。

FVector(1, 0, 0)の長さは1で、正のX方向を向きます。Unrealのワールド方位はZ-upの左手座標系です。

## 演算
- 加算：(1,2,3) + (4,5,6) = (5,7,9)。
- 減算：(4,5,6) − (1,2,3) = (3,3,3)で、後者から前者への変位です。
- スカラー倍：2 × (1,2,3) = (2,4,6)。正の係数なら方向は変わりません。
- 長さ：sqrt(X² + Y² + Z²)をSize()で計算します。距離比較だけならSizeSquared()で平方根を省略できます。
- 内積：A·B = |A||B|cos θ。向きの判定に便利で、正規化済みなら−1から1になります。
- 外積：FVector::CrossProduct(A,B)は両方に垂直なベクトルを返します。方向は演算順に依存します。
- 正規化：長さで割って単位ベクトルにします。長さがほぼゼロの場合を処理します。

## コード例
~~~cpp
FVector Location(100.0f, 200.0f, 300.0f);
float Size = Location.Size();  // UE4では約374.166
FVector Direction = Location.GetSafeNormal();

FVector A(1.0f, 0.0f, 0.0f);
FVector B(0.0f, 1.0f, 0.0f);
FVector C = A + B;             // (1, 1, 0)
float Dot = FVector::DotProduct(A, B); // 0
FVector Cross = FVector::CrossProduct(A, B); // (0, 0, 1)
~~~

Normalize()は元の値を変更し、成功可否を返します。GetSafeNormal()は安全に正規化したコピーを返し、既定では微小ベクトルにゼロを返します。元の位置が必要であればLocationを直接正規化しません。

## 活用
- 位置：オブジェクトの空間座標
- 方向：移動や向き
- 速度・加速度：物理的な移動状態
- 力：力の向きと大きさ
- 衝突：距離比較や幾何クエリ

例：

~~~cpp
const FVector ToTarget = TargetLocation - GetActorLocation();
const FVector MoveDirection = ToTarget.GetSafeNormal();
const float Facing = FVector::DotProduct(
    GetActorForwardVector(), MoveDirection);
~~~

MoveDirectionが非ゼロで双方が正規化済みなら、Facingが正の場合はおおむね前方に対象が存在します。ただし視線が通っていることは意味しません。遮蔽物はTraceなどで検証します。

範囲判定ではToTarget.SizeSquared()とRange * Rangeを比較できます。ワールド座標とローカル座標、単位（Unrealの既定距離単位はセンチメートル）を明示すると方向・位置の混同や性能問題を防げます。
