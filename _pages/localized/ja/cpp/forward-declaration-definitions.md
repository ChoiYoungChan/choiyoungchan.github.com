---
layout: single
lang: ja
locale: ja-JP
title: "C++ の前方宣言と定義：可視性、関数プロトタイプ、リンケージ"
excerpt: "宣言順序のエラーを解決し、宣言と定義を区別します。"
description: "宣言順序のエラーを解決し、宣言と定義を区別します。"
permalink: /ja/cpp/forward-declaration-definitions/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-01-02
last_modified_at: 2027-01-01
---

## Add をコンパイラが見つけられない理由

main が Add(1,2) を呼び、関数 Add を後で定義して事前宣言しなかったとします。同じソースファイルに本体が存在しても、呼び出し位置の通常の名前探索では見つかりません。Visual C++ なら C3861（識別子が見つからない）となることがあります。定義を main より前に移せば解決しますが、大規模なプログラムで物理的な定義順に依存するのは不便です。

## 前方宣言

前方宣言は定義前に識別子の存在をコンパイラに伝えます。関数プロトタイプには戻り値型、名前、引数型があり、関数本体を持たずセミコロンで終わります。引数名は省略できますが、意図の分かる名前は共同開発に役立ちます。

```cpp
#include <iostream>

int Add(int x, int y); // Declaration

int main() {
    std::cout << "The sum of 1 and 2 is: " << Add(1, 2) << '\n';
}

int Add(int x, int y) { // Definition
    return x + y;
}
```

期待出力：

    The sum of 1 and 2 is: 3

## 宣言と定義の違い

元の文章で逆になっていた説明を修正します。宣言は名前と型を導入し、定義は関数本体を提供するかオブジェクトの記憶領域を定義します。

| コード | 意味 |
| --- | --- |
| int Add(int, int); | 関数の宣言のみ |
| int Add(int x,int y) { return x+y; } | 関数の定義 |
| extern int game_money; | 記憶領域を定義しない変数宣言 |
| int game_money = 0; | 変数の定義 |

すべての定義は宣言ですが、すべての宣言が定義ではありません。再利用する宣言はヘッダに置き、呼び出し側と実装ファイルで取り込み、対応する定義をソースファイルに置きます。定義がなければコンパイルできてもリンク時に失敗する場合があります。複数翻訳単位で非 inline の外部定義を重複させないようにします。

class Engine; のようなクラス前方宣言も、不完全型へのポインタ・参照宣言などで利用できます。値としての生成やメンバアクセスには完全な定義が必要です。
