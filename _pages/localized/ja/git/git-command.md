---
layout: single
lang: ja
locale: ja-JP
title: "Gitコマンド一覧：初期化、ステージ、ブランチ、リモート"
excerpt: "初期設定、日々の変更管理、ブランチ操作、差分確認を用途別に整理した実践コマンド集。"
description: "初期設定、日々の変更管理、ブランチ操作、差分確認を用途別に整理した実践コマンド集。"
permalink: /ja/git/git-command/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-01-10
last_modified_at: 2027-01-01
---

## 初期設定
~~~bash
git init
git config --global user.name "Your Name"
git config --global user.email "name@example.com"
git config --list
~~~

git initで管理用の.gitディレクトリが作成されます。グローバルの名前・メールは既定のコミット識別情報です。プロジェクトごとに異なる場合はローカル設定を使います。

## 基本コマンド
| コマンド | 目的 |
| --- | --- |
| git remote / git remote -v | リモート名、URLを表示 |
| git status | 作業ツリーとインデックスを確認 |
| git clone URL | リモートを複製 |
| git add path | ファイルまたはディレクトリをステージ |
| git add . | 現在のパス以下の変更をステージ |
| git add -p | 差分のまとまり単位で選択 |
| git commit -m "message" | ローカルコミットを作成 |
| git commit --amend -m "new message" | 最新コミットを置き換え |
| git push -u origin main | 公開しupstreamを設定 |
| git fetch | リモートの情報を取得し、統合しない |
| git merge origin/main | 現在のブランチへ指定参照を統合 |
| git pull | fetch後、設定に応じてmerge/rebaseで統合 |

git add .の前にstatusと差分を確認し、鍵や一時ファイルを含めないようにします。amendではコミットIDが変わるため基本的に未公開作業で使います。fetch後に確認してからmergeすると変更内容を把握しやすくなります。

## ブランチ操作
~~~bash
git branch feature                 # 作成
git checkout feature               # 切り替え
git checkout -b bugfix/example     # 作成と切り替え
git branch -m old-name new-name    # 名前変更
git branch -d feature              # 条件を満たすブランチを削除
git branch -a                      # ローカル・リモート追跡参照一覧
~~~

ブランチ切り替え用の新しいコマンドはgit switchです。ファイルを指定したcheckoutは編集内容を失う場合があるため、意図的に復元する場合だけgit restore pathを使用し、事前に差分を確認します。

## 覚えておきたいコマンド
~~~bash
git add -f path                     # 意図的にignoreを無視
git stash                          # 追跡済み変更を一時保存
git stash list
git stash apply                    # stashを削除せず復元
git diff                           # 未ステージ差分
git diff --staged                  # ステージ済み差分とHEAD
git diff HEAD^ HEAD                # 最新コミットでの変更
git diff branch1 branch2           # ブランチのスナップショット比較
git log --oneline --graph --all     # 履歴を可視化
git rebase main                    # 現在のコミットをmain上へ再適用
git rm path                        # 追跡済みファイルを削除しステージ
~~~

stashは通常、-uを指定しない限り未追跡ファイルを含みません。rebaseはmergeと異なりコミットを再適用し、IDを変更します。git rm -fはローカル変更を破棄する可能性があるため事前に確認します。

## 実践フロー
更新をfetchし、作業ブランチを作成、編集・テスト、git diffで確認、必要箇所をステージしてgit diff --stagedを確認します。意味のあるメッセージでコミットし、目的のブランチへプッシュします。ローカルコミットと公開を混同しないことが重要です。

- [Git公式リファレンス](https://git-scm.com/docs)
- [Gitコマンド集](https://khs613.github.io/github/github-base/)
- [AtlassianのGit用語集](https://www.atlassian.com/git/glossary)
- [git rmの解説](https://snowsystem.net/git/git-command/git-rm/#)
