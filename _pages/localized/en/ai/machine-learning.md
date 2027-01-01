---
layout: single
lang: en
locale: en-US
title: "Machine learning fundamentals: learning types, common models and generalization"
excerpt: "Understand training and inference, supervised/unsupervised/reinforcement learning, common algorithms and tradeoffs."
description: "Understand training and inference, supervised/unsupervised/reinforcement learning, common algorithms and tradeoffs."
permalink: /en/ai/machine-learning/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-03-20
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Machine learning explained

Machine learning enables a system to learn relationships from data rather than requiring every prediction rule to be explicitly programmed.

## Training and inference

During training, an algorithm fits parameters or stores representations based on observations. At inference, the trained model predicts for new data. Correct training results do not guarantee correct inference on unfamiliar inputs; evaluate generalization independently.

## Three major learning paradigms

![Three types of machine learning](https://github.com/user-attachments/assets/1ea3f041-b851-4a55-b3a5-6fd01a540950)

Original image attribution: ResearchGate.

**Supervised learning:** trains from inputs and target labels. Classification predicts categories such as spam versus normal, regression predicts continuous values such as temperature or house prices.

![Supervised learning illustration](https://github.com/user-attachments/assets/ff46d475-0bdd-4284-bf56-1c9849de76c0)

Original image attribution: edushots.

**Unsupervised learning:** finds structure without labeled targets, for example clustering similar observations or reducing dimensionality for analysis.

![Unsupervised learning illustration](https://github.com/user-attachments/assets/9ad9d52f-03c2-4861-9783-6af35b41832c)

Original image attribution: edushots.

**Reinforcement learning:** an agent interacts with an environment and learns actions or policies to maximize expected accumulated reward.

![Agent interacting with environment](https://github.com/user-attachments/assets/ce9b10ff-4a84-48b0-88ac-f331bb13b734)

Original image attribution: ResearchGate.

## Common models

| Model | Typical use |
| --- | --- |
| Linear regression | Continuous output approximated as a linear combination of inputs |
| Logistic regression | Category probability using a logistic function for binary classification |
| Decision tree | Hierarchical feature-based decisions |
| Random forest | Ensemble of randomized trees |
| Support vector machine | Large-margin classification, possibly kernel based |
| K-nearest neighbors | Predict from nearby labeled examples; supports regression too |

## Advantages and limitations

Data-driven prediction, automation and pattern discovery are important advantages. Limitations include dependence on representative data, overfitting and interpretability. Evaluate models on fresh data and choose metrics that match business costs. For example, detecting a rare faulty component requires recall and false-positive analysis, not only overall accuracy.

## Relationship to deep learning

Deep learning is one subset of machine learning; it uses neural networks with multiple learned transformations. Other machine learning techniques remain valuable for tasks with smaller data or structured features.

![Hierarchy of AI, machine learning and deep learning](https://github.com/user-attachments/assets/49e29589-a7f9-42a8-99f9-9fb197f9f925)

Original image attribution: NVIDIA.

## Next steps

Explore [supervised learning](/ai/supervised-learning/), [unsupervised learning](/ai/unsupervised-learning/), [reinforcement learning](/ai/reinforcement-learning/) and [evaluation methods](/ai/ai-model-performance-evaluation/) to turn these categories into practical experiments.
