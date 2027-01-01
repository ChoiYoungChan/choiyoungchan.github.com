---
layout: single
lang: en
locale: en-US
title: "AI terminology glossary: machine learning, neural networks, NLP and evaluation"
excerpt: "An organized reference of AI terminology, from model training and data splits to embeddings and language models."
description: "An organized reference of AI terminology, from model training and data splits to embeddings and language models."
permalink: /en/ai/ai-term-organization/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-04-20
last_modified_at: 2027-01-01 22:36:25 +0900
---

## How to use this glossary

Terms often overlap. Machine learning is part of AI, and deep learning is part of machine learning. Distinguish training from evaluation and the model's prediction from its real-world usefulness.

## Core AI and machine learning

| Term | Meaning |
| --- | --- |
| AI (Artificial Intelligence) | Systems designed to perform tasks involving perception, language, reasoning or decision-making. |
| Machine learning (ML) | Learning a model or behavior from data rather than enumerating every rule. |
| Deep learning (DL) | ML using multiple layers of neural-network transformations. |
| Model | A learned or specified function mapping observations to predictions, representations or actions. |
| Classification | Predicting categorical outcomes. |
| Regression | Predicting continuous numerical values. |
| Clustering | Grouping observations using feature similarity or another structure. |
| Reinforcement learning | Learning a policy through interaction to maximize expected return. |
| Supervised learning | Learning from paired inputs and targets. |
| Unsupervised learning | Discovering patterns without labeled targets. |
| Unsupervised pretraining | Learning a representation without task labels before adapting to a downstream task. |
| Data mining | Extracting useful patterns or knowledge from datasets. |
| Random forest | An ensemble of randomized decision trees for classification or regression. |

## Model optimization

| Term | Meaning |
| --- | --- |
| Neural network | A composition of parameterized transformations, often with nonlinear activations. |
| Weights | Learnable coefficients controlling transformations. |
| Bias | An additive parameter shifting a neuron's output before activation; distinct from statistical bias. |
| Error | A discrepancy between prediction and target; its exact definition depends on the task. |
| Gradient descent | Updating parameters opposite the objective gradient to seek a minimum. |
| Learning rate | Scalar controlling the size of optimization updates. |
| Backpropagation | Computing gradients through a composition of operations via the chain rule; an optimizer updates weights. |
| Batch | A group of examples processed together. |
| Mini-batch | A subset of training examples used to estimate a gradient. |
| Epoch | One complete pass through the training data. |
| Hyperparameter | A configuration chosen outside ordinary weight optimization (e.g. learning rate). |
| Regularization | Constraints or penalties that reduce excessive model complexity or improve generalization. |
| Dropout | Randomly masking activations during training, normally disabled at inference. |

## Evaluation and data

| Term | Meaning |
| --- | --- |
| Training data | Examples used to fit the learned parameters. |
| Validation data | Examples used for model selection or configuration choices, separate from final testing. |
| Test data | Held-out examples used for final generalization evaluation. |
| Sampling | Selecting observations from a population or dataset. |
| Model evaluation | Measuring performance under a defined protocol and metrics. |
| Accuracy | Fraction of correctly classified examples. |
| Cross-validation | Repeated train/validation splitting to estimate generalization and select settings. |
| Generalization | Performance on examples beyond those used for fitting. |
| Overfitting | Excessive adaptation to training-specific patterns or noise, harming generalization. |
| Underfitting | Insufficient model fit, frequently resulting in high training and validation error. |

## Architectures and language

| Term | Meaning |
| --- | --- |
| CNN (Convolutional Neural Network) | Neural network using shared convolution kernels, often for spatial data. |
| RNN (Recurrent Neural Network) | Neural network updating a recurrent state over a sequence. |
| GAN (Generative Adversarial Network) | Generator and discriminator trained with adversarial objectives to model a data distribution. |
| NLP (Natural Language Processing) | Computational analysis, understanding or generation of human language. |
| Tokenization | Splitting text into model-defined processing units. |
| Token | One such unit, which can be a word, subword, punctuation or byte-related unit. |
| Normalization | Transforming text into a consistent form (e.g. Unicode normalization); in ML it can also mean feature scaling. |

## Text representations and NLP

| Term | Meaning |
| --- | --- |
| Corpus | A collection of text used for language analysis or training. |
| Vocabulary | Set of tokens recognized by a tokenizer or representation model. |
| Embedding | A numeric vector representation of a discrete or complex input. |
| Word embedding | Vector representation of a word conveying learned relationships. |
| One-hot encoding | A vector with one class position equal to one and the others zero. |
| Bag of words (BoW) | Frequency or presence representation ignoring word order. |
| TF-IDF | Term frequency weighted by inverse document frequency, reducing weight for common terms. |
| Word2Vec | Models such as CBOW and Skip-gram learning vectors from nearby word contexts. |
| GloVe | Word vectors learned from global word co-occurrence statistics. |
| Seq2Seq | A model mapping input sequences to output sequences, e.g. translation. |
| Attention | Computing weighted combinations of value representations based on query/key compatibility. |
| Transformer | Architecture built around attention and feed-forward transformations; training can process positions in parallel subject to masks. |
| BERT | A pretrained bidirectional Transformer encoder commonly used for understanding tasks. |
| GPT | Generative Pre-trained Transformer, typically using autoregressive token generation. |
| Sentiment analysis | Estimating expressed sentiment or polarity from text. |
| Topic modeling | Discovering latent themes across documents. |
| Named entity recognition (NER) | Identifying and typing spans such as people, locations and organizations. |
| Part-of-speech tagging | Assigning grammatical categories to tokens. |
| Dependency parsing | Analyzing grammatical dependencies between words. |
| Language model | A model of probabilities of linguistic units or sequences, used for prediction or generation. |

## Connecting the terms in a practical workflow

Split data, prepare transformations from training examples only, optimize the weights using minibatches and backpropagation, select hyperparameters using validation/CV, and evaluate on an untouched test. For text, tokenize, convert tokens to representations (e.g. embeddings), process them in a language model and decode predictions. The same terms apply differently across tasks, so consult the model and dataset definitions before comparing reported accuracy.
