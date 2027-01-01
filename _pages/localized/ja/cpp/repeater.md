---
layout: single
lang: ja
locale: ja-JP
title: "C++ のループまとめ：for、範囲 for、while、do-while"
excerpt: "適切な反復形式を選び、参照と終了条件の誤りを避けます。"
description: "適切な反復形式を選び、参照と終了条件の誤りを避けます。"
permalink: /ja/cpp/repeater/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-11-12
last_modified_at: 2027-01-01
---

## なぜ反復処理を使うか

カウンタの表示や配列・vector・list の処理を毎回手書きすると冗長で入力数の変化にも対応できません。ループによって同じ操作と終了条件を簡潔に記述できます。

## 1. for 文

基本形式は for (初期化; 条件; 更新) { 本体 } です。初期化は一度、条件は各反復前、更新は各反復後に実行されます。各式を省略してもセミコロン二つは必要です。for (;;) は break などで抜けるまで無限ループです。更新式を省略するなら本体で状態を変化させます。

## 2. 範囲ベース for

C++11 の範囲 for は対象範囲の要素を順番に取り出します。for (auto n : values) はコピーなので n を変えても元データは変わりません。for (auto& n : values) は参照で変更でき、for (const auto& n : values) はコピーを避けつつ読み取り専用の参照にします。

## 3. while 文

while(condition) は本体より先に条件を検査し、for (; condition;) と対応します。入力や状態の変化によって反復回数が決まる処理に便利です。

## 4. do-while 文

do { 本体 } while(条件); は本体の後で条件を検査するので最低一度実行されます。メニュー表示や入力検証に適し、最後のセミコロンが必要です。元の入力例では条件が逆だったため、六未満を受け付ける場合は六以上の間に再入力します。

## 完全な例

```cpp
#include <iostream>
#include <array>

int main() {
    // Count-controlled loop
    for (int i = 0; i < 10; ++i) std::cout << i << ' ';
    std::cout << '\n';

    // Read into elements by reference
    std::array<int, 10> input{};
    for (auto& n : input) {
        if (!(std::cin >> n)) return 1;
    }
    int sum = 0;
    for (const auto& n : input) sum += n;
    std::cout << "sum = " << sum << '\n';

    // Same 0..9 iteration with while
    int i = 0;
    while (i < 10) std::cout << i++ << ' ';
    std::cout << '\n';

    int total = 0, j = 1;
    while (j <= 100) total += j++;
    std::cout << total << '\n'; // 5050

    // Prompt at least once; accept a number below 6
    int answer;
    do {
        std::cout << "Enter a number below 6: ";
        if (!(std::cin >> answer)) return 1;
    } while (answer >= 6);
}
```

整数十個を入力した後で回答値を入力します。最初と三つ目のループは 0〜9 を表示し、合計は十個の入力に対応し、次の総和は常に 5050 です。不正入力では無限ループを避けて終了します。空の範囲、不正な数値、最初から条件を満たす入力などの境界条件も検証しましょう。
