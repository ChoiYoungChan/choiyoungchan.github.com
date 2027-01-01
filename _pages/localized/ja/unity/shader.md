---
layout: single
lang: ja
locale: ja-JP
title: "Unityシェーダー入門：Surface Shader・HLSL・Shader Graph"
excerpt: "シェーダーステージとSurface Shaderを理解し、Material経由でGameObjectへ適用します。"
description: "シェーダーステージとSurface Shaderを理解し、Material経由でGameObjectへ適用します。"
permalink: /ja/unity/shader/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-12-17
last_modified_at: 2027-01-01
---

## シェーダーとは

シェーダーは描画パイプラインで用いられ、一般的にGPU上で実行されるプログラムです。Vertex Shaderは頂点位置や属性を変換し、Fragment Shaderは補間されたデータなどからフラグメントの色を求めます。ラスタライズ、Depth Test、Blendなどを経て最終画面のピクセルが決まります。

色、テクスチャ、照明、水面や歪みなどの特殊効果を制御できます。

## シェーダー作成方式の選択

* **Surface Shader：** Built-in Render Pipeline向けUnityの高水準機能。表面の属性からライティングやPassの一部を生成します。URPやHDRPでそのまま動作するものではありません。
* **Vertex/Fragment Shader：** ShaderLab/HLSLでステージを記述し細かく制御します。Passやパイプラインへの適合を明示する必要があります。
* **Shader Graph：** 対応パイプラインで利用するノードベースの作成方法。処理を可視化し、全ステージを手動コード化せず演出を構成できます。

## ShaderLabの構造

Projectウィンドウの右クリックからCreate > Shaderを選択し、使用中のパイプラインに対応するテンプレートを選びます。ShaderLabではProperties、SubShader、Passと描画ステートを定義し、Pass内のコードには一般的にHLSLを使います。

```shaderlab
Shader "YourShaderName"
{
    Properties { /* material parameters */ }
    SubShader
    {
        Pass { /* vertex and fragment programs, render state */ }
    }
}
```

## Built-inのSurface Shader例

```hlsl
Shader "Custom/SimpleSurfaceShader"
{
    Properties { _Color ("Color", Color) = (1,1,1,1) }
    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        CGPROGRAM
        #pragma surface surf Lambert
        struct Input { float3 worldPos; };
        fixed4 _Color;
        void surf (Input IN, inout SurfaceOutput o)
        {
            o.Albedo = _Color.rgb;
            o.Alpha = _Color.a;
        }
        ENDCG
    }
    FallBack "Diffuse"
}
```

Lambertライティングを用いて拡散色を計算し、Opaque RenderTypeを指定した例です。Alphaを代入しても透明描画の設定にはなっていません。URPではBuilt-inの例を無変更で使わず、Shader Graphや対応するURP HLSL Passで記述します。

## Materialの作成と適用

1. ProjectウィンドウでCreate > Materialを選びます。
2. Built-inプロジェクトのInspectorでShader欄からCustom/SimpleSurfaceShaderを選択します。
3. Colorプロパティを変更し、Mesh RendererへMaterialをドラッグします。
4. ライトを配置し、対象を動かして色やライティングの変化を確認します。

マゼンタ表示ならConsoleのシェーダーコンパイルエラーやパイプラインの互換性を確認します。Frame DebuggerでPassの動作、Profilerで演出の負荷を確認します。特にモバイル向けでは実機検証が重要です。Unity公式資料、Asset Store、開発コミュニティなども対応サンプルの参考になります。
