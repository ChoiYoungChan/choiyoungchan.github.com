---
layout: single
lang: en
locale: en-US
title: "MergeSort in Unity: stable divide-and-conquer sorting"
excerpt: "Understand divide, conquer and merge; implement stable C# MergeSort using one reusable buffer."
description: "Understand divide, conquer and merge; implement stable C# MergeSort using one reusable buffer."
permalink: /en/algorithm/MergeSort/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-04-30
last_modified_at: 2027-01-01 22:40:00 +0900
---

## How the algorithm works

MergeSort recursively splits an array into smaller halves, sorts each half, and merges two sorted sequences. It is a classic divide-and-conquer algorithm. When equal elements are taken from the left range first, it is stable.

1. Divide the half-open range [lo, hi) into two halves.
2. Recursively sort each half until its length is at most one.
3. Merge items into a temporary buffer by comparing the smallest remaining items.
4. Copy the merged range back to the array.

![MergeSort split and merge illustration](https://user-images.githubusercontent.com/40765022/189512910-63127b9d-d415-4308-be86-5b0840ccb2c2.jpg)

[Original image source](https://medium.com/@paulsoham/merge-sort-63d75df76388).

## Complexity and trade-offs

The recurrence T(n)=2T(n/2)+O(n) yields O(n log n) work in the best, average and worst cases for this implementation. It uses O(n) auxiliary buffer storage plus O(log n) recursion depth. Compared with copying whole lists at every split, allocating one reusable buffer avoids many unnecessary allocations. Stable sorting is useful when preserving the earlier order of records with equal keys.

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

    static void Sort(int[] a)
    {
        var buffer = new int[a.Length];
        MergeSort(a, buffer, 0, a.Length);
    }
    
    static void MergeSort(int[] a, int[] buffer, int lo, int hi)
    {
        if (hi - lo <= 1) return;
        int mid = lo + (hi - lo) / 2;
        MergeSort(a, buffer, lo, mid);
        MergeSort(a, buffer, mid, hi);
        int i = lo, j = mid, k = lo;
        while (i < mid && j < hi)
            buffer[k++] = a[i] <= a[j] ? a[i++] : a[j++];
        while (i < mid) buffer[k++] = a[i++];
        while (j < hi) buffer[k++] = a[j++];
        System.Array.Copy(buffer, lo, a, lo, hi - lo);
    }
}
```

Try `5, 1, 4, 1, -2`. The expected output is `-2, 1, 1, 4, 5`. Also test `1, 1, 1`, already sorted data, reverse order, and a malformed token. Keep the sorting method separate from the UI so that you can unit-test the pure array operation; an empty array should simply remain empty.


For application code that requires sorting rather than studying algorithms, prefer the tested standard library `System.Array.Sort` unless there is a specific reason to implement a custom algorithm.
