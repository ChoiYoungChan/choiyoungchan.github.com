---
layout: single
lang: ja
locale: ja-JP
title: "git merge：Fast-forward、マージコミット、コンフリクト解決"
excerpt: "ブランチを統合する方法、衝突の再現と解決、マージオプションの違いを説明します。"
description: "ブランチを統合する方法、衝突の再現と解決、マージオプションの違いを説明します。"
permalink: /ja/git/git-merge/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-01-05
last_modified_at: 2027-01-01
---

## マージとは
ローカルの別ブランチで開発した変更を他のブランチへ統合することです。Gitは二つの先端と共通祖先を比較します。同じ行を互いに異なる内容へ変更している場合は衝突として停止し、人が統合内容を判断します。

コンフリクトの表示例：

~~~text
<<<<<<< HEAD
現在のブランチのコード
=======
取り込み側のコード
>>>>>>> feature
~~~

マーカーを取り除いて正しい内容に編集し、テスト後にステージしてコミットします。git statusで未解決ファイルを確認します。取り消す場合はgit merge --abortを利用できますが、開始前に未完了作業を保護することが大切です。

## Fast-forwardマージ
main（またはmaster）がコミットAを指し、dev_2_1202がAとその後のBを持つ場合、mainに統合するとmainの参照をBまで進めるだけで済みます。

~~~bash
git switch -c test
# ファイルを編集
git add .
git commit -m "test"
git switch main
git merge test
~~~

統合先のブランチをチェックアウトしてからgit mergeを実行します。feature側でマージしてもmainは更新されません。

## Non-fast-forwardマージ
共通祖先Aの後にmainとfeatureの双方が別々のコミットを持つとき、通常は親が二つあるマージコミットが生成されます。

~~~bash
git switch main
git switch -c feature
# ファイルを編集
git add .
git commit -m "feature change 1"
# 追加の変更
git add .
git commit -m "feature change 2"
git switch main
# 別の変更
git add .
git commit -m "main change"
git merge feature
~~~

衝突した場合は編集、git add、git commitの順で処理します。git log --graph --oneline --allで履歴を確認できます。

## rebaseを使う場合
featureのコミットを現在のmainの上へ再適用すれば、線形履歴を作れます。コミットIDが変わるので共有済みブランチではチーム内で調整なしに実行しません。

~~~bash
git switch dev_2_1202
git rebase main
git switch main
git merge dev_2_1202
~~~

衝突時は編集してステージしgit rebase --continue、取り消しはgit rebase --abortを使います。

## 主なオプション
- git merge feature：現在のブランチへfeatureを統合します。
- git merge --squash feature：変更内容をまとめてインデックスに準備し、別途コミットが必要です。統合元をマージ親として記録しません。
- git merge --no-ff feature：fast-forward可能でもマージコミットを作成します。
- git merge --ff-only feature：fast-forwardできない場合は拒否します。

更新済みmainから作業ブランチを作成し、変更範囲を絞ったコミットをプッシュしてレビュー後にリポジトリの方針で統合するのが基本です。[Git公式ドキュメント](https://git-scm.com/docs/git-merge)。
