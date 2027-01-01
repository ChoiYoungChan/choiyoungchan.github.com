---
layout: single
lang: ja
locale: ja-JP
title: "機器の貸出・返却記録で紛失と二重予約を減らす：Tarkenil Assetの活用例"
excerpt: "共用機器を管理するチーム・研究室向けの貸出記録表、運用規則、記入例。"
description: "共用機器を管理するチーム・研究室向けの貸出記録表、運用規則、記入例。"
permalink: /ja/micro-saas/tarkenil-asset-equipment-loan-return-log/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 10:11:01 +0900
last_modified_at: 2027-01-01 20:11:47 +0900
---

## 共用機器が最後にどこにあったか探す時間がかかっていませんか？

研究室、撮影チーム、整備現場では、持ち出した人を記憶に頼ると同じ機器を二重に予約したり返却漏れに遅れて気づいたりします。Excelから始める場合も資産情報と貸出履歴を分けます。

## 1. 資産マスターと貸出ログ

| 資産ID | 機器名 | 保管場所 |
| --- | --- | --- |
| EQ-001 | デジタルノギス | 工具箱A |
| EQ-002 | サーモグラフィカメラ | キャビネットB |

~~~csv
loan_id,asset_id,borrower,checkout,due,returned,condition
L001,EQ-002,Team A,2027-01-01,2027-01-04,,正常
L002,EQ-001,Team B,2027-01-01,2027-01-01,2027-01-01,正常
~~~

例ではEQ-002は未返却、EQ-001は返却済みです。実際の従業員個人情報を公開資料に含めないようにします。

## 2. 記録ルール

- 機器名が似ていても資産IDは重複させない。
- 貸出ごとに新しい loan_id を付与。
- 返却時は既存行の returned に日付を記録して状態を確認。
- 予定日を過ぎて returned が空なら延滞の確認対象とする。

日付セルを実際の日付形式にしてから、E列を予定日、F列を返却日として次の式を使えます。

~~~text
=IF(F2<>"","返却済み",IF(E2<TODAY(),"延滞","貸出中"))
~~~

## 3. Tarkenil Assetを利用する際の確認事項

Tarkenil Asset は機器や資産管理のために検討できる製品です。以上の表は独立した運用例で、実際の入力画面や自動化機能を示すものではありません。製品で提供する機器貸出記録様式と対応項目を確認し、小規模チームで資産ID二つを登録・貸出・返却して検証した上で拡大します。

貸出可否は単一の原本データで判断します。定期校正や安全点検期限は貸出期限と区別して管理します。

**[Tarkenil Asset 製品サイト](https://asset.tarkenil.com/)** · [製品お問い合わせ](https://tarkenil.com/pages/contact)
