---
layout: single
lang: ja
locale: ja-JP
title: "検査報告書から不良率と改善の優先順位を計算する：Tarkenil QC"
excerpt: "検査数量、不良品数、不良発生件数を区別し、別途作るCSVを分析する例です。"
description: "検査数量、不良品数、不良発生件数を区別し、別途作るCSVを分析する例です。"
permalink: /ja/micro-saas/tarkenil-qc-defect-rate-pareto-quality-review/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: "目次"
date: 2027-01-02 00:54:51 +0900
last_modified_at: 2027-01-02 00:54:51 +0900
---

## 毎日報告書を作っても、どの不良から改善すべきか分からないとき

検査結果が複数の報告書に分散していると、単純な件数だけでは品質の変化を理解しにくくなります。検査数量が増えて不良件数が増えた可能性もあり、1つの製品から複数の欠陥が見つかることもあるためです。

![Tarkenil QCの活用フロー：Inspection records → Defect counts → Priority analysis（説明用の図）](/assets/images/micro-saas/20270102/tarkenil-qc-defect-rate-pareto-quality-review.svg)

*業務フローの概念図（実際の製品画面ではありません）。*

## 検査記録から改善課題へ

Tarkenil QCはスマートフォンで製造検査を記録し、PDF報告書を作成するWebサービスです。記録された結果を基に別の分析表を作り、不良率や種類別の発生回数を計算できます。以下は自分で用意するCSVの例で、QCのCSV出力機能を説明したものではありません。

## 1. 不良品数と欠陥発生件数を区別する

```csv
batch,inspected,defective
A,100,3
B,80,5
C,120,4
```

検査数量は合計300個、不良品は12個なので、全体の不良率は4%です。バッチごとの率を単純平均すると検査数量の違いを反映できません。合計の不良品数を合計の検査数量で割ります。

## 2. 欠陥の種類を別途集計する

| 架空の欠陥の種類 | 発生回数 |
|---|---:|
| 傷 | 8 |
| 締結不良 | 4 |
| 変形 | 3 |

合計15件で不良品12個とは異なります。1つの製品で複数の欠陥が発生することがあるためです。傷は15件中8件、約53%で最も多くなっています。頻度の高い問題から原因分析を検討しながら、緊急性や重大性も別に評価しましょう。

## 3. 翌週も同じ基準で比較する

検査期間、サンプル数、欠陥の定義を明確にし、品目や設備別に区分します。未記録の検査を不良ゼロとして扱わないようにし、少量のサンプルの変動だけで改善効果を判断せず、十分なデータを確認します。

これは品質改善会議向けの架空の分析例です。製品が不良の根本原因を自動で判定したり、統計分析機能を提供したりすることを意味するものではありません。

**[Tarkenil QCを使う](https://qc.tarkenil.com/)** · [公式製品一覧](https://tarkenil.com/pages/software-products)

## 関連する活用ガイド

- [通信が不安定な製造現場の検査記録を管理する：Tarkenil QC](/ja/micro-saas/tarkenil-qc-offline-field-inspection/)
- [製造現場の初品検査と交代引き継ぎをつなぐ：Tarkenil QC](/ja/micro-saas/tarkenil-qc-shift-handoff-first-piece-check/)
- [受入検査で不適合品を見逃さない記録管理：Tarkenil QC](/ja/micro-saas/tarkenil-qc-incoming-lot-nonconformance/)
