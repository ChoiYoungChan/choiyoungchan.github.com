---
layout: single
lang: en
locale: en-US
title: "Git command reference: initialization, staging, branches and remotes"
excerpt: "A practical Git command reference organized by setup, day-to-day work, branches and diagnosis."
description: "A practical Git command reference organized by setup, day-to-day work, branches and diagnosis."
permalink: /en/git/git-command/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-01-10
last_modified_at: 2027-01-01
---

## Initial setup
~~~bash
git init
git config --global user.name "Your Name"
git config --global user.email "name@example.com"
git config --list
~~~

git init creates the metadata directory .git. The global name and email become the default commit identity; set them locally instead when projects require distinct identities.

## Daily commands
| Command | Purpose |
| --- | --- |
| git remote / git remote -v | List remote names or URLs |
| git status | Inspect working tree and index |
| git clone URL | Copy a remote repository |
| git add path | Stage file or directory |
| git add . | Stage changes under current path |
| git add -p | Interactively stage individual hunks |
| git commit -m "message" | Create a local commit |
| git commit --amend -m "new message" | Replace the most recent commit |
| git push -u origin main | Publish and set upstream |
| git fetch | Obtain remote objects and tracking refs without integrating |
| git merge origin/main | Integrate named ref into current branch |
| git pull | Fetch and integrate using configured merge or rebase behavior |

Before running git add ., inspect status and diffs; avoid staging secrets and temporary files. Amend changes the latest commit ID. Use it on unpublished work unless coordinated. A fetch followed by inspection and merge is often useful when avoiding surprises.

## Branch operations
~~~bash
git branch feature                 # create
git checkout feature               # switch
git checkout -b bugfix/example     # create and switch
git branch -m old-name new-name    # rename
git branch -d feature              # delete when eligible
git branch -a                      # list local and remote-tracking references
~~~

git switch is a modern alternative for checkout's branch-switching behavior. File-oriented git checkout can discard local edits, so prefer git restore path only when intentionally restoring a file and check what will change first.

## Useful diagnostic commands
~~~bash
git add -f path                     # deliberately override ignore
git stash                          # temporarily store tracked edits
git stash list
git stash apply                    # restore without deleting stash entry
git diff                           # unstaged differences
git diff --staged                  # staged changes versus HEAD
git diff HEAD^ HEAD                # latest commit's changes
git diff branch1 branch2           # compare branch snapshots
git log --oneline --graph --all     # visualize history
git rebase main                    # replay current branch on main
git rm path                        # remove tracked file and stage removal
~~~

git stash does not normally include untracked files unless requested with -u. git rebase differs from merge: it replays commits and changes their identities. git rm -f can discard locally changed content; inspect first.

## Example workflow
Fetch updates, start a task branch, edit and verify, inspect git diff, stage targeted changes and review git diff --staged. Commit with a meaningful message and push to the intended branch. Do not confuse a local commit with a published one.

- [Git reference](https://git-scm.com/docs)
- [Git command collection](https://khs613.github.io/github/github-base/)
- [Atlassian Git glossary](https://www.atlassian.com/git/glossary)
- [git rm notes](https://snowsystem.net/git/git-command/git-rm/#)
