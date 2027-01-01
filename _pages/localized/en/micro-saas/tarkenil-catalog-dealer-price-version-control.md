---
layout: single
lang: en
locale: en-US
title: "Prevent outdated dealer price lists with Tarkenil Catalog"
excerpt: "Maintain price versions, dealer discounts and effective dates in a spreadsheet before publishing consistent trade catalogs."
description: "Maintain price versions, dealer discounts and effective dates in a spreadsheet before publishing consistent trade catalogs."
permalink: /en/micro-saas/tarkenil-catalog-dealer-price-version-control/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 14:03:55 +0900
last_modified_at: 2027-01-01 14:03:55 +0900
---

## What if different dealers receive different prices for the same product?

A wholesale salesperson copies last month's price sheet into the current month's document. One dealer receives the new rate, another receives an old rate, and the error becomes apparent only when an order arrives. With dozens of SKUs, one change can force updates across many files.

The problem is not the visual design of the sheet but the source of truth and its effective period. Separate dealer discount conditions from base product prices to reduce the scope of changes and make final catalog prices easier to validate.

## 1. Separate base prices from trade terms

Consider a hypothetical household-goods supplier. The currency is USD and prices are per unit.

| SKU | Effective date | Base wholesale | Partner discount | Partner price |
| --- | --- | ---: | ---: | ---: |
| BOX-01 | 2027-01-01 | $12.00 | 10% | $10.80 |
| BOX-02 | 2027-01-01 | $18.50 | 5% | $17.58 |
| BOX-03 | 2027-01-01 | $24.00 | 0% | $24.00 |

If column C is the base price and D the discount, use ROUND(C2*(1-D2),2) in E2 in Excel. Follow actual company policies for taxes, rounding and combined discounts. For example, 40 BOX-01 units total $432 before shipping and taxes.

Instead of copying base prices across multiple documents, associate them with SKU and price version. Keep dealer-group discount policies in a separate table and include only approved final prices in external documents.

## 2. Preserve the price-change history

If BOX-01's base price changes to $13.00 in February, add a new version rather than deleting January's row. With the same 10% discount the updated unit price is $11.70. Contract terms determine which price applies to an outstanding quote.

~~~csv
sku,price_version,effective_date,unit_price_usd
BOX-01,2027-01,2027-01-01,10.80
BOX-02,2027-01,2027-01-01,17.58
BOX-03,2027-01,2027-01-01,24.00
BOX-01,2027-02,2027-02-01,11.70
~~~

This CSV is an example of source management, not a claim that any particular service imports all these fields automatically. Filter for valid items at the effective date when preparing catalog output, and label the currency and version.

## 3. Prepare shareable material with Tarkenil Catalog

Tarkenil Catalog is a web service for using Excel and CSV product information to prepare catalogs, line sheets and price lists, with PDF or link sharing. This does not mean that dealer pricing or permissions are automatically managed; separate source-data management from outward-facing material.

1. Select the dealer group and effective date in the source spreadsheet and validate final prices by SKU.
2. Remove internal costs and other dealers' discounts from the external data; prepare the CSV.
3. Use the product list in Catalog to prepare the price sheet, checking the supported fields and output options.
4. Compare three sample items with the calculation sheet before exporting or sharing. Include the price version and validity period in the document title or accompanying note.
5. Verify the intended recipient when sharing dealer-specific links or files.

## 4. Calculate the impact of adopting a new workflow

A hypothetical supplier revises eight dealer sheets each month and spends 20 minutes checking each one: 160 minutes in total. If calculating prices centrally reduces checks to five minutes per sheet, checking takes 40 minutes, a difference of 120 minutes. This is an illustrative assumption, not a guaranteed saving from the service.

After adoption, track editing time, incorrectly sent sheets, revised quotations and dealer clarification requests. Evaluate whether pricing errors fall, not merely whether the PDF or share link looks better.

## 5. Pre-send checklist and FAQ

- Do currencies, units, decimal precision, tax and shipping assumptions match?
- Are the new effective date and validity of previous quotes clear?
- Have internal costs and unrelated dealers' commercial terms been excluded?
- Do product photos, SKUs, prices and descriptions match the correct rows?

**Does sharing a price list finalize the transaction?** No. Confirm quantities, availability, payment and delivery separately.

**Does Catalog automate discount calculation?** The discount calculations and version management here illustrate a source spreadsheet workflow. Consult official product features for the current automation scope.

## Make dealer product materials more consistent

If maintaining product source data and sharing current-price catalogs is recurring work, explore Catalog.

**[Tarkenil Catalog official website](https://catalog.tarkenil.com/)**

[Current software products and supported scope](https://tarkenil.com/pages/software-products)
