---
layout: single
lang: ja
locale: ja-JP
title: "四半期ごとの現物棚卸し：資産台帳と実機を照合する方法: Tarkenil Asset"
excerpt: "資産IDを基準に現物と台帳を照合し、差異の原因を調査する棚卸し手順です。"
description: "資産IDを基準に現物と台帳を照合し、差異の原因を調査する棚卸し手順です。"
permalink: /ja/micro-saas/tarkenil-asset-physical-inventory-reconciliation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: "目次"
date: 2027-01-02 00:54:51 +0900
last_modified_at: 2027-01-02 00:54:51 +0900
---

## 台帳に書かれた場所に、実際の設備はありますか？

資産が増えると、台帳上の保管場所と実際の場所が異なることがあります。見つからない設備をすぐに紛失扱いにすると、貸出中、修理中、別拠点への移動中の資産を誤って除却する恐れがあります。

![Tarkenil Assetの活用フロー：Register → Physical count → Reconcile gaps（説明用の図）](/assets/images/micro-saas/20270102/tarkenil-asset-physical-inventory-reconciliation.svg)

*業務フローの概念図（実際の製品画面ではありません）。*

## 資産IDで差異を発見する

Tarkenil Assetに関連する業務活用例です。公式製品一覧ではAssetの現在の利用可否や機能を確認できていないため、実際に使うツールの入力項目やレポート機能を確認してから導入してください。表計算ソフトでも同じ棚卸し手順を実施できます。

| 資産ID | 台帳の場所 | 確認した場所 | 判定 |
|---|---|---|---|
| PC-013 | 事務所A | 事務所A | 一致 |
| CAM-005 | 倉庫 | スタジオ | 場所の差異 |
| MTR-009 | 実験室 | 未確認 | 要調査 |

架空の記録です。場所の差異と現物未確認は別の調査項目として区別します。

## 1. 基準日と台帳を固定する

棚卸しの基準日を決め、資産ID、名称、台帳上の場所、状態を一覧化します。対象範囲を明確にし、期間中に新規取得した設備は別に記録します。実物確認時は一意の識別番号を記録し、二重計上を防ぎます。

## 2. 差異を分類して調査する

1. 台帳にあり現物も確認済み：一致を記録。
2. 台帳にあるが現物未確認：移動、修理、貸出記録を確認。
3. 現物があるが未登録：購入記録と重複を確認。
4. 場所が異なる：確認した場所と移動履歴を更新。

例えば対象80台のうち72台を確認した場合、一次確認率は90%です。残り8台のうち6台が修理・移動記録で確認できれば、調査対象は2台となります。調査対象と実際の紛失件数は区別しましょう。

## 3. 照合結果を確定して次回に生かす

資産ごとの調査結果と台帳の修正内容を残します。会計上の資産価額や除却判断は別の基準で処理し、現物確認だけで確定しないようにします。

**[Tarkenil公式製品一覧](https://tarkenil.com/pages/software-products)** · [資産管理について問い合わせる](https://tarkenil.com/pages/contact)

## 関連する活用ガイド

- [設備ごとの点検履歴を整理する資産台帳：Tarkenil Assetの活用例](/ja/micro-saas/tarkenil-asset-equipment-maintenance-register/)
- [設備の更新・廃棄時に資産履歴を残す管理方法: Tarkenil Asset](/ja/micro-saas/tarkenil-asset-disposal-lifecycle-documentation/)
- [機器の貸出・返却記録で紛失と二重予約を減らす：Tarkenil Assetの活用例](/ja/micro-saas/tarkenil-asset-equipment-loan-return-log/)
