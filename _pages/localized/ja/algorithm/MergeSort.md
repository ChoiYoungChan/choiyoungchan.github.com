---
layout: single
lang: ja
locale: ja-JP
title: "Unityのマージソート：安定な分割統治型ソート"
excerpt: "分割・統治・結合を理解し、一つのバッファで安定なマージソートをC#実装する。"
description: "分割・統治・結合を理解し、一つのバッファで安定なマージソートをC#実装する。"
permalink: /ja/algorithm/MergeSort/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-04-30
last_modified_at: 2027-01-01 22:40:00 +0900
---

## アルゴリズムの動作

マージソートは配列を再帰的に半分に分け、各部分を整列した後、二つの整列済み列を結合する分割統治アルゴリズムです。同値の要素は左の区間を先に選ぶことで安定性を保ちます。

1. 半開区間[lo, hi)を左右に分割する。
2. 長さが1以下になるまで各半分を再帰的に整列する。
3. 残りの最小要素を比較して一時バッファに結合する。
4. 結合結果を配列に書き戻す。

![マージソートの分割と結合の図](https://user-images.githubusercontent.com/40765022/189512910-63127b9d-d415-4308-be86-5b0840ccb2c2.jpg)

[元の画像出典](https://medium.com/@paulsoham/merge-sort-63d75df76388)。

## 計算量と特徴

漸化式T(n)=2T(n/2)+O(n)から、この実装の時間計算量は最良・平均・最悪ともO(n log n)です。補助バッファO(n)、再帰深さO(log n)が必要です。分割ごとにリストを複製せず、再利用バッファを一つ確保すると余分な割り当てを減らせます。同じキーのレコードについて元の順序を保持したい場合に安定性が役立ちます。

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

`5, 1, 4, 1, -2`を入力すると、期待結果は`-2, 1, 1, 4, 5`です。`1, 1, 1`、整列済み、逆順、不正な文字列も確認します。整列処理をUIから分離すると配列操作だけを単体テストできます。空配列はそのまま空であることを確認しましょう。


アルゴリズムの学習ではなくアプリケーションで整列が必要なら、特別な理由がない限りテスト済みの標準ライブラリ`System.Array.Sort`を利用するのが適切です。
