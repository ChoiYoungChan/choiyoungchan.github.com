---
layout: single
lang: ja
locale: ja-JP
title: "git bisect入門：回帰バグが発生したコミットを特定する"
excerpt: "二分探索と再現可能な自動テストによって、最初に不具合が発生したコミットを特定します。"
description: "二分探索と再現可能な自動テストによって、最初に不具合が発生したコミットを特定します。"
permalink: /ja/git/git-bisect-regression-debugging/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## すべてのコミットを確認する必要はあるか
昨日は動作したのに、今日のデプロイで障害が起きたとします。ログで再現条件は判明していても、数十件の変更のどれが原因か分からないことがあります。git bisectは正常と確認できたリビジョンと異常なリビジョンの間を二分探索します。正常から異常に一度だけ変化する線形履歴では、100件の候補を約7回の判定で絞り込めます。マージや複数回の修正・再発がある履歴では追加確認が必要です。

## 1. 練習用リポジトリ
作業中のプロジェクトではなく空の別ディレクトリで実行してください。BashとPython 3が必要です。

```bash
mkdir bisect-demo
cd bisect-demo
git init -b main
git config user.name "Demo"
git config user.email "demo@example.com"

printf 'print(2 + 2)\n' > app.py
git add app.py
git commit -m "Good: return 4"
git tag good-demo

printf '# initial example\n' > README.md
git add README.md
git commit -m "Add documentation"

printf 'print(2 + 3)\n' > app.py
git add app.py
git commit -m "Bug: incorrect calculation"

printf '# another change\n' >> README.md
git add README.md
git commit -m "Update documentation"
```

最初のリビジョンでは4が出力されます。3番目の変更で5が出力されるバグが入り、4番目は文書だけを更新しています。最新コミットが原因とは限りません。

## 2. テストの自動判定
現在のHEADが異常、タグgood-demoが正常です。環境によってはpython3をpythonに置き換えてください。

```bash
git bisect start HEAD good-demo
git bisect run sh -c 'out=$(python3 app.py) || exit 125; test "$out" = "4"'
```

終了コード0は正常、125を除く1〜127は異常です。125は判定不能を表します。ビルド失敗と機能の不具合を区別できるよう、事前に終了コードの契約を決めます。この例ではインタープリターの起動失敗を125に分離しています。

正常に探査が終わると、最初の異常コミットとしてBug: incorrect calculationが表示されるはずです。

```bash
git bisect log
git bisect reset
```

ハッシュを記録し、git show <commit>で差分を調べます。resetは開始前のチェックアウト状態に戻ります。

## 3. 実プロジェクトでの確認項目
- 未コミットの作業を保護します。別worktreeでの実行も便利です。
- 再現テストを決定的にし、日付やネットワーク状態による偶発的な失敗を除きます。
- 古い依存関係などでビルド不能なコミットはgit bisect skipまたは終了コード125で区別します。
- 一度修正された後に再発した履歴では探査結果の文脈を確認します。
- 候補コミットとその親を同一入力で再確認します。

## まとめ
bisectは境界を探すもので、修正そのものではありません。差分を読み、問題を再現する回帰テストを追加して修正し、再び同じ条件で動作を確認します。

- [Git公式ドキュメント](https://git-scm.com/docs/git-bisect)
- [worktreeによる並行開発](/git/git-worktree-parallel-development/)
