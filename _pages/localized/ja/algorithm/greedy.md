---
layout: single
lang: ja
locale: ja-JP
title: "貪欲法：硬貨の釣銭、区間スケジューリングと反例（C++）"
excerpt: "局所的に良い選択と最適性を証明できる貪欲選択を二つの実例で区別します。"
description: "局所的に良い選択と最適性を証明できる貪欲選択を二つの実例で区別します。"
permalink: /ja/algorithm/greedy/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-12-15
last_modified_at: 2027-01-01
---

## 貪欲法とは
貪欲法は各段階で局所的に最も良い選択をして、後戻りせず解を構築します。問題構造がこの選択を正当化すると効率よく大域最適解を求められますが、局所最適だけで大域最適を保証するわけではありません。

例：500、100、50、10ウォンの硬貨で470ウォンの釣銭を作ります。500は大きいため使わず、100を4枚（残70）、50を1枚（残20）、10を2枚選択します。7枚はこの例で最適です。ただし硬貨が1、3、4で金額6なら、貪欲では4+1+1の3枚で、最適解3+3の2枚に劣ります。

![貪欲な選択のイメージ](https://github.com/user-attachments/assets/fdf7c306-2088-4a8a-a438-2bc93106a6d8)
出典：[Greedy algorithm, Wikipedia](https://en.wikipedia.org/wiki/Greedy_algorithm)。

## 最適性の条件
- 貪欲選択性：選んだ局所行動から始まる最適解が存在します。
- 最適部分構造：その行動後の残りの部分問題の最適解によって全体の最適解を構築できます。
- マトロイドは独立性を一般化し、重み順の貪欲選択で最適な基底を求められる構造です。最適部分構造だけでは貪欲法の正当性を保証できません。

典型的な交換論法では、任意の最適解の一部を貪欲選択と交換しても目的値が悪化しないことを証明し、縮小した問題で繰り返します。

## 長所と限界
実装が簡潔、領域効率が高い、計算が速いことが多く（ソートO(n log n)が主処理になる場合があります）、証明の前提を満たす問題に適しています。前提なしでは最適解を失う可能性があります。目的、制約、選択基準を明確化し、反例を探し、動的計画法や分割統治法などと比較します。

## 例1：釣銭問題（C++）
元記事の例はC++です。硬貨を一枚ずつ引く代わりに商と余りを使います。

~~~cpp
#include <algorithm>
#include <functional>
#include <iostream>
#include <vector>

int main() {
    int remaining = 470, count = 0;
    std::vector<int> coins = {500,100,50,10};
    std::sort(coins.begin(), coins.end(), std::greater<int>());
    for (int c : coins) {
        count += remaining / c;
        remaining %= c;
    }
    if (remaining != 0) std::cout << "Exact change impossible\n";
    else std::cout << count << '\n'; // 7
}
~~~

正の額面かつ硬貨数無制限を仮定します。任意の硬貨体系で最少枚数を保証したい場合は動的計画法などを使い、貪欲結果を無条件で最少とは呼びません。

## 例2：会議室割当（区間スケジューリング、C++）
一つの部屋で重複しない会議数を最大化するには、終了時間順にソートし、最も早く終わる互換区間を選びます。最早終了は後続の会議に使える時間を最大限残します。

~~~cpp
#include <algorithm>
#include <iostream>
#include <limits>
#include <vector>

struct Activity { int start, finish; };
int main() {
    std::vector<Activity> a = {
        {1,4}, {3,5}, {0,6}, {5,7}, {3,9}, {5,9}, {6,11}, {8,12}
    };
    std::sort(a.begin(), a.end(), [](const Activity& x, const Activity& y) {
        return x.finish < y.finish;
    });
    int last = std::numeric_limits<int>::min(), count = 0;
    for (const auto& x : a) {
        if (x.start >= last) {
            last = x.finish; ++count;
            std::cout << x.start << " - " << x.finish << '\n';
        }
    }
    std::cout << count << '\n'; // 3
}
~~~

(1,4)、(5,7)、(8,12)が選ばれ3件です。空入力なら0になります。このモデルでは終了と開始が同時刻でも重複しないとします。会議ごとの価値が異なる場合や複数部屋では証明が成り立たず、重み付き区間スケジューリングなどを検討します。

## 実践の確認事項
目的を特定し、選択規則を定義し、交換論法などで証明するか反例を探し、境界条件を検証します。[クラスカル法](/algorithm/kruskal/)と[プリム法](/algorithm/prim/)ではカット性質が正当性を与えます。
