---
layout: single
lang: en
locale: en-US
title: "How to create and use .gitignore"
excerpt: "Keep generated files, logs and local-only configuration out of Git with repository ignore rules."
description: "Keep generated files, logs and local-only configuration out of Git with repository ignore rules."
permalink: /en/git/gitignore/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-01-10
last_modified_at: 2027-01-01
---

## What .gitignore does
Git projects commonly contain log files, build output, editor caches and generated libraries that do not belong in shared version control. A .gitignore file contains patterns describing untracked paths Git should ignore. It does not remove files already tracked or prevent a secret already committed from appearing in history.

## 1. Create it on GitHub
When creating a repository, choose an optional .gitignore template matching the project, such as Unity or Unreal Engine. These templates omit commonly generated editor artifacts.

![Repository creation screen with .gitignore template](https://user-images.githubusercontent.com/40765022/148752883-c7697b8c-3fd4-4157-ab96-ad8b50be26c2.png)

## 2. Create it locally
Open Git Bash in the project root and run touch .gitignore, or create a plain text file named .gitignore in an editor. The leading dot is part of the name.

![Creating the ignore file in a terminal](https://user-images.githubusercontent.com/40765022/148751318-a65f38e7-5eb2-4716-81c1-3ce30930041c.png)

![The generated .gitignore file](https://user-images.githubusercontent.com/40765022/148751360-d89b749a-b9dd-4c8b-b2db-59960038cee1.png)

For example:

~~~gitignore
*.log
/.env
/build/
/Library/
/Temp/
!build/README.md
~~~

The leading slash anchors a pattern to this .gitignore directory. A trailing slash denotes a directory. ! reverses a preceding pattern, but Git cannot re-include a file when its entire parent directory is excluded; if keeping build/README.md, instead use /build/* followed by !/build/README.md. Choose patterns specific to your project.

## 3. Use a generator
[gitignore.io](https://www.toptal.com/developers/gitignore) can combine patterns for multiple languages, editors and tools (for example Unity and PHP). Review its output rather than blindly applying exclusions.

![Generator selection for project technologies](https://user-images.githubusercontent.com/40765022/148751396-7af81d8b-41c3-4425-9444-cc7902121db6.png)

Copy the rules into .gitignore.

## 4. Commit and verify
~~~bash
git add .gitignore
git commit -m "Add project ignore rules"
git push
git status --ignored
git check-ignore -v logs/debug.log
~~~

If a file is already tracked and you intentionally want to remove it from version control but retain the local file, git rm --cached path followed by a commit achieves that; ensure shared build dependencies are not accidentally removed. Never treat .gitignore as a credential vault. If credentials were exposed, revoke them and handle history separately.

[Git ignore pattern reference](https://git-scm.com/docs/gitignore).
