---
layout: single
lang: en
locale: en-US
title: "Distinguish defect events from defective units in manufacturing records: Tarkenil QC"
excerpt: "Count multiple defects on one item without inflating the defective-unit rate"
description: "Count multiple defects on one item without inflating the defective-unit rate"
permalink: /en/micro-saas/tarkenil-qc-defect-events-vs-defective-units/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-02
last_modified_at: 2027-01-02 15:00:00 +0900
---

## The operational problem

A report shows three scratches and two dents, but that does not establish five defective products. Some products may contain both a scratch and a dent. Mixing units and events distorts quality metrics and the selection of improvement priorities.

## How Tarkenil fits

Tarkenil QC counts defect events and unique defective units separately. Inspectors need to associate observed defects with the correct inspected item so the distinction is preserved in the resulting records.

![Workflow: 50 inspected units → 5 defect events → 3 defective units → 6% defective units](/assets/images/editorial/tarkenil-qc-defect-events-vs-defective-units-en-workflow.svg)

## A practical workflow

### 1. Prepare requirements

Define a consistent identifier for each inspected unit, such as 001–050. Classify every defect by type and severity; connect multiple observations on the same unit to one item identity.

### 2. Configure and use the tool

Enter the observations in the QC checklist and confirm unit associations. Review photos where available and correct erroneous duplicate entries through the appropriate revision workflow.

### 3. Check the result and apply it

Review the report's event count and unique defective-unit count separately. Event frequencies help identify defect categories to investigate; the defective-unit proportion describes the inspected sample.

## Worked hypothetical example

Hypothetical inspection: of 50 units, item 3 has a scratch and dent, item 18 a scratch, and item 22 a scratch and dent. Five defect events occur across three units. Events per inspected unit equal 5/50=0.10, while defective-unit proportion equals 3/50=6%.

## Final review checklist

- Associate every observation with the intended unit
- Label the denominator as inspected sample or population
- Preserve a correction history instead of deleting inconvenient findings

## Conclusion

Retain evidence of each defect while ensuring that the number of defective items remains accurate.

**[Explore the official product and its current features: Tarkenil QC](https://qc.tarkenil.com/)**
