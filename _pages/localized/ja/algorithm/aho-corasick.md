---
layout: single
lang: ja
locale: ja-JP
title: "Aho–Corasick法：Trieと失敗リンクで複数パターンを検索する（C++）"
excerpt: "決定性オートマトンを構築し、失敗リンク・出力リンクと重複一致の報告を理解します。"
description: "決定性オートマトンを構築し、失敗リンク・出力リンクと重複一致の報告を理解します。"
permalink: /ja/algorithm/aho-corasick/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-02-12
last_modified_at: 2027-01-01
---

## Aho–Corasick法とは
Aho–Corasick法はKMPの考え方を複数パターンへ拡張します。Trieでパターンの共通接頭辞を共有し、失敗リンクでTrie中に表現された最長の真の接尾辞へ移動します。出力情報は現在の状態や接尾辞で一致したパターンを識別します。辞書照合、テキスト分類、配列解析、ネットワーク監視などに利用できます。

![Aho–CorasickのTrieと失敗リンクのイメージ](https://github.com/user-attachments/assets/fd4a1f86-d895-4760-bd27-25acc6ce361b)
出典：[Aho–Corasick algorithm, Wikipedia](https://en.wikipedia.org/wiki/Aho%E2%80%93Corasick_algorithm)。

## 1. Trieの構築
he、she、his、hersの四パターンを登録します。

~~~text
(root)
├─ h
│  ├─ e [he]
│  │  └─ r ─ s [hers]
│  └─ i ─ s [his]
└─ s ─ h ─ e [she]
~~~

各パターンの終端ノードに識別子を追加します。

## 2. 失敗リンクと出力リンク
ルートから幅優先探索を行い、短い接頭辞の遷移を先に確定してから子孫を処理します。"sh"の失敗リンクは"h"、"she"は"he"、"his"は"s"です。末尾の一文字だけで決めるのではなくTrie内の最長の真の接尾辞を指します。出力リンクは終端でない接尾辞状態を飛ばし、次の終端状態へ直接移動できます。

## 3. 一回の検索
"ahishers"では"his"が添字1、"she"が3、"he"が4、"hers"が4で一致します。0始まりの位置です。"she"の接尾辞状態から"he"も報告され、重複する一致を取りこぼさないことが重要です。

## 修正済みC++例
256種類のバイトを用いる密な遷移表、vectorで所有するノードにより手動メモリ解放の漏れを防ぎます。幅優先で遷移を構築し、接尾辞ごとの出力配列コピーの代わりに出力リンクを保持します。全パターン投入後、一度だけ構築し、空パターンおよび構築後の追加は無視する仕様とします。

~~~cpp
#include <array>
#include <iostream>
#include <queue>
#include <string>
#include <vector>

class AhoCorasick {
    struct Node {
        std::array<int, 256> next;
        int fail = 0, outputLink = -1;
        std::vector<int> output;
        Node() { next.fill(-1); }
    };
    std::vector<Node> nodes{1};
    std::vector<std::string> patterns;
    bool built = false;
public:
    void insert(const std::string& p) {
        if (p.empty() || built) return;
        int v = 0;
        for (unsigned char c : p) {
            if (nodes[v].next[c] == -1) {
                nodes[v].next[c] = static_cast<int>(nodes.size());
                nodes.emplace_back();
            }
            v = nodes[v].next[c];
        }
        nodes[v].output.push_back(static_cast<int>(patterns.size()));
        patterns.push_back(p);
    }
    void build() {
        if (built) return;
        built = true;
        std::queue<int> q;
        for (int c = 0; c < 256; ++c) {
            int u = nodes[0].next[c];
            if (u == -1) nodes[0].next[c] = 0;
            else q.push(u);
        }
        while (!q.empty()) {
            int v = q.front(); q.pop();
            int f = nodes[v].fail;
            nodes[v].outputLink = !nodes[f].output.empty()
                ? f : nodes[f].outputLink;
            for (int c = 0; c < 256; ++c) {
                int u = nodes[v].next[c];
                if (u == -1) nodes[v].next[c] = nodes[f].next[c];
                else {
                    nodes[u].fail = nodes[f].next[c];
                    q.push(u);
                }
            }
        }
    }
    void search(const std::string& text) const {
        if (!built) return;
        int v = 0;
        for (std::size_t i = 0; i < text.size(); ++i) {
            v = nodes[v].next[static_cast<unsigned char>(text[i])];
            for (int u = v; u != -1; u = nodes[u].outputLink) {
                for (int id : nodes[u].output) {
                    const auto& p = patterns[id];
                    std::cout << p << " at " << i + 1 - p.size() << '\n';
                }
            }
        }
    }
};
int main() {
    AhoCorasick ac;
    for (const std::string p : {"he", "she", "his", "hers"}) ac.insert(p);
    ac.build();
    ac.search("ahishers");
}
~~~

期待出力：
~~~text
his at 1
she at 3
he at 4
hers at 4
~~~

## 計算量
総パターン長M、Trie状態数S（最大M+1）、テキスト長N、文字種類Σ、報告する一致数Zとします。密な表の構築時間はO(M+SΣ)、領域O(SΣ+M)、検索O(N+Z)です。固定文字集合なら入力＋出力に対して線形です。重複一致が多数ある場合を考えるとZを省略できません。疎なMapで領域を削減できますが、遷移・失敗リンク構築の実装が計算量に影響します。

## 適した用途
長いテキスト中の多数のパターンを繰り返し探す用途に適しています。短い単一パターンならKMPやライブラリ検索、入力が小さいなら単純探索が十分な場合があり、メモリ制約も考慮します。Rabin–Karpも選択肢ですが、ハッシュ衝突は検証が必要です。文字種類が多い場合には疎なTrie、Double-Array Trie、出力リンクで領域負担を減らせます。

このコードの添字はバイト単位でUnicodeの表示文字単位ではありません。多言語文章では一貫した正規化・デコードと、表示位置への対応付けを検討してください。単一パターンは[KMP](/algorithm/kmp/)を参照します。
