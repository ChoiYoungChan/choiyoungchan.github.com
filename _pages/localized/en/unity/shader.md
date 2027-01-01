---
layout: single
lang: en
locale: en-US
title: "Unity shaders: Surface Shaders, HLSL and Shader Graph"
excerpt: "Understand shader stages and create a simple built-in Surface Shader, then assign it through a material."
description: "Understand shader stages and create a simple built-in Surface Shader, then assign it through a material."
permalink: /en/unity/shader/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-12-17
last_modified_at: 2027-01-01
---

## What a shader is

A shader is a program used by the rendering pipeline, generally executed on the GPU. Vertex shaders transform vertex positions and attributes; fragment shaders compute fragment output such as colors from interpolated data. Rasterization, depth testing and blending determine the final visible pixels.

Shaders control material color, texture mapping, lighting and special effects such as water or distortion.

## Choose the shader authoring method

* **Surface Shader:** a high-level Unity feature for the Built-in Render Pipeline, where Unity generates parts of lighting/pass code from surface properties. It does not directly work in URP or HDRP.
* **Vertex/Fragment Shader:** write the stages manually in ShaderLab/HLSL for detailed control, with pass and pipeline requirements handled explicitly.
* **Shader Graph:** node-based authoring for supported pipelines; useful to visualize calculations and build effects without manually writing every shader stage.

## ShaderLab structure

Right-click the Project window, select Create > Shader and choose a template compatible with the active render pipeline. ShaderLab describes properties, SubShaders and rendering Passes; shader code inside a Pass is typically HLSL.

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

## Example: simple Built-in Surface Shader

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

This example uses Lambert lighting to compute a diffuse material color, with the Opaque rendering tag. The shader is not a transparent implementation even if the color has an alpha component. For URP, use Shader Graph or a matching URP HLSL pass rather than copying the Built-in example unchanged.

## Create and apply a material

1. In the Project window choose Create > Material.
2. In the Inspector choose Custom/SimpleSurfaceShader from the Shader dropdown for a Built-in project.
3. Change its Color property and drag the Material onto a mesh renderer.
4. Illuminate the surface with a light and compare material color and lighting when you move the object.

If a material appears magenta, check Console shader compilation errors and the pipeline compatibility. Inspect passes with Frame Debugger and use Profiler to measure the cost of effects, especially on mobile. Unity documentation, Asset Store and the development community provide additional compatible shader examples.
