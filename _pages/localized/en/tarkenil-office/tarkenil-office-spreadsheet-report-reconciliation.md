---
layout: single
lang: en
locale: en-US
title: "Tarkenil Office workflow: reconcile spreadsheet totals with monthly PDF reports"
excerpt: "A practical method for reconciling transaction sources, summary tables, counts and units before monthly reports are issued."
description: "A practical method for reconciling transaction sources, summary tables, counts and units before monthly reports are issued."
permalink: /en/tarkenil-office/tarkenil-office-spreadsheet-report-reconciliation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 14:32:31 +0900
last_modified_at: 2027-01-01 14:32:31 +0900
---

## When one incorrect number forces you to rebuild a monthly report

A colleague refreshes the data for a monthly report. The summary sheet shows KRW 12.9 million, but the PDF still says KRW 12.5 million. Finding this after preparing a presentation means revising several documents and reviewing them again.

Correcting only the final number does not prevent recurrence. A reconciliation process verifies that source data, summary results and published documents use the same period and scope.

## 1. Fix the source-data scope

Consider these fictional project transactions. Amounts are in Korean won and cancelled transactions do not count toward the reported total.

| Transaction | Project | Status | Amount |
| --- | --- | --- | ---: |
| TX-101 | Alpha | Complete | 3,200,000 |
| TX-102 | Beta | Complete | 4,500,000 |
| TX-103 | Alpha | Complete | 5,200,000 |
| TX-104 | Beta | Cancelled | 600,000 |

With data in Excel columns A through D, calculate the completed total and count:

~~~text
=SUMIF(C2:C5,"Complete",D2:D5)
=COUNTIF(C2:C5,"Complete")
~~~

The completed total is KRW 12,900,000 across three transactions. Including the cancelled KRW 600,000 would incorrectly raise the total to KRW 13,500,000. Specify the closing date, currency and tax treatment. Follow organizational accounting policies for actual revenue recognition.

## 2. Reconcile the summary independently against its source

| Project | Completed amount | Completed count |
| --- | ---: | ---: |
| Alpha | 8,400,000 | 2 |
| Beta | 4,500,000 | 1 |
| Total | 12,900,000 | 3 |

The sum of project totals must match the overall source total. A correct total can still hide misallocated projects, so compare each one. Check duplicate transaction IDs using COUNTIF; investigate whether a duplicate is a separate transaction or correction rather than deleting it blindly.

## 3. Make the report's data provenance explicit

Record the source filename, data cutoff and summary version in the final report. Live working files may change, but keep a separate snapshot for the issued report.

~~~text
2027-01_monthly/
  raw/transactions_20270131.csv
  analysis/project_summary_v03.xlsx
  report/monthly_v03.docx
  published/monthly_v03.pdf
~~~

A report expressed in ten-thousand won units will appear very different from raw won values. Label units in headings and text and check the conversions; the example total is 1,290 units of KRW 10,000.

## 4. Make PDF review a repeatable procedure

1. Check source row counts, exclusion criteria and cutoff dates.
2. Compare summary and source totals; investigate differences by item.
3. Compare document and presentation figures against the summary.
4. Review PDF pagination, clipped tables, font substitutions and units.
5. Record the released filename version and review date. When needed, test whether formulas and tables of the editable originals survive other editors.

If the same 20 figures are copied into three files each month, there are 60 verification points. A clear source and per-document checklist make it easier to identify what must be reviewed again. This does not guarantee automated elimination of errors; maintain business-specific criteria and responsibilities.

## 5. Common mistakes

- **The total matches, so everything is fine:** also reconcile items by project, counts, duplicates and exclusions.
- **Changing display precision changes the numbers:** formatting may not alter the underlying value. Set rounding policies and distinguish calculated from displayed figures.
- **The PDF opens, so publication is done:** PDF appearance and editable DOCX compatibility are different. Verify representative documents in the recipients' actual environments.
- **Keep overwriting the working source:** reproducing the basis of earlier reports becomes difficult. Separate frozen records from in-progress files.

## The document workflow Tarkenil Office aims to support

Tarkenil Office is desktop office software under development, intended to connect document, spreadsheet and PDF tasks. In repeated reporting, the key is not just export speed, but preserving numbers and document structure and enabling a consistent review process.

This is a workflow that can be applied today using ordinary office tools. It does not claim that Tarkenil Office already automates reconciliation or data linking or that a commercial version is available. Confirm supported functions and release plans through the official channel.

**[Tarkenil Office workflow and product inquiries](https://tarkenil.com/pages/contact)**

[Currently available software products](https://tarkenil.com/pages/software-products)
