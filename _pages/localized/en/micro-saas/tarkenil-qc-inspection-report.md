---
layout: single
lang: en
locale: en-US
title: "From shop-floor inspection records to PDF inspection reports with Tarkenil QC"
excerpt: "Capture manufacturing measurements on site, classify results using explicit tolerances and prepare traceable inspection reports."
description: "Capture manufacturing measurements on site, classify results using explicit tolerances and prepare traceable inspection reports."
permalink: /en/micro-saas/tarkenil-qc-inspection-report/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:40:00 +0900
---

## Why enter the same measurement twice?

After visual and dimensional inspection, a technician may return to the office and retype a handwritten sheet into Excel. Missing values and mismatched part numbers create extra work. Capture measurements at the point of inspection and reuse the same records in the report instead.

Tarkenil QC is a service for recording manufacturing inspection data on a smartphone and producing PDF reports. Its official description includes offline inspection recording; confirm the relevant conditions before relying on it.

## 1. Define the inspection criteria

Here is a fictional machined part. For real jobs, the drawing, customer specification, inspection procedure and sampling plan are authoritative.

| Characteristic | Requirement | Example reading | Result |
| --- | --- | --- | --- |
| Outer diameter | 20.00 ± 0.05 mm | 20.03 mm | Conforming |
| Overall length | 50.00 ± 0.10 mm | 49.96 mm | Conforming |
| Surface | No scratches | No scratches | Conforming |

For the diameter, the limits are 19.95 and 20.05 mm. A reading of 20.08 mm is therefore outside tolerance. The length limits are 49.90 and 50.10 mm. Do not change a result to make it conform; consider measurement uncertainty and the decision rule specified by the quality procedure.

Record part number, lot, drawing revision, date, inspector and instrument where required.

## 2. Record measurements at the point of inspection

Open the supported inspection workflow on the device and enter the actual reading and disposition. On unreliable networks, test the offline workflow and ensure records are successfully reflected after connectivity returns. Avoid creating a second record when resuming an interrupted session.

```text
Drawing / inspection standard
          ↓
Part + lot + instrument + measurement
          ↓
Conformance decision / exception record
          ↓
Review and PDF inspection report
```

This is an illustrative process flow, not a product screenshot.

## 3. Handle exceptions explicitly

If the outer diameter is 20.08 mm, retain the original value and inspection timestamp. Follow your organization's procedures for retesting, quarantine or nonconformance. Record additional measurements separately instead of replacing the initial reading. The software supports documentation; actual acceptance remains governed by the applicable quality procedure.

## 4. Review and export a PDF report

Share the PDF with production staff, QA or the customer as appropriate. Before distribution, compare the part code, lot, inspection criteria and actual measurements with the source records. Make sure rows, units and remarks have not been truncated by page breaks.

| Application | Example |
| --- | --- |
| Machining | Diameter, length, surface |
| Incoming inspection | Item code, quantity, appearance |
| Outgoing inspection | Lot-based results |
| In-process checks | Measurements at each manufacturing step |

## Practical release check

- Are drawing revision and lot number correct?
- Are failed measurements visible and traceable?
- Is the report consistent with the original record?
- Are the instrument and inspector recorded when required?
- Is the file the approved version, not an earlier draft?

Reducing duplicate data entry is especially useful when inspections repeat across lots. Start with a small inspection template, verify the output with known test values, and adapt it to your actual quality process.

**[Explore Tarkenil QC](https://qc.tarkenil.com/)** · [Official product directory](https://tarkenil.com/pages/software-products)
