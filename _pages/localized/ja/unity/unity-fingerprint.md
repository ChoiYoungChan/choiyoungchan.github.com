---
layout: single
lang: ja
locale: ja-JP
title: "UnityのAPK・KeystoreからSHA-1とSHA-256証明書フィンガープリントを取得する"
excerpt: "keytoolまたはapksignerで署名証明書を確認し、Upload KeyとApp Signing Keyを区別します。"
description: "keytoolまたはapksignerで署名証明書を確認し、Upload KeyとApp Signing Keyを区別します。"
permalink: /ja/unity/unity-fingerprint/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-01-12
last_modified_at: 2027-01-01
---

## フィンガープリントが必要な場面

AndroidのAPI連携では、パッケージ名と署名証明書のフィンガープリントでアプリを識別することがあります。フィンガープリントは公開証明書のダイジェストであり、秘密鍵やパスワードではありません。SHA-1は20バイト、SHA-256は32バイトです。サービスが要求する値を省略せずコピーします。

## Keystoreから取得

対応JDKのkeytoolを利用できるターミナルを開き、Keystoreのある場所で証明書情報を表示します。

```bash
keytool -list -v -keystore my-upload-key.keystore
# 複数エントリがある場合はエイリアスで指定
keytool -list -v -keystore my-upload-key.keystore -alias my-key-alias
```

パスワードはコマンド履歴に残さず、プロンプトで入力します。出力内のCertificate fingerprints、SHA1、SHA256を確認します。次は省略した表示例で、実際に使用できる値ではありません。

```text
Alias name: my-key-alias
Entry type: PrivateKeyEntry
Certificate fingerprints:
     SHA1: F5:A5:7E:6F:C2:CE:08:...
     SHA256: 93:A2:2C:38:3B:AF:...
```

JKSの場合はPKCS12へ移行する推奨警告が表示されることがあります。フィンガープリントの確認だけなら形式移行は必須ではありません。唯一のKeystoreを上書きしたり署名IDを安易に変更したりしないようにします。

## 署名済みAPKから取得

APK Signature Scheme v2/v3の署名は従来のJAR署名エントリーに含まれるとは限りません。Android SDK Build-Toolsのapksignerを優先します。

```bash
apksigner verify --print-certs app-release.apk
```

署名証明書のダイジェストと検証結果が表示されます。PATHにない場合は導入済みAndroid SDK内のapksignerを指定します。v1のJAR署名を含むAPKならkeytoolで確認することも可能です。

```bash
keytool -printcert -jarfile app-release.apk
```

旧記事の-listと-printcertを合わせた指定は不要です。新しい署名のみのAPKではkeytoolから期待した証明書が表示されないことがあるので、APKファイル自体のハッシュから署名証明書のフィンガープリントを推定しないでください。

## 正しい値を選ぶ

* Debug/Releaseビルドでは通常署名証明書が異なります。
* Play App SigningではUpload KeyとApp Signing Keyが異なる場合があります。実際に利用者がインストールするAPKの証明書が必要なAPIには、その署名証明書の値を登録します。
* パッケージ名、必要なSHA-1/SHA-256、ビルド・署名環境を一緒に管理し、登録した値との一致と署名ビルドでの動作を確認します。

元記事のMD5、SHA1、SHA256は省略された出力例です。サービスが要求する完全なダイジェストを使用し、対応している場合はSHA-256を優先します。
