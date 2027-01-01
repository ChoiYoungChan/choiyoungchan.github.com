---
layout: single
lang: ja
locale: ja-JP
title: "Unityのクイックソート：分割統治と安全な分割処理"
excerpt: "配列の分割、重複値への対応、再帰の終了条件とUnityで使えるC#実装を解説。"
description: "配列の分割、重複値への対応、再帰の終了条件とUnityで使えるC#実装を解説。"
permalink: /ja/algorithm/QuickSort/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-04-23
last_modified_at: 2027-01-01 22:40:00 +0900
---

## アルゴリズムの動作

クイックソートは分割統治型の整列アルゴリズムです。ピボットを選び、配列をその前後に分割し、左右の部分配列を再帰的に整列します。分割が均衡すれば平均O(n log n)ですが、偏りが続くとO(n²)になります。

1. 中央の値をピボットに選ぶ。
2. 左右のインデックスを内側へ動かし、反対側に移すべき要素を探す。
3. インデックスが交差していなければ交換し、同じ値でも両方を進める。
4. 残りの左右の区間を再帰的に整列する。各呼び出しで区間が縮小する必要がある。

![クイックソートの分割を表すアニメーション](https://user-images.githubusercontent.com/40765022/164965350-02f0ba7c-a474-47ca-89e0-7ccbbea38e0a.gif)

[元の画像出典](https://namu.wiki/w/%EC%A0%95%EB%A0%AC%20%EC%95%8C%EA%B3%A0%EB%A6%AC%EC%A6%98?from=%ED%80%B5%20%EC%A0%95%EB%A0%AC#s-2.2.3)。

## 計算量と特徴

通常のクイックソートは再帰スタック（平均O(log n)、最悪O(n)）を除けば配列内で処理しますが、安定ソートではありません。中央ピボットは整列済み配列の先頭を常に使う場合の偏りを避けられますが、最悪計算量は保証されません。実用的な実装ではイントロソートなどが用いられます。

## UnityのC#実装例

原文はUnityのUIで数値を入力・出力するデモです。以下は動作を保ちながら、入力ごとに新しい配列を作り、不正な入力時には例外で停止せずメッセージを表示するように改善した実装です。GameObjectにスクリプトを追加し、InputFieldとTextを設定してボタンのOnClickイベントをOnClickEnterにつなげます。従来のuGUIを使用する例なので、TextMeshPro利用時はTMP_InputField・TMP_Textに置き換えられます。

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

`5, 1, 4, 1, -2`を入力すると、期待結果は`-2, 1, 1, 4, 5`です。`1, 1, 1`、整列済み、逆順、不正な文字列も確認します。整列処理をUIから分離すると配列操作だけを単体テストできます。空配列はそのまま空であることを確認しましょう。

## 原文の実行動画

<video style="max-width:100%;height:auto" playsinline controls="controls">
  <source src="/assets/images/post/Algorithm/Sort/QuickSort_004.mp4" type="video/mp4">
</video>

<video style="max-width:100%;height:auto" playsinline controls="controls">
  <source src="/assets/images/post/Algorithm/Sort/QuickSort_005.mp4" type="video/mp4">
</video>

アルゴリズムの学習ではなくアプリケーションで整列が必要なら、特別な理由がない限りテスト済みの標準ライブラリ`System.Array.Sort`を利用するのが適切です。
