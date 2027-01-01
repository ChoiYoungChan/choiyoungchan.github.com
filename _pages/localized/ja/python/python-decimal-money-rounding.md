---
layout: single
lang: ja
locale: ja-JP
title: "Python Decimalによる正確な金額計算と丸め方針"
excerpt: "floatの表現誤差、文字列からのDecimal生成、quantize、丸め規則とテストを学びます。"
description: "floatの表現誤差、文字列からのDecimal生成、quantize、丸め規則とテストを学びます。"
permalink: /ja/python/python-decimal-money-rounding/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 20:11:47 +0900
---

## 0.1 + 0.2 が期待値と一致しない場合

二進浮動小数点では多くの十進小数を正確に表せません。センサや科学計算で生じる小さな誤差は許容誤差で扱える場合がありますが、金額では明示的な単位と丸め方針が必要です。

```python
print(0.1 + 0.2)  # 一般的な Python float の結果: 0.30000000000000004
from decimal import Decimal

assert Decimal("0.1") + Decimal("0.2") == Decimal("0.3")
```

Decimal は十進表現を扱います。Decimal(0.1) は二進浮動小数点で既に近似された値を変換するため、Decimal("0.1") と異なる場合があります。外部金額は文字列または最小通貨単位の整数から変換します。

## 1. 丸め規則を明示

```python
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN

cent = Decimal("0.01")
x = Decimal("2.345")
assert x.quantize(cent, rounding=ROUND_HALF_UP) == Decimal("2.35")
assert x.quantize(cent, rounding=ROUND_HALF_EVEN) == Decimal("2.34")
```

ROUND_HALF_UP は正確な中間値をゼロから離れる方向に丸めます。ROUND_HALF_EVEN は同距離の場合に末尾の桁が偶数になるように丸めます。取引条件や管轄の税計算規則に合う方式を使います。

## 2. 単価と数量を組み合わせる

架空の価格計算で単価と数量を掛け、最終金額を小数2桁にします。

```python
from decimal import Decimal, ROUND_HALF_UP

def line_total(price: str, quantity: int) -> Decimal:
    amount = Decimal(price)
    if not amount.is_finite() or amount < 0:
        raise ValueError("invalid amount")
    if type(quantity) is not int or quantity < 0:
        raise ValueError("invalid quantity")
    return (amount * quantity).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

assert line_total("12.345", 2) == Decimal("24.69")
assert line_total("0.005", 1) == Decimal("0.01")
```

個別に丸めた金額の合計と、丸め前の合計を一度丸める結果は異なる場合があります。0.005 が二つなら個別丸めの和は0.02、全体を丸めると0.01です。適切な計算順序は業務要件で決めます。

Decimal も演算コンテキストの有効桁数 precision に応じて丸められることがあります。任意の長い値やすべての除算が常に正確とは限りません。

## 3. JSON 境界で確認する

```python
import json
from decimal import Decimal

obj = json.loads('{"price": 12.345}', parse_float=Decimal)
assert obj["price"] == Decimal("12.345")
```

外部APIが通貨の最小単位整数または金額文字列を規定していれば、その契約を使用します。通貨によっては小数2桁とは限りません。

## 4. テスト項目

- 価格0、最小許容値、数量0、最大値、不正入力。
- 丸めの中間値、返金を扱うなら負数の丸め。
- 割引・税・運送費の適用順。
- 項目合計と注文合計が合意された会計規則に合うか。
- 保存・再読込後の通貨と金額が同じか。

Decimal は表現と計算の問題を扱う道具です。どの単位でいくら請求し、いつ丸めるかはドメイン規則として別途文書化します。

## 参考資料

- [Python decimal公式ドキュメント](https://docs.python.org/3/library/decimal.html)
- [Python JSON: parse_float](https://docs.python.org/3/library/json.html)
