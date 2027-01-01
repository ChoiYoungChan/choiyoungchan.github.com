---
layout: single
lang: en
locale: en-US
title: "Why Unity materials turn magenta: shader and URP troubleshooting"
excerpt: "Diagnose missing or incompatible shaders, migrate materials to URP, and verify the result."
description: "Diagnose missing or incompatible shaders, migrate materials to URP, and verify the result."
permalink: /en/unity-error-respond/material-urp-issue/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-02-17
last_modified_at: 2027-01-01
---

## Symptom: a magenta object

If a material or entire 3D scene appears bright magenta, Unity is usually displaying its error shader. The problem is often the shader or render-pipeline configuration rather than the model geometry.

![Magenta material example](https://github.com/user-attachments/assets/71f6ea93-60b8-4151-bad0-31a0814e03d2)

![Another object using the error shader](https://github.com/user-attachments/assets/27609eff-6927-4b30-8981-3b2ed5eb7331)

## Causes

1. **Missing or failed shader:** a shader file was removed, imported incompletely, or did not compile. Check shader errors in the Console.
2. **Render-pipeline mismatch:** Built-in, Universal Render Pipeline (URP), and High Definition Render Pipeline (HDRP) use different shader families. A Built-in Standard material is not automatically a URP Lit material.
3. **Version mismatch:** a shader or its package may use APIs that the installed Unity or pipeline version does not support.
4. **Incorrect material assignment:** the material has no valid shader, or the chosen shader does not support the configured properties or rendering mode.
5. **Other import or platform problems:** an incomplete asset import, unsupported graphics API, or driver problem can also prevent shaders from compiling.

## Match the active render pipeline

Review Project Settings > Graphics and Quality. A pipeline asset selected for the active quality level can override the global configuration. Check the material's shader field against that pipeline.

### Convert a URP material

Older Unity editors expose a command similar to:

```text
Edit > Render Pipeline > Universal Render Pipeline > Upgrade Selected Materials
```

Menu names vary by Unity release. If available, use the Render Pipeline Converter to convert compatible Built-in materials. Backup first and check whether custom shaders need manual migration.

![Example of a material upgrade menu in an older editor](https://github.com/user-attachments/assets/adbbcdb5-03cd-4f71-9013-5311807b9de7)

### Reimport an affected material

After conversion, right-click the material and choose Reimport if a stale import prevents the updated shader from appearing.

![Reimporting a material](https://github.com/user-attachments/assets/1cde58a3-fa46-4ba0-b829-e9f30c79033a)

### Inspect shader and properties

Changing a material property may trigger a refresh, which can appear to fix the issue temporarily. Do not treat that as a durable correction. Check the shader's texture slots, keywords, surface type, and Console errors. Any custom shader must be written for the correct pipeline.

![Inspecting material settings](https://github.com/user-attachments/assets/d39a899c-b7ac-4f6e-b816-5509c020a049)

## Verify

Test a fresh URP Lit material first. If it renders correctly but the original asset remains magenta, the issue is isolated to that asset or shader. Confirm both the Scene view and a target-platform build. A clean Editor scene alone does not guarantee that platform shader variants compile correctly.
