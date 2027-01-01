---
layout: single
lang: en
locale: en-US
title: "Selection sort in Unity: minimum selection, swaps and complexity"
excerpt: "Compare selection and insertion sorting, understand swaps and instability, and implement selection sort in C#."
description: "Compare selection and insertion sorting, understand swaps and instability, and implement selection sort in C#."
permalink: /en/algorithm/SelectSort/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-04-30
last_modified_at: 2027-01-01 22:40:00 +0900
---

## How the algorithm works

Selection sort fixes the next position first and finds the smallest remaining element to fill it. Insertion sort instead takes the next item and inserts it into its position within the sorted prefix.

1. Set the current index i as the candidate minimum.
2. Search indices i+1 through n−1 for a smaller value.
3. Swap the best candidate with a[i] only when necessary.
4. Advance i; the sorted prefix grows by one item.

![Selection sort minimum selection steps](https://user-images.githubusercontent.com/40765022/189513532-3df318bf-e2d7-48e1-b46b-d9c844f8cfec.png)

[Original image source](https://programmercave0.github.io/blog/2017/08/29/C++-Selection-sort-using-STL).

## Complexity and trade-offs

Selection sort always makes n(n−1)/2 comparisons: Θ(n²), even if the input is already sorted. It makes at most n−1 actual swaps and uses O(1) extra storage. This may be attractive where writes are expensive and n is small. It is generally unstable: for [2a, 2b, 1], swapping 1 with 2a changes the relative order of the equal keys.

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
        for (int i = 0; i < a.Length - 1; i++)
        {
            int min = i;
            for (int j = i + 1; j < a.Length; j++)
                if (a[j] < a[min]) min = j;
            if (min != i)
                (a[i], a[min]) = (a[min], a[i]);
        }
    }
}
```

Try `5, 1, 4, 1, -2`. The expected output is `-2, 1, 1, 4, 5`. Also test `1, 1, 1`, already sorted data, reverse order, and a malformed token. Keep the sorting method separate from the UI so that you can unit-test the pure array operation; an empty array should simply remain empty.

![Original Unity demonstration](https://user-images.githubusercontent.com/40765022/166093945-b77e9b75-c2dd-4d33-a4a6-97fb30f0821e.png)


For application code that requires sorting rather than studying algorithms, prefer the tested standard library `System.Array.Sort` unless there is a specific reason to implement a custom algorithm.
