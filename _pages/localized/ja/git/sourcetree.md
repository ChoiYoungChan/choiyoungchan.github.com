---
layout: single
lang: ja
locale: ja-JP
title: "Sourcetree完全ガイド：GUIでGitリポジトリを管理する"
excerpt: "Sourcetreeの導入、変更管理、ブランチ、衝突解決、stash・rebase・submoduleを解説します。"
description: "Sourcetreeの導入、変更管理、ブランチ、衝突解決、stash・rebase・submoduleを解説します。"
permalink: /ja/git/sourcetree/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-05-20
last_modified_at: 2027-01-01
---

## Sourcetreeとは
SourcetreeはGitリポジトリの履歴、差分、ブランチを可視化するGUIクライアントです。マウス操作で管理できますが、コミット・プッシュ・マージ・リベースの意味はコマンドラインと同じです。

## 1. 導入と設定
[公式サイト](https://www.sourcetreeapp.com/)からOSに合うインストーラーを取得し、案内に沿って導入します。WindowsのTools > Options、macOSのPreferencesなどでGitの名前・メールアドレス、外部エディターとマージツールを設定します。AccountsやAuthenticationから対応するサービス（GitHub、GitLab、Bitbucketなど）へ接続します。直接連携に対応しない場合は適切な認証方式でURLからクローンできます。メニュー名はOS・バージョンによって異なります。

## 2. リポジトリ管理
New/Create repositoryで保存先と名称を選びローカルリポジトリを作成します。既存リモートはCloneで元URLと保存先を指定します。

変更はWorking CopyまたはFile Statusに表示されます。意図した内容を選択してステージし、差分を確認してメッセージを入力しCommitを実行します。この時点ではローカルのみです。Pushで指定ブランチを送信し、リモートで確認します。Pullは上流の変更を取得・統合し、Fetchは取得だけを行います。想定外の更新がある場合はfetch後に確認して統合します。

## 3. ブランチ管理
Branchから作業内容の分かる名称を入力し、意図したコミットから作成します。一覧で切り替えられます。マージは統合先をチェックアウトしてからMergeで統合元を選択します。公開前に履歴と差分、テスト結果を確認します。

## 4. コンフリクトの解決
マージやプルで衝突するとWorking Copyに対象ファイルが表示されます。外部マージツールやエディターで双方の変更、必要なら共通祖先を確認し、正しい統合結果を編集します。保存後に解決済みとしてマークし、未解決箇所がないことを確認してマージをコミットします。衝突マーカーが残った状態では解決済みにしません。

## 5. 高度な機能
- Stash：未完了の変更を一時保存し、Stashes一覧から目的のブランチへ適用します。無関係な編集を壊さないようにします。
- Rebase：現在のコミットを新しい基点へ再適用します。履歴やブランチのコンテキストメニューから操作し、基点を確認します。公開済み共有履歴は調整なく書き換えません。
- Submodule：RepositoryまたはサブモジュールのメニューからURLと保存先を指定して別リポジトリを追加できます。親が特定コミットを参照するため、アクセス可能性と更新後の動作を確認します。

## 実践フロー
不具合修正ならmainの更新をfetchし、目的別のブランチを作成、編集・テスト、ファイル差分確認、ステージ、コミット、featureのプッシュへ進みます。統合前に履歴グラフを確認します。GUIで基本作業を簡単にし、複雑な診断にはコマンドラインを併用すると便利です。

- [Sourcetree公式サイト](https://www.sourcetreeapp.com/)
- [Git公式リファレンス](https://git-scm.com/docs)

