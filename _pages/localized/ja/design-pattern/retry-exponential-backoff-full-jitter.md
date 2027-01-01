---
layout: single
lang: ja
locale: ja-JP
title: "一時的なAPI障害に対処するRetryパターン：指数バックオフとFull Jitter"
excerpt: "再試行の集中を避ける待機式、期限、冪等性、Pythonによる仮想時刻の検証を解説する。"
description: "再試行の集中を避ける待機式、期限、冪等性、Pythonによる仮想時刻の検証を解説する。"
permalink: /ja/design-pattern/retry-exponential-backoff-full-jitter/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 13:33:25 +0900
last_modified_at: 2027-01-01 13:33:25 +0900
---

## 一時的障害から復旧しようとして障害を拡大してしまったら？

外部APIの503や接続タイムアウトは、もう一度送ると成功する場合がある。ただし全クライアントが同じ間隔で再試行すると復旧中のサーバーに負荷が集中する。例えば1,000クライアントが同時に失敗し、一秒後に再試行すると1,000件の追加要求が集中し得る。

再試行は信頼性を向上させる手段だが、無限ループは復旧を妨げる。失敗の種類を区別し、総所要時間と試行回数の両方を制限する必要がある。

## 1. 指数バックオフとFull Jitter

iを最初の再試行で0とし、基本待機時間b、上限Cを定義する。

```text
upper(i) = min(C, b × 2^i)
delay(i) ~ Uniform(0, upper(i))
E[delay(i)] = upper(i) / 2
```

b=0.2秒、C=1秒なら最初の待機範囲は[0, 0.2]、[0, 0.4]、[0, 0.8]、以降[0, 1.0]となる。固定遅延では同時に失敗した要求の次回実行も重なるが、ランダムな待機で実行時刻を分散できる。すべての状況で成功することや過負荷を防止することを保証するわけではない。

## 2. 回数と全体の時間予算を同時に制限する

HTTP接続・応答のタイムアウトと全体のdeadlineは異なる。各試行に3秒を許容して4回試すと待機時間を除いても12秒かかり得る。全体の予算が3秒なら次の試行に残り時間だけを渡す。

以下はHTTPライブラリに依存しない例である。operationに残り時間を渡すので、実ネットワーク実装ではI/Oタイムアウトとして適用する。

```python
import random
import time

class TransientError(Exception):
    pass

def retry(operation, *, attempts=4, budget=3.0, base=0.2,
          cap=1.0, clock=time.monotonic, sleep=time.sleep,
          rng=random.random):
    if attempts < 1 or budget <= 0 or base <= 0 or cap <= 0:
        raise ValueError("invalid retry policy")

    deadline = clock() + budget
    for i in range(attempts):
        remaining = deadline - clock()
        if remaining <= 0:
            raise TimeoutError("retry budget exhausted")
        try:
            return operation(remaining)
        except TransientError:
            if i == attempts - 1:
                raise
            delay = rng() * min(cap, base * 2**i)
            if delay >= deadline - clock():
                raise TimeoutError("no time for another attempt")
            sleep(delay)

# deterministic test with a virtual clock
now = [0.0]
calls = []
def clock():
    return now[0]
def sleep(seconds):
    now[0] += seconds
def operation(timeout):
    calls.append(timeout)
    if len(calls) < 3:
        raise TransientError("temporary outage")
    return "OK"

assert retry(operation, clock=clock, sleep=sleep,
             rng=lambda: 0.5) == "OK"
assert len(calls) == 3
assert abs(now[0] - 0.3) < 1e-9
print("OK, attempts:", len(calls), "wait:", round(now[0], 2))
```

予想される出力は `OK, attempts: 3 wait: 0.3` である。仮想時刻を使うので実際に待機せず試験できる。TransientErrorだけを再試行し、入力エラー等はそのまま伝播する。このラッパー単体ではoperation内のブロッキングを強制終了できない。

## 3. どの要求を再送できるのか？

| ケース | 基本対応 |
|---|---|
| 一時的接続失敗 | 残り時間内で再試行を検討 |
| 一時的503 | バックオフとサーバー指示を適用 |
| 429 | Retry-Afterがあれば解釈し制限を守る |
| 400 不正な要求 | 入力修正前に繰り返さない |
| 権限エラー | アクセス状態確認、無限再試行禁止 |
| 決済・注文タイムアウト | 取引状態の照会、重複処理に注意 |

サーバーが注文を処理した後に応答だけを失った場合もある。決済や作成処理ではサーバーが提供する冪等キーや要求状態照会を用いる。同じ業務要求を新しいIDで作り直すことは再試行と異なる。例はRetry-After未実装のため実際のHTTPアダプタで対応する。

## 4. サービス階層で再試行が掛け算される問題

A→B→Cの各階層が初回を含め三回呼び出すなら、最悪で3³=27回もの下流呼び出しが生じ得る。再試行を一か所に集約するか、全体の試行予算を共有する。SDKとアプリケーションで二重に設定されていないかも確認する。

サーキットブレーカーや並行実行制限は再試行と異なる目的を持つ。バックオフは追加要求の時刻を調整し、並行実行制限は同時処理数を抑える。失敗が持続する場合は新規流入そのものを下げる必要がある。

## 5. 実運用指標と失敗時の検証

初回成功、失敗後の成功、全試行失敗、時間予算消費、再試行禁止エラーを個別に試験する。統合試験では503とタイムアウトを繰り返し注入し、実呼び出し数が制限内であるか、並行再試行が同時刻に集中していないかを記録する。

最終成功率、初回失敗率、元要求あたり試行数、総遅延のp95/p99、期限超過回数を観測する。成功率が上がってもコストや遅延が急増するなら改善とは限らない。

## 参考資料

- [AWS Builders' Library: Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)
- [AWS Architecture Blog: Exponential Backoff And Jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/)
