---
layout: single
lang: en
locale: en-US
title: "Record partial cancellations and credits with Tarkenil Invoice"
excerpt: "Keep the original invoice record and reconcile the reason and amount of a credit."
description: "Keep the original invoice record and reconcile the reason and amount of a credit."
permalink: /en/micro-saas/tarkenil-invoice-credit-note-partial-discount/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: "On this page"
date: 2027-01-02 00:54:51 +0900
last_modified_at: 2027-01-02 00:54:51 +0900
---

## What if a customer cancels part of an order after invoicing?

Overwriting the original invoice can make it difficult to determine what was initially billed and why it changed. This is especially troublesome if the document has already been sent to the customer: the two parties may retain different records. Preserve the original and record the adjustment separately.

![Tarkenil Invoice workflow: Original invoice → Credit note → Adjusted balance (illustrative diagram)](/assets/images/micro-saas/20270102/tarkenil-invoice-credit-note-partial-discount.svg)

*Illustrative workflow, not a product screenshot.*

## A credit note is not a payment

The official product listing describes Tarkenil Invoice as a tool for creating invoices, quotes and credit notes. A credit note can document a reduction in an invoiced amount, but creating one does not itself initiate a bank transfer or card refund.

## 1. Separate the original transaction and reduction

Consider this hypothetical order, excluding taxes and other fees.

| Item | Calculation | Amount |
|---|---|---:|
| Original invoice | 20 × $25 | $500 |
| Cancelled units | 3 × $25 | $75 |
| Adjusted invoice value | $500 - $75 | $425 |
| Actual receipts | | $400 |
| Outstanding balance | $425 - $400 | $25 |

Check actual tax treatment and applicable document requirements for the transaction and jurisdiction.

## 2. Record the adjustment and reconcile payment

1. Confirm the original invoice number, date, client and amount.
2. Record the cancelled quantity, unit price, reason for credit or return, and date.
3. Open the credit-note feature on the official Tarkenil Invoice site and document the adjustment in relation to the original transaction.
4. Check the arithmetic and explain both the amount credited and the revised balance to the customer.
5. Compare the bank or payment provider's records. Keep an actual refund or an agreed future offset separate from the document adjustment.

## 3. Reconcile at month-end

For each client, verify the relationship between invoiced amount, credits, actual payments and outstanding balances. If the client had already paid $500, the $75 credit could leave a balance to return or settle separately. Check the payment record to avoid paying the same refund twice.

Track the time required to locate original records and the number of unresolved discrepancies. A clear record of the original transaction and subsequent changes makes client discussions easier.

**[Manage billing documents with Tarkenil Invoice](https://invoice.tarkenil.com/)** · [Official product directory](https://tarkenil.com/pages/software-products)

## Related practical guides

- [Create clear service quotes with scope and extras: Tarkenil Invoice](/en/micro-saas/tarkenil-invoice-quote-scope-approval/)
- [Review customer receivables every week with Tarkenil Invoice](/en/micro-saas/tarkenil-invoice-overdue-balance-aging-review/)
- [Manage milestone billing for client projects with Tarkenil Invoice](/en/micro-saas/tarkenil-invoice-project-milestone-billing/)
