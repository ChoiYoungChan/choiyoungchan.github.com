---
layout: single
lang: en
locale: en-US
title: "Keep spreadsheet statistics, charts and final PDF reports consistent"
excerpt: "Reconcile source spreadsheet formulas and report values, including weighted rates, figure provenance and final PDF validation."
description: "Reconcile source spreadsheet formulas and report values, including weighted rates, figure provenance and final PDF validation."
permalink: /en/tarkenil-office/tarkenil-office-report-chart-data-consistency/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:40:00 +0900
---

## The source data changed, but did the report change too?

A report is not reliable merely because its tables and charts were correct when first created. When an input value is corrected, figures, text and conclusions may need to change. This is fundamentally a data traceability problem, not a formatting problem.

## 1. Distinguish source calculations from summary statistics

Consider a fictional production dataset:

| Date | Units produced | Defective units | Daily defect rate |
| --- | ---: | ---: | ---: |
| Dec 1 | 200 | 4 | 2% |
| Dec 2 | 100 | 5 | 5% |
| Dec 3 | 300 | 3 | 1% |
| Total | 600 | 12 | 2% |

The overall defect rate per unit is 12/600 = 2.0%. Averaging the three daily rates gives (2% + 5% + 1%)/3 ≈ 2.67%. Both calculations are meaningful, but they answer different questions. The first weights days by production volume; the second treats every day equally.

If column B contains production and C contains defects, use:

```text
=IF(SUM(B2:B4)=0,"N/A",SUM(C2:C4)/SUM(B2:B4))
```

Apply a percentage display format. The zero-denominator condition is explicit rather than silently returning a misleading zero. Keep full numerical precision for subsequent calculations and round only presentation values unless a specific rule requires otherwise.

## 2. Record chart provenance

| Report element | Data location | Basis |
| --- | --- | --- |
| Fig. 1 daily output | production.xlsx / Daily | Dec 1–3 |
| Table 2 defect rate | production.xlsx / Summary | Unit weighted |
| Conclusion | Summary calculation | 2.0% |

A copied chart image may not update when its source spreadsheet changes. Record the workbook revision, sheet, source range and analysis date. Make the chart title, axes, units and legend explicit. For example, do not label the average daily defect rate as the total defect rate.

```text
Raw production log → Calculation sheet → Table / chart
                                             ↓
                                    Report text → Final PDF
```

The diagram shows dependencies, not a product interface.

## 3. Check the final document in order

1. Freeze the source data revision and time range.
2. Check calculation formulas, denominators, and units.
3. Compare the document tables, charts and numerical statements.
4. Export PDF and check axis labels, legends and page breaks.
5. Record PDF issue date and source revision.

Imagine correcting Dec 2 defective units from five to four. The overall rate becomes 11/600 ≈ 1.83%, while the mean daily rate becomes about 2.33%. Update both results where applicable. If only the discussion text changes, the chart may still contradict it.

## Tarkenil Office and the workflow

Tarkenil Office is a desktop office application under development. Its goal is to streamline work across documents, spreadsheets and PDFs, where interoperability and traceability matter in research and manufacturing. This article describes a procedure that can be used with general office tools today, not a promise of commercial release or automatic chart linking.

**[Discuss your reporting requirements with Tarkenil](https://tarkenil.com/pages/contact)** · [Public software directory](https://tarkenil.com/pages/software-products)
