---
layout: single
lang: en
locale: en-US
title: "Sourcetree: visual Git repository management guide"
excerpt: "Install Sourcetree, manage changes and branches, resolve conflicts and use stash, rebase and submodules."
description: "Install Sourcetree, manage changes and branches, resolve conflicts and use stash, rebase and submodules."
permalink: /en/git/sourcetree/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-05-20
last_modified_at: 2027-01-01
---

## What Sourcetree offers
Sourcetree is a graphical Git client that visualizes repository history, diffs and branches. It lets developers manage Git operations through a GUI, but commit, push, merge and rebase have the same meanings as on the command line.

## 1. Installation and settings
Download an installer matching your OS from the [official website](https://www.sourcetreeapp.com/) and follow the setup prompts. In Tools > Options (Windows) or Preferences (macOS), configure the Git user name/email and preferred external editor or merge tool. Under accounts or authentication, connect your preferred platform when supported (GitHub, GitLab or Bitbucket); otherwise clone by URL using the appropriate authentication method. Menu labels vary across platforms and versions.

## 2. Manage repositories
Use New/Create repository to choose a location and name and initialize a local repository. Use Clone to supply the source URL and target folder for a remote repository.

Changes appear in the working copy or File Status area. Select files and stage the intended content, inspect diffs, write a message and select Commit. This creates a local commit. Push sends your selected branch to the remote; verify the remote branch after completion. Pull obtains and integrates upstream changes, while Fetch obtains them without integration. Review the fetch before merging if the changes are unexpected.

## 3. Branches
Select Branch, enter a descriptive name and create it from the intended commit. Switch by choosing a branch in the list. To merge, check out the destination branch first, then use Merge to select the source. Review history and file changes and run tests before publishing.

## 4. Conflict resolution
When a merge or pull encounters conflicting edits, the working-copy area shows conflicted files. Open the external merge tool or editor; compare both versions and their common base if offered. Edit to the correct combined content. Save, mark resolved, verify all conflicts are gone and commit the merge. Do not mark a file resolved while conflict markers remain.

## 5. Advanced features
- Stash: temporarily store unfinished changes; inspect the Stashes list and apply to the intended branch, preserving unrelated edits.
- Rebase: replay a branch's commits onto a different base. Use the history/branch context menu, confirm the intended base and avoid rewriting shared published history without coordination.
- Submodule: in Repository or the submodule menu, add another repository by URL and destination path. Remember that the parent tracks a specific submodule commit, so verify access and test after updating.

## Practical workflow
For a bug fix, fetch main, make a named feature branch, edit and test, inspect the file diffs, stage the intended changes, commit and push the feature branch. Review the branch graph before integration. The GUI makes this workflow accessible, while the command line remains useful for complex diagnostics.

- [Sourcetree official site](https://www.sourcetreeapp.com/)
- [Git reference](https://git-scm.com/docs)

