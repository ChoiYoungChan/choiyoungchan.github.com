---
layout: single
lang: ja
locale: ja-JP
title: "C++ RAII：例外発生時もファイル・メモリ・ロックを安全に解放する"
excerpt: "資源の取得と解放をオブジェクトの寿命に結び付けるファイル・mutex の実例です。"
description: "資源の取得と解放をオブジェクトの寿命に結び付けるファイル・mutex の実例です。"
permalink: /ja/cpp/cpp-raii-resource-cleanup/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## メモリ以外の資源も解放が必要

ファイルを開く、あるいは mutex を取得すると、不要になった時点で解放する責任が発生します。途中の return や例外により手動解放が飛ばされると、ファイルが開いたままになったり他の処理がロック待ちになったりします。

RAII（Resource Acquisition Is Initialization）は資源取得をオブジェクトの初期化に、解放を破棄に結び付ける方式です。通常のスコープ離脱でも例外時のスタック巻き戻しでも、所有するローカルオブジェクトが破棄されれば資源が解放されます。

## 1. ファイル出力ストリーム

```cpp
#include <fstream>
#include <stdexcept>

void write_report(const bool fail) {
    std::ofstream file("report.txt");
    if (!file) {
        throw std::runtime_error("Cannot open report");
    }

    file << "Report started\n";
    if (fail) {
        throw std::runtime_error("Report failed");
    }
    file << "Report completed\n";
    file.close();
    if (!file) {
        throw std::runtime_error("Write failed");
    }
}
```

write_report が例外を投げても、スタック上のストリームが資源を解放します。正常経路の明示的な close と状態確認では、閉じる際のエラーも検出できます。ただし RAII は既に書き込んだバイトを巻き戻したり永続化を保証したりするものではありません。原子的な更新が必要なら、一時ファイルへの書き込みと結果の確認後に適切な置換を行います。

## 2. mutex に RAII を適用する

手動 lock/unlock の組み合わせは例外経路で壊れやすいものです。std::lock_guard は初期化時にロックし、破棄時にアンロックします。

```cpp
#include <iostream>
#include <mutex>
#include <stdexcept>

std::mutex counter_mutex;
int counter = 0;

void update(bool fail) {
    std::lock_guard<std::mutex> guard(counter_mutex);
    if (fail) {
        throw std::runtime_error("update failed");
    }
    ++counter;
}

int main() {
    try {
        update(true);
    } catch (const std::exception& e) {
        std::cout << e.what() << '\n';
    }
    update(false);
    std::cout << "counter = " << counter << '\n';
}
```

GCC または Clang でコンパイル・実行します。

```bash
g++ -std=c++17 -pthread main.cpp -o app
./app
```

期待される出力：

```text
update failed
counter = 1
```

最初の update では例外が発生しますが、巻き戻し時に guard が mutex を解放します。次回は再び取得して counter を増加させられます。最後の読み出しは同一スレッドで行います。実際に複数スレッドで読み書きするなら読み出し側もロック規約に従う必要があります。

## 3. 標準 RAII 型を優先する

| 資源 | 管理用の型 |
| --- | --- |
| 動的メモリ | std::unique_ptr、std::vector |
| ファイル | std::ifstream、std::ofstream |
| mutex の所有権 | std::lock_guard、std::unique_lock |

独自の所有権型を作成する際はコピーとムーブの動作を明確にし、同じ資源を二重解放しないようにします。標準ハンドルと Rule of Zero を優先しましょう。デストラクタは例外を投げない設計とし、強制終了やクラッシュ時には実行されない場合もあるため永続データの復旧は別に設計します。

## まとめ

RAII は解放を呼び出し側の記憶ではなくオブジェクトの寿命に結び付けます。ポインタだけでなくファイルやロックなどにも適用でき、所有権のスコープは必要な範囲に限定するのが基本です。

## 参考資料

- [C++ Core Guidelines: R.1 Manage resources automatically using resource handles and RAII](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#Rr-raii)
- [C++ Working Draft: class destructors](https://eel.is/c++draft/class.dtor)
