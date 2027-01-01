---
layout: single
lang: ja
locale: ja-JP
title: "UnityのAndroid Gradleビルドエラー総合ガイド"
excerpt: "Gradleの版、キャッシュ、SDK/JDK、R8、テンプレート、署名、依存関係、メモリの問題を特定します。"
description: "Gradleの版、キャッシュ、SDK/JDK、R8、テンプレート、署名、依存関係、メモリの問題を特定します。"
permalink: /ja/unity-error-respond/unity-gradle-error/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-01-12
last_modified_at: 2027-01-01
---

## 最初の原因を読む

UnityのAndroidビルド失敗はGradleエラーにまとめられることがあります。重要なのはConsoleや書き出し先のスタックトレースにある最初の原因例外です。Unity版、Androidビルド対象、JDK、Gradle、Android Gradle Plugin（AGP）、対象構成を記録します。

```bash
./gradlew --version
./gradlew assembleRelease --stacktrace
./gradlew :launcher:dependencies --configuration releaseRuntimeClasspath
```

Windowsではgradlew.batを使います。モジュール名はプロジェクトにより異なります。生成されたGradleプロジェクトは再ビルドで上書きされる場合があるため、可能な限りUnity側のテンプレートやパッケージ設定を修正します。

## 原因別の対処法

| エラー分類 | 原因 | 対応 |
|---|---|---|
| Gradleバージョン不整合 | WrapperとAGPが非互換 | gradle-wrapper.properties、AGP、Unity対応版を確認 |
| キャッシュ破損 | 古い・破損した依存関係 | Gradle停止、依存関係更新、必要なら該当キャッシュのみ整理 |
| SDK/NDK/JDK不整合 | Unity対応外のツール構成 | 付属External Toolsを基準に、Project Settingsのパスと版を確認 |
| ProGuard/R8 | 無効なkeep規則、クラス不足、バイトコード不整合 | 報告された規則や依存関係を修正。Minify無効化は切り分け用 |
| ネットワーク | MavenやWrapper取得が通信・プロキシで失敗 | リポジトリURL、TLS、プロキシ、接続を確認 |
| Java Heap Space | JVMヒープ不足 | 空きRAMに応じたヒープサイズに調整 |
| Gradleテンプレート | 古い独自テンプレート、プレースホルダー欠落 | 同じUnity版の新規プロジェクトと比較し、変更を移行 |
| Keystore | キー・パス・エイリアス・パスワード不整合 | Publishing Settingsを確認し、署名鍵を保全 |
| Firebase/AdMob | 依存関係の競合・重複 | 互換版を選択してForce Resolve、AAR重複を確認 |
| Unsupported class file major version | 実行ツールが新しいバイトコードを読めない | JDK、Gradle、AGP、依存関係を互換構成に揃える |

## 具体的な設定とコマンド

独自JDKが必要な場合はgradle.propertiesでJava Homeを指定できます。JDK 11以上なら必ずよいのではなく、対象Gradle/AGPとの互換性が必要です。十分な空きRAMがあるPCでのヒープ設定例は次のとおりです。

```properties
org.gradle.jvmargs=-Xmx4096M
```

最大4GBのヒープを指定する設定であり、必ずビルドが収まることを保証するものではありません。ヒープ問題の調査中は他のメモリ使用量の多いアプリを閉じます。

依存関係の再取得には次を使えます。

```bash
./gradlew --stop
./gradlew --refresh-dependencies assembleDebug --stacktrace
```

VPNやGradle Daemonの無効化がネットワークエラー一般を解決するわけではありません。ログで根拠がある場合に通信経路やプロセスを調べます。AGPとUnityの対応関係を確認せずdistributionUrlを最新版に変更しないでください。

独自mainTemplate.gradleを利用している場合、元のテンプレートをバックアップして同一Unity版の新規プロジェクトから生成したものと比較します。R8が規則エラーを報告したときはAssets/Plugins/Android/proguard-user.txtを調べます。古いandroid.enableR8設定はサポートされない場合があります。

公開済みアプリで新しいKeystoreを作成すると、既存の署名IDで更新できなくなることがあります。元の署名情報を復旧するか、配布プラットフォームの正式な鍵変更手順に従います。

## 修正の確認

Full Stack Traceを有効にし、最初の有意な原因を修正して同じ対象構成で再ビルドします。特にMinifyを使用している場合はDebugだけでなくReleaseビルドも確認します。解決策と実際のバージョン情報をREADMEに残しましょう。
