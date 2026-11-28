---
type: TASK
from: <planner>
to: glm-executor
re: <PLAN id>
next_turn: glm-executor
stage: executing
---
# TASK: <title>

kind: <investigate | execute>

## Goal
<one sentence>

## Read first
- AGENTS.md
- <files>

## Scope
may edit:
- <paths>
must not touch:
- <paths>
Everything else is read-only.

## Steps
1.
2.

## Done when (each item must be checkable)
- [ ]
- [ ]

## Report
Write a REPORT using `.agents/templates/REPORT.md`.
Paste real command output. Declare any out-of-scope edit.
If stuck, write a QUESTION and stop. Do not guess.
