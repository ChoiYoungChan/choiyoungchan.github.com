---
layout: single
lang: ja
locale: ja-JP
title: "UnityのTenjin SDK重複ビルドエラーを解消する"
excerpt: "Android・iOSのSDK重複を特定し、Gradleの依存関係とバージョン競合を解消します。"
description: "Android・iOSのSDK重複を特定し、Gradleの依存関係とバージョン競合を解消します。"
permalink: /ja/unity-error-respond/duplicate-tenjinSDK/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-08-10
last_modified_at: 2027-01-01
---

## 重複エラーが発生する理由

Androidビルドでは、複数のライブラリが同一クラスを定義するとエラーになります。iOSのリンク時にも、異なるオブジェクトファイルが同一シンボルを公開すると競合します。UnityではTenjin SDKがアセットパッケージ、手動で配置したAAR/JAR、別プラグインなどから導入されるため、SDKフォルダが一つしか見えなくても、実際のビルドに依存関係が重複することがあります。

| 原因 | 確認する箇所 |
|---|---|
| SDKの複数回インポート | Assetsに旧版と新版の両方がないか |
| プラットフォーム別プラグインの重複 | Plugins/Android、Plugins/iOSのAAR、JAR、framework |
| 他プラグインとの競合 | Firebase、Adjustなどの解析・計測SDKの依存関係 |
| SDKのバージョン不整合 | Unity、Android、iOSビルドツールとの対応 |
| Gradle設定の競合 | モジュール宣言、Maven依存関係、独自テンプレート |

## 削除前に原因を特定する

1. プロジェクトをバックアップまたはコミットし、エラーを再現します。ログから重複しているクラス名やシンボル名を記録します。
2. ProjectウィンドウでTenjin、TenjinSDKを検索して、バージョンと導入経路を比較します。同名ファイルがあるだけで不要と判断しないでください。
3. Android・iOS向けプラグインのインポート設定を確認し、対象OSに実際に含まれるファイルを調べます。
4. Androidプロジェクトを書き出している場合、AssetsだけでなくGradleの依存関係ツリーも調べます。アプリのモジュール名はプロジェクトに合わせます。

```bash
./gradlew :launcher:dependencies --configuration releaseRuntimeClasspath
./gradlew :launcher:dependencyInsight --dependency tenjin --configuration releaseRuntimeClasspath
```

Windowsではgradlew.batを使います。出力から重複クラスを含むライブラリを特定します。Maven依存関係と手動で追加したAARが同じクラスを含む場合があります。

## 競合の解消

* 対応しているSDKを一つの導入経路に統一し、不要と確認できた旧版・重複版のみを整理します。
* AndroidプラグインフォルダとiOSのframeworkを点検します。似た名前というだけで無関係のライブラリを削除しないでください。
* 他のSDKが競合する場合は、各ベンダーが案内する互換性のあるバージョンに揃えます。依存関係の所有元が不明なら提供元に確認します。
* 再インポートする場合は、旧版を所定の手順で削除し、必要なプロジェクト設定を残したうえで互換版を導入します。
* build.gradleのdependenciesとsettings.gradleのモジュール設定を確認します。依存関係リゾルバーを利用している場合は生成されたファイルも確認し、設定変更後に再解決します。

対象プラットフォームごとにビルドし直し、重複エラーが消えることに加えて、テストビルドで意図した計測SDKが初期化されることまで確認します。

## 再発防止

SDKの導入経路とバージョンを記録し、手動AARと依存関係リゾルバーによる二重導入を避けます。SDKは一つずつ更新すると、問題が発生した際に切り分けやすくなります。
