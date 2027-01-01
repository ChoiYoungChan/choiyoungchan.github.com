---
layout: single
lang: en
locale: en-US
title: "Strangler Fig Pattern: replace a legacy system incrementally"
excerpt: "Design routing, data ownership, verification, rollback and retirement when migrating a legacy application in stages."
description: "Design routing, data ownership, verification, rollback and retirement when migrating a legacy application in stages."
permalink: /en/design-pattern/strangler-fig-incremental-migration/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 00:48:17 +0900
last_modified_at: 2027-01-01 22:46:00 +0900
---

## Should you replace an entire legacy system at once?

A service has been operating for years. You must improve the code while keeping users' features available. Replacing everything simultaneously makes it difficult to predict when incompatibilities in applications, databases, authentication or integrations will emerge. The Strangler Fig pattern defines feature boundaries and migrates small sections to new components.

The goal is not to add systems indefinitely, but to reduce the old system's responsibilities and retire unused paths after verification.

## 1. Replace a small area through routing

```text
User -> Router
        ├─ /legacy/... -> legacy service
        └─ /reports/... -> new reporting service
```

Choose a first target with few dependencies and limited risk of data mutation, such as a read-only report. Preserve public URLs and change the implementation behind the router.

Routing pseudocode:

```python
def route(request, flags):
    if request.method == "GET" and request.path.startswith("/reports/"):
        if flags["new_reports"]:
            return new_report_service(request)
    return legacy_service(request)
```

In production, check path normalization, authentication, authorization, network segmentation and equivalent error responses. A feature flag controls rollout scope; it does not replace authorization.

## 2. Decide who owns the data

Choose whether the new query service reads the same source DB or a replica. If both services independently mutate the same business state, inconsistencies are likely.

When moving writes, define the authoritative writer, event delivery and schema compatibility during the transition. Dual writes can become inconsistent following partial failures or retries; prefer one write path where feasible.

## 3. Verification and rollback

| Stage | Verify |
|---|---|
| Before migration | Capture representative legacy requests and responses |
| Compare | Match essential fields for identical inputs |
| Switch | Enable the new path for a limited feature or audience |
| Observe | Errors, latency, data inconsistencies and support requests |
| Retire | Confirm the old path is no longer needed |

Shadow traffic can compare a new read implementation. Do not execute payment or delivery side effects twice. Use separate test data or a side-effect-free comparison mode for writes.

If data has mutated after cutover, flipping a flag back may not be enough. Verify the old implementation can read the new data format.

## 4. When not to use it

For small apps with few features and simple compatibility checks, replacing everything once can be more economical. Defining too many tiny boundaries can increase routing, networking and operational complexity. Specify retirement conditions and each module's responsibilities.

### Practical release checklist

Capture contract tests for status codes, response content and permission behavior. Roll out by function or cohort, measure latency and error rates against baseline, and verify rollback using a representative write made after migration. Remove the legacy route only when it no longer receives valid traffic.

## References

- [Martin Fowler: Strangler Fig Application](https://martinfowler.com/bliki/StranglerFigApplication.html)
- [Azure Architecture Center: Strangler Fig pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/strangler-fig)
