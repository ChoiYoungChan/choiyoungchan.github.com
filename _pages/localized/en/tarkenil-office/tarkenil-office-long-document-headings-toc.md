---
layout: single
lang: en
locale: en-US
title: "Tarkenil Office workflow: manage headings, contents and references in long technical specifications"
excerpt: "Manage DOCX heading hierarchy, automatic contents, figure and table references, and final PDF review."
description: "Manage DOCX heading hierarchy, automatic contents, figure and table references, and final PDF review."
permalink: /en/tarkenil-office/tarkenil-office-long-document-headings-toc/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 01:30:53 +0900
last_modified_at: 2027-01-01 14:32:31 +0900
---

## What if adding one page misaligns the entire table of contents?

Technical specifications, test procedures and research reports can be long and revised frequently. Making headings bold does not create a document hierarchy. Manually typing page numbers and the table of contents means correcting every later location when a middle chapter changes length.

Distinguish visual styles from structural meaning.

## 1. Define the heading hierarchy

~~~text
Heading 1: 1. Scope
Heading 1: 2. Product requirements
  Heading 2: 2.1 Mechanical specifications
  Heading 2: 2.2 Environmental conditions
Heading 1: 3. Test method
Heading 1: Appendix
~~~

Applying structural heading styles in a document editor can support table-of-contents generation, navigation, accessibility tools and format conversion. Decide consistently whether chapter numbering is manual or uses a multilevel numbering scheme.

## 2. Manage figure and table references explicitly

| Document element | Example |
| --- | --- |
| Figure number | Figure 2. Test apparatus |
| Table number | Table 3. Measurement conditions |
| Text reference | See Table 3 |
| Configuration source | test-config.xlsx / Run02 |

Inserting or deleting a figure in the middle may change numbering. If the editor supports updating captions and cross-references, use it and inspect the result before final export. Otherwise maintain a list of reference changes to prevent omissions.

## 3. Editing and compatibility checks

If teams use different editors, open exported DOCX in the recipient's actual environment and verify formula preservation, table height and width, pagination and the table of contents. For complex content, a smaller representative test document is more efficient for initial validation.

When issuing a PDF, inspect page count, font substitutions, clipped figures and whether referenced objects exist. A matching PDF appearance does not establish complete preservation of all internal elements of the editable DOCX.

## 4. Final checklist

- Do heading levels follow a logical hierarchy?
- Do the contents and page numbers match the final file?
- Do figure/table numbers match their in-text references?
- Are revised requirements recorded in the revision history?
- Are review notes or temporary content absent from the published file?

## Tarkenil Office development direction

Tarkenil Office is desktop office software under development intended to connect long documents, spreadsheets and PDF tasks. Research and manufacturing users need not only long-document editing performance but also consistent structure, tables, formulas and references.

This workflow applies to ordinary document editors as well. Confirm the specific scope and availability of automatic contents and cross-references in Tarkenil Office through the official contact channel.

**[Tarkenil Office use cases and product inquiries](https://tarkenil.com/pages/contact)**

[Public software products](https://tarkenil.com/pages/software-products)
