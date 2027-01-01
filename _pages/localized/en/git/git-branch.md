---
layout: single
lang: en
locale: en-US
title: "Git branches: create, switch, rename and merge"
excerpt: "Understand branch references, HEAD and collaborative branch workflows with command examples."
description: "Understand branch references, HEAD and collaborative branch workflows with command examples."
permalink: /en/git/git-branch/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-01-05
last_modified_at: 2027-01-01
---

## What a branch represents
A Git branch is a movable reference to a commit, not a complete copy of the repository or a separate working directory. Creating a branch from the current version establishes another line of development that shares earlier history. A separate checkout can be created with git worktree if two tasks must use files concurrently.

## Why use branches?
- Experiment with a new implementation without changing the release branch.
- Keep a reference to a known version (a tag may be better for a fixed release).
- Collaborate by developing independent features/fixes, reviewing each and integrating into a shared main branch.

A common team workflow maintains main as the integration point. Developers fetch current main, create task branches, commit and push them, then merge through a review or pull request according to the team's policy. Avoid competing direct pushes to main.

## Terms
HEAD usually points to the current branch. In detached HEAD it points directly to a commit. master and main are conventional default branch names, configurable when initializing Git.

## Commands
~~~bash
git branch <branch_name>                     # create
git branch -d <branch_name>                  # delete merged branch
git branch -m <old_name> <new_name>           # rename
git branch                                   # local list, * = current
git branch -a                                # include remote-tracking refs
git checkout <branch_name>                   # switch (legacy command)
git checkout -b <branch_name>                # create and switch
git checkout -                               # previous branch
~~~

Modern Git also supports git switch and git switch -c for the branch operations. Use git branch -d only after ensuring relevant work is integrated; it refuses certain unmerged branches.

## Example
~~~bash
git switch main
git pull --ff-only
git switch -c feature/new-feature
# Edit, test, stage and commit
git add path/to/file
git commit -m "Add new feature"
git push -u origin feature/new-feature
~~~

Likewise use bugfix/issue-123 for an independent fix. After review, integrate feature/new-feature through the team's merge/pull request process, or locally:

~~~bash
git switch main
git merge feature/new-feature
~~~

Keep branch names descriptive. Before switching, check git status: uncommitted edits may follow the checkout or prevent switching. Do not use a branch as a substitute for a durable backup of untracked files.

[Git branch documentation](https://git-scm.com/docs/git-branch).
