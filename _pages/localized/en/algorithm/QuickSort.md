---
layout: single
lang: en
locale: en-US
title: "QuickSort in Unity: divide and conquer with safe partitioning"
excerpt: "How QuickSort partitions an array, handles duplicates and avoids recursion errors, with a reusable C# implementation and Unity input example."
description: "How QuickSort partitions an array, handles duplicates and avoids recursion errors, with a reusable C# implementation and Unity input example."
permalink: /en/algorithm/QuickSort/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-04-23
last_modified_at: 2027-01-01 22:40:00 +0900
---

## How the algorithm works

QuickSort is a divide-and-conquer sorting algorithm. Select a pivot, partition the array around it, and recursively sort the left and right subranges. With balanced splits it averages O(n log n), but repeatedly uneven splits cost O(n²).

1. Choose the midpoint value as a pivot.
2. Move two indices inward until they point to items on the wrong side.
3. Swap when the indices have not crossed, then advance both indices even if values are equal.
4. Recursively sort the two remaining ranges. The ranges must shrink on every call.

![Animation of QuickSort partitioning](https://user-images.githubusercontent.com/40765022/164965350-02f0ba7c-a474-47ca-89e0-7ccbbea38e0a.gif)

[Original image source](https://namu.wiki/w/%EC%A0%95%EB%A0%AC%20%EC%95%8C%EA%B3%A0%EB%A6%AC%EC%A6%98?from=%ED%80%B5%20%EC%A0%95%EB%A0%AC#s-2.2.3).

## Complexity and trade-offs

QuickSort is usually in-place apart from recursion stack storage (average O(log n), worst O(n)); the ordinary partition procedure is not stable. A midpoint pivot avoids the specific failure of always taking the first item of an already sorted array, but does not guarantee balanced splits. A production implementation can use introspective sorting to bound worst-case costs.

## Unity C# example

The original demonstration uses Unity UI input and output fields. The revised implementation below keeps the same behavior, but parses each submission into a fresh array and reports invalid input instead of accumulating old values. Add the script to a GameObject, assign the InputField and Text references, and connect the button's OnClick event to OnClickEnter. This uses legacy uGUI; TextMeshPro users can substitute TMP_InputField and TMP_Text.

```csharp
using UnityEngine;
using UnityEngine.UI;
using System.Linq;

public class SortDemo : MonoBehaviour
{
    [SerializeField] InputField input;
    [SerializeField] Text output;

    public void OnClickEnter()
    {
        string[] parts = input.text.Split(',');
        int[] values = new int[parts.Length];
        for (int i = 0; i < parts.Length; i++)
        {
            if (!int.TryParse(parts[i].Trim(), out values[i]))
            {
                output.text = "Invalid integer";
                return;
            }
        }
        Sort(values, 0, values.Length - 1);
        output.text = string.Join(", ", values);
    }

    static void Sort(int[] a, int left, int right)
    {
        if (left >= right) return;
        int i = left, j = right;
        int pivot = a[left + (right - left) / 2];
        while (i <= j)
        {
            while (a[i] < pivot) i++;
            while (a[j] > pivot) j--;
            if (i <= j)
            {
                (a[i], a[j]) = (a[j], a[i]);
                i++;
                j--;
            }
        }
        if (left < j) Sort(a, left, j);
        if (i < right) Sort(a, i, right);
    }
}
```

Try `5, 1, 4, 1, -2`. The expected output is `-2, 1, 1, 4, 5`. Also test `1, 1, 1`, already sorted data, reverse order, and a malformed token. Keep the sorting method separate from the UI so that you can unit-test the pure array operation; an empty array should simply remain empty.

## Original runtime demonstrations

<video style="max-width:100%;height:auto" playsinline controls="controls">
  <source src="/assets/images/post/Algorithm/Sort/QuickSort_004.mp4" type="video/mp4">
</video>

<video style="max-width:100%;height:auto" playsinline controls="controls">
  <source src="/assets/images/post/Algorithm/Sort/QuickSort_005.mp4" type="video/mp4">
</video>

For application code that requires sorting rather than studying algorithms, prefer the tested standard library `System.Array.Sort` unless there is a specific reason to implement a custom algorithm.
