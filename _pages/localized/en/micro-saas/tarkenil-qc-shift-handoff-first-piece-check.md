---
layout: single
lang: en
locale: en-US
title: "Connect first-piece inspections with shift handovers using Tarkenil QC"
excerpt: "A workflow for sharing quality deviations and reinspection criteria between manufacturing shifts."
description: "A workflow for sharing quality deviations and reinspection criteria between manufacturing shifts."
permalink: /en/micro-saas/tarkenil-qc-shift-handoff-first-piece-check/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: "On this page"
date: 2027-01-02 00:54:51 +0900
last_modified_at: 2027-01-02 00:54:51 +0900
---

## Does the next shift know the condition of the previous run?

Even the same product made on the same equipment can show different measurement results after a tool replacement, material change or temperature fluctuation. Without connecting the previous shift's last result to the next shift's first result, it is harder to narrow down when a problem started.

![Tarkenil QC workflow: Last piece A → First piece B → Shift handover (illustrative diagram)](/assets/images/micro-saas/20270102/tarkenil-qc-shift-handoff-first-piece-check.svg)

*Illustrative workflow, not a product screenshot.*

## Use inspection records for shift handovers

Tarkenil QC supports mobile manufacturing inspection records and PDF report creation. These records can help convey the information the next shift needs to continue work.

## 1. Record the last check and the next first-piece inspection

Assume a hypothetical assembly component has a height requirement of 25.00 ± 0.10 mm. The acceptable range is 24.90 to 25.10 mm.

| Inspection point | Measurement | Result |
|---|---:|---|
| Shift A, last piece | 24.99 | Pass |
| Shift B, first piece | 25.07 | Pass |
| Shift B, reinspection | 25.11 | Fail |

This table contains fictional demonstration data. Include the work order, equipment, measuring instrument and applicable criterion in your actual records.

## 2. Investigate the reason for the change

There was a 0.08 mm increase between Shift A and Shift B, although both values were within tolerance. That alone does not prove a process problem, but it is a useful reason to examine change records. The third result is out of tolerance and must be handled according to established quality procedures.

## 3. Hand off a report and define restart criteria

Record the inspection on a phone and prepare the PDF for handover. Include open issues, equipment or tooling changes, the responsible person and any needed reinspection. Approval to restart production or ship products belongs to the organization's approval process, not to the recording tool itself.

Compare the number of out-of-tolerance results per shift, reinspections, and time to identify causes over a month. Replace the example measurements and criteria with those for your actual parts.

**[Try Tarkenil QC](https://qc.tarkenil.com/)** · [Official product directory](https://tarkenil.com/pages/software-products)

## Related practical guides

- [Manage manufacturing inspections in low-connectivity environments with Tarkenil QC](/en/micro-saas/tarkenil-qc-offline-field-inspection/)
- [Calculate defect rates and improvement priorities from inspection reports with Tarkenil QC](/en/micro-saas/tarkenil-qc-defect-rate-pareto-quality-review/)
- [Track nonconforming incoming lots and inspection records with Tarkenil QC](/en/micro-saas/tarkenil-qc-incoming-lot-nonconformance/)
