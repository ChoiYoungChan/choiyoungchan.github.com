---
layout: single
lang: en
locale: en-US
title: "A reproducible laboratory workflow for experiment data, manuscripts and PDF review"
excerpt: "Connect raw measurements, analysis, manuscript revisions and peer feedback through clear data provenance and document versioning."
description: "Connect raw measurements, analysis, manuscript revisions and peer feedback through clear data provenance and document versioning."
permalink: /en/tarkenil-office/tarkenil-office-lab-document-workflow/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:40:00 +0900
---

## When reviewing the manuscript takes longer than the experiment

Laboratory research involves collecting data, calculating results, writing reports and papers, and incorporating feedback from supervisors and coauthors. If a collaborator updates the analysis while a supervisor comments on a PDF, the manuscript and presentation can quickly diverge. Connect raw data, analysis and review decisions so that results can be traced back to their sources.

## 1. Separate raw data from derived files

A predictable folder structure is enough to begin:

```text
ResearchProject/
├── 01_RawData/
├── 02_Analysis/
├── 03_Manuscript/
├── 04_Review/
└── 05_Final/
```

Keep original instrument output intact. Store calculations, graphs and scripts separately. Record the instrument identifier, run date, protocol version and units where applicable. For sensitive research data, follow your institution's access and retention policies.

## 2. Track the origin of reported numbers

| Item | Source | Where it appears |
| --- | --- | --- |
| Measured values | Run01.csv | Results table 1 |
| Mean value | Analysis.xlsx | Manuscript results |
| Conditions | Protocol.docx | Methods |
| Review comments | Review_v02.pdf | Manuscript v03 edits |

Suppose runs produce readings of 10.1, 10.3 and 10.2 mm. The mean is 10.2 mm. If a reading is corrected, the data table, calculation and reported value must all be checked. Keep a record of exclusions and analysis settings rather than silently changing inputs.

For code-based analysis, record the Git commit or script version, dependency versions and input dataset identifier. This makes it easier to recreate a figure rather than relying solely on a copied image.

## 3. Manage manuscript review versions

```text
Manuscript_v01_Draft.docx
Manuscript_v02_Review.docx
Manuscript_v03_Revised.docx
Manuscript_v03_Review.pdf
```

Record each review comment, the affected section, owner and resolution. Avoid confusing `final_final.docx` with the actually approved version. If a figure is replaced, preserve its caption and verify that references to the figure still work. Prefer legible graphs with units, labeled axes and accessible colors, based on the actual analysis rather than decorative graphics.

## 4. Validate before submission

- Raw inputs and analysis version can be identified.
- Reported means, units and significant figures match the analysis.
- Figure captions and citations resolve correctly.
- Coauthor and supervisor comments are addressed or explicitly deferred.
- The final PDF contains the intended version, with no clipped tables or missing characters.

## Where Tarkenil Office fits

Tarkenil Office is a desktop office application under development. It aims to reduce unnecessary transitions between document, spreadsheet and PDF tasks. The workflow described above can already be applied using existing general office tools; it does not imply that Office is commercially released or that all functionality is available.

If your laboratory or manufacturing team has a document workflow that would benefit from better integration, describe the required formats and the repeated tasks in your inquiry.

**[Discuss Tarkenil Office and your workflow](https://tarkenil.com/pages/contact)** · [Currently published Tarkenil products](https://tarkenil.com/pages/software-products)
