---
layout: single
lang: ja
locale: ja-JP
title: "git rebase：ローカルコミットの修正、並べ替え、削除"
excerpt: "Interactive Rebaseで履歴を整理し、衝突を解決する手順とコミットID変更の影響を説明します。"
description: "Interactive Rebaseで履歴を整理し、衝突を解決する手順とコミットID変更の影響を説明します。"
permalink: /ja/git/git-rebase/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-01-10
last_modified_at: 2027-01-01
---

## rebaseとは
git rebaseは一連のコミットの基点を変更する操作です。新しい始点の上に変更を再適用して履歴を作り直します。マージコミットのない論理的で線形な履歴を作れますが、再適用されたコミットのIDは変わります。

## 使用目的
- 機能ブランチをmainの最新状態に追従させつつ、個々の変更を保つ。
- メッセージの訂正、順番の変更、コミットの分割や統合を行う。
- チームへ公開する前に未公開のコミットを整理する。

## featureをmain上へ再適用
~~~bash
git switch feature
git status --short
git rebase main
~~~

mainはローカルで現在参照している状態です。リモートの変更が必要なら先にfetchして確認します。衝突したらファイルを修正し、ステージしてgit rebase --continueを実行します。git rebase --abortは開始前に戻し、git rebase --skipは現在の変更を省略します。意図的に省略する場合、または既に適用済みと確認した場合のみ使います。

## Interactive Rebase
個人ブランチの直近3件を編集する例です。

~~~bash
git branch backup-before-rebase
git rebase --interactive HEAD~3
~~~

古い順のコミット一覧が表示されます。pickをrewordにするとメッセージ変更、editにすると内容編集、squashまたはfixupで前のコミットと統合、dropで省略します。依存関係を保ったまま行の並べ替えも可能です。editで停止したらgit commit --amendで修正し、git rebase --continueを実行します。完了後はgit logで確認し、テストします。

## 注意点
他の人が依存している共有コミットを書き換えることは避け、通常のmergeを選びます。公開済みの個人ブランチを書き換える必要がある場合は事前に調整し、無条件のforce pushではなくgit push --force-with-leaseを選びます。想定しているリモートのリビジョンを確認してください。force-with-leaseだけであらゆる競合が防げるわけではありません。

結果に問題がある場合はバックアップブランチやgit reflogで以前のコミットを特定し、復旧ブランチを作ります。バックアップ参照を用意すると試行錯誤しやすくなります。

[Git公式ドキュメント](https://git-scm.com/docs/git-rebase)。
