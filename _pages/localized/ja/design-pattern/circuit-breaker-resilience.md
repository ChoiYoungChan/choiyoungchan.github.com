---
layout: single
lang: ja
locale: ja-JP
title: "Circuit Breaker：分散サービスで障害の連鎖を防ぐ"
excerpt: "Closed・Open・Half-Openの状態遷移、再試行の違いとPythonでの単体テストを解説します。"
description: "Closed・Open・Half-Openの状態遷移、再試行の違いとPythonでの単体テストを解説します。"
permalink: /ja/design-pattern/circuit-breaker-resilience/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:45:00 +0900
---

## 障害が発生したサービスを呼び続けるとどうなるか

注文サービスから呼ぶ決済APIの応答に30秒かかるとします。失敗した要求を即座に再試行するとAPIが回復する前に処理が蓄積し、コネクションプールやワーカースレッドを使い切る可能性があります。単純な再試行だけでは障害の拡大を防げません。

Circuit Breakerは繰り返し発生する障害を検出すると外部呼び出しを一時的に停止し、速やかに失敗を返します。その後、限定的な試験呼び出しにより回復を判断します。

## 1. 三つの状態

| 状態 | 意味 | 遷移 |
|---|---|---|
| Closed | 呼び出しを許可 | 連続失敗が閾値に達するとOpen |
| Open | 即時拒否 | 待機時間の経過後Half-Open |
| Half-Open | 限られた試験呼び出しを許可 | 成功でClosed、失敗でOpen |

依存サービスごとに適切な失敗の条件を決めます。認証や入力検証のエラーをネットワーク障害と同じように数えると正常なサービスまで遮断してしまいます。

## 2. Pythonによる状態遷移の学習用実装

```python
class CircuitOpen(Exception):
    pass

class CircuitBreaker:
    def __init__(self, threshold, cooldown, clock):
        self.threshold = threshold
        self.cooldown = cooldown
        self.clock = clock
        self.failures = 0
        self.state = "closed"
        self.opened_at = None

    def call(self, operation):
        if self.state == "open":
            if self.clock() - self.opened_at < self.cooldown:
                raise CircuitOpen("temporarily unavailable")
            self.state = "half-open"

        try:
            result = operation()
        except (TimeoutError, ConnectionError):
            self.failures += 1
            if self.state == "half-open" or self.failures >= self.threshold:
                self.state = "open"
                self.opened_at = self.clock()
            raise

        self.failures = 0
        self.opened_at = None
        self.state = "closed"
        return result
```

この例は閾値と待機時間が正であり、順次呼び出しを行うことを前提にしています。並行要求がある本番環境では、状態遷移を同期させ、Half-Openでの試験呼び出しの数を制限します。実績のあるライブラリの利用も検討してください。

## 3. 実際に待たない単体テスト

```python
time = [0.0]
breaker = CircuitBreaker(2, 10.0, lambda: time[0])
calls = [0]

def failing():
    calls[0] += 1
    raise TimeoutError()

for _ in range(2):
    try:
        breaker.call(failing)
    except TimeoutError:
        pass

assert breaker.state == "open"
try:
    breaker.call(failing)
except CircuitOpen:
    pass

assert calls[0] == 2  # 追加の外部呼び出しが発生していない。
time[0] += 11.0
assert breaker.call(lambda: "OK") == "OK"
assert breaker.state == "closed"
```

偽の時計を注入すると10秒待たずに状態遷移を検証できます。本番では時刻変更の影響を受けにくい単調増加時計を使用します。

## 4. Retry・Timeout・Bulkheadとの違い

- Timeout：個々の要求の待機時間を制限する。
- Retry：一時的な失敗に対して再試行する。
- Circuit Breaker：繰り返し失敗する依存先への後続呼び出しを遮断する。
- Bulkhead：資源プールや同時実行数を分離し、一つの障害による資源枯渇を防ぐ。

再試行回数と総待機時間には上限を設定します。書き込み処理の結果を受け取る前に切断されると、相手側では処理が完了している可能性があります。注文や請求の重複を防ぐには冪等性キーなどのドメイン設計が別途必要です。

## 5. 運用時の指標

依存サービスごとにOpen回数、実際の呼び出し数、拒否数、応答時間の分布、Half-Openの成功率を記録します。失敗率の上昇だけで閾値を下げず、入力・権限・稼働障害を分類し、復旧時間と正常処理率を合わせて評価します。

### 実践チェックリスト

- 下流の障害で上流の資源プールが枯渇しないことを確認する。
- Half-Openの試験呼び出しが失敗するケースも偽の時計でテストする。
- 無関係な依存先を一つの回路でまとめず、依存先やエンドポイントごとに管理する。
- キャンセルを検証し、復旧直後にどの程度の負荷が戻るか計測する。

## 参考資料

- [Azure Architecture Center: Circuit Breaker pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)
- [Azure Architecture Center: Retry pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/retry)
