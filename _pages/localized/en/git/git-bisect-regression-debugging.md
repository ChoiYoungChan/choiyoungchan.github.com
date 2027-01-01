---
layout: single
lang: en
locale: en-US
title: "Git bisect: identify the commit that introduced a regression"
excerpt: "Use binary search and a reproducible automated test to narrow the first bad commit."
description: "Use binary search and a reproducible automated test to narrow the first bad commit."
permalink: /en/git/git-bisect-regression-debugging/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Why bisect instead of reviewing every commit?
Yesterday's build worked, but today's deployment fails. Logs establish the trigger without identifying which of dozens of changes caused it. Git bisect repeatedly splits the interval between a known good revision and a known bad revision. A linear history that changes from good to bad once has approximately seven decisions for 100 candidates. Merge histories and repeated fixes or regressions complicate the conclusion.

## 1. Prepare a disposable repository
Run the following in an empty directory, not your working project. It requires Bash and Python 3.

```bash
mkdir bisect-demo
cd bisect-demo
git init -b main
git config user.name "Demo"
git config user.email "demo@example.com"

printf 'print(2 + 2)\n' > app.py
git add app.py
git commit -m "Good: return 4"
git tag good-demo

printf '# initial example\n' > README.md
git add README.md
git commit -m "Add documentation"

printf 'print(2 + 3)\n' > app.py
git add app.py
git commit -m "Bug: incorrect calculation"

printf '# another change\n' >> README.md
git add README.md
git commit -m "Update documentation"
```

The first revision prints 4. The third introduces a bug that prints 5; the fourth merely edits documentation. The latest commit is therefore not necessarily responsible.

## 2. Automate the test
The current HEAD is bad and the tagged revision is good. Replace python3 with python if that is your interpreter.

```bash
git bisect start HEAD good-demo
git bisect run sh -c 'out=$(python3 app.py) || exit 125; test "$out" = "4"'
```

An exit code of 0 means good; 1–127 except 125 means bad. 125 means the revision cannot be evaluated. In production, distinguish build failures from functional failures and establish the exit-code contract before starting. The example returns 125 when the interpreter fails.

Git reports the first bad commit, expected to be the revision labeled Bug: incorrect calculation.

```bash
git bisect log
git bisect reset
```

Record the hash and inspect its diff with git show <commit>. Reset returns to the checkout from before the session.

## 3. Production checklist
- Preserve uncommitted changes; a separate worktree is convenient.
- Define a deterministic test. Dates, network conditions and external APIs should not determine the result accidentally.
- Skip unbuildable historic revisions rather than silently classifying them as bad (git bisect skip or exit 125).
- Inspect context when the history contains a repair followed by another failure.
- Verify the suspect commit and its parent with the same inputs; do not treat bisection as proof of the entire root cause.

## Conclusion
Bisect finds a boundary, not a fix. Inspect the diff, create a regression test that reproduces the issue, then patch and run the original test again.

- [Git bisect documentation](https://git-scm.com/docs/git-bisect)
- [Parallel development with worktree](/git/git-worktree-parallel-development/)
