---
layout: single
lang: ja
locale: ja-JP
title: "精度100%の落とし穴：グループ単位の検証でデータリークを防ぐ"
excerpt: "反復測定・ユーザー・機器のデータで行単位分割のリークを再現し、GroupKFoldと独立テストを設計します。"
description: "反復測定・ユーザー・機器のデータで行単位分割のリークを再現し、GroupKFoldと独立テストを設計します。"
permalink: /ja/ai/ml-group-aware-validation-data-leakage/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 14:32:31 +0900
last_modified_at: 2027-01-01 14:32:31 +0900
---

## 高い精度でも新しい顧客ではうまく動かないモデル

装置ごとに毎秒振動データを収集する場面を考えます。100万行を無作為に学習80%、検証20%へ分けると、同じ装置が両方に含まれる可能性があります。分類器が故障の一般的特徴ではなく装置固有の信号を覚えただけでも、高い評価を得られます。

過学習と関係する問題ですが、正則化や Dropout を追加するだけでは解決しません。検証データが実際の配備状況を代表しているかを先に確認します。

## 1. 行の独立性が崩れる理由

グループ g の j 番目の観測を x(g,j) とします。同一患者、ユーザー、装置、製造ロット、原本文書の観測は共有潜在要因 z(g) によって相関することがあります。

~~~text
x(g,j) = f(z(g), 観測ごとの変化) + noise(g,j)
~~~

未知のグループへの一般化が目的なら、検証グループと学習グループは重複してはいけません。そうしないと検証リスクは既知グループに対する条件付きリスクに近づきます。全行を独立と仮定することで標準誤差を過小評価する場合もあります。

グループリークは正解列をそのまま特徴量にすることとは異なります。装置番号を削除しても画像背景や測定機器の校正特性が ID の代理変数となり得ます。

## 2. 最小再現実験：120行の落とし穴

12グループに各10観測、グループごとに固定の二値ラベルを付与します。以下の参照型分類器は既知グループの多数ラベルを記憶し、未知グループには学習全体の多数ラベルを返します。一般規則を学習しない意図的な対照モデルです。

~~~python
from collections import Counter

rows = [(g, g % 2) for g in range(12) for _ in range(10)]

def fit_lookup(train):
    votes = {}
    for group, label in train:
        votes.setdefault(group, Counter())[label] += 1
    known = {g: c.most_common(1)[0][0] for g, c in votes.items()}
    fallback = Counter(y for _, y in train).most_common(1)[0][0]
    return lambda g: known.get(g, fallback)

def evaluate(train, test):
    predict = fit_lookup(train)
    overlap = {g for g, _ in train} & {g for g, _ in test}
    accuracy = sum(predict(g) == y for g, y in test) / len(test)
    return len(overlap), accuracy

# Every group contributes eight train rows and two test rows.
row_train = [r for i, r in enumerate(rows) if i % 10 < 8]
row_test = [r for i, r in enumerate(rows) if i % 10 >= 8]

# Four completely unseen groups, with balanced binary labels.
group_train = [r for r in rows if r[0] < 8]
group_test = [r for r in rows if r[0] >= 8]

assert evaluate(row_train, row_test) == (12, 1.0)
assert evaluate(group_train, group_test) == (0, 0.5)
for name, train, test in [
    ("row", row_train, row_test),
    ("group", group_train, group_test),
]:
    overlap, accuracy = evaluate(train, test)
    print(f"{name}: overlap={overlap}, accuracy={accuracy:.2f}")
~~~

出力は row: overlap=12, accuracy=1.00 と group: overlap=0, accuracy=0.50 です。行分割では各グループ8行を学習、2行をテストとし、グループ分割では最後の4グループの全行を保留します。テスト行数は異なりますが、重要なのは既知グループを評価しているかどうかです。均衡した合成データの 0.50 は現実のデータ一般の性能ではありません。

## 3. GroupKFold と Pipeline

実データでは GroupKFold により同じグループが学習と検証の両方に入ることを防げます。5分割には最低5グループが必要で、各 fold のクラス分布も確認します。

次は NumPy 配列 X、y、groups を用意した二値分類の例です。X には推論時に利用可能な特徴のみを入れ、グループ ID を別に渡します。

~~~python
from sklearn.model_selection import GroupKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

# X: available-at-prediction features; y: labels; groups: entity IDs
pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))
cv = GroupKFold(n_splits=5)
for train, test in cv.split(X, y, groups):
    assert not (set(groups[train]) & set(groups[test]))
scores = cross_val_score(pipe, X, y, groups=groups, cv=cv,
                         scoring="balanced_accuracy")
~~~

分割前に全データでスケーラーを fit せず Pipeline 内に置きます。スケーリング統計量やモデル係数を各 fold の学習データだけで求めるためです。ラベル依存の特徴選択、欠損値処理、target encoding、データ拡張も同じ原則に従います。fold に一つのクラスしかない場合、指標や学習が不安定になり得るため、グループ制約下の層化または分割設計を検討します。

## 4. 評価を配備状況に合わせる

| 配備場面 | 検証設計 |
| --- | --- |
| 既知装置の次の観測を予測 | 時系列分割、過去の情報のみ |
| 未知装置への適用 | 装置 ID 単位の分離 |
| 新しい病院や工場への適用 | 拠点単位の保留 |
| 将来の新規顧客 | グループと時間制約を併用 |

グループ分割だけでは未来データで過去を予測する問題は解決しません。新規グループと未来区間の両方を保留する必要があります。同一患者の画像や一つの原本文書の chunk は同一グループとします。

## 5. 信頼できる評価のチェックリスト

- 分割前にグループ別サンプル数、クラス分布、重複原本を確認。
- 学習・検証・最終テスト間のグループ交差が空か検証。
- 内部検証でハイパーパラメータを選び、独立テストは最後に使用する。繰り返し参照したテストは独立とはいえません。
- accuracy と併せて balanced accuracy、クラス別 recall、グループ別性能を確認。大規模グループの影響が強ければグループ単位の macro 平均も比較。
- 不確かさの評価では相関した行を独立とせず、グループ単位の再標本化などを検討。

分割を変えてスコアが低下してもモデルが突然劣化したわけではありません。従来のスコアが別の問いに答えていただけかもしれません。実際の配備単位で分割することが信頼できる改善の出発点です。

## 参考資料

- [scikit-learn: Cross-validation for grouped data](https://scikit-learn.org/stable/modules/cross_validation.html#cross-validation-iterators-for-grouped-data)
- [GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html)
- [Common pitfalls: data leakage](https://scikit-learn.org/stable/common_pitfalls.html)

