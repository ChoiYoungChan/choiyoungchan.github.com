---
layout: single
lang: en
locale: en-US
title: "BFG Repo-Cleaner: remove large files and secrets from Git history"
excerpt: "Understand history rewriting, credential rotation, backups and repository cleanup."
description: "Understand history rewriting, credential rotation, backups and repository cleanup."
permalink: /en/git/git-bfg/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-01-10
last_modified_at: 2027-01-01
---

## What BFG does
[BFG Repo-Cleaner](https://rtyley.github.io/bfg-repo-cleaner/) rewrites Git history to remove unwanted files, blobs or text. Large binary files and accidentally committed keys remain in earlier commits after ordinary deletion. BFG can help reduce history size or remove known sensitive material; it cannot revoke credentials or erase every existing clone, cache or fork.

If a key or password was exposed, revoke or rotate it immediately. Do not wait for cleanup. Rewrite shared history only with coordination and a protected backup.

## When to use it
- A large file blocks pushes or bloats a repository. Hosting services have file-size restrictions; check the provider's current documentation.
- Credentials or private material entered history.
- A previous cleanup was incomplete. Consider git-filter-repo for complex rewriting.

## Installation
On macOS, Homebrew offers brew install bfg. On Windows, install a compatible Java runtime and obtain the JAR from the [official download and instructions](https://rtyley.github.io/bfg-repo-cleaner/#usage). Keep a secured backup separately from the mirror to be rewritten.

## Example procedure
Use a fresh mirror of a disposable example repository or a coordinated maintenance copy. First ensure the tip no longer contains the offending content, because BFG protects current commits by default.

~~~bash
git clone --mirror https://example.com/team/repo.git repo.git
bfg --delete-files 'private.key' repo.git
bfg --delete-folders 'unwanted-folder' repo.git
bfg --strip-blobs-bigger-than 100M repo.git
cd repo.git
git reflog expire --expire=now --all
git gc --prune=now --aggressive
~~~

Choose only the needed cleanup option. On Windows substitute java -jar /path/to/bfg.jar for bfg. The original command name for removing objects above a size is --strip-blobs-bigger-than; --strip-biggest-blobs takes a count, not a size.

Inspect the resulting refs, history and representative files before replacing the remote. Rewriting can change every affected commit ID, signatures, branch tips and open pull requests. Coordinate pushing the rewritten refs and fresh clones with collaborators. Follow the hosting provider's instructions for cached copies and pull request references. Add ignore rules or use Git LFS where appropriate to prevent recurrence.

## References
- [BFG official documentation](https://rtyley.github.io/bfg-repo-cleaner/)
- [Windows walkthrough](https://medium.com/@vs28031996/remove-git-history-with-bfg-repo-cleaner-866808826eea)
- [Removing large files on macOS](https://qiita.com/aosho235/items/f944c0148a6fbe711a5a)
- [Removing passwords from history](https://qiita.com/jnchito/items/64ffb76a9c645323f43c)

