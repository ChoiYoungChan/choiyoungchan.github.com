---
layout: single
lang: en
locale: en-US
title: "Git rebase: modify, reorder and remove local commits"
excerpt: "Use interactive rebase to organize a branch's history, resolve conflicts and understand the consequences."
description: "Use interactive rebase to organize a branch's history, resolve conflicts and understand the consequences."
permalink: /en/git/git-rebase/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-01-10
last_modified_at: 2027-01-01
---

## What is rebase?
Git rebase changes the base of a series of commits. It replays commits on another commit, like rebuilding a section of track following a new starting point. It can produce a logical, linear history without merge commits, but the replay creates different commit IDs.

## Why use it?
- Bring a feature branch up to date with main while preserving individual logical changes.
- Correct commit messages, change order, split or combine commits.
- Organize unpublished commits before sharing with teammates.

## Rebase a feature onto main
~~~bash
git switch feature
git status --short
git rebase main
~~~

The target main is the current local reference. Fetch and inspect updates first if you need the remote state. With a conflict, resolve files, stage the resolutions, then git rebase --continue. git rebase --abort restores the pre-rebase state; git rebase --skip omits the current change, so use it only when intentionally discarding that patch or confirming it is already incorporated.

## Interactive rebase
To edit the last three commits of a private branch:

~~~bash
git branch backup-before-rebase
git rebase --interactive HEAD~3
~~~

Git opens a list from oldest to newest. Change pick to reword to modify a message, edit to pause and modify content, squash or fixup to combine with the preceding change, or drop to omit a commit. Reorder lines if dependencies remain valid. During edit, use git commit --amend and git rebase --continue. Review git log and test after completion.

## Important constraints
Rebasing commits already relied upon by others rewrites their shared history. Prefer ordinary merges on shared branches. If a published personal branch must be rewritten, coordinate first and use git push --force-with-lease rather than a blind force push; review the expected remote revision before updating. Never assume a force-with-lease makes every collaboration race harmless.

If a rebase result is wrong, inspect the backup branch or use git reflog to locate the previous commit, then create a recovery branch. A backup reference makes experimentation less risky.

[Git rebase documentation](https://git-scm.com/docs/git-rebase).
