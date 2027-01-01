---
layout: single
lang: ja
locale: ja-JP
title: "Null Objectパターン：省略可能な依存関係のnullチェックを減らす"
excerpt: "意図的な無動作の実装を注入し、本物の障害を隠さない設計をC#で解説します。"
description: "意図的な無動作の実装を注入し、本物の障害を隠さない設計をC#で解説します。"
permalink: /ja/design-pattern/null-object-optional-dependency/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:45:00 +0900
---

## 省略可能な機能のためにあらゆるコードでnullチェックが必要な場合

レポート生成サービスが処理イベントをオブザーバーに任意で通知するとします。呼ぶたびに存在を確認すると中核の業務処理が付随機能の構成に依存します。Null Objectパターンは意図的に何もしない実装を提供します。

前提はその依存関係が本当に省略可能であることです。データベースや決済など必須の依存先の障害を無動作の実装で隠してはいけません。

## 1. オブザーバーの契約を分ける

```csharp
public interface IReportObserver
{
    void OnCreated(string reportId);
}

public sealed class NullReportObserver : IReportObserver
{
    public void OnCreated(string reportId) { }
}

public sealed class ConsoleReportObserver : IReportObserver
{
    public void OnCreated(string reportId)
        => Console.WriteLine($"created {reportId}");
}

public sealed class ReportService
{
    private readonly IReportObserver observer;

    public ReportService(IReportObserver observer)
        => this.observer = observer ?? throw new ArgumentNullException(nameof(observer));

    public string Create(string id)
    {
        if (string.IsNullOrWhiteSpace(id))
            throw new ArgumentException("report ID required", nameof(id));

        // 実際のレポート生成処理は別途実装します。
        observer.OnCreated(id);
        return id;
    }
}
```

```csharp
var silent = new ReportService(new NullReportObserver());
silent.Create("R-001");

var visible = new ReportService(new ConsoleReportObserver());
visible.Create("R-002");
```

業務コードはオブザーバーの有無で分岐しません。コンストラクタ呼び出しまたはDIのcomposition rootに実装の選択を任せます。コンパイル時にはSystemやSystem.Collections.Generic名前空間（または暗黙のusing）が必要です。

## 2. 障害を隠さない契約

NullReportObserverは利用者が通知を無効にすると決めたときに選択します。イベント配信が必要なサービスで障害が発生したのにNull Objectへ差し替え、成功したと記録してはいけません。

| 状況 | 適切な動作 |
|---|---|
| 任意のデバッグログが未設定 | 無動作でもよい |
| 決済失敗 | エラーと状態を処理 |
| 必須監査記録の失敗 | サービスの要件に応じた明示的な処理 |
| 存在しない注文 | Not Foundなど区別可能な結果 |

必須記録と利便性を目的とするオブザーバーはドメインの契約で区別します。

## 3. テストダブルとの違い

Null Objectは付随処理が不要な通常運用でも使えます。StubやFakeはテストのための簡易的な代替物で、Spyは呼び出し内容を観察する代替物です。

```csharp
public sealed class RecordingObserver : IReportObserver
{
    public List<string> Seen { get; } = new();
    public void OnCreated(string reportId) => Seen.Add(reportId);
}

// 테스트 메서드 내부
var spy = new RecordingObserver();
var service = new ReportService(spy);
service.Create("R-003");
if (spy.Seen.Count != 1 || spy.Seen[0] != "R-003")
    throw new Exception("observer contract violated");
```

通知を省略しても正常結果が保たれることと、設定したオブザーバーがイベントを受け取ることを確認します。オブザーバー自身が例外を送出した場合の動作も決めておきます。

## 4. 別の選択肢

Nullable reference typesを有効にして参照の省略可能性を型で表す方法もあります。一箇所の単純な分岐ならnullチェックのほうが明快です。複数の場所で同じ省略可能なインターフェースを利用し、無動作が正常な契約である場合にNull Objectを検討します。

### 実践的な検証

無動作と記録の両方の実装で同じサービステストを実行します。空のレポートIDはどちらもエラーになるべきです。必須の通知の場合は例外を握りつぶさず、生成前に契約を検証してください。

## 参考資料

- [Microsoft Learn: NullLogger](https://learn.microsoft.com/en-us/dotnet/api/microsoft.extensions.logging.abstractions.nulllogger)
- [Microsoft Learn: Nullable reference types](https://learn.microsoft.com/en-us/dotnet/csharp/nullable-references)
