---
layout: single
lang: ja
locale: ja-JP
title: "Python HypothesisによるProperty-Based Testing：予想外の入力を自動検証する"
excerpt: "生成戦略、不変条件、反例縮小を使ってPython関数の予想外の入力を検証します。"
description: "生成戦略、不変条件、反例縮小を使ってPython関数の予想外の入力を検証します。"
permalink: /ja/python/python-hypothesis-property-based-testing/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 01:11:59 +0900
last_modified_at: 2027-01-01 22:53:00 +0900
---

## 数件の例が通過しても全入力で正しいのか

ソート、パーサー、データ変換の正常例・異常例は出発点として有効ですが、広い入力範囲には開発者が想像していなかった境界値が存在することがあります。

Property-based testingは特定入力だけを正答と比較するのではなく、関数が満たすべき性質を定義し、さまざまな入力を生成して検査します。Hypothesisは生成戦略と反例縮小（shrinking）を提供します。

## 1. ソート結果の性質

```python
# pip install pytest hypothesis
from collections import Counter
from hypothesis import given, strategies as st

def sort_values(a):
    return sorted(a)

@given(st.lists(st.integers(), max_size=100))
def test_sort_properties(a):
    result = sort_values(a)
    assert all(x <= y for x, y in zip(result, result[1:]))
    assert Counter(result) == Counter(a)
    assert sort_values(result) == result
```

二つ目の性質は重複要素の個数が保存されることを確認します。昇順になることだけを確認すると入力をすべて消した空リストも通過するため、複数の性質を組み合わせます。

## 2. 反例の自動発見

次の実装はソート前にsetへ変換するため重複要素を失います。

```python
def bad_sort(a):
    return sorted(set(a))

@given(st.lists(st.integers(), max_size=10))
def test_bad_sort(a):
    assert Counter(bad_sort(a)) == Counter(a)
```

例えば[0, 0]は失敗します。Hypothesisは失敗入力を見つけると通常より小さな再現例へ縮小しようとします。最初に見つかる反例は設定によって異なります。契約は重複除去ではなくソートなので有効な反例です。

## 3. 可逆変換のRound-tripテスト

```python
import json

@given(st.dictionaries(st.text(), st.integers(), max_size=20))
def test_json_round_trip(data):
    encoded = json.dumps(data, ensure_ascii=True)
    assert json.loads(encoded) == data
```

JSONが標準対応する文字列キーと整数値に入力を制限しています。tuple、datetime、独自オブジェクトには別のエンコード契約が必要です。

## 4. 実行と活用

```sh
pytest -q
```

先に例の指示どおりpytestとhypothesisをインストールします。bad-sortのテストは意図的に失敗します。全件成功を求める前に修正するか分離します。再現入力から根本原因を確認し、回帰テストを残します。ランダムな試験は完全な数学的証明ではありません。外部状態を使う場合はサイズ・実行時間を制限し、テスト専用リソースを使用します。

明確な例、境界値、性質ベースのテストを組み合わせるとプログラムの不変条件を広く検証できます。

### 練習

逆順でソートする実装や負数を落とす実装で、どの性質が検出するか試しましょう。重複、空リスト、極端な整数を明示的な例に追加します。生成される特定の反例やテストの順番には依存しないようにします。

## 参考資料

- [Hypothesis Quickstart](https://hypothesis.readthedocs.io/en/latest/quickstart.html)
- [Hypothesis strategies](https://hypothesis.readthedocs.io/en/latest/reference/strategies.html)
