---
layout: single
lang: ja
locale: ja-JP
title: "C++ のベクトル化と自動ベクトル化：SIMD、アラインメント、計測"
excerpt: "SIMD とコンパイラの自動ベクトル化を理解し、端数処理を含む AVX の例を確認します。"
description: "SIMD とコンパイラの自動ベクトル化を理解し、端数処理を含む AVX の例を確認します。"
permalink: /ja/cpp/vectorization/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-14
last_modified_at: 2027-01-01
---

## ベクトル化とは

SIMD（Single Instruction, Multiple Data）は一つのベクトル命令で複数データを扱います。ベクトル化ループは要素群をレジスタに読み込み、ベクトル演算を適用して結果を格納します。メモリ帯域、依存関係、その他の負担が許せば反復計算の処理量を増やせます。

## 長所と限界

演算処理量の向上とベクトル演算の簡潔さが長所です。一方、実装の複雑さ、アラインメント、データ依存性、移植性が制約になります。a[i]=a[i−1]+b[i] のような反復間依存は単純な SIMD 化を妨げます。分岐にはマスクや選択演算が必要なことがあり、解析しにくい関数呼び出しもベクトル化を阻害します。

可能なら連続メモリ配置を用います。一部の整列命令は 16 や 32 バイト境界のアドレスを必要とするため alignas や整列された確保を使用しますが、非整列ロードを使える CPU もあり、必ずしも整列が必須ではありません。SSE、AVX、AVX2、AVX-512 は異なる ISA 機能であり、CPU が対応するものを使います。intrinsic はアーキテクチャ間の移植性を低下させます。

## 自動ベクトル化

最適化コンパイラはループ、依存性、エイリアス、境界、型を解析して明示的 intrinsic なしに SIMD 命令を生成します。連続かつ独立したデータに対する単純なカウントループが良い候補です。最適化レベル、コンパイラとバージョンに依存し、すべてのループが変換されるわけではありません。

GCC -fopt-info-vec や MSVC /Qvec-report などの報告で実際のベクトル化を確認します。一般に -O2 や -O3 などの最適化で該当パスが有効になります。-ffast-math は浮動小数点のセマンティクスを変える変換を許すことがあり、数値的意味が重要なら速度だけで有効にしないようにします。

## 修正済み AVX の例

```cpp
#include <iostream>
#include <cstddef>
#include <immintrin.h>

// Requires AVX support at runtime; compile with -mavx or an equivalent target.
void add_arrays(const float* a, const float* b, float* c, std::size_t n) {
    std::size_t i = 0;
    for (; n - i >= 8; i += 8) {
        __m256 va = _mm256_loadu_ps(a + i);
        __m256 vb = _mm256_loadu_ps(b + i);
        _mm256_storeu_ps(c + i, _mm256_add_ps(va, vb));
    }
    for (; i < n; ++i) c[i] = a[i] + b[i];
}

void add_scalar(const float* a, const float* b, float* c, std::size_t n) {
    for (std::size_t i = 0; i < n; ++i) c[i] = a[i] + b[i];
}

int main() {
    float a[9] = {1,2,3,4,5,6,7,8,9};
    float b[9] = {9,10,11,12,13,14,15,16,17};
    float c[9]{};
    add_arrays(a,b,c,9);
    for (float x : c) std::cout << x << ' ';
    std::cout << '\n';
}
```

元の例は通常のスタック配列に整列保証なしで整列ロードを使い、n が 8 の倍数であると仮定していました。この例では非整列ロード・ストアと端数用スカラーループを使います。浮動小数点加算命令は AVX が必要で、AVX2 固有ではありません。対応 x86 環境で g++ -O3 -mavx main.cpp -o app とコンパイルします。期待値は 10 12 14 16 18 20 22 24 26 です。

AVX 非対応の CPU や OS では AVX 版を実行しないでください。移植性のある製品では実行時または配備時に対応実装を選択し、スカラー版を保持します。

## 検証とベンチマーク

0、小規模、端数あり、大規模の配列で add_scalar と結果を比較します。各配列が有効な境界を持ち、別々であることを確認します（重複を許す場合は契約を定義）。現実的なサイズとキャッシュ条件で繰り返し計測し、コンパイラ報告やアセンブリも調べます。メモリ帯域が律速なら SIMD で必ず高速になるわけではありません。先にスカラー参照実装でデバッグしましょう。
