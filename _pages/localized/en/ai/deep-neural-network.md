---
layout: single
lang: en
locale: en-US
title: "Deep neural networks (DNN): layers, backpropagation and TensorFlow classification"
excerpt: "Understand deep neural network architectures, nonlinear layers, training and validation with corrected MNIST and synthetic examples."
description: "Understand deep neural network architectures, nonlinear layers, training and validation with corrected MNIST and synthetic examples."
permalink: /en/ai/deep-neural-network/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-01-13
last_modified_at: 2027-01-01 22:36:25 +0900
---

## What is a deep neural network?

A DNN is an artificial neural network with multiple layers of learnable transformations. It can learn nonlinear representations for images, text, sound and structured data. The biological brain is a loose inspiration, not evidence that the model reproduces biological cognition.

![Deep neural network input, hidden and output layers](https://github.com/user-attachments/assets/9f4845ec-2fcb-4608-a898-9b4885e7d261)

Image source: [Deep Neural Network example](https://www.researchgate.net/figure/Deep-Neural-Network-DNN-example_fig2_341037496).

## Characteristics and architectures

DNNs extract useful features, can be trained end-to-end and support diverse architectures: fully connected networks connect successive layers densely; CNNs share convolutional filters and may use pooling for image features; recurrent networks update state for sequences. Modern attention-based networks also model interactions across tokens.

Advantages include expressive nonlinear modeling and flexible feature learning. Limitations include compute and data requirements, overfitting and tuning complexity.

## Training pipeline

1. Input data reaches the input layer.
2. Weighted layers transform representations: z=W h+b.
3. Activation functions such as ReLU introduce nonlinearity h'=max(0,z).
4. Hidden layers form new features.
5. Output layer produces predictions suitable for the task.
6. Loss measures prediction discrepancy.
7. Backpropagation computes weight gradients; the optimizer applies the updates.
8. Repeat over training batches while validating.

Without nonlinear activations, stacked linear layers collapse into a linear transformation.

## MNIST with TensorFlow/Keras

Install TensorFlow, then execute:

```python
import tensorflow as tf

tf.keras.utils.set_random_seed(42)
(xtr,ytr),(xte,yte) = tf.keras.datasets.mnist.load_data()
xtr,xte = xtr.astype("float32")/255, xte.astype("float32")/255
model = tf.keras.Sequential([
    tf.keras.Input(shape=(28,28)),
    tf.keras.layers.Flatten(),
    tf.keras.layers.Dense(128,activation="relu"),
    tf.keras.layers.Dense(64,activation="relu"),
    tf.keras.layers.Dense(10,activation="softmax")
])
model.compile(optimizer="adam", loss="sparse_categorical_crossentropy",
              metrics=["accuracy"])
model.fit(xtr,ytr,epochs=5,batch_size=64,validation_split=.1,
          callbacks=[tf.keras.callbacks.EarlyStopping(
              monitor="val_loss",patience=2,restore_best_weights=True)])
print(model.evaluate(xte,yte))
```

Images are 28×28 and are explicitly flattened to 784 features. The previous example's mismatch between raw images and a 784-wide dense input is avoided. Sparse categorical cross-entropy accepts integer class IDs, so one-hot encoding is not required. The independent test set is used only for final evaluation.

## Binary classification example: synthetic apple/peach measurements

The following simulated inputs have class-dependent feature patterns rather than identically distributed random pixels, which would contain no learnable relation to the label.

```python
import numpy as np
import tensorflow as tf
from sklearn.model_selection import train_test_split

tf.keras.utils.set_random_seed(7)
rng = np.random.default_rng(7)
apple = rng.normal([.8,.2], [.12,.12], size=(100,2))
peach = rng.normal([.3,.7], [.12,.12], size=(100,2))
X = np.vstack([apple, peach]).astype("float32")
y = np.r_[np.zeros(100),np.ones(100)].astype("float32")
Xtr,Xte,ytr,yte = train_test_split(X,y,test_size=.2,stratify=y,random_state=42)
model = tf.keras.Sequential([
    tf.keras.Input(shape=(2,)),
    tf.keras.layers.Dense(16,activation="relu"),
    tf.keras.layers.Dense(8,activation="relu"),
    tf.keras.layers.Dense(1,activation="sigmoid")
])
model.compile(optimizer="adam",loss="binary_crossentropy",metrics=["accuracy"])
model.fit(Xtr,ytr,epochs=30, validation_split=.2,verbose=0)
print(model.evaluate(Xte,yte,verbose=0))
for p in model.predict(np.array([[.8,.2],[.3,.7]]), verbose=0).ravel():
    print("Peach" if p>=.5 else "Apple", float(p))
```

The two input dimensions are fictional measurements, not real fruit photographs or physical properties. Outputs are sigmoid probabilities; the code uses .5 as a demonstration decision threshold. For actual images, collect labeled images, ensure independent splits and use an image-appropriate architecture.

## Validation and tuning

Handle missing values, outliers and appropriate scaling. Monitor validation error; use dropout, regularization and early stopping where helpful. Compare learning rate, batch size, hidden widths and layers with controlled training budgets. Do not select hyperparameters on final test data. Measure performance and model size on the target hardware instead of assuming deeper is better.

## Reference

- [TensorFlow Keras classification tutorial](https://www.tensorflow.org/tutorials/keras/classification)
