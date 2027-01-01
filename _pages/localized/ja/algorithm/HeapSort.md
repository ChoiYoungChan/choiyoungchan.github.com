---
layout: single
lang: ja
locale: ja-JP
title: "Unityのヒープソート：最大ヒープの構築と配列内整列"
excerpt: "ヒープのインデックス、ボトムアップ構築、最大値の取り出しをC#で実装する。"
description: "ヒープのインデックス、ボトムアップ構築、最大値の取り出しをC#で実装する。"
permalink: /ja/algorithm/HeapSort/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-04-30
last_modified_at: 2027-01-01 22:40:00 +0900
---

## アルゴリズムの動作

ヒープソートは二分ヒープで残りの最大値を効率的に選択します。最大ヒープでは親の値が子以上という条件を保ちます。0始まりの配列でiの子は2i+1と2i+2、根以外の親は(i−1)/2です。

1. n/2−1から内部ノードを下方向へ調整し、最大ヒープを作る。
2. 根（最大値）と未整列部分の末尾を交換する。
3. ヒープサイズを1減らし、整列済みの末尾には触れない。
4. 根のヒープ条件を復元して繰り返す。

![ヒープソートに用いる二分ヒープの構造](https://user-images.githubusercontent.com/40765022/166093865-c9c5c6fc-9bed-4c8d-8ae0-3509946b181f.png)

[元の画像出典](https://namu.wiki/w/%ED%9E%99%20%ED%8A%B8%EB%A6%AC)。

## 計算量と特徴

ボトムアップのヒープ構築はO(n)で、O(n log n)ではありません。取り出し段階はどのケースでもO(n log n)です。補助配列はO(1)で安定ソートではありません。配列全体を整列せず、次の最小値・最大値だけを繰り返し取得するなら優先度付きキューが適しています。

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

`5, 1, 4, 1, -2`を入力すると、期待結果は`-2, 1, 1, 4, 5`です。`1, 1, 1`、整列済み、逆順、不正な文字列も確認します。整列処理をUIから分離すると配列操作だけを単体テストできます。空配列はそのまま空であることを確認しましょう。

## 原文の実行動画

<video style="max-width:100%;height:auto" playsinline controls="controls">
  <source src="/assets/images/post/Algorithm/Sort/HeapSort_004.mp4" type="video/mp4">
</video>

<video style="max-width:100%;height:auto" playsinline controls="controls">
  <source src="/assets/images/post/Algorithm/Sort/HeapSort_005.mp4" type="video/mp4">
</video>

アルゴリズムの学習ではなくアプリケーションで整列が必要なら、特別な理由がない限りテスト済みの標準ライブラリ`System.Array.Sort`を利用するのが適切です。
