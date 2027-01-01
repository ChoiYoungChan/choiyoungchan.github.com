---
layout: single
lang: ja
locale: ja-JP
title: "C# HttpClientの再利用とタイムアウト設計：接続プールとエラー処理"
excerpt: "HTTP接続の再利用、DNS更新、リクエスト単位の時間制限を実践します。"
description: "HTTP接続の再利用、DNS更新、リクエスト単位の時間制限を実践します。"
permalink: /ja/c-sharp/csharp-httpclient-reuse-timeout/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## 接続管理が重要な理由
リクエストごとにHttpClientを作成・破棄すると、継続的に通信するアプリケーションでネットワーク資源を浪費します。適切なクライアント再利用と明示的な時間制限は、安定したHTTP通信の基本です。

## 1. 接続プールとDNS変更
HttpClientはハンドラが管理する接続プールを使用します。既存接続を再利用すれば新規接続のコストを削減できますが、長寿命の接続ではDNS変更後も古いIPを使い続ける可能性があります。現行.NETのPooledConnectionLifetimeは古い接続の再利用を制限し、新規接続時のDNS再解決を促します。実行中のリクエストを強制中断するタイムアウトではありません。

## 2. クライアントの再利用と応答確認
次のコンソール例では公開サンプルサイトにGETを2回送ります。
```csharp
using System;
using System.Net.Http;
using System.Threading.Tasks;

using var handler = new SocketsHttpHandler
{
    PooledConnectionLifetime = TimeSpan.FromMinutes(2)
};

using var client = new HttpClient(handler, disposeHandler: false)
{
    Timeout = TimeSpan.FromSeconds(10)
};

for (int i = 0; i < 2; i++)
{
    try
    {
        using var response = await client.GetAsync("https://example.com/");
        response.EnsureSuccessStatusCode();
        string html = await response.Content.ReadAsStringAsync();
        Console.WriteLine($"Request {i + 1}: {(int)response.StatusCode}, {html.Length} chars");
    }
    catch (OperationCanceledException)
    {
        Console.WriteLine("タイムアウトまたはキャンセル");
    }
    catch (HttpRequestException ex)
    {
        Console.WriteLine($"HTTPまたは接続失敗: {ex.Message}");
    }
}
```
dotnet new console -n HttpExampleでプロジェクトを作り、Program.csを置き換えてdotnet runします。ネットワークとサーバーが正常ならHTTP 200と本文長が2回表示されますが、結果はサーバー状況に依存します。同じクライアントを使い、終了時にリソースが解放されます。

## 3. 時間制限を区別する
| 設定 | 対象 |
| --- | --- |
| HttpClient.Timeout | クライアントのリクエスト時間制限 |
| CancellationToken | 呼び出し元固有の中断・期限 |
| PooledConnectionLifetime | 接続の再利用可能な寿命 |

大規模ダウンロードは60秒、短い照会は3秒など異なる期限を設定できます。個々の処理にトークンを渡し、CancelAfterで固有の期限を設定します。リクエスト開始後に共通HttpClient設定を毎回変更するのは避けます。

## 4. 実際のアプリへの適用
サービスの寿命にわたりHttpClientを維持するか、ASP.NET CoreのIHttpClientFactoryでハンドラを管理します。名前付きクライアントは異なるホスト・認証設定を分離できます。GETの一時的な通信失敗と、重複実行の危険がある決済・注文を同様に再試行しないでください。本例は再試行せずエラーを表示します。タイムアウト、HTTPエラー、接続失敗を分けて測定し、遅いエンドポイントと非2xx応答を結合テストに含めます。本文長だけで業務データの正しさを判断しないことも重要です。

## 参考資料

- [Microsoft Learn: Guidelines for using HttpClient](https://learn.microsoft.com/en-us/dotnet/fundamentals/networking/http/httpclient-guidelines)
- [Microsoft Learn: HttpClient.Timeout](https://learn.microsoft.com/en-us/dotnet/api/system.net.http.httpclient.timeout)
