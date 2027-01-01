---
layout: single
lang: ja
locale: ja-JP
title: "実務のソフトウェアデザインパターン：代表的なパターンと選択基準"
excerpt: "Singleton、Prototype、Factory、Abstract Factory、Decorator、Iterator、Observer、MVC、MVP、MVVMの要点を整理します。"
description: "Singleton、Prototype、Factory、Abstract Factory、Decorator、Iterator、Observer、MVC、MVP、MVVMの要点を整理します。"
permalink: /ja/design-pattern/design-pattern/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2022-01-21
last_modified_at: 2027-01-01 23:00:00 +0900
---

## デザインパターンとは

デザインパターンは繰り返し発生するソフトウェア設計問題に対する再利用可能な解決方針です。完成コードではありません。建築のアーチ構造が荷重を分散する原理のように、特定の文脈に応じた実装を導きます。

## 利用する理由

- 同じ構造上の問題を毎回解かず、確立された設計知識を再利用する。
- 責務を明確にして保守性を高める。
- Singletonなど共有用語でインスタンスの寿命制約を簡潔に伝える。
- 文脈に合う場合に品質を向上する。ただしバグ低減や高速化が自動的に保証されるわけではないため検証する。

## よく使うパターン

### 生成に関するパターン

- [Singleton](/design%20pattern/singleton/): インスタンスを一つに制限しアクセスポイントを提供します。隠れたグローバル状態を避けるにはスコープ付きDIも検討します。
- [Prototype](/design%20pattern/prototype/): 原型オブジェクトを複製して新規生成します。所有資源の浅いコピー・深いコピーを明確にします。
- [Factory](/design%20pattern/factory/): 生成処理をカプセル化し、具体的な生成手順をクライアントから隠します。
- [Abstract Factory](/design%20pattern/abstract/): 具体クラスを指定せず、同じ様式の椅子や机など関連製品群を生成します。

### 構造に関するパターン

- [Decorator](/design%20pattern/decorator/): 継承の組み合わせを増やす代わりに、同じインターフェースを実装するラッパーで機能を追加します。

### 振る舞いに関するパターン

- [Iterator](/design%20pattern/iterator/): しおりのようにコレクション内部を隠し、順番に走査できるようにします。
- [Observer](/design%20pattern/observer/): 主体の変更を複数の購読者に通知します。UIイベント更新などに利用します。

### プレゼンテーション設計

- [MVC](/design%20pattern/mvc/): Modelは業務状態、Viewは表示、Controllerは入力の解釈と変更の調整を担当します。
- [MVP](/design%20pattern/mvp/): PresenterがModelとViewインターフェースを仲介し、通常ViewとModelの直接連携を減らします。
- [MVVM](/design%20pattern/mvvm/): ViewModelが表示状態とコマンドを公開しViewがバインドします。

## 名前ではなく課題から選ぶ

| 解決したい課題 | 候補 |
|---|---|
| 具体実装を変えず機能を追加 | Decorator |
| 関連する実装群を一貫して生成 | Abstract Factory |
| 複数の独立した購読者に通知 | Observer |
| コレクションの走査を公開 | Iterator |
| UI状態と業務ロジックの分離 | MVC、MVP、MVVM |

パターンは文脈に依存します。採用時は保つべき不変条件、依存関係、寿命、障害時の動作を定義し、余分なクラスで解決する課題がなければ単純な関数や合成を優先します。
