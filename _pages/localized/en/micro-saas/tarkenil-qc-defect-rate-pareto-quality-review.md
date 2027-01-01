---
layout: single
lang: en
locale: en-US
title: "Calculate defect rates and improvement priorities from inspection reports with Tarkenil QC"
excerpt: "An example of distinguishing inspected units, defective units and defect occurrences, then analysing a separate CSV."
description: "An example of distinguishing inspected units, defective units and defect occurrences, then analysing a separate CSV."
permalink: /en/micro-saas/tarkenil-qc-defect-rate-pareto-quality-review/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: "On this page"
date: 2027-01-02 00:54:51 +0900
last_modified_at: 2027-01-02 00:54:51 +0900
---

## Producing daily reports but unsure which problem to address first?

When inspection results are scattered across reports, simple counts alone may not explain a quality trend. Defect counts may rise because more units were inspected, and a single defective product may have multiple defects.

![Tarkenil QC workflow: Inspection records → Defect counts → Priority analysis (illustrative diagram)](/assets/images/micro-saas/20270102/tarkenil-qc-defect-rate-pareto-quality-review.svg)

*Illustrative workflow, not a product screenshot.*

## Turn records into improvement priorities

Tarkenil QC is a web service for recording manufacturing inspections on a phone and creating PDF reports. Use the actual recorded results to prepare a separate analytical table of defect rates and occurrence counts. The following CSV is an independently prepared example, not a description of a QC CSV export feature.

## 1. Distinguish defective units from defect occurrences

```csv
batch,inspected,defective
A,100,3
B,80,5
C,120,4
```

There are 300 inspected units and 12 defective units, so the overall defective-unit rate is 4%. Simply averaging three batch percentages ignores their different sample sizes. Calculate the rate by dividing total defective units by total inspected units instead.

## 2. Tabulate defect types separately

| Hypothetical defect | Occurrences |
|---|---:|
| Scratches | 8 |
| Fastener issues | 4 |
| Deformation | 3 |

There are 15 defect occurrences, not 12, because a unit may have more than one defect. Scratches account for 8 out of 15 occurrences, about 53%. Investigate frequent issues first where appropriate, but consider urgency and severity independently.

## 3. Compare next week's results consistently

Keep inspection periods, sample sizes and defect definitions clear, and separate results by product and equipment. Do not count missing inspections as zero defects. Do not infer improvement from fluctuations in a small sample alone; review sufficient data.

This is a hypothetical analytical example for a quality-improvement meeting, not a claim that the product automatically identifies root causes or provides statistical analysis features.

**[Try Tarkenil QC](https://qc.tarkenil.com/)** · [Official product directory](https://tarkenil.com/pages/software-products)

## Related practical guides

- [Manage manufacturing inspections in low-connectivity environments with Tarkenil QC](/en/micro-saas/tarkenil-qc-offline-field-inspection/)
- [Connect first-piece inspections with shift handovers using Tarkenil QC](/en/micro-saas/tarkenil-qc-shift-handoff-first-piece-check/)
- [Track nonconforming incoming lots and inspection records with Tarkenil QC](/en/micro-saas/tarkenil-qc-incoming-lot-nonconformance/)
