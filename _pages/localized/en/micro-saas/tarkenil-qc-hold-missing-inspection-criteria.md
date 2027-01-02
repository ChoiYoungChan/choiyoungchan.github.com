---
layout: single
lang: en
locale: en-US
title: "Handle missing inspection criteria with an explicit HOLD: Tarkenil QC"
excerpt: "Avoid a silent pass when the approved inspection threshold is unavailable"
description: "Avoid a silent pass when the approved inspection threshold is unavailable"
permalink: /en/micro-saas/tarkenil-qc-hold-missing-inspection-criteria/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-02
last_modified_at: 2027-01-02 15:00:00 +0900
---

## The operational problem

A measurement may look ordinary without actually having an approved tolerance. If inspectors fill that gap using memory from a previous product, the judgment might apply the wrong design revision. Missing acceptance evidence should remain visible.

## How Tarkenil fits

Tarkenil QC applies a user-defined checklist, measurement units, tolerance bounds and decision criteria. Its documented behavior is to give HOLD for missing criteria rather than silently passing. HOLD does not substitute for a release decision or a corrective-action process.

![Workflow: Missing criterion → Record readings → Keep HOLD → Confirm approved criteria](/assets/images/editorial/tarkenil-qc-hold-missing-inspection-criteria-en-workflow.svg)

## A practical workflow

### 1. Prepare requirements

Check required measurements, units, drawing revision and approved acceptance bounds. Do not invent missing limits; identify the person responsible for clarifying them.

### 2. Configure and use the tool

Capture observed measurement values in QC. When a required criterion is missing, confirm HOLD and communicate the unresolved item and context to the responsible owner.

### 3. Check the result and apply it

Obtain the current approved criterion and reconcile it with the observations. If a finalized report needs amendment, create the appropriate revision. The release owner decides disposition separately.

## Worked hypothetical example

Hypothetical example: a measured tightening torque reads 4.2 N·m, but the approved drawing omits its bounds. Keep HOLD rather than treating the reading as a pass. If the verified revised criterion is 4.0–4.4 N·m, compare the reading against that and the other conditions. These numbers are an illustrative training example, not torque guidance.

## Final review checklist

- Check the drawing and work-instruction revision plus units
- Distinguish HOLD from rejection and PASS
- Keep criterion authorization and actual product release separate

## Conclusion

Make unresolved decision evidence explicit rather than converting it into a convenient pass.

**[Explore the official product and its current features: Tarkenil QC](https://qc.tarkenil.com/)**
