---
layout: single
lang: ja
locale: ja-JP
title: "Pythonの一時ファイルとos.replaceで保存中断に備える"
excerpt: "同じディレクトリに一時ファイルを作り、fsyncと置換で設定ファイルを保護する実装。"
description: "同じディレクトリに一時ファイルを作り、fsyncと置換で設定ファイルを保護する実装。"
permalink: /ja/python/python-atomic-file-save-os-replace/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 00:37:49 +0900
last_modified_at: 2027-01-01 13:08:24 +0900
---

## 保存ボタンを押した瞬間にプログラムが終了したら？

既存の設定ファイルを書き込みモードで開くと以前の内容が切り詰められる。新しいJSONの書き込み前にプロセスが終了すると、不完全なファイルで次の起動に失敗し得る。

原本を直接上書きせず、同じディレクトリに一時ファイルを書いて有効性を確認してからファイル名を原子的に置換すると、この問題を抑えられる。停電時の耐久性についてはファイルシステムや環境の保証を別途確認する必要がある。

## 1. Python実装

```python
import json
import os
import tempfile
from pathlib import Path

def save_json(path: Path, value: dict) -> None:
    path = Path(path)
    encoded = json.dumps(value, ensure_ascii=False, allow_nan=False)
    temporary = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8",
            dir=path.parent, prefix=f".{path.name}.",
            delete=False
        ) as f:
            temporary = Path(f.name)
            f.write(encoded)
            f.flush()
            os.fsync(f.fileno())

        # 閉じたJSONを検証して置換する
        with temporary.open(encoding="utf-8") as f:
            json.load(f)

        os.replace(temporary, path)
        temporary = None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
```

一時ファイルを対象と同じディレクトリに作ることで、ファイルシステムをまたぐrenameの失敗を抑える。Windowsでも一時ファイルを閉じた後に置換する。

## 2. 動作検証

```python
from tempfile import TemporaryDirectory

with TemporaryDirectory() as folder:
    p = Path(folder) / "settings.json"
    save_json(p, {"language": "ko", "zoom": 100})
    save_json(p, {"language": "en", "zoom": 125})
    assert json.loads(p.read_text(encoding="utf-8"))["zoom"] == 125

    before = p.read_bytes()
    try:
        save_json(p, {"invalid": float("nan")})
    except ValueError:
        pass
    assert p.read_bytes() == before
```

二つ目の検証ではシリアライズの失敗を発生させ、既存ファイルが保持されることを確認する。さらに強い試験が必要なら一時ファイルへの書き込み失敗やos.replaceの失敗をmockで再現する。実際のプロセス強制終了の実験は破棄可能なテストディレクトリだけで行う。

## 3. 原子的置換と永続性は異なる

対応する条件でos.replaceが成功すると対象ファイル名が置換される。読み取り側が半分だけ書かれた新しいファイルを見ることを防げる。しかし停電時にファイルシステムやドライブが全データを永続化できるかは別の問題である。

POSIX環境では置換後の親ディレクトリのfsyncが必要な場合があり、保証はファイルシステムごとに異なる。権限、所有者、ACL、メタデータが一時ファイルの条件と異なる場合もあるので、必要なアプリでは保持方針を追加する。

## 4. 並行保存の問題

二つのプロセスが同時に同じ設定ファイルを置換すると、個別には完全なファイルでも最後の置換が以前の変更を上書きする可能性がある。複数の書き手を支援するならファイルロックやバージョンベースのcompare-and-swapを検討する。この手法は複数ファイル全体のDBトランザクションを代替しない。

## 参考資料

- [Python os.replace](https://docs.python.org/3/library/os.html#os.replace)
- [Python os.fsync](https://docs.python.org/3/library/os.html#os.fsync)
- [Python tempfile](https://docs.python.org/3/library/tempfile.html)
