---
layout: single
lang: en
locale: en-US
title: "GitHub Desktop: a practical guide to visual Git workflows"
excerpt: "Install GitHub Desktop, create and clone repositories, commit, sync, resolve conflicts and review AI-generated code."
description: "Install GitHub Desktop, create and clone repositories, commit, sync, resolve conflicts and review AI-generated code."
permalink: /en/git/github-desktop/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2025-02-20
last_modified_at: 2027-01-01
---

## What GitHub Desktop does
GitHub Desktop is a graphical interface for Git. It helps beginners and experienced developers manage commits, branches and collaboration without memorizing every command. It is still Git underneath: a commit is local, and pushing publishes it.

## 1. Installation and settings
1. Download the installer for your operating system from [the official website](https://desktop.github.com/) and follow the installation instructions.
2. On Windows open File > Options; on macOS open GitHub Desktop > Settings. In Accounts select Sign in to GitHub.com.
3. Under Git enter your name and email, which appear in commits. Choose your preferred editor in settings for editing and resolving conflicts.

## 2. Manage repositories
To create a local repository, select File > New repository, enter its name, location and description, optionally select a .gitignore template and license, then select Create repository. Publishing to GitHub is a separate action.

To clone an existing remote, select File > Clone repository, choose URL or a listed repository, choose the local path and select Clone.

When files change, the Changes tab lists them and displays their diffs. Check only intended files, write a meaningful Summary and optional Description, and select Commit to the current branch. Commit does not publish anything to the remote. Select Push origin and confirm the new commit on GitHub. Fetch origin updates knowledge of the remote; when updates exist, Pull origin integrates them locally.

## 3. Branches
Use Current Branch > New branch, enter a name and create the branch. Switch with the same dropdown. To combine work, first switch to the destination branch, then choose Branch > Merge into current branch and select the source branch. Review the result before pushing. A fast-forward merge need not create a separate merge commit.

## 4. Resolve a conflict
A merge or pull can display files with overlapping changes. Open each in an editor, examine the conflicting alternatives, resolve them and save. Do not simply choose one side if both contain required changes. Mark the resolved files as resolved, then commit the merge. Run tests before publishing the resolution.

## 5. History, settings and stash
Repository > Repository settings manages settings such as the remote and repository configuration. Use History to inspect commit messages, files and diffs. For unfinished edits, right-click the list heading under Changes and select Stash All Changes, if available in your version. When switching branches, Desktop may offer to bring edits along or leave them on the current branch. To resume, inspect the target branch and working tree and use Stashed Changes > Restore. Menu names vary by platform and version.

## 6. Review AI-generated code
1. Inspect Changes before committing. Look for files outside the request, credentials, generated logs and unrelated edits.
2. Select only files intended for the commit. Fix unwanted additions in the editor without discarding unrelated work.
3. Exercise success and failure cases. For stock deduction, test quantity zero, negative quantities, and exactly available inventory.
4. Commit with a concise reason and push once the result is verified.

Use a dedicated branch when experimenting. The terminal commands git diff and git diff --cached provide an additional view of working and staged patches. See [the AI code validation guide](/ai/ai-coding-git-diff-test/).

## References
- [GitHub Desktop docs](https://docs.github.com/en/desktop)
- [Stashing and restoring changes](https://docs.github.com/en/desktop/making-changes-in-a-branch/stashing-changes-in-github-desktop)

GUI tooling makes collaboration easier, but the same basic habits apply: keep changes focused, inspect diffs, test, and understand when work becomes public.
