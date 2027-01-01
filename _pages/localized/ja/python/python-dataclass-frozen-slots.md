---
layout: single
lang: ja
locale: ja-JP
title: "Python dataclass：frozen・slots・default_factoryによる値オブジェクト設計"
excerpt: "自動生成メソッド、可変デフォルト値の分離、不変性、ハッシュ契約と実行時検証を実習します。"
description: "自動生成メソッド、可変デフォルト値の分離、不変性、ハッシュ契約と実行時検証を実習します。"
permalink: /ja/python/python-dataclass-frozen-slots/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:46:00 +0900
---

## データ保持クラスの定型コードを減らす

API応答を内部モデルに変換する際、コンストラクタ、比較、デバッグ出力を毎回記述する必要はありません。Pythonのdataclassは宣言したフィールドから一部のメソッドを生成します。ただし型ヒントは実行時の入力を自動検証しません。

## 1. default_factoryで可変の初期値を分離する

```python
from dataclasses import dataclass, field

@dataclass
class Job:
    id: str
    labels: list[str] = field(default_factory=list)

a = Job("first")
b = Job("second")
a.labels.append("urgent")
assert b.labels == []
```

default_factoryはインスタンス生成時に関数を呼び、別のリストを作成します。同じ可変リストを複数インスタンスで共有する失敗を防ぎ、必要になった時点で割り当てを行います。

## 2. 識別子を値オブジェクトとして表現する

```python
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class ProductKey:
    seller_id: str
    sku: str

    def __post_init__(self):
        if not self.seller_id or not self.sku:
            raise ValueError("seller_id and sku required")

p = ProductKey("seller-001", "SKU-A")
q = ProductKey("seller-001", "SKU-A")
assert p == q
assert len({p, q}) == 1
```

frozen=Trueは属性への代入を禁止する動作を生成するため、基本的な値オブジェクトに適しています。slots=Trueは通常インスタンス別の__dict__を作らず、構造を明確にしメモリ使用量を減らせます（Python 3.10以降）。継承の構成によっては辞書が残ります。

## 3. frozenは深い不変性を保証しない

```python
@dataclass(frozen=True)
class Config:
    tags: list[str]

c = Config(["default"])
c.tags.append("new")  # 内部のリストは依然として可変。
```

不変な値を表すにはtuple[str, ...]などの不変コンテナを使い、内部要素も不変か確認します。Configがfrozenでもリストはハッシュ化できないのでhash(c)は失敗します。使用中にハッシュ値が変わるオブジェクトを辞書キーやset要素にしてはいけません。

```python
@dataclass(frozen=True, slots=True)
class TagConfig:
    tags: tuple[str, ...]

cfg = TagConfig(("default", "new"))
assert cfg in {cfg}
```

## 4. 外部入力と内部値オブジェクトの区別

```python
def parse_key(payload: dict) -> ProductKey:
    seller = payload.get("seller_id")
    sku = payload.get("sku")
    if not isinstance(seller, str) or not isinstance(sku, str):
        raise ValueError("expected string identifiers")
    return ProductKey(seller.strip(), sku.strip())
```

型ヒントは呼び出し側と静的解析に契約を伝えます。信頼できないJSONなどを読む境界では長さ、形式、値域を実際に検証します。

## 5. メモリコストの測定

多数の単純レコードにslotsを適用するなら、同数のインスタンスを生成してtracemallocとOSのRSSを比較します。sys.getsizeof一回では参照オブジェクトや別の辞書を含む全メモリを測れません。継承、シリアライズ、動的属性の要否も検討します。

dataclassは定型コードを減らしますが、不変性、入力検証、ハッシュ契約は設計時に明示します。

### 練習

Jobを1000個作成して一つのlabelsを変更しても他が変化しないことを確認します。ProductKey.skuへの代入でFrozenInstanceErrorになることを確認します。ConfigとTagConfigのハッシュ可能性を比較してください。tupleがハッシュ可能なのは全要素もハッシュ可能な場合です。

## 参考資料

- [Python dataclasses公式文書](https://docs.python.org/3/library/dataclasses.html)
- [Pythonデータモデル：__hash__](https://docs.python.org/3/reference/datamodel.html#object.__hash__)
