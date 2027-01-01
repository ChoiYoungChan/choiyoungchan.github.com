---
layout: single
lang: ja
locale: ja-JP
title: ".NET DIのサービス寿命：Transient・Scoped・Singletonの選択"
excerpt: "スコープ境界、キャプティブ依存関係、解放をC#の実例で説明します。"
description: "スコープ境界、キャプティブ依存関係、解放をC#の実例で説明します。"
permalink: /ja/c-sharp/csharp-dotnet-di-service-lifetime/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 01:08:57 +0900
last_modified_at: 2027-01-01
---

## データベースコンテキストが複数要求で共有されたら
.NET DIコンテナはオブジェクトを生成し、寿命を管理します。誤った寿命を選ぶとユーザー固有の状態が要求間で共有されたり、オブジェクトが長期間保持されたりします。
| 寿命 | 意味 |
|---|---|
| Transient | 解決するたびに新規インスタンス |
| Scoped | 同じスコープ内で同一インスタンス |
| Singleton | コンテナの寿命中に共有する1インスタンス |

ASP.NET Coreでは通常HTTP要求ごとにスコープを作成します。バックグラウンドサービスや手動スコープでは業務単位を明示します。

## 1. 寿命の実習
.NETコンソールプロジェクトにMicrosoft.Extensions.DependencyInjectionを追加します。
```csharp
using Microsoft.Extensions.DependencyInjection;

var services = new ServiceCollection();
services.AddScoped<RequestContext>();
services.AddSingleton<AppState>();
services.AddTransient<Formatter>();

using var provider = services.BuildServiceProvider(
    new ServiceProviderOptions { ValidateScopes = true });

using var s1 = provider.CreateScope();
using var s2 = provider.CreateScope();

var a = s1.ServiceProvider.GetRequiredService<RequestContext>();
var b = s1.ServiceProvider.GetRequiredService<RequestContext>();
var c = s2.ServiceProvider.GetRequiredService<RequestContext>();

if (!ReferenceEquals(a, b) || ReferenceEquals(a, c))
    throw new Exception("Scoped lifetime violated");

if (!ReferenceEquals(
        s1.ServiceProvider.GetRequiredService<AppState>(),
        s2.ServiceProvider.GetRequiredService<AppState>()))
    throw new Exception("Singleton lifetime violated");

if (ReferenceEquals(
        s1.ServiceProvider.GetRequiredService<Formatter>(),
        s1.ServiceProvider.GetRequiredService<Formatter>()))
    throw new Exception("Transient lifetime violated");

sealed class RequestContext { }
sealed class AppState { }
sealed class Formatter { }
```
この例は状態を持たない型で参照の同一性を示しています。実際のサービスでは寿命が並行性とリソース解放に影響します。

## 2. Captive dependency
SingletonにScopedサービスを注入すると、要求固有の状態が意図した寿命を超えて保持される可能性があります。ValidateScopesで不適切な解決を検出できます。BackgroundServiceでScopedサービスを使う場合はIServiceScopeFactoryで業務単位のスコープを生成します。
```csharp
using var scope = scopeFactory.CreateScope();
var scoped = scope.ServiceProvider.GetRequiredService<RequestContext>();
// スコープ内で処理を実行
```
非同期解放が必要ならCreateAsyncScopeとawait usingを利用します。スコープ内のオブジェクトを長期キャッシュせず、範囲外で再利用しないでください。開発時にValidateOnBuildも利用すると構成上の誤りを早めに検出できます。

## 3. 選択基準
Singletonはスレッドセーフに共有できる設定やキャッシュ向きです。Scopedは要求単位の状態や一般的なDbContextに適します。Transientは軽量で独立したサービス向きですが、Singletonに取り込まれたTransientはSingletonと同じ時間だけ残ることがあります。

コンテナが生成したIDisposableは通常コンテナやスコープが解放します。外部で生成してAddSingletonに登録したインスタンスの解放は外部所有者が担当します。

## 4. 検証
要求間の状態分離、スコープ終了時の解放、Singletonの並行呼び出しの安全性、ルートからScopedを解決した際の検証エラーをテストします。検証設定が無効でも寿命の契約を守る必要があります。

## 参考資料

- [Microsoft Learn: Dependency injection in .NET, service lifetimes](https://learn.microsoft.com/en-us/dotnet/core/extensions/dependency-injection#service-lifetimes)
- [Microsoft Learn: Dependency injection guidelines](https://learn.microsoft.com/en-us/dotnet/core/extensions/dependency-injection-guidelines)
