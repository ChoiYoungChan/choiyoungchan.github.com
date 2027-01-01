---
layout: single
lang: en
locale: en-US
title: "Quarterly physical asset inventory: reconcile the register with actual equipment: Tarkenil Asset"
excerpt: "An asset inventory workflow for reconciling equipment against its register and investigating discrepancies."
description: "An asset inventory workflow for reconciling equipment against its register and investigating discrepancies."
permalink: /en/micro-saas/tarkenil-asset-physical-inventory-reconciliation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: "On this page"
date: 2027-01-02 00:54:51 +0900
last_modified_at: 2027-01-02 00:54:51 +0900
---

## Do the assets in your register exist where it says they do?

As a team accumulates equipment, the location in its inventory system may differ from the physical storage location. Immediately marking a missing asset as lost can mistakenly remove equipment that is on loan, being repaired or transferred to another site.

![Tarkenil Asset workflow: Register → Physical count → Reconcile gaps (illustrative diagram)](/assets/images/micro-saas/20270102/tarkenil-asset-physical-inventory-reconciliation.svg)

*Illustrative workflow, not a product screenshot.*

## Find discrepancies using stable asset IDs

This is an asset workflow relevant to Tarkenil Asset. Asset's current availability and feature set are not confirmed in Tarkenil's official product directory. Verify the fields and reporting features of the solution you intend to use before adopting this workflow. The same process can be completed with a spreadsheet.

| Asset ID | Registered location | Observed location | Result |
|---|---|---|---|
| PC-013 | Office A | Office A | Match |
| CAM-005 | Storeroom | Studio | Location mismatch |
| MTR-009 | Laboratory | Not found | Investigate |

These are illustrative records. A location mismatch and an unlocated asset should be separate categories for investigation.

## 1. Freeze the inventory as of a defined date

Create a list containing asset ID, description, registered location and condition as of the inventory date. Define the inspection scope. Record newly acquired equipment separately so the reference list does not continuously change during the count. Record unique IDs during the physical inspection and filter out duplicate observations.

## 2. Classify and investigate differences

1. Listed and physically located: record the match.
2. Listed but not located: check transfers, repairs and loans.
3. Located but not registered: check purchase records and possible duplicates.
4. Different location: update the verified location and transfer history.

For example, if 72 of 80 expected assets are found, the initial confirmation rate is 90%. If records later account for six of the remaining eight, two still require investigation. Distinguish the investigation count from actual asset loss.

## 3. Close the reconciliation and prepare the next count

Retain each investigation result and the changes made to the asset register. Accounting values and disposal decisions require separate criteria; physical confirmation alone does not determine either.

**[Explore Tarkenil software products](https://tarkenil.com/pages/software-products)** · [Contact Tarkenil about asset management](https://tarkenil.com/pages/contact)

## Related practical guides

- [Build an equipment maintenance register: a Tarkenil Asset use case](/en/micro-saas/tarkenil-asset-equipment-maintenance-register/)
- [Preserve asset history when replacing or retiring equipment: Tarkenil Asset](/en/micro-saas/tarkenil-asset-disposal-lifecycle-documentation/)
- [Reduce lost equipment and double booking with a loan-and-return log: Tarkenil Asset](/en/micro-saas/tarkenil-asset-equipment-loan-return-log/)
