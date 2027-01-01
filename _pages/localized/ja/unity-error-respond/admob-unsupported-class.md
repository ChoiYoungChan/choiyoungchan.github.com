---
layout: single
lang: ja
locale: ja-JP
title: "UnityのAdMobでUnsupported class version numberが出たときの対処法"
excerpt: "JDK・Gradle・Android Gradle Plugin・依存関係の対応を確認し、Javaクラスのバージョンエラーを解決します。"
description: "JDK・Gradle・Android Gradle Plugin・依存関係の対応を確認し、Javaクラスのバージョンエラーを解決します。"
permalink: /ja/unity-error-respond/admob-unsupported-class/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-03-21
last_modified_at: 2027-01-01
---

## AdMobのビルドが失敗する理由

"Unsupported class version number" は、JavaクラスファイルのバージョンをJVMまたはバイトコード処理ツールが読み取れない場合に発生するエラーです。AdMobなどのAndroidプラグインに、より新しいJDKでコンパイルされた依存関係が含まれることがあります。Unityの内蔵JDKはエディターのバージョンに対応しているため、単純に最新版JDKを導入すれば直るとは限りません。

| クラスファイルのメジャーバージョン | Javaリリース |
|---|---|
| 52 | 8 |
| 55 | 11 |
| 61 | 17 |
| 65 | 21 |

GradleとAndroid Gradle Plugin（AGP）の不整合、Android SDKプラットフォームの不足、compile SDKの不足、古いD8/R8などが関連する場合もあります。

## 実際に使用しているツールを調べる

Android Gradleプロジェクトを書き出すか生成先を確認し、そのディレクトリでWrapperを実行します。

```bash
./gradlew --version
./gradlew assembleDebug --stacktrace
./gradlew :launcher:dependencies --configuration debugRuntimeClasspath
```

Windowsではgradlew.batを使用します。最初の原因例外、利用中のJVMのパス、対応していないクラスを含む依存関係を確認します。Gradleが使うJVMはシェルのPATH上のJavaとは異なる場合があります。

## JDKとGradleの互換性を揃える

UnityのEdit > Preferences > External Toolsを開きます。まずエディターに付属するJDK、Gradle、SDK、NDKを基準にします。プラグインがより新しいツールチェーンを必要とする場合、対応するUnityへの更新、または互換性のあるプラグイン版を選びます。独自JDKが必要ならExternal Toolsまたはgradle.propertiesで指定できます。

```properties
org.gradle.java.home=C:/Program Files/Java/jdk-11
```

これは例です。実際には使用するGradleとAGPが要求するJDKを選択します。古いプロジェクトのWrapper設定の例は次のとおりです。

```properties
distributionUrl=https\://services.gradle.org/distributions/gradle-7.5-all.zip
```

Gradle、AGPのclasspath、JDKをそれぞれ無条件に最新版に上げず、対象リリースの互換性表を参照します。また、Android APIレベル（旧ビルドでのcompileSdkVersion 31など）とJavaクラスファイルのバージョンは別の設定です。配布先とSDKの要件に合ったAndroid SDKプラットフォームを使います。

## R8とProGuard

R8はAndroidアプリのコード最適化と縮小を行います。ビルド失敗が縮小後のクラス欠落やリフレクションに関するものなら、依存ライブラリが提供するconsumer rules、プロジェクトのproguard-user.txtを調べます。すべてのGoogle/Unityクラスを保持するのではなく、必要なリフレクション対象だけに絞ったkeepルールが望ましいです。

Gradle初期化時やdex処理時のJavaクラスバージョンエラーはkeepルールでは直りません。先にツールチェーンを揃えます。

## キャッシュと依存関係を整理する

* External Dependency Managerで利用可能ならAndroid Resolver > Force Resolveを行い、重複ライブラリを確認します。
* TempやLibraryなどの生成キャッシュを整理する前にUnityを終了します。Assets、ProjectSettings、Packagesは維持し、再生成に時間がかかることを想定します。
* ~/.gradle/caches全体の削除より、まずWrapperの--refresh-dependenciesを試します。Gradleを停止して、破損を確認済みのキャッシュだけを整理します。

開発用APK/AABを再ビルドし、テスト広告ユニットでAdMobの初期化と広告取得まで確認してから配布しましょう。
