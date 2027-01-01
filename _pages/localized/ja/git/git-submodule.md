---
layout: single
lang: ja
locale: ja-JP
title: "git submodule：別のリポジトリを特定リビジョンで組み込む"
excerpt: "サブモジュールの追加、取得、更新、削除と親リポジトリ・依存側コミットの管理を解説します。"
description: "サブモジュールの追加、取得、更新、削除と親リポジトリ・依存側コミットの管理を解説します。"
permalink: /ja/git/git-submodule/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-01-10
last_modified_at: 2027-01-01
---

## submoduleとは
Git submoduleは、別のGitリポジトリを下位ディレクトリとして組み込む仕組みです。独立した部品を組み合わせるイメージです。親リポジトリにはパス、.gitmodulesにURL、特定コミットを指すgitlinkが記録されます。内部のファイル全体は親の通常ファイルとして追跡されません。

## 利点と利用場面
外部ライブラリ、複数プロジェクトで共有するコード、大規模システムの分割などに利用できます。独立した開発とリリース履歴を維持し、特定コミットを指定することで依存バージョンの再現性を確保します。一方で管理が複雑になり、参照コミットの衝突が起きる場合があります。

## 追加・クローン・初期化
~~~bash
git submodule add https://example.com/team/library.git vendor/library
git add .gitmodules vendor/library
git commit -m "Add library submodule"
~~~

新規クローンの場合：

~~~bash
git clone --recurse-submodules https://example.com/team/project.git
~~~

既存のチェックアウトの場合：

~~~bash
git submodule init
git submodule update --init --recursive
git submodule status
~~~

git submodule updateが取得するのは親の記録するコミットであり、常に最新の上流版ではありません。vendor/libraryを指定すれば対象だけ更新できます。

## 固定バージョンの更新
~~~bash
git submodule update --remote vendor/library
git diff --submodule
git add vendor/library
git commit -m "Update library revision"
~~~

新しい上流コミットを確認し、親プロジェクトのテストを通してから新しいgitlinkを記録します。親の参照をプッシュする前に依存側コミットがアクセス可能なリモートへプッシュされている必要があります。

## 注意点
既定のupdateではdetached HEADになる場合があります。編集する際は内部で適切なブランチに切り替え、コミット・プッシュし、親側で新しいポインタをステージします。更新前に内部の未コミット変更を保護します。gitlinkの衝突は使用すべきリビジョンを選択してテストします。

削除する場合は未完了作業を確認し、git submodule deinit vendor/library、git rm vendor/libraryを実行して.gitmodulesの差分を確認しコミットします。deinitだけではローカルの登録解除であり、親の追跡対象から消えません。内部Gitメタデータを無条件に削除しないでください。

[Git公式ドキュメント](https://git-scm.com/docs/git-submodule)。
