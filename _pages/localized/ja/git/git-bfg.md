---
layout: single
lang: ja
locale: ja-JP
title: "BFG Repo-Cleaner：Git履歴から大容量ファイルや秘密情報を除去する"
excerpt: "履歴書き換え、認証情報のローテーション、バックアップ、リポジトリ整理の手順を解説します。"
description: "履歴書き換え、認証情報のローテーション、バックアップ、リポジトリ整理の手順を解説します。"
permalink: /ja/git/git-bfg/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-01-10
last_modified_at: 2027-01-01
---

## BFGとは
[BFG Repo-Cleaner](https://rtyley.github.io/bfg-repo-cleaner/)はGit履歴を書き換え、不要なファイル、Blob、文字列を除去するツールです。大容量バイナリや誤ってコミットした鍵は通常の削除後も過去の履歴に残ります。BFGはリポジトリの肥大化や既知の秘密情報の除去に役立ちますが、認証情報の失効や既存のクローン・キャッシュ・フォークの完全削除まではできません。

鍵やパスワードが公開された場合は直ちに失効・再発行します。履歴整理を待たないでください。共有履歴の書き換えはチーム内調整と保護されたバックアップが必要です。

## 利用場面
- 大容量ファイルがプッシュを阻害する、または履歴を肥大化させる場合。ホスティング側の制限は最新の公式資料で確認します。
- 認証情報や非公開データが履歴に入った場合。
- 以前の整理が不完全な場合。複雑な書き換えにはgit-filter-repoも選択肢です。

## インストール
macOSではHomebrewでbrew install bfgを利用できます。Windowsでは対応するJavaランタイムを導入し、[公式ダウンロードと手順](https://rtyley.github.io/bfg-repo-cleaner/#usage)からJARを取得します。書き換えるミラーとは別に安全なバックアップを保持します。

## 使用例
練習用リポジトリの新規ミラー、または調整済みのメンテナンス用コピーで実行します。BFGは既定で最新コミットを保護するため、先に最新状態から対象データを削除してください。

~~~bash
git clone --mirror https://example.com/team/repo.git repo.git
bfg --delete-files 'private.key' repo.git
bfg --delete-folders 'unwanted-folder' repo.git
bfg --strip-blobs-bigger-than 100M repo.git
cd repo.git
git reflog expire --expire=now --all
git gc --prune=now --aggressive
~~~

必要な整理オプションだけを選びます。Windowsではbfgをjava -jar /path/to/bfg.jarに置き換えます。サイズ上限で消す正式な指定は--strip-blobs-bigger-thanです。--strip-biggest-blobsはサイズではなく個数です。

リモートを置き換える前に参照、履歴、代表的なファイルを確認します。履歴変更はコミットID、署名、ブランチ先端、未完了PRに影響する場合があります。書き換えた参照の公開と再クローンは共同作業者と調整し、キャッシュやPR参照の整理はホスティングサービスの手順に従います。再発防止にはignore設定やGit LFSも検討します。

## 参考
- [BFG公式ドキュメント](https://rtyley.github.io/bfg-repo-cleaner/)
- [Windowsの詳細手順](https://medium.com/@vs28031996/remove-git-history-with-bfg-repo-cleaner-866808826eea)
- [macOSでの大容量ファイル除去](https://qiita.com/aosho235/items/f944c0148a6fbe711a5a)
- [履歴内パスワード除去](https://qiita.com/jnchito/items/64ffb76a9c645323f43c)
