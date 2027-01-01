---
layout: single
lang: en
locale: en-US
title: "Git submodules: include another repository at a pinned revision"
excerpt: "Add, clone and update submodules while keeping parent and dependency commits reproducible."
description: "Add, clone and update submodules while keeping parent and dependency commits reproducible."
permalink: /en/git/git-submodule/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-01-10
last_modified_at: 2027-01-01
---

## What is a submodule?
Git submodule lets a project include a separate Git repository under a subdirectory, like independent building blocks. The parent repository records the submodule path, URL (in .gitmodules), and a gitlink pointing to a specific commit. It does not track all the nested files as ordinary parent paths.

## Benefits and use cases
Submodules allow reusable libraries, shared code across projects and decomposition of large systems while maintaining independent development and release histories. Pinning a commit makes the dependency revision reproducible. The trade-off is additional management and possible merge conflicts over dependency pointers.

## Add, clone and initialize
~~~bash
git submodule add https://example.com/team/library.git vendor/library
git add .gitmodules vendor/library
git commit -m "Add library submodule"
~~~

For a new clone:

~~~bash
git clone --recurse-submodules https://example.com/team/project.git
~~~

For an existing checkout:

~~~bash
git submodule init
git submodule update --init --recursive
git submodule status
~~~

git submodule update checks out the commits recorded by the parent, not necessarily the latest upstream version. Specify vendor/library to update only that submodule.

## Update the pinned version
~~~bash
git submodule update --remote vendor/library
git diff --submodule
git add vendor/library
git commit -m "Update library revision"
~~~

Inspect the upstream revision and run the parent project's tests before recording the new gitlink. Ensure the submodule commit is actually pushed to its own accessible remote before pushing the parent pointer; otherwise teammates cannot initialize it.

## Common pitfalls
The default update often uses detached HEAD. To edit the submodule, switch to an appropriate branch inside it, commit and push there, then stage the new pointer in the parent. Preserve uncommitted nested edits before updates. Resolve a gitlink conflict by choosing and testing the intended submodule revision.

To remove an existing module, first inspect for unfinished work, then git submodule deinit vendor/library and git rm vendor/library; inspect changes to .gitmodules and commit. deinit alone unregisters local checkout rather than removing the tracked dependency from the parent. Do not blindly delete internal Git metadata.

[Git submodule documentation](https://git-scm.com/docs/git-submodule).
