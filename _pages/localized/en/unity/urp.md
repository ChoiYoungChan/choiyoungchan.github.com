---
layout: single
lang: en
locale: en-US
title: "Unity URP explained: render pipeline, quality settings and an unlit shader"
excerpt: "Understand URP assets, Forward/Deferred rendering, Renderer Features and a minimal HLSL shader."
description: "Understand URP assets, Forward/Deferred rendering, Renderer Features and a minimal HLSL shader."
permalink: /en/unity/urp/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-12-14
last_modified_at: 2027-01-01
---

## What is URP?

The Universal Render Pipeline is a Scriptable Render Pipeline (SRP) designed to scale across platforms. Its assets, rendering configuration and shader ecosystem let you tailor graphics features for mobile, desktop and console. Consistent tools do not mean identical performance or visual quality everywhere; select quality levels according to hardware and project goals.

URP supports Shader Graph, post-processing and renderer features, with custom rendering extensions in C# and shaders written in ShaderLab/HLSL.

## Configure a URP asset

Create a compatible URP Asset and assign it in Graphics Settings; Quality settings may override it. Configure parameters according to visual requirements.

| Setting | Effect |
|---|---|
| Render Scale | Internal rendering resolution; 0.8 can reduce pixel work but lowers image detail |
| MSAA | Reduces geometry-edge aliasing where supported, with GPU/memory costs |
| Shadow settings | Trade resolution/distance/cascades against performance |
| Post-processing | Bloom, color grading and other effects consume resources |

The supported settings differ by URP release and renderer.

## Forward versus Deferred

Forward rendering evaluates lighting during object rendering and can suit simpler scenes or constrained devices. Deferred rendering first stores surface attributes and then computes lighting from those buffers; it may suit lighting-heavy scenes but consumes bandwidth and has platform/feature constraints. Some URP releases also offer Forward+. Benchmark the chosen approach rather than assuming Deferred is always better for high-quality content.

![Example of URP rendering configuration](https://github.com/user-attachments/assets/ea0cf65f-c711-4c92-bca8-9a4cd5f57ad2)

## Rendering workflow

1. Select the correct pipeline asset and URP shaders/materials. Built-in Standard shaders require migration, not merely a pipeline switch.
2. Use Shader Graph or manually write ShaderLab/HLSL shaders. C# is used for render-pass features and pipeline scripting, not as the shader language itself.
3. Combine real-time and baked lighting according to scene needs. Screen Space Ambient Occlusion may be provided through a supported URP Renderer Feature, depending on release.
4. Configure Volume-based post-processing such as Bloom, Depth of Field and Vignette, then render and present the frame.

![Overview of URP rendering and visual effects](https://github.com/user-attachments/assets/769637f0-602e-4efb-833f-ee244920f192)

## Minimal URP shader

Save this as a .shader asset. It transforms object-space positions into homogeneous clip space and returns a constant material color. It is intentionally unlit; it does not calculate shadows, normals or physically based lighting.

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

Create a Material, select Custom/URPBasicShader and assign it to a mesh in a URP scene. Change Base Color to verify material properties. Use Frame Debugger to inspect the pass, and profile target builds before extending it with texture or light calculations.
