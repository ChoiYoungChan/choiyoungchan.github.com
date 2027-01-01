---
layout: single
lang: ja
locale: ja-JP
title: "KMP（Knuth–Morris–Pratt）法：LPSとC++実装"
excerpt: "最長の真の接頭辞・接尾辞表を構築し、重複一致を含む検索位置を線形時間で求めます。"
description: "最長の真の接頭辞・接尾辞表を構築し、重複一致を含む検索位置を線形時間で求めます。"
permalink: /ja/algorithm/kmp/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-01-19
last_modified_at: 2027-01-01
---

## KMP法とは
Knuth–Morris–Pratt法はテキストTからパターンPを検索する際、失敗後に先頭へ戻るのではなく、以前一致した文字を再利用します。パターンのLPS表（接尾辞でもある最長の真の接頭辞）を前処理し、その表でテキストを走査する二段階で動作します。

![KMP文字列検索のイメージ](https://github.com/user-attachments/assets/a06be367-d3df-4fa9-a173-60abe5073bf0)
出典：[KMP pattern searching, GeeksforGeeks](https://www.geeksforgeeks.org/kmp-algorithm-for-pattern-searching/)。

## LPS表
LPS[i]はP[0..i]に対し、接頭辞かつ接尾辞である最長の真の部分文字列の長さです。部分文字列全体と同じものは含みません。ABA、ABAB、ABABAならそれぞれ1、2、3となります。

![LPSの接頭辞と接尾辞のイメージ](https://github.com/user-attachments/assets/2ac9854d-2b28-4723-b06d-b559517ea245)

| 対象文字列 | 一致する真の接頭辞・接尾辞 | LPS |
| --- | --- | --- |
| A | なし | 0 |
| AB | なし | 0 |
| ABA | A | 1 |
| ABAB | AB | 2 |
| ABABA | ABA | 3 |
| ABABAC | なし | 0 |

![LPS計算表](https://github.com/user-attachments/assets/a4edecb1-aacb-4b44-a620-28b35b719e93)

ABABACの結果は[0,0,1,2,3,0]です。パターンのj番目で不一致が起きたとき、LPS[j−1]が次の一致済み接頭辞の長さとなり、テキストのインデックスを巻き戻す必要がありません。

### LPS構築（C++）
~~~cpp
#include <iostream>
#include <string>
#include <vector>

std::vector<std::size_t> computeLPS(const std::string& p) {
    std::vector<std::size_t> lps(p.size(), 0);
    std::size_t len = 0, i = 1;
    while (i < p.size()) {
        if (p[i] == p[len]) lps[i++] = ++len;
        else if (len != 0) len = lps[len - 1];
        else lps[i++] = 0;
    }
    return lps;
}

int main() {
    for (auto n : computeLPS("ABABAC")) std::cout << n << ' ';
    std::cout << '\n';
}
~~~

期待出力は0 0 1 2 3 0です。lenが非ゼロで新しい文字を延長できない場合は次に短い境界へ移動します。

## 検索（C++）
iをテキスト、jをパターンの添字とします。一致すれば前進、不一致でj>0ならLPS[j−1]に短縮し、j=0ならiを進めます。jがパターン長に到達したらi−jを記録し、LPSで戻って重複一致を保持します。

~~~cpp
#include <iostream>
#include <string>
#include <vector>

std::vector<std::size_t> computeLPS(const std::string& p) {
    std::vector<std::size_t> lps(p.size(), 0);
    for (std::size_t i = 1, len = 0; i < p.size();) {
        if (p[i] == p[len]) lps[i++] = ++len;
        else if (len) len = lps[len - 1];
        else lps[i++] = 0;
    }
    return lps;
}
std::vector<std::size_t> search(const std::string& t,
                                const std::string& p) {
    std::vector<std::size_t> matches;
    if (p.empty()) return matches; // explicit policy: empty pattern ignored
    const auto lps = computeLPS(p);
    for (std::size_t i = 0, j = 0; i < t.size();) {
        if (t[i] == p[j]) {
            ++i; ++j;
            if (j == p.size()) {
                matches.push_back(i - j);
                j = lps[j - 1]; // retain overlapping suffix
            }
        } else if (j) j = lps[j - 1];
        else ++i;
    }
    return matches;
}
int main() {
    for (auto i : search("ABABDABACDABABCABAB", "ABABCABAB"))
        std::cout << "Match at " << i << '\n';
    for (auto i : search("AAAAA", "AAA"))
        std::cout << "Overlap at " << i << '\n';
}
~~~

期待出力はMatch at 10、続いてOverlap at 0、1、2です。このAPIでは空パターンを無視する仕様を明示しています。他のAPIでは別仕様も可能です。

## 計算量と注意点
テキスト長N、パターン長Mについて、前処理O(M)、検索O(N)（結果出力を除く）、追加領域O(M)です。添字の進行と失敗時の短縮によって繰り返しの多い入力でも総進行は線形です。単純探索は最悪O(NM)です。一度だけ短い文字列を検索するならライブラリが高速な場合もありますが、KMPは予測可能な上限を持ちます。

複数パターンには[Aho–Corasick法](/algorithm/aho-corasick/)も検討するとよいでしょう。C++例はバイトを比較します。利用者に見える文字単位の添字が必要なら正規化、デコード、添字変換の方針を合わせます。
