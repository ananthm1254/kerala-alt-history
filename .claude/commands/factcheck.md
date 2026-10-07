---
description: Fact-check the real-history parts of a file or period
argument-hint: <file path or period>
---

> Suggested approach only. Use your judgement: change the steps, tools or order if a better way fits the task.


Use the `fact-checker` agent on **$ARGUMENTS**.

Give the agent the file(s) and these instructions: check every (R) and (◇) claim — dates, names,
places, numbers, titles — against reliable sources. Ignore (◆) events except to flag ones that
contradict real facts they depend on. Return a table: claim · verdict (correct / wrong / unsure) ·
correct version · source URL.

When the agent returns, show the user the wrong and unsure items, propose fixes, and save the
verified facts to `research/`. Apply fixes only after the user approves.
