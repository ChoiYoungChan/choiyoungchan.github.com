---
layout: single
lang: ja
locale: ja-JP
title: "Knowledge Distillation：温度スケーリングとKLダイバージェンスで小型モデルを学習する"
excerpt: "Teacherのlogits、soft target、温度二乗補正、交差エントロピーとの混合損失を実装します。"
description: "Teacherのlogits、soft target、温度二乗補正、交差エントロピーとの混合損失を実装します。"
permalink: /ja/ai/dl-knowledge-distillation-temperature-kl/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 00:28:29 +0900
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 大きなモデルの予測を小さなモデルへ伝える理由

大規模モデルの推論遅延やメモリ消費が問題であれば、小さなモデルの学習を検討できます。知識蒸留（Knowledge Distillation）はTeacherモデルの出力分布をStudentの追加学習目標として用いる手法です。

One-hotラベルとは異なり、Teacherの予測確率には他クラスとの相対的な類似性に関する情報が含まれます。一方、誤った予測やバイアスも伝わることがあるため、Student自体の評価が必要です。

## 1. 温度Tによるsoft target

TeacherとStudentのlogitsをz_t、z_sとします。

```text
p_t(i|x) = softmax(z_t / T)_i
p_s(i|x) = softmax(z_s / T)_i

L_soft = T² · KL(p_t || p_s)
L = (1-α) · CE(y, z_s) + α · L_soft
```

温度が大きいと出力分布が滑らかになります。T²は高温度でlogitに対するsoft lossの勾配が小さくなる効果を補う一般的な係数です。温度と混合係数αは検証データで選択するべきであり、万能な値ではありません。

KLダイバージェンスには方向性があります。ここではTeacher確率を基準とし、Studentの対数確率を入力します。分布が一致すればKL項は0です。

## 2. PyTorchによる実装

```python
import torch
import torch.nn.functional as F

def distill_loss(student, teacher, labels, temperature=2.0, alpha=0.5):
    if temperature <= 0 or not 0 <= alpha <= 1:
        raise ValueError("invalid hyperparameters")

    T = temperature
    hard = F.cross_entropy(student, labels)
    with torch.no_grad():
        target = F.softmax(teacher / T, dim=-1)
    soft = F.kl_div(
        F.log_softmax(student / T, dim=-1),
        target,
        reduction="batchmean",
    ) * T**2
    return (1-alpha) * hard + alpha * soft

torch.manual_seed(42)
student = torch.randn(4, 3, requires_grad=True)
teacher = torch.randn(4, 3)
labels = torch.tensor([0, 1, 2, 1])
loss = distill_loss(student, teacher, labels)
loss.backward()
assert student.grad is not None
assert torch.isfinite(student.grad).all()
```

Teacherの出力は通常固定するため勾配計算を停止します。dropoutや移動統計があるTeacherはevalモードで出力の一貫性を確保します。batchmeanはKLの全要素の和をバッチサイズで割るため、数学的な平均に対応します。言語モデルなどの系列データではpaddingを除外し、有効な予測位置数に応じて正規化してください。

## 3. 比較実験

| 実験 | 設定 |
| --- | --- |
| A | hard labelのみでStudentを学習 |
| B | hard labelとTeacher soft target、T=2 |
| C | hard labelとTeacher soft target、T=4 |

Student構造、データ分割、乱数seed、学習予算を固定し、精度、一般化、確率校正、推論遅延、モデルサイズを比較します。Teacherの順伝播またはlogits保存コストも学習コストに含めます。集計指標に隠れる能力低下を見落とさないよう、Teacherが得意だったタスクや希少クラスの混同行列も調べます。

## 4. 適用上の限界

TeacherとStudentのクラス定義が異なるとlogitsを直接比較できません。異なるtokenizerや語彙を使うLLMでも、同一位置のトークン確率をそのまま比較できるとは限りません。系列単位の出力蒸留、別の対応付け、異なる目的関数が必要なことがあります。

蒸留を行ったからといって性能の維持やライセンス上の再利用権が保証されるわけではありません。Teacherとデータの利用条件を確認し、実際の目的環境で配布モデルを検証してください。

## 参考資料
- [Hinton et al., Distilling the Knowledge in a Neural Network (2015)](https://arxiv.org/abs/1503.02531)
- [PyTorch KLDivLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.KLDivLoss.html)
- [PyTorch cross_entropy](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.cross_entropy.html)
