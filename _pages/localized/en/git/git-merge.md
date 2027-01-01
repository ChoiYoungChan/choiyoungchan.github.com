---
layout: single
lang: en
locale: en-US
title: "Git merge: fast-forward, merge commits and conflict resolution"
excerpt: "Learn how to integrate branches, reproduce a merge conflict and choose merge options."
description: "Learn how to integrate branches, reproduce a merge conflict and choose merge options."
permalink: /en/git/git-merge/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-01-05
last_modified_at: 2027-01-01
---

## What is a merge?
After developing on a local branch, changes can be integrated into another branch. Git compares the two tips and their common ancestor. If both sides change the same lines incompatibly, it stops and asks you to decide what to keep.

A typical conflict looks like:

~~~text
<<<<<<< HEAD
code from the current branch
=======
code from the incoming branch
>>>>>>> feature
~~~

Edit the file to a valid result, remove all markers, run tests, stage the resolution and commit. Use git status to identify remaining unresolved paths. If you need to abandon the merge, git merge --abort generally restores the state before it began; preserve unfinished work before starting.

## Fast-forward merge
Suppose master (or main) points to commit A, and dev_2_1202 contains A followed by B. Merging that branch into main advances main to B without a separate merge commit.

~~~bash
git switch -c test
# Edit a file
git add .
git commit -m "test"
git switch main
git merge test
~~~

The direction matters: run git merge on the destination branch. A merge into the feature branch updates the feature, not main.

## Non-fast-forward merge
If both main and feature have their own commits after A, integrating them normally creates a commit with two parents.

~~~bash
git switch main
git switch -c feature
# Edit files
git add .
git commit -m "feature change 1"
# Make another change
git add .
git commit -m "feature change 2"
git switch main
# Make a different change
git add .
git commit -m "main change"
git merge feature
~~~

If conflicting edits overlap, fix them and git add each resolved path, then git commit. Inspect git log --graph --oneline --all.

## Rebase before merging
A feature branch can be rebased onto the current main to replay its commits and produce a linear history. This rewrites the feature commit IDs; avoid doing so to shared work unless the team explicitly coordinates it.

~~~bash
git switch dev_2_1202
git rebase main
git switch main
git merge dev_2_1202
~~~

If a rebase conflicts, fix and stage files, then git rebase --continue, or abort with git rebase --abort.

## Common options
- git merge feature: integrates feature into the current branch.
- git merge --squash feature: prepares the combined file changes in the index; a separate git commit is required. It does not record feature as a merge parent, useful for compacting experimental history.
- git merge --no-ff feature: records a merge commit even when fast-forward is possible.
- git merge --ff-only feature: declines a non-fast-forward merge.

For a new task, branch from updated main, make focused commits, push the feature for review, and merge under the repository's chosen policy. [Git merge documentation](https://git-scm.com/docs/git-merge).
