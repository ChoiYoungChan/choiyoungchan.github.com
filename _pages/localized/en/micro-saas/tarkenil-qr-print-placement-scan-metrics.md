---
layout: single
lang: en
locale: en-US
title: "Measure offline QR campaigns: compare placements using scan rates"
excerpt: "Distinguish scans from conversions and measure exposure denominators when comparing printed placements."
description: "Distinguish scans from conversions and measure exposure denominators when comparing printed placements."
permalink: /en/micro-saas/tarkenil-qr-print-placement-scan-metrics/
author_profile: true
sidebar_main: true
tags:
  - Tarkenil QR
  - QR
  - Micro SaaS
toc: true
toc_sticky: true
toc_label: "On this page"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## Does a high QR scan count prove an advertisement worked?
Printed campaigns reveal how many signs were ordered, but not necessarily how many people saw them. More scans do not prove visitors read the offer or purchased a product. A sign beside checkout and another at the entrance may have different foot traffic, so raw scan totals alone can be misleading.

## Solution: separate scan activity from downstream outcomes
[Tarkenil QR](https://qr.tarkenil.com/) describes dynamic-code statistics by day, country and device. Existing dynamic-plan holders can use these metrics to compare placements with separate codes.

The official page currently states that new paid purchases are paused. The free dynamic trial includes one code for up to 14 days or 100 scans. For long multi-location comparisons, check existing plan availability or use free static QR codes with your own website logs. The free static generator itself does not include dynamic scan statistics.


![Measure offline QR campaigns: compare placements using scan rates](/assets/images/micro-saas/20270102/tarkenil-qr-print-placement-scan-metrics.svg)

## Design and run a placement experiment
1. Choose locations A and B. Keep print size, design, copy and landing-page content the same.
2. Prepare distinct URLs on your own site, such as /offer/?src=counter and /offer/?src=entry, that render equivalent content.
3. Choose Link in Tarkenil QR and generate the two static codes in PNG or SVG format. If you have valid dynamic codes on an existing account, separate them by placement and verify the destinations. Do not assume a new free account includes two dynamic codes.
4. Test each sign with a phone and verify the campaign tag and destination. Log internal test scans.
5. Estimate or measure the number of people passing each location during comparable weekdays and hours. Keep scans, website requests and submitted inquiries as distinct metrics.

## Hypothetical calculation
Suppose location A receives 25 scans from an estimated 500 exposures and B receives 15 scans from 150. A has more scans, but its estimated scan rate is 25/500=5%, compared with 15/150=10% for B. The higher observed rate does not prove the location itself caused the improvement. Time of day, visitor mix, repeated scans and sample size all matter.

When exposure estimates are uncertain, disclose how they were obtained and swap locations across comparable periods. Calculate actual inquiry or purchase conversion using separate completion records.

## Start now
[Open the Tarkenil QR generator](https://qr.tarkenil.com/), create placement-specific static URLs and define the measurement protocol before paying for print materials.
