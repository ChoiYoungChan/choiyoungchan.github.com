---
layout: single
lang: ja
locale: ja-JP
title: "一部キャンセルと減額をクレジットノートで記録する：Tarkenil Invoice"
excerpt: "元の請求記録を残しながら減額理由と精算額を管理する方法です。"
description: "元の請求記録を残しながら減額理由と精算額を管理する方法です。"
permalink: /ja/micro-saas/tarkenil-invoice-credit-note-partial-discount/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: "目次"
date: 2027-01-02 00:54:51 +0900
last_modified_at: 2027-01-02 00:54:51 +0900
---

## 請求後に注文の一部が取り消されたら？

請求書を発行した後で項目を消して上書きすると、当初何を請求していたか、なぜ変更したのか分かりにくくなります。特に取引先へすでに書類を送付している場合、発行側と受領側で異なる版を持つことになります。当初の書類を保管し、変更理由と金額を別途記録しましょう。

![Tarkenil Invoiceの活用フロー：Original invoice → Credit note → Adjusted balance（説明用の図）](/assets/images/micro-saas/20270102/tarkenil-invoice-credit-note-partial-discount.svg)

*業務フローの概念図（実際の製品画面ではありません）。*

## クレジットノートと返金は別の処理

Tarkenil Invoiceは請求書・見積書のほか、クレジットノートの作成機能を公式製品一覧で紹介しています。クレジットノートは請求額の減額を記録する書類として利用できますが、作成しただけで銀行振込やカード返金が実行されるわけではありません。

## 1. 元の取引と減額分を分ける

税金やその他費用を除いた架空の取引例です。

| 項目 | 計算 | 金額 |
|---|---|---:|
| 当初の請求 | 20個 × 2,500円 | 50,000円 |
| 取消品目 | 3個 × 2,500円 | 7,500円 |
| 調整後の請求額 | 50,000 - 7,500 | 42,500円 |
| 実際の入金額 | | 40,000円 |
| 未回収残高 | 42,500 - 40,000 | 2,500円 |

実際の税務上の取扱い、書類の形式は地域や取引条件に合わせて確認してください。

## 2. 調整内容と実際の入金を記録する

1. 当初の請求書番号、発行日、取引先、金額を確認します。
2. 取消数量、単価、返品・減額の理由と日付を記録します。
3. Tarkenil Invoiceの公式サイトでクレジットノート作成機能を使い、当初の取引に関連する調整事項を記載します。
4. 計算を確認し、取引先へ減額分と調整後の残高を明示します。
5. 銀行や決済サービスの記録を照合し、実際の返金と次回の請求からの相殺を区別して管理します。

## 3. 月末に元の請求と精算額を照合する

取引先ごとに当初の請求額、減額、既入金額、未回収残高の関係を確認します。すでに50,000円を受領していたなら、減額後の7,500円は返金または別途精算の対象になる可能性があります。二重返金を避けるには実際の支払記録の確認が欠かせません。

元の書類を探す時間や未解決の差額件数を測定しましょう。当初の取引と変更内容が明確なら、取引先との調整がしやすくなります。

**[Tarkenil Invoiceで請求書類を管理する](https://invoice.tarkenil.com/)** · [公式製品一覧](https://tarkenil.com/pages/software-products)

## 関連する活用ガイド

- [作業範囲と追加費用が伝わる見積書の作り方：Tarkenil Invoice](/ja/micro-saas/tarkenil-invoice-quote-scope-approval/)
- [顧客別の未回収金を毎週確認する方法：Tarkenil Invoice](/ja/micro-saas/tarkenil-invoice-overdue-balance-aging-review/)
- [プロジェクトの段階別請求書管理：Tarkenil Invoice](/ja/micro-saas/tarkenil-invoice-project-milestone-billing/)
