---
layout: single
lang: en
locale: en-US
title: "Build a requirements-to-test traceability matrix: Tarkenil Office workflow"
excerpt: "Connect requirements, test cases, results and evidence across documents and spreadsheets."
description: "Connect requirements, test cases, results and evidence across documents and spreadsheets."
permalink: /en/tarkenil-office/tarkenil-office-requirement-test-traceability/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 12:30:20 +0900
last_modified_at: 2027-01-01 12:30:20 +0900
---

## Tests passed, but which requirements did they verify?

In software and precision-equipment projects, a pile of test results may obscure whether every customer requirement was verified. A requirements traceability matrix (RTM) links requirements, tests and evidence so teams can find missing checks and assess changes.

## 1. Connect records using IDs

Consider a hypothetical business application.

| Requirement | Test ID | Expected result | Status |
|---|---|---|---|
| REQ-001 CSV export | T-101 | Preserve three rows and headers | PASS |
| REQ-002 Empty data | T-102 | Show guidance, no crash | FAIL |
| REQ-003 Korean file name | T-103 | Save succeeds | NOT RUN |

PASS means the expected result was met in the tested version and conditions, not that the entire product is defect-free. A requirement may be linked to multiple tests.

## 2. Separate the document and spreadsheet roles

Describe requirements, acceptance criteria, IDs and change history in the requirements document. Record the tested version, environment, expected and observed results, and evidence references in the test matrix. Summarize results and remaining issues in the client report while retaining original IDs.

For example, changing REQ-002 from FAIL to PASS after a fix requires a new execution record and version. Preserve the earlier failure instead of deleting it.

## 3. A Tarkenil Office use case

Tarkenil Office is document- and spreadsheet-oriented software under development. This scenario illustrates a workflow for connecting requirements documents, test matrices and reports. Do not assume that automatic traceability, specific format compatibility or digital signature features are already commercially available.

Start by organizing the team's actual templates, document formats, access permissions and quality procedures, and define acceptance criteria.

## 4. Before delivery

Check unexecuted and failed cases, any approved exceptions, links between requirements and tests, version consistency and reproducible evidence. Keep confidential client records in approved locations.

[**Contact Tarkenil about Office development and adoption**](https://tarkenil.com/pages/contact)
