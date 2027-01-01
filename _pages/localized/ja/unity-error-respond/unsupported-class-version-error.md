---
layout: single
lang: ja
locale: ja-JP
title: "UnityのUnsupported class version numberエラーの原因と復旧"
excerpt: "Javaバイトコードの非互換とUnity起動時の無限ロードを区別し、Androidビルドツールを復旧します。"
description: "Javaバイトコードの非互換とUnity起動時の無限ロードを区別し、Androidビルドツールを復旧します。"
permalink: /ja/unity-error-respond/unsupported-class-version-error/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-03-05
last_modified_at: 2027-01-01
---

## 二種類の障害を区別する

Androidビルド時のJavaクラスバージョン非対応と、Unity起動画面が無限に続く問題は、どちらも開発を中断させますが同一のエラーではありません。元の調査メモでは起動時の問題も扱っているため、本記事ではまずタイトルのビルドエラーに対応し、次にエディター復旧の手順を整理します。

## Javaクラスファイルのバージョン不整合

Javaコンパイラが生成するバイトコードにはメジャーバージョンがあります。JVMまたは解析ツールがそのバージョンを理解できなければUnsupported class versionエラーになります。Java 8は52、Java 11は55、Java 17は61、Java 21は65です。

Gradleプロジェクトを書き出し、次を実行します。

```bash
./gradlew --version
./gradlew assembleDebug --stacktrace
```

Windowsはgradlew.batを使用します。Gradleが実際に使っているJVM、例外に出ているクラスバージョン、どの依存ライブラリやプラグインを処理しているかを確認します。

* JVMがクラスを起動できない場合、対応するJVM、または対応版でコンパイルされた依存関係に揃えます。
* Gradle、AGP、D8、R8などがバイトコードを解析できない場合、JDKだけでは直らないことがあります。Unity、JDK、Gradle、AGPを互換構成に揃えます。
* 可能な限りUnityのExternal Tools付属ツールを基準にします。Wrapperや依存関係をすべて無条件に更新しないでください。
* 手動インポートしたライブラリや重複パッケージを点検し、依存関係を一つずつ変更して再ビルドします。

## エディターの起動が止まっている場合

Editor.logを確認して、アセット、スクリプト、パッケージ取得、ライセンスのどこで止まっているか調べます。UnityとHubを再起動し、必要ならPCを再起動します。同じエディターで空プロジェクトを開き、インストール自体の問題か切り分けます。インポートキャッシュが原因ならUnityを終了して生成ディレクトリLibraryを改名し、再生成させます。Assets、Packages、ProjectSettingsは保全し、最近変更したアセットとメタ情報をバックアップから復元します。

認証エラーが記録されている場合はHubの正式なライセンス機能で確認します。パッケージ互換性、ネットワーク、ディスク容量、メモリ、グラフィックスドライバーも調べます。パスが長すぎる、旧プラグインが非ASCIIパスで動作しない場合は、短いパスにバックアップをコピーします。ProjectVersion.txtのUnity版または対応する移行手順を使います。

## 検証

ビルド失敗は同じGradleタスクを再実行して対象エラーが消えたことを確認し、対象プラットフォームでビルドします。起動失敗はプロジェクトを二回開き、PlayモードとConsoleを確認します。

根拠のない設定初期化やキャッシュ全削除は避け、原因に直接対応する小さな修正を積み重ねましょう。
