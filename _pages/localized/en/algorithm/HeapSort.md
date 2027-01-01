---
layout: single
lang: en
locale: en-US
title: "HeapSort in Unity: build a max heap and sort in place"
excerpt: "Learn heap indices, bottom-up heap construction and repeated extraction with a robust C# example."
description: "Learn heap indices, bottom-up heap construction and repeated extraction with a robust C# example."
permalink: /en/algorithm/HeapSort/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-04-30
last_modified_at: 2027-01-01 22:40:00 +0900
---

## How the algorithm works

HeapSort uses a binary heap to select the largest remaining element efficiently. A max heap maintains the invariant that a node's value is at least as large as its children's. In a zero-indexed array the children of i are 2i+1 and 2i+2, and the parent of non-root i is (i−1)/2.

1. Construct a max heap by sifting internal nodes downward, starting at n/2−1.
2. Swap the root (maximum) with the last unsorted item.
3. Reduce the heap size by one so the sorted suffix is never touched.
4. Restore the heap property at the root and repeat.

![Binary heap structure used for HeapSort](https://user-images.githubusercontent.com/40765022/166093865-c9c5c6fc-9bed-4c8d-8ae0-3509946b181f.png)

[Original image source](https://namu.wiki/w/%ED%9E%99%20%ED%8A%B8%EB%A6%AC).

## Complexity and trade-offs

Building a heap from an array bottom-up costs O(n), not O(n log n). The extraction phase costs O(n log n) in all cases. HeapSort needs O(1) auxiliary array storage and is not stable. In contrast, a priority queue is appropriate when the application repeatedly needs only the next minimum or maximum rather than a completely sorted array.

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
        Sort(values);
        output.text = string.Join(", ", values);
    }

    static void SiftDown(int[] a, int root, int size)
    {
        while (root < size / 2)
        {
            int child = 2 * root + 1;
            if (child + 1 < size && a[child] < a[child + 1])
                child++;
            if (a[root] >= a[child]) break;
            (a[root], a[child]) = (a[child], a[root]);
            root = child;
        }
    }
    
    static void Sort(int[] a)
    {
        for (int i = a.Length / 2 - 1; i >= 0; i--)
            SiftDown(a, i, a.Length);
        for (int size = a.Length; size > 1; size--)
        {
            (a[0], a[size - 1]) = (a[size - 1], a[0]);
            SiftDown(a, 0, size - 1);
        }
    }
}
```

Try `5, 1, 4, 1, -2`. The expected output is `-2, 1, 1, 4, 5`. Also test `1, 1, 1`, already sorted data, reverse order, and a malformed token. Keep the sorting method separate from the UI so that you can unit-test the pure array operation; an empty array should simply remain empty.

## Original runtime demonstrations

<video style="max-width:100%;height:auto" playsinline controls="controls">
  <source src="/assets/images/post/Algorithm/Sort/HeapSort_004.mp4" type="video/mp4">
</video>

<video style="max-width:100%;height:auto" playsinline controls="controls">
  <source src="/assets/images/post/Algorithm/Sort/HeapSort_005.mp4" type="video/mp4">
</video>

For application code that requires sorting rather than studying algorithms, prefer the tested standard library `System.Array.Sort` unless there is a specific reason to implement a custom algorithm.
