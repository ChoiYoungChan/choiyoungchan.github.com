---
layout: single
lang: en
locale: en-US
title: "Unity UniRx: reactive streams, operators, schedulers and disposal"
excerpt: "Use observables to model Unity events, compose streams, update UI safely and manage subscriptions."
description: "Use observables to model Unity events, compose streams, update UI safely and manage subscriptions."
permalink: /en/unity-code/unirx/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-02-25
last_modified_at: 2027-01-01
---

## What is UniRx?
UniRx brings Reactive Extensions (Rx) to Unity. It models events as observable streams rather than scattered callbacks. Like a pipeline, operators transform and combine values before the subscriber consumes them.

## Main features
- Observable represents events/values over time.
- LINQ-style operators: Where filters, Select maps, Merge combines emissions, Zip pairs ordered emissions, Throttle suppresses superseded values.
- Schedulers specify execution context; Unity object and UI access belongs on the main thread.
- Integration with MonoBehaviour, UI events and Unity-specific observables.

Reactive code can reduce event management boilerplate and improve complex flow composition, but requires learning subscription lifetimes and operators. Very long pipelines or careless hot-source subscriptions make code harder to reason about. Keep operators focused and named when useful.

## Setup and event conversion
Use a version of [UniRx](https://github.com/neuecc/UniRx) compatible with the Unity project, following its documented installation procedure. Add using UniRx and using UniRx.Triggers for the relevant Unity triggers. The code below is intended for MonoBehaviour methods and an assigned Button.

~~~csharp
using UniRx;
using UniRx.Triggers;
using UnityEngine;
using UnityEngine.UI;

// Inside MonoBehaviour Start(), with assigned Button field:
button.OnClickAsObservable()
    .Subscribe(_ => Debug.Log("Button clicked"))
    .AddTo(this);

Observable.EveryUpdate()
    .Where(_ => Input.GetMouseButtonDown(0))
    .Subscribe(_ => Debug.Log("Mouse clicked"))
    .AddTo(this);

this.OnCollisionEnterAsObservable()
    .Subscribe(c => Debug.Log(c.gameObject.name))
    .AddTo(this);
~~~

Where restricts per-frame work to relevant clicks rather than logging every frame. AddTo(this) disposes subscriptions when the associated object is destroyed. Collider/Rigidbody and event configuration must allow the relevant collision callbacks.

## Operators and timing
With using System for TimeSpan:

~~~csharp
Observable.EveryUpdate()
    .Where(_ => Input.GetMouseButtonDown(0))
    .Delay(TimeSpan.FromSeconds(1))
    .Subscribe(_ => Debug.Log("One second after click"))
    .AddTo(this);

var a = Observable.Interval(TimeSpan.FromSeconds(1));
var b = Observable.Interval(TimeSpan.FromSeconds(2));
a.Merge(b)
    .Subscribe(x => Debug.Log(x))
    .AddTo(this);
~~~

Delay shifts each event by one second, while Merge combines both independent interval streams. It doesn't wait for them to align; use Zip if pairing is required. Where can filter events and Select can transform the value. Throttle is useful for debounce-style search fields; decide whether the UI should use scaled or unscaled scheduling during pause.

## Thread scheduling
A pure calculation may run on a background scheduler. ObserveOnMainThread then routes results to UI safely. For example in a component with assigned UI text:

~~~csharp
Observable.Start(() => LongRunningOperation())
    .ObserveOnMainThread()
    .Subscribe(result => uiText.text = result,
               ex => Debug.LogException(ex))
    .AddTo(this);
~~~

The background function must not read or write Unity API objects. Disposal prevents later subscriber notifications, not necessarily cancellation of underlying long-running CPU work.

## Subscription lifetime
Use a CompositeDisposable for a group of registrations. When a panel is temporarily disabled, clear it and rebuild on enable; dispose permanently on destroy.

~~~csharp
using UniRx;
using UnityEngine;
using UnityEngine.UI;

public class RxPanel : MonoBehaviour
{
    [SerializeField] private Button button;
    private readonly CompositeDisposable active = new CompositeDisposable();

    void OnEnable()
    {
        button.OnClickAsObservable()
            .Subscribe(_ => Debug.Log("Click"))
            .AddTo(active);
    }
    void OnDisable() { active.Clear(); }
    void OnDestroy() { active.Dispose(); }
}
~~~

AddTo(this) alone ordinarily waits until destruction, so it is not equivalent to disabling a pooled GameObject. Unsubscribe using Dispose or appropriate lifetime helpers. Test repeated enable/disable, destruction, errors, and asynchronous results after leaving the scene.

For new projects verify package maintenance and compatibility with the installed Unity version; the observable concepts and lifecycle discipline apply regardless of the chosen reactive library.
