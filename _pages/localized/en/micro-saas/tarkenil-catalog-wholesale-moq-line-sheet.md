---
layout: single
lang: en
locale: en-US
title: "Create wholesale line sheets with MOQ, case sizes and unit prices: Tarkenil Catalog"
excerpt: "Organize SKU information, minimum order quantities, pack sizes and pricing for B2B buyers."
description: "Organize SKU information, minimum order quantities, pack sizes and pricing for B2B buyers."
permalink: /en/micro-saas/tarkenil-catalog-wholesale-moq-line-sheet/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 12:30:20 +0900
---

## Why do buyers contact you again even after receiving a price list?

A wholesale price list that shows only the unit cost makes it difficult to calculate an actual order. Ambiguous minimum order quantity (MOQ), case quantities, lead times, currency and tax treatment create repeated email exchanges.

A line sheet helps buyers review products and supply terms quickly. Consistent product identifiers and clear trading information matter more than decorative pictures.

## 1. Define order units

This is a hypothetical product list.

| SKU | Product | Unit wholesale price | Units/case | MOQ |
|---|---|---:|---:|---:|
| P-101 | Small storage box | $4.50 | 12 | 24 |
| P-102 | Medium storage box | $7.20 | 8 | 16 |
| P-103 | Large storage box | $12.00 | 6 | 12 |

For P-101, an MOQ of 24 means at least two cases and $108 in merchandise. Define shipping, taxes and other costs separately. Label whether prices are per case or per unit.

## 2. Prepare a source spreadsheet

```csv
sku,name,unit_wholesale_usd,units_per_case,minimum_units
P-101,Small Storage Box,4.50,12,24
P-102,Medium Storage Box,7.20,8,16
P-103,Large Storage Box,12.00,6,12
```

This data structure is illustrative, not a claim that every column is automatically recognized by any particular service. Check supported import-field mapping and add separate explanatory terms when needed.

With case quantity in column D and minimum units in column E, Excel's `=ROUNDUP(E2/D2,0)` calculates the rounded-up number of cases. Order units must match actual terms.

## 3. Assemble the material using Tarkenil Catalog

Tarkenil Catalog is a web service for creating catalogs, line sheets and price lists from Excel/CSV product data and sharing PDF or links.

1. Create a consistent source table for SKU, name and price.
2. Use the product list to build wholesale material and align terms with supported display formats.
3. Before exporting or sharing, sample three SKUs to compare numbers, specifications and terms against the source.
4. Deliver the PDF or shared link and state the price effective date.

## 4. Improve the reliability of the material

- Match product images to actual SKUs.
- State wholesale currency and whether tax is included.
- Reflect actual lead times and minimum order units.
- Include discounts, shipping and payment terms only when agreed.
- Track the document date and version to avoid reusing outdated material.

Receiving a line sheet does not constitute a completed transaction. Confirm quantity, shipping destination, availability and prices before the final order.

## Prepare wholesale product information faster

A consistent Excel/CSV data structure makes updating and reviewing price documents easier as the product list grows. Check the official site for Catalog's supported functions and pricing.

[**Tarkenil Catalog official website**](https://catalog.tarkenil.com/)

[Product directory](https://tarkenil.com/pages/software-products)
