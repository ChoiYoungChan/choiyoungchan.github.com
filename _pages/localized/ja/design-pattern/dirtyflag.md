---
layout: single
lang: ja
locale: ja-JP
title: "C++ の Dirty Flag パターン：必要になるまで高価な再計算を遅延する"
excerpt: "派生データをキャッシュし、入力変更時に無効化する変換行列の実例です。"
description: "派生データをキャッシュし、入力変更時に無効化する変換行列の実例です。"
permalink: /ja/design-pattern/dirtyflag/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-01-15
last_modified_at: 2027-01-01
---

## Dirty Flag パターンとは

元データが派生結果の計算後に変更されたかを記録し、必要なときだけ再計算する最適化手法です。「洗濯が必要」と札を付けた洗濯かごのように dirty の場合のみ計算し、clean なら結果を再利用します。複数回の更新を一回の高価な計算にまとめられます。

## 構成とライフサイクル

- 元データ：計算への入力。
- Dirty Flag：キャッシュが古いことを示す真偽値。
- 計算とキャッシュ：派生結果および計算処理。

初期化時は有効な結果が既に存在しない限り dirty とします。変更操作はキャッシュを無効化し、読み出し時にフラグを検査します。必要な場合は再計算し、成功した後でのみフラグを clean にします。それ以外は前回結果を再利用します。

## 例：平行移動行列のキャッシュ

```cpp
#include <array>
#include <cassert>
#include <iostream>

class Transform {
    float x_, y_, z_;
    bool dirty_ = true;
    using Matrix = std::array<float, 16>;
    Matrix matrix_{};
    int computations_ = 0;

public:
    Transform(float x, float y, float z) : x_(x), y_(y), z_(z) {}

    void SetPosition(float x, float y, float z) {
        if (x_ == x && y_ == y && z_ == z) return;
        x_ = x; y_ = y; z_ = z;
        dirty_ = true;
    }

    Matrix GetMatrix() {
        if (dirty_) {
            std::cout << "Calculating matrix...\n";
            matrix_ = {1,0,0,x_, 0,1,0,y_, 0,0,1,z_, 0,0,0,1};
            ++computations_;
            dirty_ = false;
        }
        return matrix_;
    }

    int Computations() const { return computations_; }
};

int main() {
    Transform transform(1,2,3);
    auto first = transform.GetMatrix();
    auto second = transform.GetMatrix();
    assert(first == second && transform.Computations() == 1);

    transform.SetPosition(4,5,6);
    auto third = transform.GetMatrix();
    assert(third[3] == 4 && third[7] == 5 && third[11] == 6);
    assert(transform.Computations() == 2);
}
```

簡略化した行優先 4×4 平行移動行列で、回転とスケールは省略しています。この規約では平行移動成分は添字 3、7、11 です。"Calculating matrix..." は初回取得時と SetPosition による変更後の初回取得時の二回のみ表示されます。連続した読み出しや同一座標の代入では再計算しません。配列を値で返すことで内部領域への不適切な変更や古い借用ポインタの保持を避けます。

## 長所とトレードオフ

CPU の反復計算を減らし、キャッシュ効果が得られ、比較的簡単に実装できます。一方、フラグ確認、追加の保存領域、無効化処理が必要で、計算自体が安価なら効果が小さい場合もあります。すべての変更経路で関連キャッシュを無効化します。親の Transform 変更で子孫の行列も古くなる場合があります。

並行処理では入力・フラグ・結果を一緒に同期する必要があります。atomic フラグだけでは行列のデータ競合や、別スレッドによる更新がフラグ解除で失われる問題を防げません。共有する場合はロック、あるいは所有権が明確なバージョン付き公開プロトコルを使います。

## 活用例

- グラフィックス：位置、回転、スケールの変更時のみ行列を計算。
- ゲームエンジン：境界や派生物理属性を再計算。物理シミュレーション本体には継続的な時間ステップが必要な場合があります。
- UI：内容やレイアウト変更時に再描画。
- データ同期：変更レコードを転送対象として記録し、応答確認・再試行は別途処理。

反復読み出し、読み出し前の複数更新、同一入力、初期化、計算失敗をテストします。経過時間だけでなく再計算回数と実際の計算原価を測定しましょう。
