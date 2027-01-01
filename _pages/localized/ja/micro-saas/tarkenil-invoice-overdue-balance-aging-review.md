---
layout: single
lang: ja
locale: ja-JP
title: "顧客別の未回収金を毎週確認する方法：Tarkenil Invoice"
excerpt: "未回収残高と経過日数を確認し、入金確認の優先順位を決める業務手順です。"
description: "未回収残高と経過日数を確認し、入金確認の優先順位を決める業務手順です。"
permalink: /ja/micro-saas/tarkenil-invoice-overdue-balance-aging-review/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: "目次"
date: 2027-01-02 00:54:51 +0900
last_modified_at: 2027-01-02 00:54:51 +0900
---

## 売上が増えているのに銀行残高が増えないのはなぜ？

請求書の発行額と実際の入金額は異なります。取引先が10社ほどになると、メールから請求書ごとの支払期日を探し出すだけでも手間がかかります。毎週、顧客別の未回収残高と入金を確認する習慣をつけると、予想キャッシュフローをより現実的に把握できます。

![Tarkenil Invoiceの活用フロー：Outstanding balance → Due date aging → Reconcile payment（説明用の図）](/assets/images/micro-saas/20270102/tarkenil-invoice-overdue-balance-aging-review.svg)

*業務フローの概念図（実際の製品画面ではありません）。*

## 顧客ごとの残高を確認する

Tarkenil Invoiceはブラウザで請求書、見積書、クレジットノートを作成し、顧客ごとの未回収金額を確認できるサービスです。ここでは製品の残高情報と別途の入金記録を組み合わせる手順を説明します。自動督促機能があるという意味ではありません。

## 1. 確認日と優先順位を決める

1月25日に確認する架空の例です。

| 取引先 | 支払期日 | 残額 | 経過 |
|---|---|---:|---|
| A | 1/10 | 35,000円 | 15日経過 |
| B | 1/20 | 12,000円 | 5日経過 |
| C | 2/5 | 48,000円 | 期日前 |

未回収残高の合計は95,000円、期日超過分は47,000円です。期日超過割合は47,000÷95,000≒49.5%です。同じ基準で継続して計算すれば、未回収の売上そのものの増加と支払遅延を区別しやすくなります。

## 2. 毎週15分の確認手順を作る

1. 公式サイトで顧客の未回収残高と発行済み請求書を確認します。
2. 銀行や決済サービスの入金額、支払参照番号を照合します。
3. 必要な調整後の残高を使い、期日前、1〜30日経過、31日以上経過などに分けて別表に記録します。
4. 期日が過ぎた金額の大きい案件から入金の未照合や記録漏れを調べ、確認できた内容をもとに取引先へ支払状況を問い合わせます。
5. 次の確認日、未解決の異議や合意事項を記録します。

## 3. 数字の意味を理解する

支払期日前の残高は延滞ではありません。支払条件の変更や分割払いの合意がある場合は、それを先に確認しましょう。通貨が異なる金額は換算せずに単純合計しないようにします。目的は一律に督促することではなく、実際の入金と期待されるキャッシュフローの差を把握することです。

**[Tarkenil Invoiceで顧客別残高を確認する](https://invoice.tarkenil.com/)** · [公式製品一覧](https://tarkenil.com/pages/software-products)

## 関連する活用ガイド

- [作業範囲と追加費用が伝わる見積書の作り方：Tarkenil Invoice](/ja/micro-saas/tarkenil-invoice-quote-scope-approval/)
- [一部キャンセルと減額をクレジットノートで記録する：Tarkenil Invoice](/ja/micro-saas/tarkenil-invoice-credit-note-partial-discount/)
- [プロジェクトの段階別請求書管理：Tarkenil Invoice](/ja/micro-saas/tarkenil-invoice-project-milestone-billing/)
