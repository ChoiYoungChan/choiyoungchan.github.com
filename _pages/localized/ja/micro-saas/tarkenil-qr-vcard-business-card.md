---
layout: single
lang: ja
locale: ja-JP
title: "展示会で連絡先交換を効率化するvCard QR名刺の作り方"
excerpt: "vCardの構造、QRコード生成、印刷前のスキャン確認、プライバシーと連絡先変更への対応を解説。"
description: "vCardの構造、QRコード生成、印刷前のスキャン確認、プライバシーと連絡先変更への対応を解説。"
permalink: /ja/micro-saas/tarkenil-qr-vcard-business-card/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 01:28:20 +0900
last_modified_at: 2027-01-01 22:40:00 +0900
---

## 展示会での名刺交換をもっとスムーズに

名刺交換後に氏名、会社名、電話番号、メールアドレスを改めて入力するのは手間です。vCardは連絡先を構造化したデータ形式で、対応するスマートフォンでQRコードを読み取れば連絡先の追加に利用できます。公開したい業務用情報だけを含めましょう。

## 1. vCardの基本構造

次は架空の業務用連絡先を表すvCard 3.0の例です。

```text
BEGIN:VCARD
VERSION:3.0
N:Kim;Alex;;;
FN:Alex Kim
ORG:Example Company
TEL;TYPE=WORK,VOICE:+1-202-555-0100
EMAIL;TYPE=INTERNET:alex@example.com
URL:https://example.com
END:VCARD
```

Nの構造化項目では姓が先、名が後です。FNは表示名です。電話番号には国番号を含め、バージョンごとのエスケープや改行の規則を確認します。QRコードは暗号化ではないため、コードを取得した人は内包された連絡先データを読み取れます。

## 2. Tarkenil QRで名刺用コードを生成する

Tarkenil QRではvCardなど目的別の生成ページを提供しています。対応する生成機能を開き、氏名、会社名、業務用電話番号・メールアドレス、Webサイトの項目を準備して入力します。生成結果を検証したうえで利用可能な出力形式を選びます。

日本語や韓国語の氏名、アクセント付きの文字も実際に読み取って確認します。端末やカメラアプリによって、連絡先追加画面が開く場合と元のデータを表示する場合があります。

## 3. 印刷前に読み取り品質を確認する

QRコードには十分なコントラストと周囲の余白が必要です。装飾や文字が余白に侵入しないように配置し、実際の名刺サイズで印刷して試しましょう。利用可能なら鮮明な画像やベクター形式を選び、縦横比を崩さないようにします。

| 確認項目 | 内容 |
| --- | --- |
| 連絡先 | 表記・国番号・メールアドレス |
| iPhone・Android | 連絡先として認識するか |
| 印刷サイズ・照明 | 実際の条件で読み取れるか |
| 余白 | 文字や装飾が重なっていないか |
| プライバシー | 自宅住所など不要な情報を含めない |

## 4. 静的コードとプロフィールURLを使い分ける

vCardを直接内包した静的QRを使うと、電話番号が変わっても既存の印刷物は更新されません。一方、プロフィールURLを内包するコードなら、URLを維持する限りリンク先の情報を更新できます。

```text
静的vCard QR   → 端末が連絡先データを読む
プロフィールQR → 更新可能なWebページを開く
```

QRコードを主な連絡手段にしても、名刺には人が読める業務用メールも記載しておくと安心です。

**[Tarkenil QR公式サイト](https://qr.tarkenil.com/)** · [公式製品一覧](https://tarkenil.com/pages/software-products)

仕様：[RFC 2426（vCard 3.0）](https://www.rfc-editor.org/rfc/rfc2426) · [RFC 6350（vCard 4.0）](https://www.rfc-editor.org/rfc/rfc6350)。
