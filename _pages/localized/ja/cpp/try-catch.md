---
layout: single
lang: ja
locale: ja-JP
title: "C++ の try、throw、catch：例外処理と復旧の境界"
excerpt: "型付き例外による実行時障害の処理、解放と性能の限界を理解します。"
description: "型付き例外による実行時障害の処理、解放と性能の限界を理解します。"
permalink: /ja/cpp/try-catch/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-12-16
last_modified_at: 2027-01-01
---

## 例外とは

C++ の例外は障害や例外的な条件を報告するため明示的に投げられる値です。構文エラーとは異なり、未定義動作全般を捕捉するものでもありません。C ではステータスコードが一般的ですが、C++ は try/throw/catch も提供します。

try は例外を扱いたい処理の範囲、throw は例外オブジェクトの伝播開始、catch は一致する例外の受け取りと処理を表します。コピーやスライシングを避けるには const 参照で受け取ります。

## 実行可能な例

```cpp
#include <iostream>
#include <stdexcept>

int divide(int a, int b) {
    if (b == 0) throw std::invalid_argument("division by zero");
    return a / b; // small illustrative integer inputs
}

int main() {
    for (int divisor : {2, 0, 5}) {
        try {
            std::cout << divide(10, divisor) << '\n';
        } catch (const std::invalid_argument& e) {
            std::cerr << "Invalid input: " << e.what() << '\n';
        } catch (const std::exception& e) {
            std::cerr << "Unexpected failure: " << e.what() << '\n';
        }
    }
}
```

期待結果は 5、ゼロ除算の不正入力メッセージ、2 です。stdout と stderr が別ストリームなので表示順の混在は環境によって異なります。既知の障害から復帰してループは継続します。派生型など具体的な例外の catch を基底型より前に置きます。

## 復旧と自動巻き戻しは別

スタック巻き戻しにより構築済みの自動オブジェクトは破棄されます（RAII）。しかし DB の更新や送信済みメッセージ、ファイル上書きなどは自動では元に戻りません。必要に応じてトランザクションとスコープ管理の資源ハンドルを利用します。サーバではリクエスト単位の境界で例外を扱い、一件の失敗で他の処理を停止させない設計が可能ですが、ログと状態の一貫性は維持します。

## 性能と選択

多くの実装では正常経路の try 自体に目立つ毎回の負荷がなく、実際の throw と巻き戻しが高価になります。すべての try が遅いと決めつけず計測します。頻繁に予測される不正入力には明示的な検査やエラー値も選択し、例外は意味のある障害の伝播に利用します。未知の例外を黙って無視したり、メモリ破壊から catch で回復できると仮定したりしないでください。
