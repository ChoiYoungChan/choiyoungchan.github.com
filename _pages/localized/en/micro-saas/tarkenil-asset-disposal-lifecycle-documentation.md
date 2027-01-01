---
layout: single
lang: en
locale: en-US
title: "Preserve asset history when replacing or retiring equipment: Tarkenil Asset"
excerpt: "A practical asset lifecycle record from acquisition and use to maintenance, replacement and retirement."
description: "A practical asset lifecycle record from acquisition and use to maintenance, replacement and retirement."
permalink: /en/micro-saas/tarkenil-asset-disposal-lifecycle-documentation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: "On this page"
date: 2027-01-02 00:54:51 +0900
last_modified_at: 2027-01-02 00:54:51 +0900
---

## Do you delete the old equipment record when a replacement arrives?

Deleting an asset row when equipment is retired also removes its purchase, repair and warranty history. That makes it harder to assess failure frequency or choose the right configuration for the next purchase.

![Tarkenil Asset workflow: Asset history → Replacement review → Retired record (illustrative diagram)](/assets/images/micro-saas/20270102/tarkenil-asset-disposal-lifecycle-documentation.svg)

*Illustrative workflow, not a product screenshot.*

## Represent the asset lifecycle with explicit statuses

This example is relevant to Tarkenil Asset, but its current public feature set is not confirmed in the official directory. The workflow below can be implemented in a verified asset management tool or a spreadsheet.

| Status | Records to keep |
|---|---|
| Registered | Asset ID, purchase date, model, acquisition cost |
| In use | Responsible person, installed location, principal workload |
| Under repair | Fault description, inspection and repair costs |
| Replacement review | Expected additional cost, operational problems |
| Retired | Retirement date, method, handover records |

## 1. Separate old and replacement equipment

Retain the original asset ID, and give the new equipment a new ID. When a replacement occurs, link the two records with a relationship field. Preserve duration of use and actual repair costs so you can compare equipment condition and performance.

## 2. Build a forward-looking replacement comparison

Suppose equipment A has incurred $300 in repairs over the past year, the next repair quote is $250, and a replacement would cost $1,200. The $300 already spent is not itself a future purchase cost, but it helps analyze failure frequency. Compare anticipated repairs over the next 12 months, downtime, installation costs and the expected useful life of the replacement.

## 3. Keep the history after retirement

Change the asset's status to retired and remove it from active inventory views without deleting its history. For equipment with storage media, follow your organization’s data erasure procedure and confirm whether data remains before disposal. Use your organization's recordkeeping and approval procedures for sale, disposal and accounting.

**[Explore Tarkenil software products](https://tarkenil.com/pages/software-products)** · [Ask about asset management tools](https://tarkenil.com/pages/contact)

## Related practical guides

- [Build an equipment maintenance register: a Tarkenil Asset use case](/en/micro-saas/tarkenil-asset-equipment-maintenance-register/)
- [Quarterly physical asset inventory: reconcile the register with actual equipment: Tarkenil Asset](/en/micro-saas/tarkenil-asset-physical-inventory-reconciliation/)
- [Reduce lost equipment and double booking with a loan-and-return log: Tarkenil Asset](/en/micro-saas/tarkenil-asset-equipment-loan-return-log/)
