---
layout: single
lang: ja
locale: ja-JP
title: "出荷前の抜取検査で合意済みの合否基準を明確にする：Tarkenil QC"
excerpt: "顧客指定のサンプル数とAc/Reによる判定手順を整理する"
description: "顧客指定のサンプル数とAc/Reによる判定手順を整理する"
permalink: /ja/micro-saas/tarkenil-qc-pre-shipment-acceptance-rule-input/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-02
last_modified_at: 2027-01-02 15:00:00 +0900
---

## 現場で起きる問題

大量出荷前の検査で許容不良数が検査担当者によって異なると、同じ製品でも判定が変わります。顧客が指定した抜取計画、サンプル数、欠点分類ごとの合否判定数を明確にします。

## Tarkenilを活用する方法

Tarkenil QCはスマートフォンでチェック項目、測定値、欠点、写真を記録し、利用者が入力したサンプル数とAc/Reを適用します。AQL表を自動で参照する機能はありません。検査計画は顧客との合意と適切な規格に基づき担当者が確定します。

![作業フロー: 合意済み基準 → サンプル80個 → Major 2 = Re2 → 判定報告](/assets/images/editorial/tarkenil-qc-pre-shipment-acceptance-rule-input-ja-workflow.svg)

## 具体的な手順

### 1. 準備と要件の確認

合意された抽出方法とCritical・Major・Minorなどの欠点分類を確認し、承認済み計画のサンプル数と各Ac/Reを記録します。

### 2. ツールの設定と作業

QCのチェック項目と判定基準に入力します。検査対象を識別できるよう記録し、観察された欠点を該当する分類に登録します。

### 3. 結果確認と適用

検査終了後に判定を確認します。サンプル数と各分類の基準を照合し、どの条件を超過したか確認します。不合格ロットの処置は組織の別途の出荷判定手順に従います。

## 架空の実務例

架空の顧客指定計画：ロット1,000個、サンプル80個、Critical Ac0/Re1、Major Ac1/Re2、Minor Ac3/Re4。観察数が0、2、1ならMajorがRe2に達し、不合格です。これらは説明用の値でありISOやAQL表から引用したものではありません。

## 最終確認チェックリスト

- サンプル数とAc/Reを承認済み計画と照合
- 分類の根拠を写真と検査基準から確認
- 検査報告書は認定証明書や無欠点保証ではない

## まとめ

観察した不良だけでなく、合意された判定基準も報告書に記録しましょう。

**[公式製品ページで機能を確認する: Tarkenil QC](https://qc.tarkenil.com/)**
