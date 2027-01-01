---
layout: single
lang: ja
locale: ja-JP
title: "C++ のスコープと名前の可視性：ブロック・名前空間・関数・クラス"
excerpt: "識別子を使える範囲をオブジェクト寿命・リンケージと区別します。"
description: "識別子を使える範囲をオブジェクト寿命・リンケージと区別します。"
permalink: /ja/cpp/scope/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-10-02
last_modified_at: 2027-01-01
---

## スコープとは

スコープはプログラム中で名前を利用できる範囲を示します。記憶域期間、オブジェクトの寿命、リンケージに関係しますが、同一ではありません。元の解説で取り上げた五つの種類を整理します。

### ブロックスコープ

中括弧内で宣言した変数は通常、宣言位置からブロックの末尾、および内側のブロックで利用できます。内側の名前が外側の名前を隠すこともあります。

### ファイル／グローバルと名前空間スコープ

関数やクラスの外の宣言は通常名前空間スコープです。外部リンケージを持つ名前は適切な宣言を通して別の翻訳単位でも同じ実体を参照できます。名前空間内の static は内部リンケージを持ち翻訳単位内に限定されます。無名名前空間も用いられます。スコープとリンケージは別概念です。

### 関数スコープ

ラベルは典型的な関数スコープです。goto のラベルはジャンプに関する制約の下で同じ関数内から参照でき、関数の外では見えません。通常の関数内変数はブロックスコープです。

### 関数プロトタイプスコープ

宣言に含まれる仮引数名は省略できます。仮引数名の宣言範囲は関数宣言子の末尾までであり、一つの引数リスト内で名前を重複させません。

### クラススコープ

メンバはクラススコープおよびアクセス規則に従います。クラス外でメンバを定義するには Class::member を用います。別の名前によって隠されたグローバル名には :: を明示的に付けることができます。

## サンプルコード

```cpp
#include <iostream>

int number = 1;                   // namespace/global scope
int Function(int number);        // parameter name in declaration

class SampleClass {
    int m_number = 10;            // class scope
public:
    void Result();
};

void SampleClass::Result() {
    std::cout << m_number << ' ' << ::number
              << ' ' << Function(m_number) << '\n';
}

int Function(int number) { return number; }

int main() {
    int temp = 2;                 // block scope
    std::cout << number << ' ' << temp << '\n';
    {
        int local = 3;           // nested block scope
        std::cout << number << ' ' << temp << ' ' << local << '\n';
        goto done;
    }
done:                            // function-scope label
    SampleClass obj;
    obj.Result();
    std::cout << Function(5) << '\n';
}
```

期待される出力：

    1 2
    1 2 3
    10 1 10
    5

元の例にあった存在しないグローバルメンバ、未定義関数呼び出しを修正し、標準の int main を使用しています。goto はラベルの範囲を示すためだけの例で、通常は構造化された制御フローを優先します。ブロック内 static 変数は可視範囲が限定されても静的記憶域期間を持つため、スコープと寿命が別概念であることが分かります。
