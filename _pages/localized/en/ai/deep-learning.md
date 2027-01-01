---
layout: single
lang: en
locale: en-US
title: "Deep learning fundamentals: forward pass, backpropagation, optimizers and architectures"
excerpt: "Learn how a deep network trains, compare gradient descent methods and understand ANN, CNN, RNN, Transformer and GAN."
description: "Learn how a deep network trains, compare gradient descent methods and understand ANN, CNN, RNN, Transformer and GAN."
permalink: /en/ai/deep-learning/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-03-21
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Deep learning explained

Deep learning is a machine learning approach using multiple learnable neural-network transformations. Layers progressively represent information and predict outcomes. It can model complex patterns in images, sequences and other data, without implying that a neural network replicates the human brain.

## Forward propagation and backpropagation

Forward propagation computes each layer's activation h_l=φ(W_l h_(l-1)+b_l). Compare the output with targets using a loss function. Backpropagation then computes gradients through that chain; the optimizer—not backpropagation itself—updates weights and biases.

![Neural-network propagation illustration](https://github.com/user-attachments/assets/09d0b465-6745-451d-8d8b-a3617830af75)

![Neural-network computation and gradients](https://github.com/user-attachments/assets/7a9234fc-c73a-4702-84c0-43ba3e78c87f)

Original image attribution: GeeksforGeeks.

## Optimization algorithms

Gradient descent updates parameters opposite the loss gradient. Stochastic GD uses a randomly sampled example or small batch, while mini-batch GD divides training data into subsets that balance efficient vectorization with noisy updates. Momentum and Adam are variants often used for training.

![Mini-batch gradient descent](https://github.com/user-attachments/assets/e86a40d7-d8fd-49a8-a839-3943e491f13b)

Original image attribution: alwaysai.

## Model architectures

- MLP/ANN: dense layers with nonlinear activations.
- CNN: convolutional filters extract local spatial features.
- RNN: recurrent state for sequence data; LSTM and GRU provide gating.
- Transformer: attention-based interaction, used in language models such as BERT and GPT, and also beyond text.
- GAN: generator and discriminator trained adversarially to produce data-like outputs.

## A small runnable experiment

```python
import torch
from torch import nn

torch.manual_seed(42)
X=torch.tensor([[0.,0.],[0.,1.],[1.,0.],[1.,1.]])
y=torch.tensor([[0.],[1.],[1.],[0.]])
model=nn.Sequential(nn.Linear(2,16),nn.ReLU(),nn.Linear(16,1))
loss_fn=nn.BCEWithLogitsLoss()
opt=torch.optim.Adam(model.parameters(),lr=.03)
for step in range(1000):
    opt.zero_grad()
    logits=model(X)
    loss=loss_fn(logits,y)
    loss.backward()
    opt.step()
print("loss",float(loss.detach()))
with torch.no_grad():
    p=torch.sigmoid(model(X))
print("predictions",(p>=.5).int().ravel().tolist())
```

The model learns a nonlinear XOR relation; it should print predictions [0,1,1,0] for the training set with this initialization, not a test accuracy. BCEWithLogitsLoss combines sigmoid and binary cross entropy numerically stably. For real datasets add validation and final test splits.

## Benefits and limitations

Deep models can learn complex representations and reduce handcrafted features. They are applicable to image, text and sound tasks. However, large models may require substantial data and compute, be hard to interpret, and overfit. Pretraining and small architectures can reduce resource needs, but performance depends on the actual task. Evaluate on representative unseen inputs and compare against simpler baselines.
