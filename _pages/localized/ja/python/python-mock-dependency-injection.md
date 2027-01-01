---
layout: single
lang: ja
locale: ja-JP
title: "Python unittest.mockと依存性注入で外部APIなしの単体テストを行う"
excerpt: "正常応答、異常な料金、タイムアウト、外部メソッド呼び出しを再現可能なPythonテストで検証します。"
description: "正常応答、異常な料金、タイムアウト、外部メソッド呼び出しを再現可能なPythonテストで検証します。"
permalink: /ja/python/python-mock-dependency-injection/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:46:00 +0900
---

## テストのたびに外部APIへ接続する必要はあるか

配送料、為替、決済状況の機能ではサーバーや通信状況によってテスト結果が変わることがあります。本当に確かめたいのは外部サーバーそのものではなく、アプリが結果を正しく処理するかもしれません。Mockは外部呼び出しを置き換え、依存性注入は必要なオブジェクトを内部で生成せず外から渡す設計です。組み合わせると実サーバーなしに障害を再現できます。

## 1. 独立して検証可能な関数を作る

注文小計に配送料を加える関数を作ります。配送料提供オブジェクトのquote()を郵便番号で呼び出します。入力検証・計算はAPI実装から分けます。

**order.py**

```python
def total_price(subtotal: int, postal_code: str, shipping) -> int:
    if subtotal < 0:
        raise ValueError("Invalid subtotal")
    if not postal_code:
        raise ValueError("Postal code required")

    fee = shipping.quote(postal_code)
    if type(fee) is not int or fee < 0:
        raise ValueError("Invalid shipping fee")
    return subtotal + fee
```

呼び出し側がshippingを注入します。本番では実サービス、テストではMockを指定できます。この例の金額は韓国ウォンの整数です。

## 2. Mockの戻り値と呼び出し記録

**test_order.py**

```python
import unittest
from unittest.mock import Mock
from order import total_price


class OrderTest(unittest.TestCase):
    def test_shipping_quote(self):
        shipping = Mock(spec_set=["quote"])
        shipping.quote.return_value = 3000
        self.assertEqual(total_price(12000, "12345", shipping), 15000)
        shipping.quote.assert_called_once_with("12345")

    def test_invalid_subtotal(self):
        shipping = Mock(spec_set=["quote"])
        with self.assertRaises(ValueError):
            total_price(-1, "12345", shipping)
        shipping.quote.assert_not_called()

    def test_external_timeout(self):
        shipping = Mock(spec_set=["quote"])
        shipping.quote.side_effect = TimeoutError("API timeout")
        with self.assertRaises(TimeoutError):
            total_price(12000, "12345", shipping)

    def test_invalid_fee(self):
        shipping = Mock(spec_set=["quote"])
        shipping.quote.return_value = -100
        with self.assertRaises(ValueError):
            total_price(12000, "12345", shipping)


if __name__ == "__main__":
    unittest.main()
```

二つのファイルを同じフォルダに保存して実行します。

```bash
python -m unittest -v test_order
```

期待結果はネット接続なしに4件すべて通過（OK）することです。最初は合計金額だけでなく、正しい郵便番号を渡したか検証します。不正な小計では外部呼び出しをしないことも確認します。side_effectでタイムアウトを再現すれば実際の障害を待つ必要はありません。

## 3. 実務のMockオプション

| オプション・メソッド | 役割 |
|---|---|
| return_value | 指定した結果を返す |
| side_effect | 例外や関数で呼び出し結果を制御 |
| spec_set | 許可する属性とメソッドを制限 |
| assert_called_once_with | 正確な引数で一度呼んだことを確認 |
| assert_not_called | 呼んでいないことを確認 |

patch()で既に利用している外部関数を置換することもできます。定義元とは限らず、実際に名前を参照する場所を置換します。内部実装に対する過剰なMockは正常なリファクタリングでも壊れます。可能なら依存性を明示し、結果と重要な外部呼び出しを検証します。

## 4. Mockで証明できないもの

このテストは業務処理の正常値・異常値・呼び出し条件を確かめますが、APIの可用性は証明しません。実際の要求形式、認証、接続時間は統合テストで別々に確認します。

### 練習

空の郵便番号、ゼロの小計、boolの配送料に対する境界テストを追加します。boolはintのサブクラスですが、型を直接比較すると拒否できます。本番APIの認証情報は単体テストのfixtureに入れません。契約変更時はインターフェーステストと統合テストを合わせて更新します。

## 参考資料

- [Python unittest.mock公式文書](https://docs.python.org/3/library/unittest.mock.html)
- [Python unittest公式文書](https://docs.python.org/3/library/unittest.html)
- [Git diffと単体テストの実践ガイド](/ai/ai-coding-git-diff-test/)
