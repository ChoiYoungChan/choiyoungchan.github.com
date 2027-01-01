---
layout: single
lang: ja
locale: ja-JP
title: "KV Cacheのメモリ計算：PrefillとDecodeの推論コスト"
excerpt: "K/Vの再利用、キャッシュ容量とGQA、推論の測定方法を整理する。"
description: "K/Vの再利用、キャッシュ容量とGQA、推論の測定方法を整理する。"
permalink: /ja/ai/llm-kv-cache-prefill-decode-memory/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 01:01:13 +0900
last_modified_at: 2027-01-01 12:30:20 +0900
---

## 生成トークンが増えるとなぜGPUメモリも増えるのか？

自己回帰型言語モデルは既読トークンを基に次のトークンを生成する。入力全体を毎回処理すると以前のattentionのkeyとvalueを繰り返し計算することになる。KV cacheは各層の以前のK/Vを保持し、新しい位置で再利用する仕組みである。

最初のプロンプトを処理するprefillでは複数位置を並列処理できるが、decodeでは新しいトークンがそれ以前のトークンに依存する。

## 1. キャッシュメモリの近似

層数L、バッチB、保存済み系列長S、KVヘッド数H_kv、ヘッド次元D、要素あたりバイト数bのとき：

```text
M = 2 × L × B × S × H_kv × D × b bytes
```

係数2はKとVの両方を保持するためである。Qヘッド数とKVヘッド数が異なるGQAモデルでは実際のKVヘッド数を用いる。

```python
def kv_cache_gib(layers, batch, seq, kv_heads, head_dim, bytes_per):
    return (2 * layers * batch * seq * kv_heads
            * head_dim * bytes_per) / 1024**3

# 例: 32 layers, FP16 cache, 4096 tokens
print(kv_cache_gib(32, 1, 4096, 8, 128, 2))
# 0.5 GiB
print(kv_cache_gib(32, 1, 4096, 32, 128, 2))
# 2.0 GiB
```

Qヘッド数が等しくてもKVヘッド数によってキャッシュ容量は大きく変わる。実際のメモリにはモデルの重み、一時的な演算領域、アラインメント、キャッシュ管理用メタデータ、GPU allocatorのオーバーヘッドも加わる。

## 2. 計算量の比較

単純なattentionのprefillでは長さSのトークンペアを計算するため、ヘッドあたりの計算量は概ねO(S²D)に比例する。新しい一つのqueryはキャッシュ内のS個のkeyと比較するのでdecodeのattentionはヘッドあたりO(SD)となり、以前のK/Vの再計算も省ける。総FLOPsはfeed-forward、projection、モデル構造による。

キャッシュがあってもdecodeのコストが系列長と無関係になるわけではない。attentionの計算量とキャッシュ読み出しのメモリ帯域コストは増加し得る。

## 3. 実際の比較シナリオ

- モデル、dtype、GPU環境を固定する。
- プロンプト長512、2048、4096でTTFT（最初のトークンまでの時間）、decode tokens/s、ピークメモリを記録する。
- バッチ1と複数同時リクエストを比較する。
- 生成長を固定し、条件ごとにウォームアップする。

同じプロンプトを繰り返す場合、prefix cachingによる初期計算の再利用を確認する。ユーザー間でキャッシュを共有する設計ではアクセス権限とデータ分離も考慮する。

## 4. 注意点

キャッシュ量子化、sliding-window attention、paged cacheは異なるコスト削減策である。保持トークン範囲や数値精度を変更する方法はモデル品質に影響し得るため、運用要件に合わせて検証する。

GiBとGBを区別し、コンテキスト上限、同時リクエスト数、生成長をまとめて考慮する。推論サーバーで実際のメモリ使用量と照合する。

## 参考資料

- [Vaswani et al., Attention Is All You Need (2017)](https://arxiv.org/abs/1706.03762)
- [Ainslie et al., GQA: Training Generalized Multi-Query Transformer Models (2023)](https://arxiv.org/abs/2305.13245)
- [Kwon et al., Efficient Memory Management for LLM Serving with PagedAttention (2023)](https://arxiv.org/abs/2309.06180)
