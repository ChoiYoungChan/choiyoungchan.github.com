---
layout: single
lang: ja
locale: ja-JP
title: "AIが生成したコードを検証する：Git diffと単体テストの実践ガイド"
excerpt: "AIの完了メッセージではなくGit diff、変更範囲、再現テストと実行結果で品質を検証します。"
description: "AIの完了メッセージではなくGit diff、変更範囲、再現テストと実行結果で品質を検証します。"
permalink: /ja/ai/ai-coding-git-diff-test/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## コードを変更しても不具合修正の証明にはならない

AIコーディングツールは数秒で数十行を生成できますが、意図しないファイル変更や正常機能への回帰を引き起こす場合があります。例えば在庫管理の負数注文を修正した際に在庫がちょうど0になる正当な取引まで拒否すれば、別の不具合が生じます。

重要なのは変更範囲確認、失敗再現、正常・境界入力のテスト、実際の入口での動作確認です。完了メッセージや変更行数だけでは判断できません。

## 1. 作業前の基準を記録

```bash
git status --short
git rev-parse --short HEAD
```

変更済み/未追跡ファイルと現在のコミットを確認します。編集中のファイルを記録し、上書きされないようにします。指示は具体的にします。

```text
目標：注文数量が0以下なら拒否。
変更範囲：inventory.pyと関連単体テスト。
維持条件：注文数量と在庫が一致する場合は正常処理。
検証：負数、0、正常数量、在庫超過をテスト。
```

## 2. Git diffによる変更確認

| コマンド | 確認内容 |
| --- | --- |
| git status --short | 変更・追加・削除・未追跡ファイル |
| git diff --stat | 未ステージ変更のサイズと一覧 |
| git diff -- inventory.py | 対象ファイルの未ステージ変更 |
| git diff --cached | ステージ済み変更 |
| git diff --check | 未ステージ変更の空白エラー |

git diffだけでは未追跡ファイルやステージ済み変更を見落とします。空白チェックは業務ロジックや脆弱性のテストではありません。

## 3. Pythonで失敗を再現して修正

修正前 inventory.py：

```python
def reserve_stock(available: int, quantity: int) -> int:
    if quantity > available:
        raise ValueError("Insufficient stock")
    return available - quantity
```

```python
print(reserve_stock(10, -3))  # 13
```

負数の注文で在庫が10から13へ増え、不具合を再現できます。

修正後 inventory.py：

```python
def reserve_stock(available: int, quantity: int) -> int:
    if available < 0:
        raise ValueError("Invalid stock")
    if quantity <= 0:
        raise ValueError("Invalid quantity")
    if quantity > available:
        raise ValueError("Insufficient stock")
    return available - quantity
```

例では整数入力が前提です。外部入力を受けるAPIなら境界でも型・形式を検査します。

## 4. 正常・境界・異常入力をテスト

修正対象と維持すべき動作を共に検証します。test_inventory.pyを用意します。

```python
import unittest
from inventory import reserve_stock


class ReserveStockTests(unittest.TestCase):
    def test_normal_order(self):
        self.assertEqual(reserve_stock(10, 3), 7)

    def test_exact_stock(self):
        self.assertEqual(reserve_stock(10, 10), 0)

    def test_invalid_quantity(self):
        for quantity in (0, -3):
            with self.subTest(quantity=quantity):
                with self.assertRaises(ValueError):
                    reserve_stock(10, quantity)

    def test_insufficient_stock(self):
        with self.assertRaises(ValueError):
            reserve_stock(2, 3)

    def test_invalid_stock(self):
        with self.assertRaises(ValueError):
            reserve_stock(-1, 1)


if __name__ == "__main__":
    unittest.main()
```

二つのファイルを同じフォルダーに保存し実行します。

```bash
python -m unittest -v test_inventory
```

五つのテストがすべて通ることが期待され、subTestによって六つの入力を確認します。

| 在庫、注文数 | 期待値 |
| --- | --- |
| (10,3) | 7 |
| (10,10) | 0 |
| (10,0) | ValueError |
| (10,-3) | ValueError |
| (2,3) | ValueError |
| (-1,1) | ValueError |

旧実装では不正注文に対するテストの一部が失敗します。修正前に失敗し修正後に成功する回帰テストは再発を検出できます。DBで持つ在庫に複数利用者が注文するなら、実ストレージと接続して原子的な在庫引当、トランザクション、重複要求も検証します。

## 5. テスト成功と実動作を区別

単体テストは関数、統合テストはAPIやDB等の連携、E2Eテストは利用者の実際の入口から最終結果を確認します。在庫関数が成功しても古いAPIにボタンが接続されていたり、デプロイが旧版のままでは問題は解決しません。

コミット前に確認：

- [ ] 意図したファイル以外は変更されていない。
- [ ] 旧不具合の再現テストが存在。
- [ ] 正常・境界入力も成功。
- [ ] 実際の入口から結果を確認済み。
- [ ] 秘密鍵、個人データ、仮ファイルが含まれない。

必要な変更のみをステージします。

```bash
git add inventory.py test_inventory.py
git diff --cached --stat
git diff --cached --check
git commit -m "Fix stock reservation quantity validation"
```

GUIなら[GitHub Desktopの使用方法](/git/github-desktop/)も参照できます。

## 要点

問題再現、最小限の修正、実入力と出力の比較が効率的です。小規模修正の依頼で広範なリファクタリングを行ったり、テストを通すため要件を変えたりするケースに注意します。テスト数より重要な動作と失敗条件をカバーしているかが重要です。

## 参考資料
- [Git公式文書: git status](https://git-scm.com/docs/git-status)
- [Git公式文書: git diff](https://git-scm.com/docs/git-diff)
- [Python公式文書: unittest](https://docs.python.org/3/library/unittest.html)
