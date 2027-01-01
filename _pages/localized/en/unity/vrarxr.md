---
layout: single
lang: en
locale: en-US
title: "Unity XR development: configure and build VR, AR and mixed reality"
excerpt: "Set up XR Plugin Management, OpenXR, AR Foundation, input and sample object placement."
description: "Set up XR Plugin Management, OpenXR, AR Foundation, input and sample object placement."
permalink: /en/unity/vrarxr/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-12-12
last_modified_at: 2027-01-01
---

## VR, AR and MR

Extended Reality (XR) is an umbrella term covering Virtual Reality (VR), Augmented Reality (AR) and Mixed Reality (MR). VR immerses the user in a virtual environment. AR overlays virtual objects on the physical world. MR emphasizes interaction between physical and virtual elements.

![Illustration comparing XR experiences](https://github.com/user-attachments/assets/fa4cf017-884b-4420-81bc-d7aaa9e4b659)

Image credit: Interaction Design Foundation, as attributed in the source article.

## Configure the development environment

Use a Unity editor version supported by your target headset or phone and the corresponding XR package. The original workflow used Unity 2021 or later. Install XR Plugin Management through Window > Package Manager. Then install the provider required for the target: Oculus XR Plugin or OpenXR for supported headsets, ARCore XR Plugin for Android, or ARKit XR Plugin for iOS.

![XR Plugin Management configuration](https://github.com/user-attachments/assets/d7fc52ba-1806-49f2-b72b-d2c5a41a3cfe)

Source: [Unity XR Plugin Management documentation (2022.3)](https://docs.unity3d.com/kr/2022.3/Manual/xr-plugin-management.html)

## VR configuration

1. Open Edit > Project Settings > XR Plugin Management and enable the intended provider for the actual platform.
2. Install XR Interaction Toolkit for interaction components. Add the supported XR Origin (called XR Rig in older releases).
3. Configure controllers, relevant Input Actions and the Input System package for action-based interactions. Ensure selected OpenXR interaction profiles match the hardware.

For a standalone Quest-style headset, select Android as platform, configure the supported provider, enable device development access if needed, and build/install. PC VR generally uses a separate platform configuration. Confirm tracking and controller behavior on the actual device.

## AR configuration

Install AR Foundation and the relevant AR provider, enable the provider in XR Plugin Management, and add an AR Session and XR Origin with AR Camera. Use ARPlaneManager, ARRaycastManager and, where needed, ARAnchorManager for stable placed content.

![AR Foundation setup example](https://github.com/user-attachments/assets/9a44328f-681d-4708-a8fd-e1bd554f3402)

Source: [Unity Learn AR Foundation setup](https://learn.unity.com/tutorial/setting-up-ar-foundation#)

For Android build with ARCore enabled and the appropriate camera permission configuration. For iOS configure ARKit and the camera usage description. AR capabilities depend on supported hardware and OS version.

## Sample VR placement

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

This example uses Unity's XR input-device API, which is separate from action-based XR Interaction Toolkit input. It detects a press transition instead of instantiating every frame while the trigger remains held.

## Sample AR placement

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

The example reads legacy Input touch events and assumes a valid AR session and detected planes. If using the new Input System exclusively, replace the touch polling with your configured input actions. Add an AR anchor according to your installed AR Foundation version when placement must remain fixed relative to a tracked environment. Avoid creating unbounded objects when repeatedly tapping.

## Validate on-device

Check tracking startup, controller interactions, permission denial, unsupported devices, and pause/resume. Measure VR frame rate, rendering resolution and latency on the headset. For AR, verify plane detection, placement orientation and tracking stability under realistic lighting.
