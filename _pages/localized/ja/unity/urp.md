---
layout: single
lang: ja
locale: ja-JP
title: "Unity URP解説：レンダーパイプライン・画質設定・Unlitシェーダー"
excerpt: "URP Asset、Forward/Deferred、Renderer Featureと最小HLSLシェーダーを理解します。"
description: "URP Asset、Forward/Deferred、Renderer Featureと最小HLSLシェーダーを理解します。"
permalink: /ja/unity/urp/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-12-14
last_modified_at: 2027-01-01
---

## URPとは

Universal Render PipelineはScriptable Render Pipeline（SRP）の一種で、複数プラットフォームに応じた構成を実現します。アセット、描画設定、シェーダーを組み合わせてモバイル、PC、コンソールに適した画質と性能を調整できます。ただし同じツールで全端末の性能・画質が一律になるわけではなく、要件とハードウェアに合わせたQuality設定が必要です。

Shader Graph、Post-processing、Renderer Featureを利用でき、C#で描画拡張、ShaderLab/HLSLでシェーダーを記述できます。

## URP Assetの設定

互換性のあるURP Assetを作成しGraphics Settingsへ割り当てます。Quality設定が上書きする場合もあります。

| 設定 | 効果 |
|---|---|
| Render Scale | 内部解像度。0.8などにするとピクセル処理が減る可能性があるが細部も減る |
| MSAA | 対応構成で形状境界のジャギーを抑える。GPU・メモリコストを伴う |
| Shadow設定 | 解像度、距離、Cascadeと性能の調整 |
| Post-processing | Bloom、Color Gradingなどの追加演出に負荷がかかる |

利用可能な設定はURP版やRendererによって異なります。

## ForwardとDeferred

Forward Renderingはオブジェクト描画時にライティングを処理し、比較的単純なシーンやリソースの限られた端末に適する場合があります。Deferredは表面情報をバッファへ保存してライティングを後で計算します。多数のライトを使うシーンに有利な場合がありますが、帯域や対応プラットフォームの制約があります。URP版によってはForward+も利用できます。高画質なら常にDeferredが優れているとは限らないので対象端末で比較します。

![URP描画設定の例](https://github.com/user-attachments/assets/ea0cf65f-c711-4c92-bca8-9a4cd5f57ad2)

## 描画の流れ

1. Pipeline AssetとURP対応Material・Shaderを設定します。Built-in Standard Shaderはパイプライン変更だけでなく移行が必要です。
2. Shader GraphまたはShaderLab/HLSLでシェーダーを作成します。C#はRender Pass拡張やパイプラインのスクリプトに使い、シェーダー本体の言語とは区別します。
3. リアルタイムとベイク済みライティングを組み合わせます。Screen Space Ambient Occlusionは対応するURP版のRenderer Featureで提供される場合があります。
4. VolumeでBloom、Depth of Field、VignetteなどのPost-processingを設定し、最終フレームを描画します。

![URPの描画と視覚効果の概要](https://github.com/user-attachments/assets/769637f0-602e-4efb-833f-ee244920f192)

## 最小のURPシェーダー

次のコードを.shaderアセットとして保存します。Object Spaceの位置を同次クリップ空間へ変換し、マテリアルの一定色を返します。Unlitの例なので影、法線、物理ベースライティングは計算しません。

```hlsl
Shader "Custom/URPBasicShader"
{
    Properties { _BaseColor("Base Color", Color) = (1,1,1,1) }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        Pass
        {
            Tags { "LightMode" = "SRPDefaultUnlit" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct Attributes { float4 positionOS : POSITION; };
            struct Varyings { float4 positionCS : SV_POSITION; };
            CBUFFER_START(UnityPerMaterial)
            float4 _BaseColor;
            CBUFFER_END
            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                OUT.positionCS = TransformObjectToHClip(IN.positionOS.xyz);
                return OUT;
            }
            half4 frag(Varyings IN) : SV_Target { return _BaseColor; }
            ENDHLSL
        }
    }
}
```

Materialを作成しCustom/URPBasicShaderを選択してURPシーン内のMeshへ適用します。Base Colorを変更しプロパティを確認します。Frame DebuggerでPassを調べ、テクスチャやライティングを追加する際は対象ビルドで性能を測定しましょう。
