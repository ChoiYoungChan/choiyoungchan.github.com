---
layout: single
lang: ja
locale: ja-JP
title: "Python例外処理：try・except・else・finallyと原因の連結"
excerpt: "予想される失敗の処理、資源の解放、独自例外、tracebackの保持を学びます。"
description: "予想される失敗の処理、資源の解放、独自例外、tracebackの保持を学びます。"
permalink: /ja/python/exception-handling/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## 例外とは何か

存在しないファイルの読み込みやゼロ除算などで例外が起きると通常の実行フローは中断します。Pythonは呼び出しスタックから処理器を探し、未処理例外はtracebackとともにプログラムを終了させることがあります。

## 1. try・exceptの基本

失敗する可能性のあるコードをtry、例外に対応するコードをexceptに記述します。

```python
try:
    # 例外が発生し得るコード
    result = 10 / 0
except ZeroDivisionError:
    # 例外の処理
    print("ゼロ除算はできません。")
```

ゼロ除算はZeroDivisionErrorになります。

## 2. 複数の例外

```python
try:
    num = int(input("数値を入力してください："))
    result = 10 / num
    print(result)
except ValueError:
    print("不正な入力です。数値を入力してください。")
except ZeroDivisionError:
    print("ゼロ除算はできません。")
```

具体的な例外を先に捕捉します。except Exceptionは通常のアプリケーション例外の多くを捕捉しますが、KeyboardInterruptやSystemExitなどのBaseExceptionのサブクラスは対象外です。

```python
try:
    # 例外が発生し得るコード
    ...
except Exception as e:
    print(f"例外： {e}")
```

処理可能な例外だけを捕捉し、予想外の失敗を正常値として返さないようにします。

## 3. elseとfinally

elseはtryが成功した場合に実行します。

```python
try:
    num = int(input("数値を入力してください："))
    result = 10 / num
except ValueError:
    print("不正な入力です。数値を入力してください。")
except ZeroDivisionError:
    print("ゼロ除算はできません。")
else:
    print(f"結果： {result}")
```

finallyは通常終了や例外伝播の際も実行され、後処理に有用です。

```python
f = None
try:
    f = open("test.txt", "r", encoding="utf-8")
    print(f.read())
except FileNotFoundError:
    print("ファイルが見つかりません。")
finally:
    if f is not None:
        f.close()
```

通常のファイル操作ではコンテキストマネージャー（with）を使うと便利です。

## 4. 独自例外

```python
class MyError(Exception):
    pass

try:
    raise MyError("独自例外の発生")
except MyError as e:
    print(f"独自例外：{e}")
```

継承したExceptionのコンストラクタによりstr(e)でメッセージを取得できます。

## 5. ファイルと通信の例

```python
try:
    with open("data.txt", "r", encoding="utf-8") as f:
        data = f.read()
except FileNotFoundError:
    print("ファイルが見つかりません。")
except IOError:
    print("ファイル入出力エラー")
```

```python
import requests

try:
    response = requests.get("https://www.example.com", timeout=10)
    response.raise_for_status()  # HTTPエラー時に例外を発生
except requests.exceptions.RequestException as e:
    print(f"通信エラー： {e}")
```

通信例にはrequestsパッケージが必要です。タイムアウトを設定し、不成功のHTTPステータスで例外を発生させます。すべての例外が再試行に適するわけではありません。

## 6. 再送出と原因の連結

低レベルのエラーを業務例外に変換しても原因は保持します。

```python
class ConfigError(Exception):
    pass

def parse_port(raw: str) -> int:
    try:
        port = int(raw)
    except ValueError as exc:
        raise ConfigError("ポートは整数でなければなりません") from exc
    if not 1 <= port <= 65535:
        raise ConfigError("ポート番号が範囲外です")
    return port

assert parse_port("8080") == 8080
try:
    parse_port("abc")
except ConfigError as exc:
    assert isinstance(exc.__cause__, ValueError)
```

処理できない例外には引数なしのraiseで元のtracebackを保持します。一時的な通信障害の再試行には回数と時間の上限を定めます。ログを残すだけで正常値を返すと呼び出し側は障害を判別できません。

## 7. 練習

存在しないファイル、不正整数、ゼロ除算でテストします。資源が解放され、予想外の例外が伝播するか確認します。人間向けメッセージを解析するのでなく例外型で失敗を伝えます。

## 参考資料

- [Pythonエラーと例外](https://docs.python.org/3/tutorial/errors.html)
