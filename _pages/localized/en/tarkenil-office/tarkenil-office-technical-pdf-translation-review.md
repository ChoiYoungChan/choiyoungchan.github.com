---
layout: single
lang: en
locale: en-US
title: "Technical PDF translation review: preserve equations, units, tables and terminology"
excerpt: "An actionable quality review process for technical translation, with revision control, terminology records and numeric checks."
description: "An actionable quality review process for technical translation, with revision control, terminology records and numeric checks."
permalink: /en/tarkenil-office/tarkenil-office-technical-pdf-translation-review/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:40:00 +0900
---

## A translation can read fluently and still be technically wrong

In a research paper or manufacturing specification, a missing minus sign, altered superscript, wrong tolerance or shifted table row can change the technical meaning. Separate language review from the preservation of data and document structure.

## 1. Identify values that must survive translation

| Element | Source example | Validation |
| --- | --- | --- |
| Tolerance | 10.00 ± 0.05 mm | Signs, decimals, values |
| Equation | V = IR | Variables, subscripts, order |
| Table | Lot A, 18.2 MPa | Row, column, unit |
| Figure | Fig. 4 | Number and cross-reference |

The tolerance's permitted range is 9.95–10.05 mm. An accidental change from ±0.05 to ±0.5 multiplies the tolerance by ten. Do not silently convert units; record the original value, conversion factor and converted value where conversion is required.

## 2. Maintain separate source and review files

```text
Specification/
  source_rev03.pdf
  terms_ko_en.xlsx
  translated_rev03_v01.docx
  review_log.xlsx
  approved_rev03_ko.pdf
```

If the supplier releases Rev04, compare the changes before reusing the Rev03 translation. Retain both source and translation versions instead of overwriting them.

## 3. Create a subject-specific glossary

“Clearance” might mean mechanical clearance or electrical insulation distance, depending on context. A fluent translation could be incorrect for the subject area.

| English term | Korean example | Context |
| --- | --- | --- |
| nominal diameter | 공칭 직경 | Engineering drawing |
| expanded uncertainty | 확장 불확도 | Calibration report |
| tensile strength | 인장 강도 | Material test |

Prefer the terminology specified by the customer's standards. Record the source page and reason for a terminology choice. In multilingual documents, include language, domain and approved display for each term instead of relying on a universal dictionary.

## 4. Review the final PDF

- Verify page count, title and revision identifier.
- Compare data values, decimals, negative signs and unit symbols.
- Inspect equations, fractions, brackets, superscripts and subscripts.
- Follow all figure and table references.
- Confirm that tables, labels and long translated sentences remain legible.

OCR may misread characters, such as 0 and O or µ and u, producing an error that looks like mistranslation. Compare essential values directly with the source image where text recognition was used. Verify layout as well as extracted text; a table row can be visually displaced while its individual words remain correct.

## Development direction of Tarkenil Office

Tarkenil Office is a desktop office application under development, aiming to connect document, spreadsheet and PDF tasks for research and manufacturing environments. This procedure is available to review teams today with existing document tools. It does not imply that Office has been released or offers fully automated translation validation.

**[Discuss technical document workflows with Tarkenil](https://tarkenil.com/pages/contact)** · [Published software products](https://tarkenil.com/pages/software-products)
