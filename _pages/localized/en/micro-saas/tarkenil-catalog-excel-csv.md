---
layout: single
lang: en
locale: en-US
title: "Create PDF catalogs and B2B line sheets from Excel and CSV with Tarkenil Catalog"
excerpt: "Organize SKUs, product specifications and prices in one source spreadsheet, then publish consistent catalogs and line sheets."
description: "Organize SKUs, product specifications and prices in one source spreadsheet, then publish consistent catalogs and line sheets."
permalink: /en/micro-saas/tarkenil-catalog-excel-csv/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:40:00 +0900
---

## Do you really need to redesign the catalog every time a price changes?

A wholesale supplier or online retailer may need to send product information to a customer before a meeting. Maintaining the same item in a spreadsheet, a PDF and a design file separately means three opportunities for an outdated price. The practical alternative is a structured product master from which customer-facing material can be prepared.

Tarkenil Catalog is a web service for turning Excel or CSV product lists into catalogs, B2B line sheets and price lists. The official product information describes PDF and share-link output.

## 1. Build a clean product master

Use one row per sellable SKU, including packaging or size variants. The following sample uses fictional products and prices in KRW:

```csv
SKU,Product,Size,WholesalePriceKRW
A001,Storage box,Small,12000
A002,Storage box,Medium,18000
A003,Storage box,Large,25000
```

These column names illustrate a structure; confirm the actual upload template and field mapping in the service. Keep SKUs as text, especially if they begin with zero. Avoid merged cells, subtotal rows within the data, and currency symbols inside numeric columns. Export CSV as UTF-8 when product names contain non-ASCII characters.

| Field | Example | Validation |
| --- | --- | --- |
| SKU | A001 | Unique and nonempty |
| Product | Storage box | Customer-readable name |
| Size | Small | Consistent units |
| WholesalePriceKRW | 12000 | Number, not formatted display text |

## 2. Separate retail and wholesale prices

A wholesale price of KRW 12,000 is not a retail price of KRW 20,000. Keep separate fields and explicitly state currency, whether taxes are included, minimum order quantities and effective dates. For different markets, maintain a separate currency price list rather than simply changing the currency label.

Before uploading, filter duplicates and blanks. Check that the export contains exactly the intended assortment; do not expose internal costs or customer-specific discounts by mistake.

## 3. Import and inspect a representative subset

Prepare the Excel or CSV file, open Tarkenil Catalog and use the supported import and catalog creation flow. Initially test three products covering different prices and specifications. Check that the product photos, names, dimensions and prices correspond to the right SKU. Use actual, approved product images rather than generic placeholder photography; check aspect ratios and a consistent crop.

```text
Product master -> Field mapping -> Catalog preview -> PDF / share link
     ^                                    |
     +----------- Corrections ------------+
```

This diagram is a workflow illustration, not a screenshot of the service.

## 4. Choose the right publication format

| Format | Useful for |
| --- | --- |
| PDF catalog | Email attachments and in-person meetings |
| Share link | Online product presentation |
| Line sheet | Wholesale items and terms |
| Price list | Finding a price by item code |

When prices change frequently, mark the date or revision on exported materials. Compare the latest share link with the revised product master, and make clear when a previously emailed PDF is superseded.

## Release checklist

- Every SKU appears once with the correct name, variant and price.
- Sample photos and product specifications describe the actual item.
- Currency, tax treatment and price effective date are unambiguous.
- The PDF pages and share link are readable on desktop and mobile.
- No supplier cost or private customer information is included.

A single maintainable product master makes every future catalog revision easier. Try the workflow with a small set of items first and expand it to the complete assortment after the output has been checked.

**[Start with Tarkenil Catalog](https://catalog.tarkenil.com/)** · [Official software directory](https://tarkenil.com/pages/software-products)
