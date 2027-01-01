---
layout: single
lang: ja
locale: ja-JP
title: ".gitignoreの作成と使い方"
excerpt: "生成物、ログ、ローカル設定をGitの管理対象から外すためのignoreルールを解説します。"
description: "生成物、ログ、ローカル設定をGitの管理対象から外すためのignoreルールを解説します。"
permalink: /ja/git/gitignore/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-01-10
last_modified_at: 2027-01-01
---

## .gitignoreとは
Gitプロジェクトにはログ、ビルド生成物、エディターキャッシュ、自動生成ライブラリなど共有管理に不要なファイルがあります。.gitignoreは未追跡のファイルを無視するためのパターンを記述したファイルです。すでに追跡されているファイルを自動削除したり、コミット済みの秘密情報を履歴から消したりはしません。

## 1. GitHubで作成する
リポジトリを新規作成する画面でUnityやUnreal Engineなどの.gitignoreテンプレートを選択できます。よくあるエディター生成物があらかじめ除外されます。

![リポジトリ作成画面の.gitignoreテンプレート選択](https://user-images.githubusercontent.com/40765022/148752883-c7697b8c-3fd4-4157-ab96-ad8b50be26c2.png)

## 2. ローカルで作成する
プロジェクトのルートでGit Bashを開きtouch .gitignoreを実行するか、エディターで.gitignoreという名前のテキストファイルを作成します。先頭のドットもファイル名の一部です。

![ターミナルでignoreファイルを作成](https://user-images.githubusercontent.com/40765022/148751318-a65f38e7-5eb2-4716-81c1-3ce30930041c.png)

![作成された.gitignoreファイル](https://user-images.githubusercontent.com/40765022/148751360-d89b749a-b9dd-4c8b-b2db-59960038cee1.png)

例：

~~~gitignore
*.log
/.env
/build/
/Library/
/Temp/
!build/README.md
~~~

先頭のスラッシュはその.gitignoreのディレクトリを基準にし、末尾のスラッシュはディレクトリを示します。!は直前の除外規則を打ち消しますが、親ディレクトリ全体が除外されていると内部のファイルを再登録できません。build/README.mdを残すなら/build/*と!/build/README.mdを順に記述します。プロジェクトごとに必要なパターンを選びましょう。

## 3. 外部ジェネレーターを使う
[gitignore.io](https://www.toptal.com/developers/gitignore)ではUnityやPHPなど複数の言語・ツールに対応するルールを合成できます。出力はそのまま適用せず内容を確認してください。

![プロジェクト技術を選択するジェネレーター画面](https://user-images.githubusercontent.com/40765022/148751396-7af81d8b-41c3-4425-9444-cc7902121db6.png)

生成されたルールを.gitignoreへ貼り付けます。

## 4. 適用と確認
~~~bash
git add .gitignore
git commit -m "Add project ignore rules"
git push
git status --ignored
git check-ignore -v logs/debug.log
~~~

追跡済みファイルをローカルに残したまま管理対象から外したい場合は、意図したファイルのみgit rm --cached pathでステージしてコミットします。共有ビルド依存関係を誤って削除しないようにします。.gitignoreは秘密情報保管機能ではありません。認証情報が露出した場合は失効させ、履歴の処理を別途行います。

[Git公式ignoreリファレンス](https://git-scm.com/docs/gitignore)。
