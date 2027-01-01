---
layout: single
lang: ja
locale: ja-JP
title: "GitHub Desktop完全ガイド：GUIで行うGitバージョン管理"
excerpt: "GitHub Desktopの導入、リポジトリ管理、コミット、同期、衝突解決、AI生成コードのレビューまで解説します。"
description: "GitHub Desktopの導入、リポジトリ管理、コミット、同期、衝突解決、AI生成コードのレビューまで解説します。"
permalink: /ja/git/github-desktop/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-02-20
last_modified_at: 2027-01-01
---

## GitHub Desktopとは
GitHub DesktopはGitをGUIで利用するツールです。すべてのコマンドを覚えなくても、コミット、ブランチ、共同開発を管理できます。内部はGitなのでコミットはローカル操作であり、プッシュによってリモートに反映されます。

## 1. インストールと設定
1. [公式サイト](https://desktop.github.com/)からOSに対応したインストーラーをダウンロードし、案内に従います。
2. WindowsではFile > Options、macOSではGitHub Desktop > Settingsを開き、AccountsからSign in to GitHub.comを選択します。
3. Git設定でコミットに記録される名前とメールアドレスを入力し、使用するエディターを設定します。

## 2. リポジトリ管理
ローカルリポジトリの作成はFile > New repositoryから名前、場所、説明を入力し、必要なら.gitignoreのテンプレートとライセンスを選択してCreate repositoryを押します。GitHubへの公開は別操作です。

既存のリモートを取得するにはFile > Clone repositoryからURLまたは一覧のリポジトリを選び、保存先を指定してCloneを実行します。

ファイルを変更するとChangesタブに一覧と差分が表示されます。対象ファイルのみ選択し、Summaryと必要に応じDescriptionを入力して現在のブランチへコミットします。この段階ではリモートは更新されません。Push originで送信し、GitHub上で確認します。Fetch originはリモート情報を更新し、変更があればPull originでローカルへ取り込みます。

## 3. ブランチ管理
Current Branch > New branchから名称を入力して作成し、同じメニューから切り替えます。統合する場合はまず統合先へ移動し、Branch > Merge into current branchで統合元を選択します。結果を確認してからプッシュします。fast-forwardでは別途マージコミットが不要な場合があります。

## 4. 衝突解決
マージまたはプルで重なる変更が発生すると、衝突ファイルが表示されます。エディターで双方の変更を確認し、必要な内容を両方残す形で修正します。保存し、解決済みとしてマークしてからマージをコミットします。テスト完了後に公開します。

## 5. 履歴・設定・stash
Repository > Repository settingsではリポジトリの設定やリモートを管理できます。Historyではコミットの内容と差分を確認します。未完了の編集を一時保存するにはChanges一覧の見出しを右クリックしてStash All Changesを選択します（バージョンによって表示が異なります）。ブランチ切り替え時に変更を持っていくか現在のブランチに残すか選択できる場合もあります。復元時はブランチと作業状態を確認し、Stashed Changes > Restoreを使います。

## 6. AI生成コードをレビューする実践手順
1. コミット前にChangesのファイルと差分を確認し、依頼範囲外の変更、認証情報、一時ログがないか調べます。
2. コミット対象だけを選び、不要な追加はエディターで修正します。既存の未コミット作業を無条件に削除しません。
3. 正常系と異常系を実行します。在庫減算なら数量0、負数、在庫数量と等しい場合を確認します。
4. 検証後に理由が分かるメッセージでコミットし、Push originを実行します。

実験は別ブランチで行い、必要に応じてターミナルのgit diff、git diff --cachedも活用します。[AIコード検証ガイド](/ai/ai-coding-git-diff-test/)に詳細を掲載しています。

## 参考資料
- [GitHub Desktop公式ドキュメント](https://docs.github.com/en/desktop)
- [stashの保存と復元](https://docs.github.com/en/desktop/making-changes-in-a-branch/stashing-changes-in-github-desktop)

GUIは協業を容易にしますが、変更範囲の明確化、差分レビュー、テスト、公開タイミングの理解は変わらず重要です。
