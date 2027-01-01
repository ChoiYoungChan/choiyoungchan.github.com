---
layout: single
lang: ja
locale: ja-JP
title: "git worktree：ブランチを切り替えずに並行開発する"
excerpt: "未コミットの作業を保護しながら、機能開発と緊急修正を別の作業ディレクトリで並行して進めます。"
description: "未コミットの作業を保護しながら、機能開発と緊急修正を別の作業ディレクトリで並行して進めます。"
permalink: /ja/git/git-worktree-parallel-development/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## 別ブランチの緊急修正が必要になったら
機能開発の途中で緊急修正が入ると、未コミットの作業が原因でgit switchが切り替えを拒否することがあります。stashや一時コミットでも対応できますが、両方を同時に実行・比較したい場合は手間が増えます。

git worktreeは一つのGitリポジトリに複数の作業ディレクトリを接続します。各ディレクトリは独自のチェックアウトとインデックスを持ち、コミットオブジェクトと通常のブランチ参照を共有します。

| 方法 | 特徴 | 用途 |
| --- | --- | --- |
| git switch | 現在のチェックアウトを変更 | 一度に一つの作業 |
| git stash | 編集を一時保存 | 短い中断 |
| git worktree | 別の作業ディレクトリを追加 | 機能開発と修正の並行 |
| git clone | 別のリポジトリを作成 | 参照も独立させる必要がある場合 |

チェックアウトするファイル分のディスク容量は必要ですが、Gitオブジェクトの大部分は共有されます。

## 1. 機能開発と緊急修正を分離
mainブランチが存在し、初回コミット済みのmy-projectを想定します。

```bash
git switch -c feature/report
git status --short
git worktree add -b fix/login ../my-project-fix main
git worktree list
```

表示例（パスやハッシュは環境によって異なります）。

```text
/work/my-project      abc1234 [feature/report]
/work/my-project-fix  abc1234 [fix/login]
```

元のディレクトリはfeature/report、新しいディレクトリはfix/loginで作業します。

```bash
cd ../my-project-fix
git status --short
git branch --show-current
```

編集とテストを済ませ、必要なファイルのみステージします。下記のファイル名は例です。

```bash
git add src/login.py
git diff --cached
git commit -m "Fix login validation"
```

## 2. 終了後の整理
必要に応じてコミットをマージまたは保持し、ディレクトリの外に移動してから削除します。

```bash
cd ../my-project
git -C ../my-project-fix status --short
git worktree remove ../my-project-fix
git worktree list
```

未コミット・未追跡ファイルがあると通常は削除を拒否されます。未完了の作業を保護してください。worktreeの削除はブランチの削除とは別です。

## 3. 実際の運用での注意
通常、同じブランチを二つのworktreeで同時にチェックアウトできません。比較・レビューにはdetached HEADを利用できます。

```bash
git worktree add --detach ../my-project-review HEAD
```

依存関係、開発サーバーのポート、ローカルDB、環境変数は自動分離されません。異なるポートとテストデータを割り当て、各ディレクトリでgit statusを確認します。AIコーディングツールを別worktreeで動かせば上書きを減らせますが、同一箇所の編集はマージ衝突になる可能性があります。

- [Git公式ドキュメント](https://git-scm.com/docs/git-worktree)
- [GitHub Desktopの使用方法](/git/github-desktop/)
- [AIが書いたコードの確認](/ai/ai-coding-git-diff-test/)
