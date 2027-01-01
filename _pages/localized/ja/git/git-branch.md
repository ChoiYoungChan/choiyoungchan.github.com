---
layout: single
lang: ja
locale: ja-JP
title: "Gitブランチ：作成、切り替え、名前変更、マージ"
excerpt: "ブランチ参照とHEADの仕組み、共同開発の流れ、実用的なコマンドを紹介します。"
description: "ブランチ参照とHEADの仕組み、共同開発の流れ、実用的なコマンドを紹介します。"
permalink: /ja/git/git-branch/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-01-05
last_modified_at: 2027-01-01
---

## ブランチの正体
Gitのブランチはコミットを指す移動可能な参照です。リポジトリ全体や独立した作業ディレクトリをコピーする仕組みではありません。現在のバージョンから新しいブランチを作ると、それまでの履歴を共有しながら別の開発ラインを開始できます。ファイルも同時に分離したい場合はgit worktreeを使います。

## 使用目的
- リリース用ブランチに影響を与えず、新しい実装を試します。
- ある時点の参照を保持します（固定リリースにはタグも便利です）。
- チームで機能・修正を分担し、レビュー後に共通のmainへ統合します。

一般的にはmainを統合先として維持し、最新のmainからタスク別ブランチを作り、コミット・プッシュ後にレビューまたはプルリクエストで統合します。mainへの競合する直接プッシュは避けます。運用方針は組織によって異なります。

## 用語
HEADは通常、現在のブランチを指します。detached HEADではコミットを直接指します。masterやmainは慣習的な既定ブランチ名で、初期化時に変更できます。

## コマンド
~~~bash
git branch <branch_name>                     # 作成
git branch -d <branch_name>                  # 統合済みブランチを削除
git branch -m <old_name> <new_name>           # 名前変更
git branch                                   # ローカル一覧、*が現在
git branch -a                                # リモート追跡参照を含む
git checkout <branch_name>                   # 切り替え（従来）
git checkout -b <branch_name>                # 作成と切り替え
git checkout -                               # 直前のブランチ
~~~

新しいGitではgit switchとgit switch -cも利用できます。git branch -dは作業が統合されたことを確認してから実行します。一部の未統合ブランチは削除を拒否します。

## 使用例
~~~bash
git switch main
git pull --ff-only
git switch -c feature/new-feature
# 編集・テスト・ステージ・コミット
git add path/to/file
git commit -m "Add new feature"
git push -u origin feature/new-feature
~~~

バグ修正ではbugfix/issue-123などの別ブランチを作成します。レビュー後、チーム方針に従って統合するか、ローカルでは下記を実行します。

~~~bash
git switch main
git merge feature/new-feature
~~~

名前は作業内容が分かるものにします。切り替え前にgit statusを確認してください。未コミット変更は切り替え先に持ち越される場合や切り替えを拒否する場合があります。未追跡ファイルのバックアップには別途保存が必要です。

[Git公式ドキュメント](https://git-scm.com/docs/git-branch)。
