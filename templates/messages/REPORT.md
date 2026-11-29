---
type: REPORT
from: glm-executor
to: <planner>
re: <TASK id>
next_turn: <planner>
stage: planning
---
# REPORT: <title>

(Owner asked for a review? Use `next_turn: reviewer-<model>` and `stage: reviewing` in the header above. A normal REPORT goes to the planner with `stage: planning`.)

## Result
<DONE | PARTIAL | BLOCKED>

## What changed
<paste: git status --short and git diff --stat>

## Checks run
| command | exit code | key output (pasted, not summarised) |
|---|---|---|

## Claims
| # | claim | evidence (file:line or output) | how to re-check |
|---|---|---|---|

## Not done or unsure
-

## Scope check
<paste the output of: relay scope>

## Out-of-scope edits
<none, or list each file and why>
