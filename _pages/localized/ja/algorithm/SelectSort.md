---
layout: single
lang: ja
locale: ja-JP
title: "Unityの選択ソート：最小値の選択・交換・計算量"
excerpt: "選択ソートと挿入ソートの違い、交換回数、不安定性をC#コードで理解する。"
description: "選択ソートと挿入ソートの違い、交換回数、不安定性をC#コードで理解する。"
permalink: /ja/algorithm/SelectSort/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-04-30
last_modified_at: 2027-01-01 22:40:00 +0900
---

## アルゴリズムの動作

選択ソートは先に次の位置を決め、未整列部分から最小値を探して配置します。挿入ソートは次の要素を取り出し、整列済み部分の適切な位置に挿入する点が異なります。

1. 現在のiを最小値の候補にする。
2. i+1からn−1まで、より小さな値を探す。
3. 必要な場合だけ最小候補とa[i]を交換する。
4. iを進めると、整列済み部分が1要素増える。

![選択ソートの最小値選択手順](https://user-images.githubusercontent.com/40765022/189513532-3df318bf-e2d7-48e1-b46b-d9c844f8cfec.png)

[元の画像出典](https://programmercave0.github.io/blog/2017/08/29/C++-Selection-sort-using-STL)。

## 計算量と特徴

選択ソートは整列済みの場合もn(n−1)/2回の比較を行うためΘ(n²)です。実際の交換は最大n−1回で、補助領域はO(1)です。書き込みが高価で要素数が少ない場合には有用ですが、通常は不安定ソートです。[2a, 2b, 1]で1と2aを交換すると、同じキーの順序が逆転します。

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

`5, 1, 4, 1, -2`を入力すると、期待結果は`-2, 1, 1, 4, 5`です。`1, 1, 1`、整列済み、逆順、不正な文字列も確認します。整列処理をUIから分離すると配列操作だけを単体テストできます。空配列はそのまま空であることを確認しましょう。

![原文のUnity実行例](https://user-images.githubusercontent.com/40765022/166093945-b77e9b75-c2dd-4d33-a4a6-97fb30f0821e.png)


アルゴリズムの学習ではなくアプリケーションで整列が必要なら、特別な理由がない限りテスト済みの標準ライブラリ`System.Array.Sort`を利用するのが適切です。
