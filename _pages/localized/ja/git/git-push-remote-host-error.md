---
layout: single
lang: ja
locale: ja-JP
title: "Git SSHエラー：REMOTE HOST IDENTIFICATION HAS CHANGEDへの対応"
excerpt: "SSHホスト鍵変更を調査し、独立した照合で指紋を検証してGitアクセスを復旧します。"
description: "SSHホスト鍵変更を調査し、独立した照合で指紋を検証してGitアクセスを復旧します。"
permalink: /ja/git/git-push-remote-host-error/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-04-20
last_modified_at: 2027-01-01
---

## なぜGit接続が拒否されるのか
SSHは接続先サーバーのホスト鍵を~/.ssh/known_hostsに保存し、次回以降の接続で比較します。違う鍵が提示されると、厳格なチェックでは認証を中止します。OS再インストール、計画的な鍵更新、同じアドレスへの別サーバー配置が原因の場合もあれば、通信の横取りや接続先改変の可能性もあります。

2023年3月のGitHub RSA鍵更新は正当な変更の例です。[GitHubの発表](https://github.blog/2023-03-23-we-updated-our-rsa-ssh-host-key/)。

代表的なエラー：

~~~text
WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!
IT IS POSSIBLE THAT SOMEONE IS DOING SOMETHING NASTY!
Someone could be eavesdropping on you right now (man-in-the-middle attack)!
It is also possible that a host key has just been changed.
Host key verification failed.
fatal: Could not read from remote repository.
~~~

## 1. ホストとフィンガープリントの検証
git remote -vでホスト名・ポート・SSH設定を確認します。警告に表示されたフィンガープリントを最新の公式資料、または独立した認証済み管理者経由で得た値と照合します。GitHubの場合は[SSH鍵フィンガープリントの公式資料](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints)を利用します。現在の接続先をスキャンした値だけでは独立した確認になりません。

## 2. 古い登録だけを削除
正当な鍵変更であることを確認できた場合に限り、該当ホストの古い記録を削除します。

~~~bash
ssh-keygen -R github.com
~~~

独自のSSHポートではクライアントの表示するホスト・ポート形式を正確に指定します。この操作はknown_hostsの該当箇所に対するもので、利用者の秘密鍵を変更するものではありません。

## 3. 再接続して確認
~~~bash
ssh -T git@github.com
~~~

新たに表示されたフィンガープリントが独立に確認した値と一致する場合のみ承認します。GitHubでは認証成功が表示されてもシェルアクセスは提供されません。その後で目的のブランチへのgit pushを試します。

## 繰り返し警告が出る場合
再生成される開発VMでは、プロビジョナーやコンソールから新しい鍵を検証し、該当記録だけを更新します。永続ホスト鍵や管理者が管理するホスト証明書も検討できます。StrictHostKeyCheckingを全面的に無効にしたりUserKnownHostsFileを/dev/nullに向けたりすると、偽装されたホストを検出できなくなります。一致しなければ接続を止め、DNS、プロキシ、通信経路を調査します。

## サーバー鍵とユーザー鍵を区別
この警告はPermission denied (publickey)とは別の障害です。後者は通常、クライアント側の認証情報に関係します。失敗している機構だけを調べるようにしてください。

