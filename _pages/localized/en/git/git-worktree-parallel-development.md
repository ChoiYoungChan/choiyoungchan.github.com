---
layout: single
lang: en
locale: en-US
title: "Git worktree: develop in parallel without repeatedly switching branches"
excerpt: "Separate feature development and urgent fixes in multiple working directories while preserving work in progress."
description: "Separate feature development and urgent fixes in multiple working directories while preserving work in progress."
permalink: /en/git/git-worktree-parallel-development/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## When another branch needs an urgent change
A feature is halfway implemented when an urgent fix arrives. git switch may refuse to switch because of uncommitted changes. Stashing or temporary commits helps, but becomes inconvenient if both versions must run at the same time.

Git worktree attaches several working directories to one repository. Each has its own checkout and index; commit objects and ordinary branch references are shared.

| Method | What it does | Best fit |
| --- | --- | --- |
| git switch | Changes current checkout | One task at a time |
| git stash | Temporarily stores edits | Short interruption |
| git worktree | Adds a separate working directory | Parallel feature and fix |
| git clone | Creates another repository | Independent repository references |

A worktree still uses disk space for the files it checks out; it avoids duplicating most Git objects.

## 1. Separate a feature from an urgent fix
Assume my-project contains commits and its main branch exists.

```bash
git switch -c feature/report
git status --short
git worktree add -b fix/login ../my-project-fix main
git worktree list
```

Expected listing (paths and hashes vary):

```text
/work/my-project      abc1234 [feature/report]
/work/my-project-fix  abc1234 [fix/login]
```

Continue feature/report in the original directory and fix/login in the new one.

```bash
cd ../my-project-fix
git status --short
git branch --show-current
```

After editing and testing the fix, stage only the relevant files. The source path here is illustrative.

```bash
git add src/login.py
git diff --cached
git commit -m "Fix login validation"
```

## 2. Clean up after completion
Merge or otherwise preserve the commit as needed and leave the directory before removing it.

```bash
cd ../my-project
git -C ../my-project-fix status --short
git worktree remove ../my-project-fix
git worktree list
```

The removal command normally rejects an unclean worktree. Inspect and preserve unfinished work. Removing the worktree does not delete its branch.

## 3. Operating constraints
Two worktrees normally cannot check out the same branch. For review or comparison create a detached worktree:

```bash
git worktree add --detach ../my-project-review HEAD
```

Dependencies, server ports, local databases and environment variables aren't isolated automatically. Allocate a unique port and separate test data. Inspect git status in each directory and keep task-specific changes in their own branch. Independent worktrees also help AI coding agents avoid overwriting one another, but Git can still encounter a merge conflict if both modify the same code.

- [Git worktree documentation](https://git-scm.com/docs/git-worktree)
- [GitHub Desktop guide](/git/github-desktop/)
- [Review AI-generated changes](/ai/ai-coding-git-diff-test/)
