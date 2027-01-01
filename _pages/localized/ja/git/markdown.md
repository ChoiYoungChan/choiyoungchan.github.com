---
layout: single
lang: ja
locale: ja-JP
title: "Markdownの文法と使い方：実践リファレンス"
excerpt: "見出し、リスト、引用、コードブロック、リンク、画像、改行を実例で学びます。"
description: "見出し、リスト、引用、コードブロック、リンク、画像、改行を実例で学びます。"
permalink: /ja/git/markdown/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-04-21
last_modified_at: 2027-01-01
---

## Markdownとは
[Markdown](https://www.markdownguide.org/getting-started/)は軽量なテキストベースのマークアップ言語です。簡潔で専用ソフトなしに編集でき、様々な形式へ変換でき、変更履歴の管理も容易で多数のツールに対応します。一方、レンダラーによって表示が異なり、すべてのHTML機能を代替できるわけではありません。CommonMarkという共通仕様があり、GitHub Flavored Markdown（GFM）では表や取り消し線などが追加されています。

## 見出し
Setext形式では下線によってレベル1、2の見出しを作ります。ATX形式は1〜6個の#と空白を使います。

~~~markdown
This is an H1
=============
This is an H2
-------------
# 見出し1
## 見出し2
### 見出し3
#### 見出し4
##### 見出し5
###### 見出し6
~~~

7段階目は定義されません。大きさのためではなく、文書構造に合わせて階層を指定します。

## 引用とリスト
~~~markdown
> 最初の引用
> > 二段目
> > > 三段目
>
> - 引用内部のリスト
~~~

番号付きは数字とドット、箇条書きは*, +, -を使います。一般的なレンダラーでは最初の番号から順に表示され、後続の番号が違っていても項目を並べ替えるわけではありません。

~~~markdown
1. 最初
2. 二番目
3. 三番目

- ゴールデンレトリバー
  - 甘えん坊
    - かわいい

* 項目
  * 入れ子
~~~

入れ子と継続段落は適切なインデントを付けます。

## コード
四つの空白またはタブでインデントします。通常は直前に空行が必要です。複数行にはフェンス付きコードブロックが便利です。開始フェンスに言語名を指定すると対応レンダラーでシンタックスハイライトが効きます。

~~~markdown
通常の段落：

    コードブロックです。

コードの終わり。
~~~

三つのバッククォートまたはチルダで囲みます。HTMLが利用できる環境では<pre>と<code>も使えます。次のJavaとC++は言語指定の例です。

~~~java
public class BootSpringBootApplication {
    public static void main(String[] args) {
        System.out.println("Hello, Honeymon");
    }
}
~~~

~~~cpp
#include <iostream>
#include <vector>
#include <algorithm>
#include <iterator>

int main() {
    std::vector<int> numbers = {5, 2, 8, 1, 9, 4};
    std::sort(numbers.begin(), numbers.end());
    for (int num : numbers) {
        std::cout << num << " ";
    }
    std::cout << "\n";
    auto it = std::find(numbers.begin(), numbers.end(), 8);
    if (it != numbers.end()) {
        std::cout << "Found 8 at index: "
                  << std::distance(numbers.begin(), it) << "\n";
    }
}
~~~

期待する出力は1 2 4 5 8 9、Found 8 at index: 4です。コード内にフェンスそのものを表示する場合は外側のフェンスを長くするか別の記号を使います。[GitHubハイライトの解説](https://docs.github.com/en/github/writing-on-github/creating-and-highlighting-code-blocks#syntax-highlighting)。

## 水平線
3個以上の-, *, _（間に空白可）で区切り線になります。通常の文の直後に---を置くとH2の下線として解釈される場合があるので空行を入れます。

~~~markdown
* * *
***
- - -
---
___
~~~

## リンク
~~~markdown
[Google](https://google.com "任意タイトル")
[リンク文字列][id]
[id]: https://example.com "任意タイトル"
<https://example.com/>
<address@example.com>
~~~

インラインリンクのタイトル指定はURLとの間を空白で区切ります。カンマは不要です。

## 強調
~~~markdown
*斜体*
_斜体_
**太字**
__太字__
~~取り消し線~~
~~~

取り消し線は一般的な拡張です。記号の隣の句読点や空白に注意します。

## 画像
~~~markdown
![内容を説明する代替テキスト](/path/to/img.jpg)
![内容を説明する代替テキスト](/path/to/img.jpg "任意タイトル")
~~~

Markdown共通の画像サイズ指定はありません。HTMLが許される環境なら次の方法があります。

~~~html
<img src="/path/to/img.jpg" width="450" height="300"
     title="サンプル" alt="ゴム製のアヒル">
<img src="/path/to/img.jpg" style="width:40%;height:auto"
     alt="ゴム製のアヒル">
~~~

代替テキストを意味のあるものにし、縦横比とモバイルの表示を確認します。

## 改行
空行で段落を分けます。CommonMarkでは行末の2個以上の空白またはバックスラッシュで強制改行できます。プラットフォームによって設定が異なるため、共同編集では見えない空白だけに依存しない方がよいでしょう。

~~~markdown
一行目\
二行目

新しい段落。
~~~

[Markdown Guide](https://www.markdownguide.org/)も参照し、公開前に実際のレンダラーでコード、画像、リンクの表示を確認します。
